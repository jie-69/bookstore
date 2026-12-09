from django import forms
from .models import BorrowRequest


class BorrowRequestForm(forms.ModelForm):
    class Meta:
        model = BorrowRequest
        fields = ["borrower_name", "borrower_email"]
        labels = {"borrower_name": "Your name", "borrower_email": "Email address"}
