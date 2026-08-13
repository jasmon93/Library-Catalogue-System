"""
db_manager.py
-------------
BIT1014 Group Project - Library Catalogue System

This file has the DatabaseManager class. It is the ONLY class that
touches the SQLite database directly - main.py never writes SQL by
itself, it just calls methods from here. The brief call this a
"separate data-access class" so I put it in its own file.

Every query that uses data typed by the user goes through a "?"
placeholder instead of joining strings together, so the program is
safe from SQL injection.

Team members:
    MOHD KHALID BIN AHMAD NAHAR - B26010010
    ABDUL MUIZ BIN YAHAYA       - B26010101
"""

import sqlite3


class DatabaseManager:
    def __init__(self, db_name="library.db"):
        self.conn = sqlite3.connect(db_name)
        self._create_table()

    def _create_table(self):
        # this run every time the program start, but "IF NOT EXISTS"
        # mean it will not wipe out the table if it is already there
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS items (
                item_id TEXT PRIMARY KEY,
                item_type TEXT NOT NULL,
                title TEXT NOT NULL,
                year INTEGER,
                author TEXT,
                isbn TEXT,
                issue_number TEXT,
                is_borrowed INTEGER NOT NULL DEFAULT 0
            )
        """)
        self.conn.commit()

    def add_item(self, item_id, item_type, title, year, author="", isbn="", issue_number=""):
        """
        Insert one new row into the items table.
        Returns True if it worked, False if the item_id is already
        used (the PRIMARY KEY stop duplicate IDs from being added).
        """
        try:
            self.conn.execute(
                "INSERT INTO items "
                "(item_id, item_type, title, year, author, isbn, issue_number, is_borrowed) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, 0)",
                (item_id, item_type, title, year, author, isbn, issue_number),
            )
            self.conn.commit()
            return True
        except sqlite3.IntegrityError:
            return False

    def get_all(self):
        cursor = self.conn.execute("SELECT * FROM items ORDER BY item_id")
        return cursor.fetchall()

    def find_by_id(self, item_id):
        cursor = self.conn.execute("SELECT * FROM items WHERE item_id = ?", (item_id,))
        return cursor.fetchone()

    def search(self, keyword):
        # LIKE with % on both side so it matches keyword anywhere
        # inside the title or the author
        like_pattern = f"%{keyword}%"
        cursor = self.conn.execute(
            "SELECT * FROM items WHERE title LIKE ? OR author LIKE ?",
            (like_pattern, like_pattern),
        )
        return cursor.fetchall()

    def update_item(self, item_id, title, year, author, isbn, issue_number):
        self.conn.execute(
            "UPDATE items SET title=?, year=?, author=?, isbn=?, issue_number=? "
            "WHERE item_id=?",
            (title, year, author, isbn, issue_number, item_id),
        )
        self.conn.commit()

    def delete_item(self, item_id):
        self.conn.execute("DELETE FROM items WHERE item_id=?", (item_id,))
        self.conn.commit()

    def set_borrowed(self, item_id, is_borrowed):
        self.conn.execute(
            "UPDATE items SET is_borrowed=? WHERE item_id=?",
            (1 if is_borrowed else 0, item_id),
        )
        self.conn.commit()

    def close(self):
        self.conn.commit()
        self.conn.close()
