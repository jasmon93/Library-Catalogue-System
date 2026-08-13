BIT1014 Group Project - Library Catalogue System
==================================================

Team members:
    MOHD KHALID BIN AHMAD NAHAR - B26010010
    ABDUL MUIZ BIN YAHAYA       - B26010101
Domain chosen: Library Catalogue

HOW TO RUN
----------
1. Make sure models.py, db_manager.py and main.py are all in the
   same folder.
2. Open a terminal in that folder.
3. Run:
       python3 main.py
   (or "python main.py" if that's what your system uses)
4. On first run the program will create library.db and fill it with
   5 sample items (3 books, 2 magazines) so the catalogue is not
   empty. On later runs it will just reuse the same database file.
5. A menu will show up, type a number (0-8) and press Enter.
   1) Add a book              - asks for ID, title, author, ISBN, year
   2) Add a magazine          - asks for ID, title, issue number, year
   3) View all items          - list every item, shows Book/Magazine
                                 and Available/Borrowed status
   4) Search items            - search by title or author (partial
                                 match is OK, e.g. "tolkien")
   5) Update an item          - change title/year and the other
                                 fields depending on Book or Magazine
   6) Borrow / return an item - toggles the item between Available
                                 and Borrowed
   7) Delete an item          - asks for confirmation (y/n) first
   8) Export catalogue to CSV - saves everything to
                                 catalogue_export.csv
   0) Exit                    - commits and closes the database
                                 connection properly before quitting

FILES IN THIS SUBMISSION
-------------------------
models.py            - LibraryItem base class, Book and Magazine
                        subclasses (inheritance + polymorphism)
db_manager.py         - DatabaseManager class, the only place that
                        talks to SQLite directly (all CRUD methods)
main.py               - the driver program, shows the menu and calls
                        the other two files
library.db            - the SQLite database file, already has 5
                        sample records in it
catalogue_export.csv  - example export made from option 8
report.pdf            - the project report (design + how it meets
                        the rubric + sample run of the program)
design_document.docx  - short design document (class diagram +
                        table schema only)
presentation.pptx     - short slide deck for the Week 14 demo
README.txt            - this file

DESIGN NOTES
------------
- LibraryItem is the base class. Book and Magazine both inherit from
  it and call super().__init__() to reuse the shared setup, then add
  their own attributes (author/isbn for Book, issue_number for
  Magazine).
- Both subclasses override describe(), which is the polymorphism
  part - main.py can call obj.describe() on either kind of item and
  get back the right text without checking the type first.
- All the persistent data lives in one SQLite table called "items",
  with an item_type column so a Book row and a Magazine row can sit
  in the same table. Every SQL statement that uses data typed by the
  user goes through a "?" placeholder, never string joining, so it
  is safe from SQL injection (checked this specifically since the
  brief said it is graded).
- The menu loop is wrapped with try/except sqlite3.Error, and every
  input() that needs a number or a non-empty value is inside its own
  validation loop, so typing something silly (like letters for the
  year) just prints a message and asks again instead of crashing.

NOTES
-----
- If library.db already exists with data in it, the sample data will
  NOT be added again (seed_sample_data() checks db.get_all() first).
- catalogue_export.csv gets overwritten every time option 8 is used.
- I know a "real" library system would also track borrowers/members,
  but I kept it to items + borrowed status since the brief only
  asks for one main kind of record to manage.

STATEMENT OF ORIGINALITY
-------------------------
We confirm that this program was written by us for the BIT1014 Group
Project and that every team member understands the whole system, in
line with the academic integrity requirements for this unit.

Signed: MOHD KHALID BIN AHMAD NAHAR
Signed: ABDUL MUIZ BIN YAHAYA
Date: 9 AUGUST 2026
