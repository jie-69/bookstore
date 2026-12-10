from django.db import models


class FeaturedPick(models.Model):
    book = models.OneToOneField(
        "books.Book",
        on_delete=models.CASCADE,
        related_name="explore_pick",
    )
    badge = models.CharField(max_length=40)
    blurb = models.CharField(max_length=240)
    is_featured = models.BooleanField(default=True)

    class Meta:
        ordering = ["-is_featured", "book__title"]

    def __str__(self):
        return f"{self.book.title} ({self.badge})"
