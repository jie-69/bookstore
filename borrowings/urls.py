from django.urls import path
from . import views

app_name = "borrowings"
urlpatterns = [
    path("", views.book_list, name="list"),
    path("book/<int:pk>/request/", views.borrow_book, name="request"),
    path("requests/pending/", views.pending_requests, name="pending_requests"),
    path("requests/<int:pk>/decision/", views.decide_request, name="decide_request"),
    path("requests/<path:email>/", views.my_requests, name="my_requests"),
]
