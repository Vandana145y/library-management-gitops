
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.exceptions import ValidationError
from django.db.models import Q, Sum, Count
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from accounts.forms import CustomUserCreationForm
from books.models import Book
from books.forms import BookForm
from circulation.models import BookIssue, BookReservation


# --------------------------------------------------
# LIBRARIAN PERMISSION
# --------------------------------------------------

def is_librarian(user):
    return (
        user.is_authenticated
        and (
            user.is_superuser
            or user.is_staff
            or getattr(user, 'librarian', False)
        )
    )


# --------------------------------------------------
# PDF TEXT EXTRACTION
# --------------------------------------------------

def extract_pdf_text(uploaded_file):
    if not uploaded_file:
        return None

    if not uploaded_file.name.lower().endswith('.pdf'):
        raise ValidationError('Only PDF files are allowed.')

    if uploaded_file.size > 10 * 1024 * 1024:
        raise ValidationError('PDF size must not exceed 10 MB.')

    file_content = uploaded_file.read()
    uploaded_file.seek(0)

    if not file_content.startswith(b'%PDF-'):
        raise ValidationError('The uploaded file is not a valid PDF.')

    try:
        import pymupdf

        with pymupdf.open(stream=file_content, filetype='pdf') as pdf:
            extracted_text = '\n'.join(
                page.get_text() for page in pdf
            ).strip()

    except Exception as error:
        raise ValidationError('Unable to read this PDF file.') from error

    if not extracted_text:
        raise ValidationError(
            'No readable text found. Scanned PDFs require OCR.'
        )

    return extracted_text


# --------------------------------------------------
# USER REGISTRATION
# --------------------------------------------------

def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(
                request,
                'Your account was created successfully. Please log in.'
            )
            return redirect('login')
    else:
        form = CustomUserCreationForm()

    return render(request, 'register.html', {'form': form})


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

@login_required
def dashboard(request):
    today = timezone.localdate()
    user = request.user

    total_books = (
        Book.objects.aggregate(total=Sum('total_copies'))['total'] or 0
    )

    available_books = (
        Book.objects.aggregate(total=Sum('available_copies'))['total'] or 0
    )

    issued_books = (
        BookIssue.objects
        .filter(user=user, is_returned=False)
        .select_related('book')
        .order_by('-issue_date')
    )

    issue_history = (
        BookIssue.objects
        .filter(user=user)
        .select_related('book')
        .order_by('-issue_date')
    )

    overdue_books = issued_books.filter(due_date__lt=today)

    search_query = request.GET.get('q', '').strip()

    books = Book.objects.all().order_by('title')

    if search_query:
        books = books.filter(
            Q(title__icontains=search_query)
            | Q(author__icontains=search_query)
            | Q(category__icontains=search_query)
            | Q(isbn__icontains=search_query)
        )

    context = {
        'is_librarian': is_librarian(user),
        'total_books': total_books,
        'available_books': available_books,
        'issued_count': issued_books.count(),
        'issued_books': issued_books,
        'issue_history': issue_history,
        'overdue_books': overdue_books,
        'books': books,
        'search_query': search_query,
        'today': today,
    }

    return render(request, 'dashboard.html', context)


# --------------------------------------------------
# ADD BOOK
# --------------------------------------------------

@login_required
@user_passes_test(is_librarian, login_url='/accounts/login/')
def add_book(request):
    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES)

        if form.is_valid():
            uploaded_pdf = request.FILES.get('pdf_file')

            if uploaded_pdf:
                try:
                    form.instance.extracted_text = extract_pdf_text(
                        uploaded_pdf
                    )
                except ValidationError as error:
                    form.add_error('pdf_file', error)

            if form.is_valid():
                form.save()
                messages.success(request, 'Book added successfully!')
                return redirect('dashboard')

            messages.error(request, 'Please correct the errors below.')
    else:
        form = BookForm()

    return render(request, 'book_form.html', {
        'form': form,
        'page_title': 'Add Book',
    })


# --------------------------------------------------
# EDIT BOOK
# --------------------------------------------------

@login_required
@user_passes_test(is_librarian, login_url='/accounts/login/')
def edit_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    if request.method == 'POST':
        form = BookForm(request.POST, request.FILES, instance=book)

        if form.is_valid():
            uploaded_pdf = request.FILES.get('pdf_file')

            if uploaded_pdf:
                try:
                    form.instance.extracted_text = extract_pdf_text(
                        uploaded_pdf
                    )
                except ValidationError as error:
                    form.add_error('pdf_file', error)

            if form.is_valid():
                form.save()
                messages.success(request, 'Book updated successfully!')
                return redirect('dashboard')

            messages.error(request, 'Please correct the errors below.')
    else:
        form = BookForm(instance=book)

    return render(request, 'book_form.html', {
        'form': form,
        'page_title': 'Edit Book',
        'book': book,
    })


# --------------------------------------------------
# DELETE BOOK
# --------------------------------------------------

@login_required
@user_passes_test(is_librarian, login_url='/accounts/login/')
def delete_book(request, book_id):
    book = get_object_or_404(Book, id=book_id)

    if request.method == 'POST':
        has_issues = BookIssue.objects.filter(book=book).exists()
        has_reservations = BookReservation.objects.filter(book=book).exists()

        if has_issues or has_reservations:
            messages.error(
                request,
                'This book cannot be deleted because it has issue '
                'or reservation history.'
            )
        else:
            book.delete()
            messages.success(request, 'Book deleted successfully!')

    return redirect('dashboard')


# --------------------------------------------------
# INVENTORY
# --------------------------------------------------

@login_required
@user_passes_test(is_librarian, login_url='/accounts/login/')
def inventory(request):
    total_books = (
        Book.objects.aggregate(total=Sum('total_copies'))['total'] or 0
    )

    available_books = (
        Book.objects.aggregate(total=Sum('available_copies'))['total'] or 0
    )

    issued_copies = BookIssue.objects.filter(is_returned=False).count()

    reserved_copies = BookReservation.objects.filter(
        status='Approved'
    ).count()

    category_rows = (
        Book.objects.values('category')
        .annotate(
            book_count=Count('id'),
            total_copies=Sum('total_copies'),
            available_copies=Sum('available_copies'),
        )
        .order_by('category')
    )

    category_summary = [
        (row['category'], row) for row in category_rows
    ]

    low_stock_books = Book.objects.filter(
        available_copies__lte=1
    ).order_by('title')

    books = Book.objects.all().order_by('title')

    context = {
        'total_books': total_books,
        'available_books': available_books,
        'issued_copies': issued_copies,
        'reserved_copies': reserved_copies,
        'category_summary': category_summary,
        'low_stock_books': low_stock_books,
        'books': books,
    }

    return render(request, 'inventory.html', context)


# --------------------------------------------------
# REPORTS
# --------------------------------------------------

@login_required
@user_passes_test(is_librarian, login_url='/accounts/login/')
def reports(request):
    today = timezone.localdate()

    total_books = (
        Book.objects.aggregate(total=Sum('total_copies'))['total'] or 0
    )

    available_books = (
        Book.objects.aggregate(total=Sum('available_copies'))['total'] or 0
    )

    issued_count = BookIssue.objects.filter(is_returned=False).count()

    returned_issues = BookIssue.objects.filter(is_returned=True)
    returned_count = returned_issues.count()

    overdue_count = BookIssue.objects.filter(
        is_returned=False,
        due_date__lt=today
    ).count()

    fine_collected = sum(
        issue.calculate_fine()
        for issue in returned_issues.filter(fine_paid=True)
    )

    pending_fines = sum(
        issue.calculate_fine()
        for issue in returned_issues.filter(fine_paid=False)
    )

    context = {
        'total_books': total_books,
        'available_books': available_books,
        'issued_count': issued_count,
        'returned_count': returned_count,
        'overdue_count': overdue_count,
        'fine_collected': fine_collected,
        'pending_fines': pending_fines,
    }

    return render(request, 'reports.html', context)


# --------------------------------------------------
# CUSTOM ERROR PAGES
# --------------------------------------------------

def custom_403(request, exception=None):
    return render(request, '403.html', status=403)


def custom_404(request, exception=None):
    return render(request, '404.html', status=404)


def custom_500(request):
    return render(request, '500.html', status=500)