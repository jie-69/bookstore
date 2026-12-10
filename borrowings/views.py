from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Q
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from books.models import Book
from .forms import BorrowRequestForm
from .models import BorrowRequest


def book_list(request):
    query = request.GET.get("q", "").strip()
    books = Book.objects.all()
    if query:
        normalized_query = query.casefold().replace("-", "").replace(" ", "")
        genre_matches = Q(genre__icontains=query) | Q(genre__icontains=normalized_query)
        for genre, label in Book.GENRE_CHOICES:
            normalized_label = label.casefold().replace("-", "").replace(" ", "")
            if normalized_query in normalized_label:
                genre_matches |= Q(genre=genre)
        books = books.filter(
            Q(title__icontains=query) | Q(author__icontains=query) | genre_matches
        )
    return render(request, "borrowings/book_list.html", {"books": books, "query": query})


def borrow_book(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == "POST":
        form = BorrowRequestForm(request.POST)
        if form.is_valid():
            item = form.save(commit=False)
            item.book = book
            item.save()
            messages.success(request, f'Your request for "{book.title}" was submitted.')
            return redirect("borrowings:my_requests", email=item.borrower_email)
    else:
        form = BorrowRequestForm()
    return render(request, "borrowings/borrow_form.html", {"book": book, "form": form})


def my_requests(request, email):
    items = BorrowRequest.objects.filter(borrower_email__iexact=email).select_related("book")
    return render(request, "borrowings/my_requests.html", {"requests": items, "email": email})


@staff_member_required
def pending_requests(request):
    items = BorrowRequest.objects.filter(status="pending").select_related("book")
    return render(request, "borrowings/pending_requests.html", {"requests": items})


@staff_member_required
@require_POST
def decide_request(request, pk):
    decision = request.POST.get("decision")
    if decision not in ("approved", "rejected"):
        return HttpResponseBadRequest("Decision must be approved or rejected.")

    updated = BorrowRequest.objects.filter(pk=pk, status="pending").update(status=decision)
    if updated:
        messages.success(request, f"The borrowing request was {decision}.")
    else:
        messages.warning(request, "This request was already reviewed or could not be found.")
    return redirect("borrowings:pending_requests")
