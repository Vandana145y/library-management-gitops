
from datetime import timedelta

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.utils import timezone
from django.db import transaction
from django.contrib import messages

from books.models import Book
from .models import BookIssue, BookReservation


# Check librarian permissions
def is_librarian(user):
    return (
        user.is_authenticated
        and (
            user.is_superuser
            or user.is_staff
            or getattr(user, 'librarian', False)
        )
    )


# Issue a book
@login_required
def issue_book(request):
    if request.method == 'POST':
        book_id = request.POST.get('book')

        if not book_id:
            messages.error(request, 'Please select a book before issuing.')
            return redirect('issue_book')

        with transaction.atomic():
            book = get_object_or_404(
                Book.objects.select_for_update(),
                id=book_id
            )

            already_issued = BookIssue.objects.filter(
                user=request.user,
                book=book,
                is_returned=False
            ).exists()

            already_reserved = BookReservation.objects.filter(
                user=request.user,
                book=book,
                status__in=['Pending', 'Approved']
            ).exists()

            if already_issued:
                messages.warning(
                    request,
                    'You have already borrowed this book.'
                )

            elif already_reserved:
                messages.warning(
                    request,
                    'You already have a reservation for this book.'
                )

            elif book.available_copies > 0:
                BookIssue.objects.create(
                    user=request.user,
                    book=book,
                    due_date=timezone.localdate() + timedelta(days=14)
                )

                book.available_copies -= 1
                book.save(update_fields=['available_copies'])

                messages.success(
                    request,
                    'Book issued successfully!'
                )

            else:
                messages.error(
                    request,
                    'No copies are currently available.'
                )

        return redirect('dashboard')

    books = Book.objects.filter(available_copies__gt=0)

    return render(
        request,
        'issue_book.html',
        {'books': books}
    )


# Return a book
@login_required
def return_book(request, issue_id):
    if request.method == 'POST':
        with transaction.atomic():
            issue = get_object_or_404(
                BookIssue.objects.select_for_update(),
                id=issue_id,
                user=request.user,
                is_returned=False
            )

            book = Book.objects.select_for_update().get(
                id=issue.book_id
            )

            issue.is_returned = True
            issue.return_date = timezone.localdate()
            issue.save(
                update_fields=['is_returned', 'return_date']
            )

            # Mark the previous issued reservation as completed
            issued_reservation = (
                BookReservation.objects.select_for_update()
                .filter(
                    user=issue.user,
                    book=book,
                    status='Issued'
                )
                .order_by('-reservation_date')
                .first()
            )

            if issued_reservation:
                issued_reservation.status = 'Completed'
                issued_reservation.save(update_fields=['status'])

            # Find the oldest pending reservation
            pending_reservation = (
                BookReservation.objects.select_for_update()
                .filter(
                    book=book,
                    status='Pending'
                )
                .order_by('reservation_date', 'id')
                .first()
            )

            if pending_reservation:
                # Allocate returned copy to reservation
                pending_reservation.status = 'Approved'
                pending_reservation.save(
                    update_fields=['status']
                )

                messages.success(
                    request,
                    f'Book returned successfully! '
                    f'Allocated to {pending_reservation.user.username}.'
                )

            else:
                book.available_copies += 1
                book.save(update_fields=['available_copies'])

                messages.success(
                    request,
                    'Book returned successfully!'
                )

        return redirect('dashboard')

    issue = get_object_or_404(
        BookIssue,
        id=issue_id,
        user=request.user,
        is_returned=False
    )

    return render(
        request,
        'return_book.html',
        {'issue': issue}
    )


# Pay fine
@login_required
def pay_fine(request, issue_id):
    if request.method == 'POST':
        with transaction.atomic():
            issue = get_object_or_404(
                BookIssue.objects.select_for_update(),
                id=issue_id,
                user=request.user
            )

            fine = issue.calculate_fine()

            if not issue.is_returned:
                messages.warning(
                    request,
                    'Return the book before paying the fine.'
                )

            elif fine <= 0:
                messages.info(
                    request,
                    'No fine is due for this book.'
                )

            elif issue.fine_paid:
                messages.info(
                    request,
                    'Fine has already been paid.'
                )

            else:
                issue.fine_paid = True
                issue.save(update_fields=['fine_paid'])

                messages.success(
                    request,
                    f'Fine of ₹{fine} paid successfully!'
                )

    return redirect('dashboard')


# Reserve a book
@login_required
def reserve_book(request, book_id):
    if request.method == 'POST':
        with transaction.atomic():
            book = get_object_or_404(
                Book.objects.select_for_update(),
                id=book_id
            )

            already_reserved = BookReservation.objects.filter(
                user=request.user,
                book=book,
                status__in=['Pending', 'Approved']
            ).exists()

            already_issued = BookIssue.objects.filter(
                user=request.user,
                book=book,
                is_returned=False
            ).exists()

            if already_reserved:
                messages.warning(
                    request,
                    'You have already reserved this book.'
                )

            elif already_issued:
                messages.warning(
                    request,
                    'You have already borrowed this book.'
                )

            elif book.available_copies > 0:
                messages.warning(
                    request,
                    'This book is available. You can issue it directly.'
                )

            else:
                BookReservation.objects.create(
                    user=request.user,
                    book=book
                )

                messages.success(
                    request,
                    'Book reserved successfully!'
                )

        return redirect('my_reservations')

    return redirect('dashboard')


# View member reservations
@login_required
def my_reservations(request):
    reservations = (
        BookReservation.objects
        .filter(user=request.user)
        .select_related('book')
        .order_by('-reservation_date')
    )

    return render(
        request,
        'my_reservations.html',
        {'reservations': reservations}
    )


# Manage all reservations - librarian only
@login_required
def manage_reservations(request):
    if not is_librarian(request.user):
        raise PermissionDenied

    reservations = (
        BookReservation.objects
        .select_related('user', 'book')
        .order_by('-reservation_date')
    )

    return render(
        request,
        'manage_reservations.html',
        {'reservations': reservations}
    )


# Approve reservation
@login_required
def approve_reservation(request, reservation_id):
    if not is_librarian(request.user):
        raise PermissionDenied

    if request.method == 'POST':
        with transaction.atomic():
            reservation = get_object_or_404(
                BookReservation.objects.select_for_update(),
                id=reservation_id,
                status='Pending'
            )

            book = Book.objects.select_for_update().get(
                id=reservation.book_id
            )

            if book.available_copies > 0:
                book.available_copies -= 1
                book.save(update_fields=['available_copies'])

                reservation.status = 'Approved'
                reservation.save(update_fields=['status'])

                messages.success(
                    request,
                    'Reservation approved successfully!'
                )

            else:
                messages.error(
                    request,
                    'No copies available for approval.'
                )

    return redirect('manage_reservations')


# Cancel reservation
@login_required
def cancel_reservation(request, reservation_id):
    if not is_librarian(request.user):
        raise PermissionDenied

    if request.method == 'POST':
        with transaction.atomic():
            reservation = get_object_or_404(
                BookReservation.objects.select_for_update(),
                id=reservation_id,
                status='Pending'
            )

            reservation.status = 'Cancelled'
            reservation.save(update_fields=['status'])

            messages.success(
                request,
                'Reservation cancelled successfully.'
            )

    return redirect('manage_reservations')


# Issue approved reservation
@login_required
def issue_reserved_book(request, reservation_id):
    if not is_librarian(request.user):
        raise PermissionDenied

    if request.method == 'POST':
        with transaction.atomic():
            reservation = get_object_or_404(
                BookReservation.objects.select_for_update(),
                id=reservation_id,
                status='Approved'
            )

            already_issued = BookIssue.objects.filter(
                user=reservation.user,
                book=reservation.book,
                is_returned=False
            ).exists()

            if already_issued:
                messages.warning(
                    request,
                    'This member already has an active issue for this book.'
                )

            else:
                # Copy was already allocated during approval
                BookIssue.objects.create(
                    user=reservation.user,
                    book=reservation.book,
                    due_date=timezone.localdate() + timedelta(days=14)
                )

                reservation.status = 'Issued'
                reservation.save(update_fields=['status'])

                messages.success(
                    request,
                    'Reserved book issued successfully!'
                )

    return redirect('manage_reservations')
