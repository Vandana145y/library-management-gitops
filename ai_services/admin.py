from django.contrib import admin
from .models import BookSummary


@admin.register(BookSummary)
class BookSummaryAdmin(admin.ModelAdmin):

    list_display = ('book', 'created_at')

    search_fields = ('book__title', 'summary')