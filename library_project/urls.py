
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

from . import views


urlpatterns = [
    path('admin/', admin.site.urls),

    # Login and logout
    path('accounts/', include('django.contrib.auth.urls')),

    # Registration
    path('register/', views.register, name='register'),

    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Circulation
    path('circulation/', include('circulation.urls')),

    # Book management
    path('add-book/', views.add_book, name='add_book'),
    path('edit-book/<int:book_id>/', views.edit_book, name='edit_book'),
    path('delete-book/<int:book_id>/', views.delete_book, name='delete_book'),

    # Reports and inventory
    path('reports/', views.reports, name='reports'),
    path('inventory/', views.inventory, name='inventory'),
]


if settings.DEBUG:
    urlpatterns += static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )


handler403 = 'library_project.views.custom_403'
handler404 = 'library_project.views.custom_404'
handler500 = 'library_project.views.custom_500'
