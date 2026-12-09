from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [("books", "0001_initial")]
    operations = [migrations.CreateModel(
        name="BorrowRequest",
        fields=[
            ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
            ("borrower_name", models.CharField(max_length=120)),
            ("borrower_email", models.EmailField(max_length=254)),
            ("requested_at", models.DateTimeField(auto_now_add=True)),
            ("status", models.CharField(choices=[("pending", "Pending"), ("approved", "Approved"), ("returned", "Returned")], default="pending", max_length=20)),
            ("book", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="borrow_requests", to="books.book")),
        ],
        options={"ordering": ["-requested_at"]},
    )]
