from django.db import models


class BorrowRequest(models.Model):
    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
        ("returned", "Returned"),
    ]
    book = models.ForeignKey("books.Book", on_delete=models.CASCADE, related_name="borrow_requests")
    borrower_name = models.CharField(max_length=120)
    borrower_email = models.EmailField()
    requested_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")

    class Meta:
        ordering = ["-requested_at"]

    def __str__(self):
        return f"{self.borrower_name}: {self.book.title} ({self.get_status_display()})"
