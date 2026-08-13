"""
models.py
---------
BIT1014 Group Project - Library Catalogue System

This file only has the "things" (classes) in my system - a book and
a magazine. It does not print anything or talk to the database, that
part is in db_manager.py and main.py. Keeping the classes on their
own like this make the project more modular (easier to read too).

Team members:
    MOHD KHALID BIN AHMAD NAHAR - B26010010
    ABDUL MUIZ BIN YAHAYA       - B26010101
Domain: Library Catalogue
"""


class LibraryItem:
    """
    Base class for anything that can be kept in the library
    catalogue. Book and Magazine below both inherit from this, so
    they get item_id, title and year for free and just add their
    own extra attributes.
    """

    def __init__(self, item_id, title, year):
        self._item_id = item_id      # leading underscore = encapsulated
        self._title = title
        self._year = year
        self._is_borrowed = False    # every new item start as available

    def describe(self):
        """
        Give back a short line describing this item. Book and
        Magazine each override this with their own version below -
        that overriding is the polymorphism part of the project.
        """
        status = "Borrowed" if self._is_borrowed else "Available"
        return f"[Item] {self._title} ({self._year}) - {status}"

    def __str__(self):
        # so print(some_item) also use the same describe() text
        return self.describe()


class Book(LibraryItem):
    """
    A book in the catalogue. Adds author and ISBN on top of the
    normal LibraryItem attributes.
    """

    def __init__(self, item_id, title, year, author, isbn):
        super().__init__(item_id, title, year)   # reuse the base class __init__
        self._author = author
        self._isbn = isbn

    def describe(self):    # overriding describe() - polymorphism
        status = "Borrowed" if self._is_borrowed else "Available"
        return (f"[Book] {self._title} by {self._author} ({self._year}) "
                f"- ISBN {self._isbn} - {status}")


class Magazine(LibraryItem):
    """
    A magazine issue in the catalogue. Instead of author/ISBN it has
    an issue number, since one magazine title can have many issues.
    """

    def __init__(self, item_id, title, year, issue_number):
        super().__init__(item_id, title, year)
        self._issue_number = issue_number

    def describe(self):    # overriding describe() too, different text
        status = "Borrowed" if self._is_borrowed else "Available"
        return (f"[Magazine] {self._title}, Issue {self._issue_number} "
                f"({self._year}) - {status}")
