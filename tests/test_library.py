import unittest
import tempfile
from pathlib import Path
from library.library_system import library
from library.book import EBook, PrintedBook

class TestLibrary(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.database_path = Path(self.temp_dir.name) / "test_library.db"
        self.lib = library(database_path=self.database_path)
        self.book1 = EBook("Test EBook", "Author")
        self.book2 = PrintedBook("Test Printed", "Author")

        self.lib.add_book(self.book1)
        self.lib.add_book(self.book2)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_borrow_ebook(self):
        result = self.lib.borrow_book("Test EBook")
        self.assertIn("downloaded", result)
        self.assertTrue(self.book1.is_borrowed)

    def test_borrow_ebook_twice_is_rejected(self):
        self.lib.borrow_book("Test EBook")
        result = self.lib.borrow_book("Test EBook")
        self.assertEqual(result, "Book already borrowed")
        self.assertTrue(self.book1.is_borrowed)

    def test_borrow_printed(self):
        result = self.lib.borrow_book("Test Printed")
        self.assertIn("issued", result)
        self.assertTrue(self.book2.is_borrowed)

    def test_borrow_printed_twice_is_rejected(self):
        self.lib.borrow_book("Test Printed")
        result = self.lib.borrow_book("Test Printed")
        self.assertEqual(result, "Printed book not available")

    def test_return_book(self):
        self.lib.borrow_book("Test Printed")
        result = self.lib.return_book("Test Printed")
        self.assertIn("returned", result)
        self.assertFalse(self.book2.is_borrowed)

    def test_return_already_available_book_is_rejected(self):
        result = self.lib.return_book("Test Printed")
        self.assertEqual(result, "Book is already available")

    def test_ebook_can_be_returned_and_borrowed_again(self):
        self.lib.borrow_book("Test EBook")
        self.assertIn("returned", self.lib.return_book("Test EBook"))
        self.assertIn("downloaded", self.lib.borrow_book("Test EBook"))

    def test_list_books_shows_author_type_and_availability(self):
        self.lib.borrow_book("Test Printed")
        result = self.lib.list_books()
        self.assertIn("Test EBook by Author (E-Book) - Available", result)
        self.assertIn("Test Printed by Author (Printed Book) - Borrowed", result)

    def test_list_empty_library(self):
        empty_library = library(database_path=Path(self.temp_dir.name) / "empty.db")
        self.assertEqual(empty_library.list_books(), "No books in the library")

    def test_book_not_found(self):
        result = self.lib.borrow_book("Unknown")
        self.assertEqual(result, "Book not found")

    def test_return_book_not_found(self):
        self.assertEqual(self.lib.return_book("Unknown"), "Book not found")

    def test_unexpected_borrow_error_is_not_hidden(self):
        class BrokenBook(EBook):
            def borrow(self):
                raise RuntimeError("unexpected failure")

        self.lib.add_book(BrokenBook("Broken", "Author"))
        with self.assertRaisesRegex(RuntimeError, "unexpected failure"):
            self.lib.borrow_book("Broken")

    def test_catalogue_loads_100_available_books_with_valid_types(self):
        catalogue_path = Path(__file__).parent.parent / "data" / "books.json"
        catalogue = library(
            database_path=Path(self.temp_dir.name) / "catalogue.db",
            catalogue_path=catalogue_path,
        )
        loaded_books = catalogue.load_catalogue(catalogue_path)

        self.assertEqual(len(loaded_books), 100)
        self.assertEqual(len(catalogue.books), 100)
        self.assertTrue(all(not book.is_borrowed for book in loaded_books))
        self.assertTrue(all(isinstance(book, (EBook, PrintedBook)) for book in loaded_books))
        self.assertTrue(any(isinstance(book, EBook) for book in loaded_books))
        self.assertTrue(any(isinstance(book, PrintedBook) for book in loaded_books))

    def test_persistence_across_library_connections(self):
        self.lib.add_book(EBook("Persistent Book", "Author"))
        self.lib.borrow_book("Persistent Book")

        reopened_library = library(database_path=self.database_path)
        persistent_book = reopened_library.find_book("Persistent Book")
        self.assertIsNotNone(persistent_book)
        self.assertTrue(persistent_book.is_borrowed)

    def test_catalogue_is_imported_only_once_across_connections(self):
        catalogue_path = Path(__file__).parent.parent / "data" / "books.json"
        catalogue_database = Path(self.temp_dir.name) / "first_run.db"
        first_run = library(database_path=catalogue_database, catalogue_path=catalogue_path)
        self.assertEqual(len(first_run.books), 100)
        first_run.load_catalogue(catalogue_path)

        second_run = library(database_path=catalogue_database, catalogue_path=catalogue_path)
        self.assertEqual(len(second_run.books), 100)

    def test_search_books_matches_title_case_insensitively(self):
        self.lib.add_book(EBook("Python Crash Course", "Eric Matthes"))
        results = self.lib.search_books("PYTHON")
        self.assertEqual([book.title for book in results], ["Python Crash Course"])

    def test_search_books_returns_empty_list_when_no_match(self):
        self.assertEqual(self.lib.search_books("missing title"), [])

if __name__ == "__main__":
    unittest.main()
