from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import include, path

urlpatterns = [
    path("admin/", admin.site.urls),
    path(
        "accounts/login/",
        LoginView.as_view(
            template_name="registration/login.html",
            redirect_authenticated_user=True,
            next_page="books:list",
        ),
        name="login",
    ),
    path(
        "accounts/logout/",
        LogoutView.as_view(next_page="books:list"),
        name="logout",
    ),
    path("explore/", include("explore.urls")),
    path("borrow/", include("borrowings.urls")),
    path("", include("books.urls")),
]
