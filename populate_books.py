"""
Populate the database with books and authors from famous_books_authors_dataset.csv.
Removes any placeholder books (e.g. "sample book 1", "author 1") and loads the CSV.

Usage:
  python manage.py shell < populate_books.py

Or with custom CSV path:
  set BOOKS_CSV=c:\path\to\famous_books_authors_dataset.csv
  python manage.py shell < populate_books.py
"""
import os
import csv
import django
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'bookstore.settings')
django.setup()

from django.conf import settings
from books.models import Category, Book

# Path to CSV: project data folder or env var
BASE_DIR = str(getattr(settings, 'BASE_DIR', os.getcwd()))
DEFAULT_CSV = os.path.join(BASE_DIR, 'data', 'famous_books_authors_dataset.csv')
CSV_PATH = os.environ.get('BOOKS_CSV', DEFAULT_CSV)


def is_placeholder(book):
    """Detect sample/placeholder books to remove."""
    title = (book.title or '').lower()
    author = (book.author or '').lower()
    if 'sample' in title or 'sample book' in title:
        return True
    if author in ('author 1', 'author1', 'sample author', 'test'):
        return True
    if title in ('sample book 1', 'sample book', 'book 1', 'test book'):
        return True
    return False


def ensure_categories():
    """Create default categories and return a dict name -> category."""
    categories_data = [
        ('Fiction', 'Novels and fictional stories'),
        ('Non-Fiction', 'Real-world topics and facts'),
        ('Science Fiction', 'Sci-fi and fantasy books'),
        ('Mystery & Thriller', 'Mystery and thriller novels'),
        ('Romance', 'Romance novels'),
        ('Biography', 'Biographies and autobiographies'),
        ('Classics', 'Classic literature'),
    ]
    result = {}
    for name, desc in categories_data:
        cat, _ = Category.objects.get_or_create(
            name=name,
            defaults={'description': desc}
        )
        result[name] = cat
    return result


def main():
    # 1) Remove placeholder/sample books
    to_delete = [b for b in Book.objects.all() if is_placeholder(b)]
    if to_delete:
        for b in to_delete:
            print(f"Removing placeholder: {b.title} by {b.author}")
        Book.objects.filter(pk__in=[b.pk for b in to_delete]).delete()
        print(f"Removed {len(to_delete)} placeholder book(s).")

    if not os.path.isfile(CSV_PATH):
        print(f"CSV not found: {CSV_PATH}")
        print("Place famous_books_authors_dataset.csv in the 'data' folder or set BOOKS_CSV.")
        return

    categories = ensure_categories()
    # Default category for all books from CSV (we don't have genre in CSV)
    default_category = categories['Fiction']

    created_count = 0
    with open(CSV_PATH, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            book_name = (row.get('Book Name') or row.get('book name') or '').strip()
            author_name = (row.get('Author Name') or row.get('author name') or '').strip()
            if not book_name or not author_name:
                continue
            book, created = Book.objects.get_or_create(
                title=book_name,
                defaults={
                    'author': author_name,
                    'category': default_category,
                    'description': f'Classic and beloved work by {author_name}.',
                    'price': Decimal('14.99'),
                    'stock': 50,
                    'available': True,
                }
            )
            if created:
                created_count += 1
                print(f"Created: {book.title} by {book.author}")

    print(f"\nDone. Created {created_count} books from CSV.")
    print(f"Total categories: {Category.objects.count()}")
    print(f"Total books: {Book.objects.count()}")


if __name__ == '__main__':
    main()
