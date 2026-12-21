from django.contrib import admin
from .models import BookIssue, BookReservation

admin.site.register(BookIssue)
admin.site.register(BookReservation)