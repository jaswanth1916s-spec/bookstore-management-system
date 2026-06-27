r"""
Load books from famous_books_authors_dataset.csv.
Removes placeholder books (e.g. "sample book 1", "author 1") and adds CSV data.

Usage:
  python manage.py populate_from_csv
  python manage.py populate_from_csv --csv "C:\path\to\famous_books_authors_dataset.csv"
"""
import csv
import os
import random
from decimal import Decimal

from django.conf import settings
from django.core.management.base import BaseCommand

from books.models import Book, Category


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


def stable_price_for_title(title: str) -> Decimal:
    """
    Generate a stable, varied price per title.
    This avoids all books having the same amount and stays consistent across runs.
    """
    r = random.Random(title)
    rupees = r.randint(99, 999)
    paise = r.choice([0, 49, 99])
    return Decimal(f"{rupees}.{paise:02d}")


class Command(BaseCommand):
    help = 'Load books from famous_books_authors_dataset.csv'

    def add_arguments(self, parser):
        parser.add_argument(
            '--csv',
            type=str,
            default=None,
            help='Path to CSV file (default: data/famous_books_authors_dataset.csv)',
        )

    def handle(self, *args, **options):
        base_dir = str(settings.BASE_DIR)
        csv_path = options.get('csv') or os.path.join(base_dir, 'data', 'famous_books_authors_dataset.csv')

        # Remove placeholder books
        to_delete = [b for b in Book.objects.all() if is_placeholder(b)]
        if to_delete:
            for b in to_delete:
                self.stdout.write(f'Removing placeholder: {b.title} by {b.author}')
            Book.objects.filter(pk__in=[b.pk for b in to_delete]).delete()
            self.stdout.write(self.style.SUCCESS(f'Removed {len(to_delete)} placeholder book(s).'))

        if not os.path.isfile(csv_path):
            self.stdout.write(self.style.ERROR(f'CSV not found: {csv_path}'))
            self.stdout.write('Place famous_books_authors_dataset.csv in the data folder or use --csv path.')
            return

        # Ensure Fiction category exists
        category, _ = Category.objects.get_or_create(
            name='Fiction',
            defaults={'description': 'Novels and fictional stories'}
        )

        created_count = 0
        with open(csv_path, 'r', encoding='utf-8') as f:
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
                        'category': category,
                        'description': f'Classic and beloved work by {author_name}.',
                        'price': stable_price_for_title(book_name),
                        'stock': 50,
                        'available': True,
                    }
                )
                if created:
                    created_count += 1
                    self.stdout.write(f'Created: {book.title} by {book.author}')

        self.stdout.write(self.style.SUCCESS(f'\nDone. Created {created_count} books from CSV.'))
        self.stdout.write(f'Total books: {Book.objects.count()}')
