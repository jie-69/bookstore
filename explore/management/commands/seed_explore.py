from django.core.management.base import BaseCommand

from books.models import Book

from explore.models import FeaturedPick


SAMPLE_PICKS = [
    {
        "title": "BookLess",
        "author": "Juan Dela Cruz",
        "genre": "nonfiction",
        "price": "150.00",
        "badge": "Staff Pick",
        "blurb": "A thoughtful staff favorite with a fresh perspective on everyday life.",
        "is_featured": True,
    },
    {
        "title": "BookLet",
        "author": "Lapu-Lapu",
        "genre": "science",
        "price": "2000.00",
        "badge": "Trending",
        "blurb": "An inviting look at big scientific ideas and the discoveries shaping our world.",
        "is_featured": True,
    },
    {
        "title": "BookOL",
        "author": "San Pedro",
        "genre": "history",
        "price": "100.00",
        "badge": "Classic",
        "blurb": "A compact historical read that brings the past into sharper focus.",
        "is_featured": False,
    },
    {
        "title": "Pig na Cat",
        "author": "Magellan",
        "genre": "kids",
        "price": "700.00",
        "badge": "New Arrival",
        "blurb": "A playful new story for curious young readers and their grown-up guides.",
        "is_featured": False,
    },
]


class Command(BaseCommand):
    help = "Create the sample books and curated picks shown on the Explore page."

    def handle(self, *args, **options):
        for sample in SAMPLE_PICKS:
            book, _ = Book.objects.get_or_create(
                title=sample["title"],
                defaults={
                    "author": sample["author"],
                    "genre": sample["genre"],
                    "price": sample["price"],
                    "description": sample["blurb"],
                },
            )
            FeaturedPick.objects.update_or_create(
                book=book,
                defaults={
                    "badge": sample["badge"],
                    "blurb": sample["blurb"],
                    "is_featured": sample["is_featured"],
                },
            )

        self.stdout.write(self.style.SUCCESS("Explore sample picks are ready."))
