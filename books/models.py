
from django.db import models


class Book(models.Model):

    title = models.CharField(max_length=200)

    author = models.CharField(max_length=150)

    isbn = models.CharField(max_length=20, unique=True)

    category = models.CharField(max_length=100)

    total_copies = models.PositiveIntegerField(default=1)

    available_copies = models.PositiveIntegerField(default=1)

    published_date = models.DateField(null=True, blank=True)

    # PDF upload
    pdf_file = models.FileField(
        upload_to="book_pdfs/",
        null=True,
        blank=True
    )

    # Text extracted from the uploaded PDF
    extracted_text = models.TextField(
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title
