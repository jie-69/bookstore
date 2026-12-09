from django.contrib import admin
from django.contrib import messages
from .models import BorrowRequest


@admin.register(BorrowRequest)
class BorrowRequestAdmin(admin.ModelAdmin):
    list_display = ("book", "borrower_name", "borrower_email", "requested_at", "status")
    list_filter = ("status", "requested_at")
    search_fields = ("book__title", "book__author", "borrower_name", "borrower_email")
    readonly_fields = ("requested_at", "status")
    actions = ("approve_requests", "reject_requests")

    def _decide_pending_requests(self, request, queryset, status, decision):
        selected_count = queryset.count()
        updated_count = queryset.filter(status="pending").update(status=status)
        self.message_user(
            request,
            f"{updated_count} pending request(s) {decision}.",
            level=messages.SUCCESS,
        )
        if skipped_count := selected_count - updated_count:
            self.message_user(
                request,
                f"{skipped_count} request(s) were unchanged because they were no longer pending.",
                level=messages.WARNING,
            )

    @admin.action(description="Approve selected pending requests")
    def approve_requests(self, request, queryset):
        self._decide_pending_requests(request, queryset, "approved", "approved")

    @admin.action(description="Reject selected pending requests")
    def reject_requests(self, request, queryset):
        self._decide_pending_requests(request, queryset, "rejected", "rejected")
