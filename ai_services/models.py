from django.db import models
from books.models import Book


class BookSummary(models.Model):

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE,
        related_name='summaries'
    )

    summary = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Summary - {self.book.title}"