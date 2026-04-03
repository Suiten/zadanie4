from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth import login
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Count
import datetime

from .models import Book, Category, Rental, Purchase
from .forms import CustomUserCreationForm, RentalForm


def book_list(request, category_id=None, author_name=None, year=None):
    """Display a list of books, optionally filtered and sorted."""
    books = Book.objects.filter(Q(stock_quantity__gt=0) | Q(is_available_for_rent=True))
    categories = Category.objects.annotate(num_books=Count('book')).filter(num_books__gt=0)
    authors = Book.objects.values_list('author', flat=True).distinct().order_by('author')
    years = Book.objects.values_list('publication_year', flat=True).distinct().order_by('-publication_year')

    current_category = None
    current_author = None
    current_year = None

    if category_id:
        category = get_object_or_404(Category, id=category_id)
        books = books.filter(category=category)
        current_category = category
    if author_name:
        books = books.filter(author=author_name)
        current_author = author_name
    if year:
        books = books.filter(publication_year=year)
        current_year = year

    sort_by = request.GET.get('sort', 'title')
    if sort_by not in ['title', 'author', 'publication_year', 'category']:
        sort_by = 'title'
    books = books.order_by(sort_by)

    context = {
        'books': books,
        'categories': categories,
        'authors': authors,
        'years': years,
        'current_category': current_category,
        'current_author': current_author,
        'current_year': current_year,
        'sort_by': sort_by,
        'page_title': "Каталог книг"
    }
    return render(request, 'store/book_list.html', context)


def book_detail(request, book_id):
    """Display details for a single book and rental form."""
    book = get_object_or_404(Book, id=book_id)
    rental_form = RentalForm()
    context = {
        'book': book,
        'rental_form': rental_form,
        'page_title': book.title
    }
    return render(request, 'store/book_detail.html', context)

@login_required
def purchase_book(request, book_id):
    """Handle book purchase logic."""
    book = get_object_or_404(Book, id=book_id)
    if request.method == 'POST':
        if book.is_available_for_purchase and book.stock_quantity > 0:
            Purchase.objects.create(user=request.user, book=book)
            book.stock_quantity -= 1
            book.save()
            messages.success(request, f"Книга '{book.title}' успешно куплена!")
            return redirect('store:purchase_history')
        else:
            messages.error(request, "Эту книгу нельзя купить или ее нет в наличии.")
            return redirect('store:book_detail', book_id=book.id)
    return redirect('store:book_detail', book_id=book.id) # Should not happen with GET

@login_required
def rent_book(request, book_id):
    """Handle book rental logic."""
    book = get_object_or_404(Book, id=book_id)
    if request.method == 'POST':
        form = RentalForm(request.POST)
        if form.is_valid():
            if book.is_available_for_rent and book.stock_quantity > 0:
                rental_period_days = int(form.cleaned_data['rental_period_days'])
                Rental.objects.create(
                    user=request.user,
                    book=book,
                    rental_period_days=rental_period_days
                )
                # For simplicity, we assume one rental copy reduces stock for others
                # A more complex system might have separate rental/purchase stock
                book.stock_quantity -=1 
                book.save()
                messages.success(request, f"Книга '{book.title}' успешно арендована на {dict(Rental.RENTAL_PERIOD_CHOICES)[rental_period_days]}.")
                return redirect('store:rental_history')
            else:
                messages.error(request, "Эту книгу нельзя арендовать или ее нет в наличии.")
        else:
            messages.error(request, "Пожалуйста, выберите срок аренды.")
        return redirect('store:book_detail', book_id=book.id)
    return redirect('store:book_detail', book_id=book.id) # Should not happen with GET

def register(request):
    """Handle user registration."""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Регистрация прошла успешно! Добро пожаловать!")
            return redirect('store:book_list')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{form.fields[field].label if field != '__all__' else 'Ошибка'}: {error}")
    else:
        form = CustomUserCreationForm()
    return render(request, 'registration/register.html', {'form': form, 'page_title': "Регистрация"})

@login_required
def user_profile(request):
    """Display user profile with their active rentals and recent purchases."""
    active_rentals = Rental.objects.filter(user=request.user, is_active=True).order_by('-due_date')
    recent_purchases = Purchase.objects.filter(user=request.user).order_by('-purchase_date')[:10]
    context = {
        'active_rentals': active_rentals,
        'recent_purchases': recent_purchases,
        'page_title': "Мой профиль"
    }
    return render(request, 'store/user_profile.html', context)

@login_required
def purchase_history(request):
    """Display user's full purchase history."""
    purchases = Purchase.objects.filter(user=request.user).order_by('-purchase_date')
    context = {
        'purchases': purchases,
        'page_title': "История покупок"
    }
    return render(request, 'store/purchase_history.html', context)

@login_required
def rental_history(request):
    """Display user's full rental history."""
    rentals = Rental.objects.filter(user=request.user).order_by('-rental_date')
    context = {
        'rentals': rentals,
        'page_title': "История аренды"
    }
    return render(request, 'store/rental_history.html', context)


def is_admin(user):
    return user.is_authenticated and user.is_staff # or user.is_superuser

@user_passes_test(is_admin)
def admin_expiring_rentals(request):
    """Admin view to see rentals expiring soon or overdue."""
    today = timezone.now().date()
    seven_days_from_now = today + datetime.timedelta(days=7)
    
    expiring_soon = Rental.objects.filter(
        is_active=True,
        due_date__date__gt=today,
        due_date__date__lte=seven_days_from_now
    ).order_by('due_date')
    
    overdue = Rental.objects.filter(
        is_active=True,
        due_date__date__lt=today
    ).order_by('due_date')

    # Simple deactivation of overdue rentals - in a real app, this would be a cron job or Celery task
    # for rental in overdue:
    #     if rental.is_active:
    #         rental.is_active = False
    #         rental.save()
    #         # Here you might trigger a notification to the user
    #         messages.info(request, f"Аренда книги '{rental.book.title}' для {rental.user.username} помечена как просроченная.")
            
    context = {
        'expiring_soon': expiring_soon,
        'overdue': overdue,
        'page_title': "Истекающие и просроченные аренды"
    }
    return render(request, 'store/admin_expiring_rentals.html', context)
