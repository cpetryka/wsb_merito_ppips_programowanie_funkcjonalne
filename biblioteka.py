from __future__ import annotations


class Book:
    """
    Represents a book in the library catalogue.
    Each book has a title, author, and a total number of copies.
    """

    def __init__(self, title: str, author: str, total_copies: int):
        self._title = title
        self._author = author
        self._total_copies = total_copies
        self._available_copies = total_copies
        self._reservations: list[str] = []  # list of readers (their logins)

    # Props
    @property
    def title(self) -> str:
        return self._title

    @property
    def author(self) -> str:
        return self._author

    @property
    def total_copies(self) -> int:
        return self._total_copies

    @property
    def available_copies(self) -> int:
        return self._available_copies

    @property
    def reservations(self) -> list[str]:
        return list(self._reservations)

    # Methods
    def borrow(self) -> bool:
        """Try to borrow one copy. Returns True on success."""
        if self._available_copies > 0:
            self._available_copies -= 1
            return True
        return False

    def add_reservation(self, reader_login: str) -> bool:
        """Reserve when no copies available. Returns True on success."""
        if self._available_copies > 0:
            return False  # still available — no need to reserve
        if reader_login in self._reservations:
            return False  # already reserved by this reader

        self._reservations.append(reader_login)

        return True

    def has_reservation(self) -> bool:
        """Check whether anyone has reserved this book."""
        return len(self._reservations) > 0

    def __str__(self) -> str:
        return (
            f"\"{self._title}\" by {self._author} "
            f"(available: {self._available_copies}/{self._total_copies})"
        )


# Klasa bazowa
class User:
    """A class which represents a library user"""

    def __init__(self, login: str, password: str, role: str):
        self._login = login
        self._password = password
        self._role = role

    @property
    def login(self) -> str:
        return self._login

    @property
    def role(self) -> str:
        return self._role

    def check_password(self, password: str) -> bool:
        return self._password == password

    def __str__(self) -> str:
        return f"User({self._login}, role={self._role})"


# Klasy pochodne od USer
class Reader(User):
    """A reader who can borrow books and request extensions."""

    def __init__(self, login: str, password: str):
        super().__init__(login, password, role="reader")
        self._borrowed_books: list[Book] = []
        self._extension_requests: list[Book] = []

    @property
    def borrowed_books(self) -> list["Book"]:
        return list(self._borrowed_books)

    @property
    def extension_requests(self) -> list["Book"]:
        return list(self._extension_requests)

    def add_borrowed(self, book: Book) -> None:
        self._borrowed_books.append(book)

    def request_extension(self, book: Book) -> bool:
        """Request an extension for a borrowed book."""
        if book not in self._borrowed_books:
            return False  # False because the book is not borrowed
        if book in self._extension_requests:
            return False  # False because the extension is already requested
        self._extension_requests.append(book)
        return True

    def remove_extension_request(self, book: Book) -> None:
        if book in self._extension_requests:
            self._extension_requests.remove(book)


class Librarian(User):
    """A librarian with administrative privileges."""

    def __init__(self, login: str, password: str):
        super().__init__(login, password, role="librarian")


# ----------------------------------------------------------------
# An example of a higher-order function (HOF)
# ----------------------------------------------------------------

def display_filtered(collection: list, predicate, formatter=str) -> None:
    """
    HOF that accepts a predicate (some filter function) and an optional formatter.
    Displays items from *collection* that satisfy *predicate*, formatted with *formatter*.
    """

    results = list(filter(predicate, collection))

    if not results:
        print("  No results matching the criteria.")
        return

    # Display 
    lines = [f"  {i}. {formatter(item)}" for i, item in enumerate(results, start=1)]
    print("\n".join(lines))


class Library:
    def __init__(self):
        self._books: list[Book] = []
        self._users: list[User] = []

    def add_book(self, book: Book) -> None:
        self._books.append(book)

    def add_user(self, user: User) -> None:
        self._users.append(user)

    def authenticate(self, login: str, password: str) -> User | None:
        # for user in self._users:
        #     if user.login == login and user.check_password(password):
        #         return user
        # return None
        
        # Comprehension
        matched = [u for u in self._users if u.login == login and u.check_password(password)]
        return matched[0] if matched else None

    # ------------------------------------------------------------------
    # Catalogue
    # -----------------------------------------------------------------
    def browse_catalogue(self) -> None:
        print("\n--- Book catalogue ---")
        print(f"{'No.':<5}{'Title':<25}{'Author':<25}{'Available copies'}")
        print("-" * 70)
        # list comprehension to build formatted rows
        rows = [
            f"{idx:<5}{book.title:<25}{book.author:<25}{book.available_copies}"
            for idx, book in enumerate(self._books, start=1)
        ]
        print("\n".join(rows))
        print()

    # ------------------------------------------------------------------
    # FILTERING catalogue  (filter + lambda / comprehension)
    # ------------------------------------------------------------------
    def filter_catalogue(self) -> None:
        """Filter books by phrase in title/author or by availability."""
        print("\n--- Filter catalogue ---")
        print("1. Search by phrase (title or author)")
        print("2. Show only available books (copies > 0)")
        choice = input("Choose (1-2): ").strip()

        if choice == "1":
            phrase = input("Enter search phrase: ").strip().lower()
            #Filter by phrase in title or author
            predicate = lambda b: phrase in b.title.lower() or phrase in b.author.lower()
            print(f"\n  Results for \"{phrase}\":")
            display_filtered(self._books, predicate, formatter=str)

        elif choice == "2":
            # filter only available books
            predicate = lambda b: b.available_copies > 0
            print("\n  Available books:")
            display_filtered(self._books, predicate, formatter=str)

        else:
            print("Invalid choice.")

    # -----------------------------------------------------------------
    # SORTING catalogue(sorted + key as lambda)

    # ------------------------------------------------------------------
    def sort_catalogue(self) -> None:
        """Display catalogue sorted by chosen criterion."""
        print("\n--- Sort catalogue ---")
        print("1. By title")
        print("2. By author")
        print("3. By available copies (ascending)")
        choice = input("Choose (1-3): ").strip()

        # lambdas with sorting keys
        sort_keys = {
            "1": lambda b: b.title.lower(),
            "2": lambda b: b.author.lower(),
            "3": lambda b: b.available_copies,
        }

        if choice not in sort_keys:
            print("Invalid choice.")
            return

        sorted_books = sorted(self._books, key=sort_keys[choice])
        print(f"\n{'No.':<5}{'Title':<25}{'Author':<25}{'Available copies'}")
        print("-" * 70)

        # list comprehension for formatted output
        rows = [
            f"{idx:<5}{book.title:<25}{book.author:<25}{book.available_copies}"
            for idx, book in enumerate(sorted_books, start=1)
        ]
        print("\n".join(rows))
        print()

    # ------------------------------------------------------------------
    # BORROW a book (+ reservation when unavailable)
    # ------------------------------------------------------------------
    def borrow_book(self, reader: "Reader") -> None:
        print("\n--- Borrow a book ---")
        title = input("Enter the book title: ").strip()

        book = self._find_book(title)
        if book is None:
            print(f'No book found with the title "{title}".')
            return

        if book.borrow():
            reader.add_borrowed(book)
            print(f'Borrowed: "{book.title}".')
        else:
            print(f'No available copies of "{book.title}".')
            
            answer = input("Would you like to reserve it? [y/n]: ").strip().lower()
            if answer == "y":
                if book.add_reservation(reader.login):
                    print(f'Reservation placed for "{book.title}".')
                else:
                    print("You have already reserved this book.")

    # Reader's borrowed list
    @staticmethod
    def show_borrowings(reader: "Reader") -> None:
        print("\n--- My borrowings ---")
        borrowed = reader.borrowed_books
        if not borrowed:
            print("You have no borrowed books.")
            return
        # list comprehension for display
        lines = [f"  {idx}. {book.title}" for idx, book in enumerate(borrowed, start=1)]
        print("\n".join(lines))
        print()

    def request_extension(self, reader: "Reader") -> None:
        print("\n--- Request an extension ---")
        borrowed = reader.borrowed_books
        if not borrowed:
            print("You have no borrowed books.")
            return

        lines = [f"  {idx}. {book.title}" for idx, book in enumerate(borrowed, start=1)]
        print("\n".join(lines))

        try:
            choice = int(input("Choose a book number: ").strip())
        except ValueError:
            print("Invalid number.")
            return

        if choice < 1 or choice > len(borrowed):
            print("Invalid number.")
            return

        book = borrowed[choice - 1]
        if reader.request_extension(book):
            print(f'Extension request sent for "{book.title}".')
        else:
            print("Extension already requested for this book.")

    def show_all_loans(self) -> None:
        print("\n--- All current loans ---")
        loans = [
            (user.login, book.title)
            for user in self._users if isinstance(user, Reader)
            for book in user.borrowed_books
        ]
        if not loans:
            print("  No active loans.")
        else:
            print("\n".join(f"  {login:<15} -> {title}" for login, title in loans))
        print()

    def handle_extension_requests(self) -> None:
        print("\n--- Extension requests ---")

        # list comprehension — collect all pending requests
        requests: list[tuple[Reader, Book]] = [
            (user, book)
            for user in self._users if isinstance(user, Reader)
            for book in user.extension_requests
        ]

        if not requests:
            print("  No pending requests.")
            return

        # Display with reservation info
        lines = [
            f"  {idx}. {reader.login} — \"{book.title}\""
            + (" [RESERVATION EXISTS]" if book.has_reservation() else "")
            for idx, (reader, book) in enumerate(requests, start=1)
        ]
        print("\n".join(lines))

        for reader, book in requests:
            reservation_info = (
                "ATTENTION!RESERVATION exists for this book!" if book.has_reservation() else ""
            )
            answer = (
                input(
                    f'\nAccept extension for "{book.title}" '
                    f"(reader: {reader.login})?{reservation_info} [y/n]: "
                )
                .strip()
                .lower()
            )
            if answer == "y":
                reader.remove_extension_request(book)
                print(f"  Extension ACCEPTED.")
            else:
                reader.remove_extension_request(book)
                print(f"  Extension REJECTED.")

    # ------------------------------------------------------------------
    # STATISTICS  (librarian)
    # -----------------------------------------------------------------
    def show_statistics(self) -> None:
        print("\n--- Library statistics ---")

        # 1. Most popular book (largest difference total - available)
        if self._books:
            most_popular = max(
                self._books,
                key=lambda b: b.total_copies - b.available_copies
            )
            borrowed_count = most_popular.total_copies - most_popular.available_copies
            print(
                f"  Most popular book: \"{most_popular.title}\" "
                f"by {most_popular.author} "
                f"(borrowed copies: {borrowed_count})"
            )
        else:
            print("  No books in catalogue.")

        # 2. Total active loans — sum + map
        readers = list(filter(lambda u: isinstance(u, Reader), self._users))
        total_loans = sum(map(lambda r: len(r.borrowed_books), readers))
        print(f"  Active loans total: {total_loans}")

        # 3. Readers sorted descending by number of borrowed books
        reader_stats = {
            r.login: len(r.borrowed_books) for r in readers
        }

        sorted_readers = sorted(
            reader_stats.items(),
            key=lambda item: item[1],
            reverse=True,
        )
        print("  Readers by number of borrowed books (descending):")
        ranking = [
            f"    {idx}. {login} — {count} book(s)"
            for idx, (login, count) in enumerate(sorted_readers, start=1)
        ]
        print("\n".join(ranking) if ranking else "    No readers.")
        print()

    # --- helper ---

    def _find_book(self, title: str) -> Book | None:
        # for book in self._books:
        #   if book.title.lower() == title.lower():
        #       return book
        # return None

        # USE next() + filter() + lambda instead of for-loop
        return next(filter(lambda b: b.title.lower() == title.lower(), self._books), None)


# --------------------------------------------------------------
# MENUS which depend on user's role
# ----------------------------------------------------------------

MAX_ATTEMPTS = 3


def reader_menu(library: Library, reader: Reader) -> None:
    while True:
        print("\n========== READER MENU ==========")
        print("1. Browse a catalogue")
        print("2. Borrow a book")
        print("3. My borrowings")
        print("4. Request an extension")
        print("5. Filter catalogue")
        print("6. Sort catalogue")
        print("7. Log out")
        print("=================================")
        choice = input("Choose an option (1-7): ").strip()

        if choice == "1":
            library.browse_catalogue()
        elif choice == "2":
            library.borrow_book(reader)
        elif choice == "3":
            library.show_borrowings(reader)
        elif choice == "4":
            library.request_extension(reader)
        elif choice == "5":
            library.filter_catalogue()
        elif choice == "6":
            library.sort_catalogue()
        elif choice == "7":
            print(f"\nLogged out user: {reader.login}. See you later!")
            break
        else:
            print("Invalid choice. Please choose an option from 1 to 7.")


def librarian_menu(library: Library, librarian: Librarian) -> None:
    while True:
        print("\n======== LIBRARIAN MENU =========")
        print("1. Browse a catalogue")
        print("2. List all current loans")
        print("3. Handle extension requests")
        print("4. Filter catalogue")
        print("5. Sort catalogue")
        print("6. Statistics")
        print("7. Log out")
        print("=================================")
        choice = input("Choose an option (1-7): ").strip()

        if choice == "1":
            library.browse_catalogue()
        elif choice == "2":
            library.show_all_loans()
        elif choice == "3":
            library.handle_extension_requests()
        elif choice == "4":
            library.filter_catalogue()
        elif choice == "5":
            library.sort_catalogue()
        elif choice == "6":
            library.show_statistics()
        elif choice == "7":
            print(f"\nLogged out user: {librarian.login}. See you later!")
            break
        else:
            print("Invalid choice. Please choose an option from 1 to 7.")



# ----------------------------------------------------------------
# INITIAL DATA

# ----------------------------------------------------------------

def create_library() -> Library:
    """Creates a Library instance populated with sample books and users."""
    library = Library()

    # Books
    library.add_book(Book("Lalka", "Boleslaw Prus", 3))
    library.add_book(Book("Pan Tadeusz", "Adam Mickiewicz", 2))
    library.add_book(Book("Quo Vadis", "Henryk Sienkiewicz", 1))
    library.add_book(Book("Book 4", "Miki tropiki", 4))
    library.add_book(Book("Book 5", "Mikolaj Stolarz", 2))

    # Readers
    library.add_user(Reader("user1", "password123"))
    library.add_user(Reader("user2", "password123"))
    library.add_user(Reader("user3", "password123"))

    # Librarian
    library.add_user(Librarian("admin", "admin123"))

    return library


# ----------------------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------------------


def main() -> None:
    print("=" * 40)
    print("  WELCOME TO THE LIBRARY SYSTEM")
    print("=" * 40)

    library = create_library()

    while True:
        # Login with attempt limit
        logged_in_user: User | None = None
        for attempt in range(1, MAX_ATTEMPTS + 1):
            print(f"\n--- Login (attempt {attempt}/{MAX_ATTEMPTS}) ---")
            login_input = input("Login: ").strip()
            password_input = input("Password: ").strip()

            if login_input.lower() == "quit":
                print("\nThank you for using the library system!")
                return

            logged_in_user = library.authenticate(login_input, password_input)
            if logged_in_user is not None:
                print(f"\nLogged in successfully as: {logged_in_user.login}")
                break
            print("Invalid login or password.")
        else:
            print("\nLogin attempt limit exceeded. Try again.\n")
            continue

        # Role-dependent menu
        if isinstance(logged_in_user, Reader):
            reader_menu(library, logged_in_user)
        elif isinstance(logged_in_user, Librarian):
            librarian_menu(library, logged_in_user)

    print("\nThank you for using the library system!")


if __name__ == "__main__":
    main()
