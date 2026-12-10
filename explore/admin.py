from django.contrib import admin

from .models import FeaturedPick


@admin.register(FeaturedPick)
class FeaturedPickAdmin(admin.ModelAdmin):
    list_display = ("book", "badge", "is_featured")
    list_filter = ("is_featured", "book__genre")
    search_fields = ("book__title", "book__author", "badge", "blurb")
