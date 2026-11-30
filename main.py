from library.library_system import library
from library.book import EBook, PrintedBook
    
def main():
    lib = library()

    while True:
        print("Library Menu")
        print("1. Borrow Book")
        print("2. Return Book")
        print("3. Add Book") 
        print("4. List Books")
        print("5. Search Books")
        print("6. Exit")

        choice_text = input("Enter choice: ").strip()
        try:
            choice = int(choice_text)
        except ValueError:
            print("Invalid input! Enter a number.")
            continue

        if choice == 1:
            title = input("Enter book title: ").strip()
            print(lib.borrow_book(title))

        elif choice == 2:
            title = input("Enter book title: ").strip()
            print(lib.return_book(title))

        elif choice == 3:
            title = input("Enter book title: ").strip()
            author = input("Enter author: ").strip()
            book_type = input("Type (ebook/printed): ").strip().lower()

            if not title or not author:
                print("Title and author cannot be empty")
            elif book_type == "ebook":
                lib.add_book(EBook(title, author))
                print("Book added")
            elif book_type == "printed":
                lib.add_book(PrintedBook(title, author))
                print("Book added")
            else:
                print("Invalid type. Enter ebook or printed.")

        elif choice == 4:
            print(lib.list_books())
        elif choice == 5:
            query = input("Enter title or part of title: ").strip()
            matches = lib.search_books(query)
            if matches:
                for book in matches:
                    print(f"{book.title} by {book.author}")
            else:
                print("No matching books found")
        elif choice == 6:
            print("Goodbye!")
            break
        else:
            print("Invalid option. Choose 1 to 6.")

if __name__ == "__main__":
    main()
