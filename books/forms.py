from django import forms

from .models import Book


class BookForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # Give browsers matching client-side hints while Django remains the
        # source of truth for validating submitted data.
        self.fields["title"].widget.attrs.update({"required": True, "maxlength": 200, "autocomplete": "off"})
        self.fields["author"].widget.attrs.update({"required": True, "maxlength": 150, "autocomplete": "off"})
        self.fields["pages"].widget.attrs.update({"min": 0, "step": 1, "inputmode": "numeric"})
        self.fields["price"].widget.attrs.update({"min": "0", "step": "0.01", "inputmode": "decimal", "required": True})
        self.fields["published_date"].widget.attrs.update({"max": "9999-12-31"})

    class Meta:
        model = Book
        fields = ["title", "author", "genre", "published_date", "pages", "price", "description"]
        widgets = {
            "published_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
            "description": forms.Textarea(attrs={"rows": 4}),
        }
