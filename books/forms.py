
from django import forms
from .models import Book


class BookForm(forms.ModelForm):

    class Meta:
        model = Book

        fields = [
            'title',
            'author',
            'isbn',
            'category',
            'total_copies',
            'available_copies',
            'published_date',
            'pdf_file',
        ]

        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter book title'
            }),

            'author': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter author name'
            }),

            'isbn': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter ISBN'
            }),

            'category': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter category'
            }),

            'total_copies': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),

            'available_copies': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '0'
            }),

            'published_date': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),

            'pdf_file': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
        }

    def clean(self):
        cleaned_data = super().clean()

        total = cleaned_data.get('total_copies')
        available = cleaned_data.get('available_copies')

        if total is not None and available is not None:
            if available > total:
                self.add_error(
                    'available_copies',
                    'Available copies cannot exceed total copies.'
                )

        return cleaned_data
