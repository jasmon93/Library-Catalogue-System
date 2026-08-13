"""
main.py
-------
BIT1014 Group Project - Library Catalogue System

This is the program that actually talk to the user. It shows the
menu, asks questions with input(), and calls the models (Book,
Magazine) and the DatabaseManager to do the real work. I tried to
keep this file mostly about "talking to the user", not about SQL.

Domain chosen: Library Catalogue
Team members:
    MOHD KHALID BIN AHMAD NAHAR - B26010010
    ABDUL MUIZ BIN YAHAYA       - B26010101
"""

import csv
import sqlite3

from models import Book, Magazine
from db_manager import DatabaseManager


# ---------- small input helpers (so bad input never crash the program) ----------

def ask_nonempty(prompt):
    while True:
        text = input(prompt).strip()
        if text == "":
            print("This cannot be empty, please try again.")
            continue
        return text


def ask_year(prompt="Year: "):
    while True:
        text = input(prompt).strip()
        try:
            year = int(text)
        except ValueError:
            print("That is not a whole number, please try again.")
            continue
        if year < 1500 or year > 2100:
            print("Please enter a year between 1500 and 2100.")
            continue
        return year


# ---------- turn a database row back into an object, so I can use describe() ----------

def row_to_object(row):
    # row order match the table: item_id, item_type, title, year,
    # author, isbn, issue_number, is_borrowed
    item_id, item_type, title, year, author, isbn, issue_number, is_borrowed = row
    if item_type == "Book":
        obj = Book(item_id, title, year, author, isbn)
    else:
        obj = Magazine(item_id, title, year, issue_number)
    obj._is_borrowed = bool(is_borrowed)
    return obj


# ---------- sample data, so the database is not empty on first run ----------

def seed_sample_data(db):
    if db.get_all():
        return  # already got some data, dont add the sample twice
    sample_rows = [
        ("B001", "Book", "Harry Potter and the Philosopher's Stone", 1997,
         "J.K. Rowling", "9780747532699", ""),
        ("B002", "Book", "The Hobbit", 1937,
         "J.R.R. Tolkien", "9780261102217", ""),
        ("B003", "Book", "Clean Code", 2008,
         "Robert C. Martin", "9780132350884", ""),
        ("M001", "Magazine", "National Geographic", 2024,
         "", "", "Vol. 245 No. 3"),
        ("M002", "Magazine", "Time", 2024,
         "", "", "Issue 12"),
    ]
    for item_id, item_type, title, year, author, isbn, issue_number in sample_rows:
        db.add_item(item_id, item_type, title, year,
                    author=author, isbn=isbn, issue_number=issue_number)


# ---------- menu actions ----------

def add_book(db):
    print("\n-- Add a new book --")
    item_id = ask_nonempty("Book ID (e.g. B004): ")
    if db.find_by_id(item_id):
        print(f"Sorry, an item with ID '{item_id}' already exists.")
        return
    title = ask_nonempty("Title: ")
    author = ask_nonempty("Author: ")
    isbn = ask_nonempty("ISBN: ")
    year = ask_year()
    ok = db.add_item(item_id, "Book", title, year, author=author, isbn=isbn)
    if ok:
        print(f"Book '{title}' added successfully!")
    else:
        print("Something went wrong, that ID might already be used.")


def add_magazine(db):
    print("\n-- Add a new magazine --")
    item_id = ask_nonempty("Magazine ID (e.g. M003): ")
    if db.find_by_id(item_id):
        print(f"Sorry, an item with ID '{item_id}' already exists.")
        return
    title = ask_nonempty("Title: ")
    issue_number = ask_nonempty("Issue number: ")
    year = ask_year()
    ok = db.add_item(item_id, "Magazine", title, year, issue_number=issue_number)
    if ok:
        print(f"Magazine '{title}' added successfully!")
    else:
        print("Something went wrong, that ID might already be used.")


def view_all(db):
    rows = db.get_all()
    if not rows:
        print("\nNo items in the catalogue yet.")
        return
    print(f"\n----- Library Catalogue ({len(rows)} item(s)) -----")
    for row in rows:
        obj = row_to_object(row)
        print(obj.describe())     # describe() here can print either a Book or a Magazine line


def search_items(db):
    keyword = ask_nonempty("Enter a title or author to search: ")
    rows = db.search(keyword)
    if not rows:
        print(f"No item found matching '{keyword}'.")
        return
    print(f"\nFound {len(rows)} item(s):")
    for row in rows:
        obj = row_to_object(row)
        print(obj.describe())


def update_item(db):
    item_id = ask_nonempty("Enter the ID of the item to update: ")
    row = db.find_by_id(item_id)
    if not row:
        print(f"No item found with ID '{item_id}'.")
        return

    obj = row_to_object(row)
    print("Current details:")
    print(obj.describe())

    title = ask_nonempty("New title: ")
    year = ask_year()
    item_type = row[1]
    if item_type == "Book":
        author = ask_nonempty("New author: ")
        isbn = ask_nonempty("New ISBN: ")
        db.update_item(item_id, title, year, author, isbn, row[6])
    else:
        issue_number = ask_nonempty("New issue number: ")
        db.update_item(item_id, title, year, row[4], row[5], issue_number)
    print("Item updated successfully!")


def borrow_or_return(db):
    item_id = ask_nonempty("Enter item ID: ")
    row = db.find_by_id(item_id)
    if not row:
        print(f"No item found with ID '{item_id}'.")
        return

    title = row[2]
    is_borrowed = row[7]
    if is_borrowed:
        db.set_borrowed(item_id, False)
        print(f"'{title}' has been returned, it is now available.")
    else:
        db.set_borrowed(item_id, True)
        print(f"'{title}' is now marked as borrowed.")


def delete_item(db):
    item_id = ask_nonempty("Enter the ID of the item to delete: ")
    row = db.find_by_id(item_id)
    if not row:
        print(f"No item found with ID '{item_id}'.")
        return

    confirm = input(f"Are you sure you want to delete '{row[2]}'? (y/n): ").strip().lower()
    if confirm == "y":
        db.delete_item(item_id)
        print("Item deleted.")
    else:
        print("Cancelled, nothing was deleted.")


def export_csv(db):
    rows = db.get_all()
    if not rows:
        print("Nothing to export yet.")
        return

    filename = "catalogue_export.csv"
    header = ["item_id", "item_type", "title", "year", "author",
              "isbn", "issue_number", "is_borrowed"]
    try:
        with open(filename, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(header)
            for row in rows:
                writer.writerow(row)
        print(f"Catalogue exported to {filename} ({len(rows)} item(s)).")
    except OSError as e:
        print(f"Could not export the file: {e}")


# ---------- the menu loop ----------

def print_menu():
    print("\n===== LIBRARY CATALOGUE SYSTEM =====")
    print("1) Add a book")
    print("2) Add a magazine")
    print("3) View all items")
    print("4) Search items (title or author)")
    print("5) Update an item")
    print("6) Borrow / return an item")
    print("7) Delete an item")
    print("8) Export catalogue to CSV")
    print("0) Exit")


def main():
    db = DatabaseManager("library.db")
    seed_sample_data(db)
    print("Welcome to the Library Catalogue System!")

    while True:
        print_menu()
        choice = input("Choose an option: ").strip()

        try:
            if choice == "1":
                add_book(db)
            elif choice == "2":
                add_magazine(db)
            elif choice == "3":
                view_all(db)
            elif choice == "4":
                search_items(db)
            elif choice == "5":
                update_item(db)
            elif choice == "6":
                borrow_or_return(db)
            elif choice == "7":
                delete_item(db)
            elif choice == "8":
                export_csv(db)
            elif choice == "0":
                print("\nClosing the database, goodbye!")
                db.close()
                break
            else:
                print("That's not a valid option, please choose from the menu.")
        except sqlite3.Error as e:
            # this catch any database problem so the program dont just crash
            print(f"A database error happened: {e}")


if __name__ == "__main__":
    main()
