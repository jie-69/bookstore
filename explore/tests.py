from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from books.models import Book

from .models import FeaturedPick


class ExplorePageTests(TestCase):
    def setUp(self):
        call_command("seed_explore", verbosity=0)
        self.url = reverse("explore:list")

    def test_seed_command_is_repeatable(self):
        call_command("seed_explore", verbosity=0)

        self.assertEqual(FeaturedPick.objects.count(), 4)
        sample = Book.objects.get(title="BookLess")
        self.assertEqual(sample.author, "Juan Dela Cruz")
        self.assertEqual(sample.genre, "nonfiction")
        self.assertEqual(str(sample.price), "150.00")

    def test_explore_shows_curated_picks_prices_and_existing_actions(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Discover &amp; curated picks")
        self.assertContains(response, "BookLess")
        self.assertContains(response, "BookLet")
        self.assertContains(response, "₱2,000.00")
        self.assertContains(response, reverse("books:list"))
        self.assertContains(
            response,
            reverse("borrowings:request", args=[Book.objects.get(title="BookLess").pk]),
        )

    def test_search_and_genre_filters_limit_curated_results(self):
        response = self.client.get(self.url, {"q": "Book", "filter": "science"})

        self.assertContains(response, "BookLet")
        self.assertNotContains(response, "BookLess")
        self.assertNotContains(response, "BookOL")
        self.assertContains(response, 'name="filter" value="science"')

    def test_unknown_filter_falls_back_to_all_picks(self):
        response = self.client.get(self.url, {"filter": "unknown"})

        self.assertEqual(response.context["active_filter"], "all")
        self.assertEqual(len(response.context["picks"]), 4)
