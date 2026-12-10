from django.test import TestCase
from django.contrib.auth import get_user_model
from django.urls import reverse

from .models import Book


class RoleNavigationTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.admin = user_model.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="test-password",
        )
        self.student = user_model.objects.create_user(
            username="student",
            password="test-password",
        )
        Book.objects.create(title="Example Book", author="Example Author")
        self.collection_url = reverse("books:list")

    def test_admin_sees_admin_links_but_not_borrow_books(self):
        self.client.force_login(self.admin)
        response = self.client.get(self.collection_url)

        self.assertContains(response, "Review requests")
        self.assertContains(response, "+ Add Book")
        self.assertContains(response, "Sign out")
        self.assertNotContains(response, "Borrow books")

    def test_student_sees_borrow_link_but_not_admin_controls(self):
        self.client.force_login(self.student)
        response = self.client.get(self.collection_url)

        self.assertContains(response, "Borrow books")
        self.assertContains(response, "Sign out")
        self.assertNotContains(response, "Review requests")
        self.assertNotContains(response, "Add a book")
        self.assertNotContains(response, "Edit")
        self.assertNotContains(response, "Delete")

    def test_student_cannot_open_book_creation_page(self):
        self.client.force_login(self.student)
        response = self.client.get(reverse("books:create"))

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("admin:login"), response.url)

    def test_book_form_renders_all_fields_and_validation_errors(self):
        self.client.force_login(self.admin)
        form_url = reverse("books:create")
        response = self.client.get(form_url)

        for field in ("title", "author", "genre", "published_date", "pages", "price", "description"):
            self.assertContains(response, f'name="{field}"')
        self.assertContains(response, "Book Details")
        self.assertContains(response, "Add New Book")

        response = self.client.post(
            form_url,
            {"title": "", "author": "", "genre": "fiction", "price": "10.00"},
        )
        self.assertContains(response, "This field is required.")

    def test_student_can_sign_in_and_sign_out(self):
        response = self.client.post(
            reverse("login"),
            {"username": "student", "password": "test-password"},
        )
        self.assertRedirects(response, self.collection_url)

        response = self.client.get(self.collection_url)
        self.assertContains(response, "Sign out")

        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, self.collection_url)

        response = self.client.get(self.collection_url)
        self.assertContains(response, "Sign in")
        self.assertNotContains(response, "Sign out")

    def test_anonymous_user_sees_sign_in_without_role_links(self):
        response = self.client.get(self.collection_url)

        self.assertContains(response, "Sign in")
        self.assertContains(response, "+ Add Book")
        self.assertNotContains(response, "Borrow books")
        self.assertNotContains(response, "Review requests")

    def test_collection_explore_link_opens_explore_module(self):
        response = self.client.get(self.collection_url)

        self.assertContains(response, f'href="{reverse("explore:list")}"')

    def test_collection_search_matches_genre_labels(self):
        Book.objects.create(title="Space Stories", author="A. Writer", genre="science")

        response = self.client.get(self.collection_url, {"q": "Science"})

        self.assertContains(response, "Space Stories")
        self.assertNotContains(response, "Example Book")
