from django.contrib import messages
from django.shortcuts import redirect, render, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST

from .forms import CustomUserCreationForm
from .models import UserBookmark
from books.models import Wishlist, Book
from orders.models import Order


def register(request):
    """Simple signup flow for the CustomUser model."""
    if request.method == "POST":
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, "Account created! Please log in.")
            return redirect(reverse("login"))
    else:
        form = CustomUserCreationForm()

    return render(request, "accounts/register.html", {"form": form})


@login_required
def dashboard(request):
    """User profile dashboard displaying order history, bookmarks, and wishlist summaries."""
    user = request.user
    profile = getattr(user, 'profile', None)
    
    # Retrieve user orders (linked by email or user)
    orders = Order.objects.filter(email=user.email).order_by('-created_at')
    
    # Retrieve bookmarks
    bookmarks = user.bookmarks.all().select_related('book')
    
    # Retrieve wishlist
    wishlist, _ = Wishlist.objects.get_or_create(user=user)
    wishlist_books = wishlist.books.all()
    
    if request.method == 'POST':
        # Profile updates
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        phone = request.POST.get('phone', '').strip()
        
        user.first_name = first_name
        user.last_name = last_name
        user.save()
        
        if profile:
            profile.phone_number = phone
            profile.save()
            
        messages.success(request, "Profile updated successfully.")
        return redirect('accounts:dashboard')
        
    context = {
        'orders': orders,
        'bookmarks': bookmarks,
        'wishlist_books': wishlist_books,
        'profile': profile,
    }
    return render(request, 'accounts/dashboard.html', context)


@login_required
@require_POST
def add_bookmark(request, book_id):
    """Save or update a reading bookmark page count and notes."""
    book = get_object_or_404(Book, id=book_id)
    page_number = request.POST.get('page_number')
    notes = request.POST.get('notes', '').strip()
    
    bookmark, created = UserBookmark.objects.get_or_create(user=request.user, book=book)
    if page_number:
        try:
            bookmark.page_number = int(page_number)
        except ValueError:
            pass
    bookmark.notes = notes
    bookmark.save()
    
    messages.success(request, f"Bookmark saved for '{book.title}' at page {page_number}.")
    return redirect(request.META.get('HTTP_REFERER', 'books:book_list'))


@login_required
def delete_bookmark(request, bookmark_id):
    """Remove a reading bookmark."""
    bookmark = get_object_or_404(UserBookmark, id=bookmark_id, user=request.user)
    book_title = bookmark.book.title
    bookmark.delete()
    messages.success(request, f"Bookmark for '{book_title}' deleted.")
    return redirect('accounts:dashboard')
