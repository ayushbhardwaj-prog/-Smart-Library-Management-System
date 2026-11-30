import json
import sqlite3
from contextlib import closing
from pathlib import Path

from library.book import EBook, PrintedBook


class library:
    def __init__(self, database_path=None, catalogue_path=None):
        project_data = Path(__file__).parent.parent / "data"
        self.database_path = Path(database_path) if database_path else project_data / "library.db"
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        self._book_references = {}
        self._create_tables()

        if database_path is None:
            catalogue_path = catalogue_path or project_data / "books.json"
            self.load_catalogue(catalogue_path)
        elif catalogue_path is not None:
            self.load_catalogue(catalogue_path)

    @property
    def books(self):
        """Return the current book records, preserving the earlier public attribute."""
        return self._get_books()

    def _connect(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _create_tables(self):
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            with connection:
                connection.execute(
                    """CREATE TABLE IF NOT EXISTS books (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        title TEXT NOT NULL,
                        author TEXT NOT NULL,
                        book_type TEXT NOT NULL CHECK (book_type IN ('ebook', 'printed')),
                        is_borrowed INTEGER NOT NULL DEFAULT 0 CHECK (is_borrowed IN (0, 1))
                    )"""
                )
                connection.execute(
                    """CREATE TABLE IF NOT EXISTS app_metadata (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL
                    )"""
                )

    @staticmethod
    def _book_from_row(row):
        if row["book_type"] == "ebook":
            book = EBook(row["title"], row["author"])
        else:
            book = PrintedBook(row["title"], row["author"])
        book.id = row["id"]
        book.is_borrowed = bool(row["is_borrowed"])
        return book

    def _get_books(self):
        with closing(self._connect()) as connection:
            rows = connection.execute("SELECT * FROM books ORDER BY id").fetchall()
        return [self._book_from_row(row) for row in rows]

    def add_book(self, book):
        if isinstance(book, EBook):
            book_type = "ebook"
        elif isinstance(book, PrintedBook):
            book_type = "printed"
        else:
            raise TypeError("Book must be an EBook or PrintedBook")

        with closing(self._connect()) as connection:
            with connection:
                cursor = connection.execute(
                    "INSERT INTO books (title, author, book_type, is_borrowed) VALUES (?, ?, ?, ?)",
                    (book.title, book.author, book_type, int(book.is_borrowed)),
                )
                book.id = cursor.lastrowid
        self._book_references[book.id] = book
        return book.id

    def load_catalogue(self, file_path):
        """Import the JSON catalogue once, atomically, into an empty database."""
        with open(file_path, "r", encoding="utf-8") as catalogue_file:
            entries = json.load(catalogue_file)
        if not isinstance(entries, list):
            raise ValueError("Catalogue must contain a list of books")
        for entry in entries:
            if not isinstance(entry, dict):
                raise ValueError("Each catalogue entry must be an object")
            if (not entry.get("title") or not entry.get("author")
                    or entry.get("type") not in ("ebook", "printed")):
                raise ValueError("Each book needs a title, author, and valid type")

        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            with connection:
                imported = connection.execute(
                    "SELECT value FROM app_metadata WHERE key = ?", ("catalogue_imported",)
                ).fetchone()
                if imported:
                    return self._get_books()

                connection.executemany(
                    "INSERT INTO books (title, author, book_type, is_borrowed) VALUES (?, ?, ?, 0)",
                    [(entry["title"], entry["author"], entry["type"]) for entry in entries],
                )
                connection.execute(
                    "INSERT INTO app_metadata (key, value) VALUES (?, ?)",
                    ("catalogue_imported", "1"),
                )
        return self._get_books()

    def find_book(self, title):
        with closing(self._connect()) as connection:
            rows = connection.execute("SELECT * FROM books ORDER BY id").fetchall()
        row = next((item for item in rows if item["title"].lower() == title.lower()), None)
        return self._book_from_row(row) if row else None

    def search_books(self, title):
        search_text = title.strip().lower()
        if not search_text:
            return []
        # Filter database records in Python to preserve str.lower() matching behavior.
        return [book for book in self._get_books() if search_text in book.title.lower()]

    def _change_borrowing_status(self, title, borrowed):
        with closing(self._connect()) as connection:
            connection.execute("BEGIN IMMEDIATE")
            try:
                rows = connection.execute("SELECT * FROM books ORDER BY id").fetchall()
                row = next((item for item in rows if item["title"].lower() == title.lower()), None)
                if row is None:
                    connection.rollback()
                    return "Book not found"

                book = self._book_references.get(row["id"], self._book_from_row(row))
                book.is_borrowed = bool(row["is_borrowed"])
                message = book.borrow() if borrowed else book.return_book()
                connection.execute(
                    "UPDATE books SET is_borrowed = ? WHERE id = ?",
                    (int(book.is_borrowed), book.id),
                )
                connection.commit()
            except ValueError as error:
                connection.rollback()
                return str(error)
            except Exception:
                connection.rollback()
                raise
        return message

    def borrow_book(self, title):
        return self._change_borrowing_status(title, True)

    def return_book(self, title):
        return self._change_borrowing_status(title, False)

    def list_books(self):
        books = self._get_books()
        if not books:
            return "No books in the library"

        lines = []
        for book in books:
            book_type = "E-Book" if isinstance(book, EBook) else "Printed Book"
            availability = "Borrowed" if book.is_borrowed else "Available"
            lines.append(f"{book.title} by {book.author} ({book_type}) - {availability}")
        return "\n".join(lines)
