from django.db import models

from django.db import models
from django.urls import reverse


class Book(models.Model):
    # The fixed list of genres: (value saved in the database, label people see)
    GENRE_CHOICES = [
        ("fiction", "Fiction"),
        ("nonfiction", "Non-fiction"),
        ("science", "Science"),
        ("history", "History"),
        ("kids", "Children"),
    ]

    title = models.CharField(max_length=200)
    author = models.CharField(max_length=150)
    genre = models.CharField(max_length=20, choices=GENRE_CHOICES, default="fiction")
    published_date = models.DateField(null=True, blank=True)
    pages = models.PositiveIntegerField(null=True, blank=True)
    price = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)  # set once, when created
    updated_at = models.DateTimeField(auto_now=True)      # updated on every save

    class Meta:
        ordering = ["title"]  # list books A to Z by default

    def __str__(self):
        return f"{self.title} by {self.author}"

    def get_absolute_url(self):
        return reverse("books:detail", args=[self.pk])