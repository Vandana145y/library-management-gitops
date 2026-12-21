
from django.urls import path
from . import views

urlpatterns = [

    # Book issue and return
    path('issue-book/', views.issue_book, name='issue_book'),
    path('return-book/<int:issue_id>/', views.return_book, name='return_book'),

    # Fine payment
    path('pay-fine/<int:issue_id>/', views.pay_fine, name='pay_fine'),

    # Book reservations
    path('reserve-book/<int:book_id>/', views.reserve_book, name='reserve_book'),
    path('my-reservations/', views.my_reservations, name='my_reservations'),

    # Librarian reservation management
    path('manage-reservations/', views.manage_reservations, name='manage_reservations'),
    path('approve-reservation/<int:reservation_id>/', views.approve_reservation, name='approve_reservation'),
    path('cancel-reservation/<int:reservation_id>/', views.cancel_reservation, name='cancel_reservation'),

    # Issue approved reservation
    path('issue-reserved-book/<int:reservation_id>/', views.issue_reserved_book, name='issue_reserved_book'),

]
