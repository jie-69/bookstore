from django.db.models import Count, Q
from django.shortcuts import render

from books.models import Book

from .models import FeaturedPick


def explore_list(request):
    query = request.GET.get("q", "").strip()
    active_filter = request.GET.get("filter", "all")
    picks = FeaturedPick.objects.select_related("book")

    if query:
        picks = picks.filter(
            Q(book__title__icontains=query)
            | Q(book__author__icontains=query)
            | Q(book__genre__icontains=query)
            | Q(badge__icontains=query)
            | Q(blurb__icontains=query)
        )

    genre_counts = {
        row["book__genre"]: row["total"]
        for row in picks.values("book__genre").annotate(total=Count("pk"))
    }
    filters = [
        {"key": "all", "label": "All", "count": picks.count()},
        {
            "key": "featured",
            "label": "Featured",
            "count": picks.filter(is_featured=True).count(),
        },
    ]
    filters.extend(
        {
            "key": genre,
            "label": label,
            "count": genre_counts.get(genre, 0),
        }
        for genre, label in Book.GENRE_CHOICES
    )

    valid_filters = {"featured", *(genre for genre, _ in Book.GENRE_CHOICES)}
    if active_filter == "featured":
        picks = picks.filter(is_featured=True)
    elif active_filter in valid_filters:
        picks = picks.filter(book__genre=active_filter)
    else:
        active_filter = "all"

    return render(
        request,
        "explore/explore.html",
        {
            "picks": picks,
            "query": query,
            "filters": filters,
            "active_filter": active_filter,
        },
    )
