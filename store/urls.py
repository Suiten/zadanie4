from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    path('', views.book_list, name='book_list'),
    path('category/<int:category_id>/', views.book_list, name='book_list_by_category'),
    path('author/<str:author_name>/', views.book_list, name='book_list_by_author'),
    path('year/<int:year>/', views.book_list, name='book_list_by_year'),
    path('book/<int:book_id>/', views.book_detail, name='book_detail'),
    path('book/<int:book_id>/purchase/', views.purchase_book, name='purchase_book'),
    path('book/<int:book_id>/rent/', views.rent_book, name='rent_book'),
    path('register/', views.register, name='register'),
    path('profile/', views.user_profile, name='user_profile'),
    path('purchase_history/', views.purchase_history, name='purchase_history'),
    path('rental_history/', views.rental_history, name='rental_history'),
    path('admin/expiring_rentals/', views.admin_expiring_rentals, name='admin_expiring_rentals'),
    # TODO: Add URLs for user authentication (login, logout, register)
] 