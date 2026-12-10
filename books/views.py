from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BookForm
from .models import Book


# READ: all books (with an optional search box)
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
    return render(request, "books/book_list.html", {"books": books, "query": query})


# READ: one book
def book_detail(request, pk):
    book = get_object_or_404(Book, pk=pk)
    return render(request, "books/book_detail.html", {"book": book})


# CREATE
@staff_member_required
def book_create(request):
    if request.method == "POST":
        form = BookForm(request.POST)          # the form filled with what the user typed
        if form.is_valid():                    # every field passed its checks
            book = form.save()                 # INSERT into the database
            messages.success(request, f'"{book.title}" was added.')
            return redirect("books:detail", pk=book.pk)
    else:
        form = BookForm()                      # an empty form for a GET request
    return render(request, "books/book_form.html", {"form": form, "page_title": "Add a book"})


# UPDATE
@staff_member_required
def book_update(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == "POST":
        form = BookForm(request.POST, instance=book)   # instance= means "edit this book"
        if form.is_valid():
            form.save()                                # UPDATE in the database
            messages.success(request, f'"{book.title}" was updated.')
            return redirect("books:detail", pk=book.pk)
    else:
        form = BookForm(instance=book)                 # form pre-filled with current values
    return render(request, "books/book_form.html", {"form": form, "page_title": f"Edit {book.title}"})


# DELETE
@staff_member_required
def book_delete(request, pk):
    book = get_object_or_404(Book, pk=pk)
    if request.method == "POST":
        title = book.title
        book.delete()                                  # DELETE from the database
        messages.success(request, f'"{title}" was deleted.')
        return redirect("books:list")
    return render(request, "books/book_confirm_delete.html", {"book": book})