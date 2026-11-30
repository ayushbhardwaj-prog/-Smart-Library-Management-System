import unittest
from library.library_system import library
from library.book import EBook, PrintedBook

class TestLibrary(unittest.TestCase):

    def setUp(self):
        self.lib = library()
        self.book1 = EBook("Test EBook", "Author")
        self.book2 = PrintedBook("Test Printed", "Author")

        self.lib.add_book(self.book1)
        self.lib.add_book(self.book2)

    def test_borrow_ebook(self):
        result = self.lib.borrow_book("Test EBook")
        self.assertIn("downloaded", result)

    def test_borrow_printed(self):
        result = self.lib.borrow_book("Test Printed")
        self.assertIn("issued", result)

    def test_return_book(self):
        self.lib.borrow_book("Test Printed")
        result = self.lib.return_book("Test Printed")
        self.assertIn("returned", result)

    def test_book_not_found(self):
        result = self.lib.borrow_book("Unknown")
        self.assertEqual(result, "Book not found")

if __name__ == "__main__":
    unittest.main()