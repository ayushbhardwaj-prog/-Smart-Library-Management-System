# Smart Library Management System

A console based library catalogue written in Python. It supports printed books and ebooks, stores the catalogue and borrowing status in SQLite, and provides a 100 book sample catalogue for initial setup.

## Features

- Borrow and return books, with availability checks that prevent repeated borrowing or returning.
- Add ebooks and printed books from the console menu.
- List books with their title, author, type, and availability.
- Search titles using case-insensitive partial matching.
- Persist books and borrowing status in a local SQLite database.
- Seed a new database from the included 100 book JSON catalogue, once per database.
- Run unit tests using Python's built-in `unittest` framework.

## Technology and design

- Python and its standard library: `sqlite3`, `json`, `pathlib`, `contextlib`, and `unittest`.
- SQLite provides local persistence; JSON provides the first-run seed data.
- No third-party Python packages are required. `requirements.txt` documents this and is intentionally dependency-free.

The object model has a base `Book` class and specialized `EBook` and `PrintedBook` subclasses. Both inherit shared title, author, ID, and availability state. The subclasses override `borrow()` to provide type-specific borrowing behavior. The `library` class manages catalogue operations and persists state through SQLite.

## Sample catalogue and database

`data/books.json` contains exactly 100 sample entries across programming, computer science, AI, data science, mathematics, engineering, business, science, literature, and technology and society. Each entry supplies a title, author, type (`ebook` or `printed`), and category.

When the application starts, it creates `data/library.db` and its tables if needed. On the first initialization of that database, the application imports the JSON catalogue and marks the import complete in the database. Later starts use SQLite and do not import the JSON entries again. Books added through the menu and borrow/return status changes are saved in SQLite.

The database is local application data and is excluded by `.gitignore`; it is generated automatically and should not be committed. Changes made to `books.json` after the initial import are not merged into an existing database. To rebuild the sample catalogue from scratch, close the application and remove `data/library.db`; the next launch will create and seed a fresh database. This also removes any books or borrowing state stored in that database.

The application permits duplicate titles. Title lookup for borrowing and returning uses the first matching book; search can return multiple matches. There are no user accounts or per-member loan records, and data is stored on the local machine rather than synchronized across devices.

## Project structure

```text
.
├── data/
│   ├── books.json          # Initial 100-book seed catalogue
│   └── library.db          # Generated SQLite database (gitignored)
├── docs/
│   ├── README.md           # Supplementary documentation index
│   ├── User Manual.pdf
│   ├── UML Class Diagram.pdf
│   ├── Test Report.pdf
│   └── presentation.pdf
├── library/
│   ├── __init__.py
│   ├── book.py             # Book, EBook, and PrintedBook classes
│   └── library_system.py   # SQLite-backed library operations
├── tests/
│   └── test_library.py
├── main.py                 # Console application entry point
├── requirements.txt
└── README.md
```

`data/library.db` may not exist until the application is run for the first time.

## Installation

Python 3.6 or later is sufficient for the language features used; use a currently supported Python release where possible. No package installation is needed for runtime dependencies.

### Windows PowerShell

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If the Python launcher is unavailable, substitute `python` for `py` when creating the virtual environment.

### Other Python environments

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The install command is optional because the project has no third-party dependencies. Run commands from the project root.

## Run the application

```text
python main.py
```

On Windows, `py main.py` can be used if that is how Python is installed. On first launch, the program creates and seeds `data/library.db` automatically.

## Run tests

```text
python -m unittest discover -s tests -v
```

The tests use temporary SQLite databases and do not change the project's application database.

## Example console workflow

```text
Library Menu
1. Borrow Book
2. Return Book
3. Add Book
4. List Books
5. Search Books
6. Exit
Enter choice: 5
Enter title or part of title: python
Python Crash Course by Eric Matthes
```

You can then choose **1** and enter `Python Crash Course` to borrow it, **4** to see availability, or **2** with the same title to return it. Choose **3** to add a book and specify `ebook` or `printed`.

## Existing documentation

- [User Manual](docs/User%20Manual.pdf)
- [UML Class Diagram](docs/UML%20Class%20Diagram.pdf)
- [Test Report](docs/Test%20Report.pdf)
- [Project Presentation](docs/presentation.pdf)
- [Supplementary documentation guide](docs/README.md)
