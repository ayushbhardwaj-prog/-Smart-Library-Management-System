class Book:
    def __init__(self, title, author):
        self.id = None
        self.title = title
        self.author = author
        self.is_borrowed = False

    def borrow(self):
        if self.is_borrowed:
            raise ValueError("Book already borrowed")
        self.is_borrowed = True
        return f"{self.title} borrowed"

    def return_book(self):
        if not self.is_borrowed:
            raise ValueError("Book is already available")
        self.is_borrowed = False
        return f"{self.title} returned"


class EBook(Book):
    def borrow(self):
        if self.is_borrowed:
            raise ValueError("Book already borrowed")
        self.is_borrowed = True
        return f"{self.title} downloaded instantly (E-Book)"


class PrintedBook(Book):
    def borrow(self):
        if self.is_borrowed:
            raise ValueError("Printed book not available")
        self.is_borrowed = True
        return f"{self.title} issued physically"
