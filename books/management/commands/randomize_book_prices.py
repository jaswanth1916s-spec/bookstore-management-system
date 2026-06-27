r"""
Assign varied prices to books (stable per title).

Usage:
  python manage.py randomize_book_prices
  python manage.py randomize_book_prices --only-default
"""

import random
from decimal import Decimal

from django.core.management.base import BaseCommand

from books.models import Book


def stable_price_for_title(title: str) -> Decimal:
    r = random.Random(title)
    rupees = r.randint(99, 999)
    paise = r.choice([0, 49, 99])
    return Decimal(f"{rupees}.{paise:02d}")


class Command(BaseCommand):
    help = "Assign varied prices to books"

    def add_arguments(self, parser):
        parser.add_argument(
            "--only-default",
            action="store_true",
            help="Only update books that still have the import default price (14.99)",
        )

    def handle(self, *args, **options):
        qs = Book.objects.all()
        if options["only_default"]:
            qs = qs.filter(price=Decimal("14.99"))

        updated = 0
        for book in qs.iterator():
            new_price = stable_price_for_title(book.title)
            if book.price != new_price:
                book.price = new_price
                book.save(update_fields=["price"])
                updated += 1

        self.stdout.write(self.style.SUCCESS(f"Updated prices for {updated} book(s)."))

