from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from books.models import Book
from .models import BorrowRequest


class BorrowCatalogTests(TestCase):
    def test_catalog_searches_genres_and_preserves_book_and_request_links(self):
        science_book = Book.objects.create(
            title="Science Book",
            author="A. Writer",
            genre="science",
        )
        Book.objects.create(title="Fiction Book", author="B. Writer", genre="fiction")

        response = self.client.get(reverse("borrowings:list"), {"q": "Science"})

        self.assertContains(response, "Science Book")
        self.assertNotContains(response, "Fiction Book")
        self.assertContains(response, reverse("books:detail", args=[science_book.pk]))
        self.assertContains(response, reverse("borrowings:request", args=[science_book.pk]))
        self.assertContains(response, "Request to borrow")
        self.assertContains(response, "Find your next read")


class BorrowFormTests(TestCase):
    def test_request_form_keeps_book_summary_fields_csrf_and_back_link(self):
        book = Book.objects.create(
            title="Science Book",
            author="A. Writer",
            genre="science",
        )
        request_url = reverse("borrowings:request", args=[book.pk])

        response = self.client.get(request_url)

        self.assertContains(response, "Request this book")
        self.assertContains(response, "Science Book")
        self.assertContains(response, "by A. Writer")
        self.assertContains(response, "Science")
        self.assertContains(response, 'name="borrower_name"')
        self.assertContains(response, 'name="borrower_email"')
        self.assertContains(response, "csrfmiddlewaretoken")
        self.assertContains(response, reverse("borrowings:list"))

    def test_request_form_displays_validation_errors(self):
        book = Book.objects.create(title="Validation Book", author="A. Writer")
        request_url = reverse("borrowings:request", args=[book.pk])

        response = self.client.post(request_url, {"borrower_name": "", "borrower_email": "invalid"})

        self.assertContains(response, "Please check the highlighted fields")
        self.assertContains(response, "This field is required.")
        self.assertContains(response, "Enter a valid email address.")


class MyRequestsViewTests(TestCase):
    def setUp(self):
        self.book = Book.objects.create(title="Request Book", author="A. Writer")
        self.request = BorrowRequest.objects.create(
            book=self.book,
            borrower_name="Alex Borrower",
            borrower_email="alex@example.com",
        )
        self.url = reverse("borrowings:my_requests", args=["alex@example.com"])

    def test_request_list_shows_email_count_status_and_book_detail_link(self):
        response = self.client.get(self.url)

        self.assertContains(response, "Requests for alex@example.com")
        self.assertContains(response, "Your borrowing requests")
        self.assertContains(response, "1 request")
        self.assertContains(response, "Request Book")
        self.assertContains(response, "Pending")
        self.assertContains(response, reverse("books:detail", args=[self.book.pk]))

    def test_empty_request_list_shows_browse_books_link(self):
        self.request.delete()

        response = self.client.get(self.url)

        self.assertContains(response, "No borrowing requests found for this email.")
        self.assertContains(response, reverse("borrowings:list"))
        self.assertContains(response, "0 requests")

    def test_success_message_displays_on_request_list(self):
        response = self.client.post(
            reverse("borrowings:request", args=[self.book.pk]),
            {"borrower_name": "Alex Borrower", "borrower_email": "alex@example.com"},
            follow=True,
        )

        self.assertContains(response, "Your request for")
        self.assertContains(response, "Request Book")
        self.assertContains(response, "was submitted.")
        self.assertContains(response, 'class="message"')


class BorrowRequestAdminTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.admin_user = user_model.objects.create_superuser(
            username="admin",
            email="admin@example.com",
            password="test-password",
        )
        self.client.force_login(self.admin_user)
        self.book = Book.objects.create(title="Example Book", author="Example Author")
        self.borrow_request = BorrowRequest.objects.create(
            book=self.book,
            borrower_name="Alex Borrower",
            borrower_email="alex@example.com",
        )
        self.changelist_url = reverse("admin:borrowings_borrowrequest_changelist")

    def _run_action(self, action):
        return self.client.post(
            self.changelist_url,
            {
                "action": action,
                "_selected_action": [str(self.borrow_request.pk)],
                "index": "0",
            },
            follow=True,
        )

    def test_changelist_shows_book_and_borrower_details(self):
        response = self.client.get(self.changelist_url)

        self.assertContains(response, "Example Book")
        self.assertContains(response, "Example Author")
        self.assertContains(response, "Alex Borrower")
        self.assertContains(response, "alex@example.com")

    def test_admin_can_approve_pending_request(self):
        self._run_action("approve_requests")

        self.borrow_request.refresh_from_db()
        self.assertEqual(self.borrow_request.status, "approved")

    def test_admin_can_reject_pending_request(self):
        self._run_action("reject_requests")

        self.borrow_request.refresh_from_db()
        self.assertEqual(self.borrow_request.status, "rejected")

    def test_decision_action_does_not_change_non_pending_request(self):
        self._run_action("approve_requests")
        self._run_action("reject_requests")

        self.borrow_request.refresh_from_db()
        self.assertEqual(self.borrow_request.status, "approved")


class PendingRequestViewTests(TestCase):
    def setUp(self):
        user_model = get_user_model()
        self.staff_user = user_model.objects.create_user(
            username="staff",
            password="test-password",
            is_staff=True,
        )
        self.book = Book.objects.create(title="Pending Book", author="Example Author")
        self.pending_request = BorrowRequest.objects.create(
            book=self.book,
            borrower_name="Pending Borrower",
            borrower_email="pending@example.com",
        )
        BorrowRequest.objects.create(
            book=self.book,
            borrower_name="Approved Borrower",
            borrower_email="approved@example.com",
            status="approved",
        )
        self.url = reverse("borrowings:pending_requests")

    def test_staff_sees_pending_request_and_related_details_only(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(self.url)

        self.assertContains(response, "Pending Book")
        self.assertContains(response, "Example Author")
        self.assertContains(response, "Pending Borrower")
        self.assertContains(response, "pending@example.com")
        self.assertContains(response, "1 pending")
        self.assertContains(response, "Approve")
        self.assertContains(response, "Decline")
        self.assertContains(
            response,
            reverse("borrowings:decide_request", args=[self.pending_request.pk]),
        )
        self.assertNotContains(response, "Approved Borrower")
        self.assertNotContains(response, "approved@example.com")

    def test_staff_sees_browse_link_when_there_are_no_pending_requests(self):
        self.client.force_login(self.staff_user)
        self.pending_request.delete()

        response = self.client.get(self.url)

        self.assertContains(response, "There are no pending borrowing requests.")
        self.assertContains(response, reverse("borrowings:list"))
        self.assertContains(response, "0 pending")

    def test_staff_sees_review_requests_button_on_collection_page(self):
        self.client.force_login(self.staff_user)
        response = self.client.get(reverse("books:list"))

        self.assertContains(response, reverse("borrowings:pending_requests"))
        self.assertContains(response, "Review requests")

    def test_pending_requests_are_not_visible_to_anonymous_users(self):
        response = self.client.get(self.url)

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("admin:login"), response.url)

    def test_staff_can_approve_pending_request(self):
        self.client.force_login(self.staff_user)
        response = self.client.post(
            reverse("borrowings:decide_request", args=[self.pending_request.pk]),
            {"decision": "approved"},
        )

        self.assertRedirects(response, self.url)
        self.pending_request.refresh_from_db()
        self.assertEqual(self.pending_request.status, "approved")

    def test_staff_can_reject_pending_request(self):
        self.client.force_login(self.staff_user)
        response = self.client.post(
            reverse("borrowings:decide_request", args=[self.pending_request.pk]),
            {"decision": "rejected"},
        )

        self.assertRedirects(response, self.url)
        self.pending_request.refresh_from_db()
        self.assertEqual(self.pending_request.status, "rejected")

    def test_invalid_decision_does_not_change_request(self):
        self.client.force_login(self.staff_user)
        response = self.client.post(
            reverse("borrowings:decide_request", args=[self.pending_request.pk]),
            {"decision": "returned"},
        )

        self.assertEqual(response.status_code, 400)
        self.pending_request.refresh_from_db()
        self.assertEqual(self.pending_request.status, "pending")
