class library:
    def __init__(self):
        self.books = []

    def add_book(self, book):
        self.books.append(book)



    def find_book(self, title):
        for book in self.books:
            if book.title.lower() == title.lower():
                return book
        return None

    def borrow_book(self, title):
        book = self.find_book(title)
        if not book:
            return "Book not found"
        try:
            return book.borrow()
        except Exception as e:
            return str(e)

    def return_book(self, title):
        book = self.find_book(title)
        if not book:
            return "Book not found"
        return book.return_book()