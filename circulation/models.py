
from django.db import models
from django.conf import settings
from django.utils import timezone

from books.models import Book


class BookIssue(models.Model):

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE
    )

    issue_date = models.DateField(auto_now_add=True)
    due_date = models.DateField()

    return_date = models.DateField(
        null=True,
        blank=True
    )

    is_returned = models.BooleanField(default=False)
    fine_paid = models.BooleanField(default=False)

    def calculate_fine(self):
        end_date = self.return_date or timezone.localdate()

        overdue_days = max(
            (end_date - self.due_date).days,
            0
        )

        return overdue_days * 5

    def __str__(self):
        return f"{self.book.title} - {self.user.username}"


class BookReservation(models.Model):

    STATUS_CHOICES = [
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Cancelled', 'Cancelled'),
        ('Issued', 'Issued'),
        ('Completed', 'Completed'),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE
    )

    book = models.ForeignKey(
        Book,
        on_delete=models.CASCADE
    )

    reservation_date = models.DateTimeField(
        auto_now_add=True
    )

    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='Pending'
    )

    def __str__(self):
        return f"{self.book.title} - {self.user.username}"
