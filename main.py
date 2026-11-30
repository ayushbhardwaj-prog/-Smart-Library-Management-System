from library.library_system import library
from library.book import EBook, PrintedBook
    
def main():
    lib = library()

    # Preloaded data
    lib.add_book(EBook("Python Basics", "John"))
    lib.add_book(PrintedBook("Data Structures", "Alice"))
    lib.add_book(EBook("AI Fundamentals", "Mike"))
    lib.add_book(PrintedBook("Operating Systems", "David"))
    lib.add_book(EBook("Machine Learning", "Andrew"))
    lib.add_book(EBook("AI Operations", "Meike"))


    while True:
        print("Library Menu")
        print("1. Borrow Book")
        print("2. Return Book")
        print("3. Add Book") 
        print("4. Exit")

        try:
            choice = int(input("Enter choice: "))

            if choice == 1:
                title = input("Enter book title: ")
                print(lib.borrow_book(title))

            elif choice == 2:
                title = input("Enter book title: ")
                print(lib.return_book(title))

            elif choice == 3:
                title = input("Enter book title: ")
                author = input("Enter author: ")
                book_type = input("Type (ebook/printed): ").lower()

                if book_type == "ebook":
                    lib.add_book(EBook(title, author))
                elif book_type == "printed":
                    lib.add_book(PrintedBook(title, author))
                else:
                    print("Invalid type")
            elif choice == 4:
                print("Goodbye!")
                break
            else:
                print("Invalid option")

        except ValueError:
            print("Invalid input! Enter a number.")

if __name__ == "__main__":
    main()