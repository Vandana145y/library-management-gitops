
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.contrib.auth import get_user_model

User = get_user_model()


def is_librarian(user):
    return (
        user.is_authenticated
        and (
            user.is_superuser
            or user.is_staff
            or getattr(user, 'librarian', False)
        )
    )


@login_required
def member_list(request):

    if not is_librarian(request.user):
        raise PermissionDenied

    search_query = request.GET.get('search', '')

    members = User.objects.filter(
        librarian=False,
        is_staff=False,
        is_superuser=False
    ).order_by('-registered_date')

    if search_query:
        members = members.filter(
            username__icontains=search_query
        )

    return render(request, 'accounts/member_list.html', {
        'members': members,
        'search_query': search_query,
    })


@login_required
def member_detail(request, member_id):

    if not is_librarian(request.user):
        raise PermissionDenied

    member = get_object_or_404(
        User,
        id=member_id,
        librarian=False,
        is_staff=False,
        is_superuser=False
    )

    return render(request, 'accounts/member_detail.html', {
        'member': member,
    })
