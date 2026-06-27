from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q, Sum, Count, F
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
import json
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.db.models.functions import TruncDate

from .models import Book, Category, Wishlist, FAQ, Review, BlogPost
from orders.models import Order, OrderItem
from cart.forms import CartAddProductForm


def book_list(request, category_slug=None):
    """View for listing all books with advanced filtering, search, and sorting."""
    categories = Category.objects.all()
    books = Book.objects.all()

    # GET filter parameters
    category_slugs = request.GET.getlist('category')
    author_filter = request.GET.get('author')
    publisher_filter = request.GET.get('publisher')
    language_filter = request.GET.get('language')
    rating_filter = request.GET.get('rating')
    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')
    in_stock_only = request.GET.get('in_stock')
    sort_by = request.GET.get('sort')
    query = request.GET.get('q', '').strip()

    category = None
    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        books = books.filter(category=category)
    elif category_slugs:
        books = books.filter(category__slug__in=category_slugs)

    if query:
        books = books.filter(
            Q(title__icontains=query) |
            Q(subtitle__icontains=query) |
            Q(author__icontains=query) |
            Q(description__icontains=query) |
            Q(tags__icontains=query)
        )

    if author_filter:
        books = books.filter(author=author_filter)
    if publisher_filter:
        books = books.filter(publisher=publisher_filter)
    if language_filter:
        books = books.filter(language=language_filter)
    if rating_filter:
        try:
            books = books.filter(rating__gte=float(rating_filter))
        except ValueError:
            pass
    if price_min:
        try:
            books = books.filter(price__gte=float(price_min))
        except ValueError:
            pass
    if price_max:
        try:
            books = books.filter(price__lte=float(price_max))
        except ValueError:
            pass
    if in_stock_only == '1':
        books = books.filter(stock__gt=0, available=True)

    # Sorting
    if sort_by == 'newest':
        books = books.order_by('-created_at')
    elif sort_by == 'oldest':
        books = books.order_by('created_at')
    elif sort_by == 'price_asc':
        books = books.order_by('price')
    elif sort_by == 'price_desc':
        books = books.order_by('-price')
    elif sort_by == 'rating':
        books = books.order_by('-rating')
    elif sort_by == 'popularity':
        books = books.order_by('-reviews_count')
    else:
        books = books.order_by('-created_at')

    # Pagination
    paginator = Paginator(books, 12)
    page = request.GET.get('page')
    try:
        books_page = paginator.page(page)
    except PageNotAnInteger:
        books_page = paginator.page(1)
    except EmptyPage:
        books_page = paginator.page(paginator.num_pages)

    wishlist_book_ids = []
    if request.user.is_authenticated:
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        wishlist_book_ids = list(wishlist.books.values_list('id', flat=True))

    # Extract distinct parameters for sidebar filters dynamically (max 15 for readability)
    distinct_authors = Book.objects.values_list('author', flat=True).distinct()[:15]
    distinct_publishers = Book.objects.values_list('publisher', flat=True).distinct()[:15]
    distinct_languages = Book.objects.values_list('language', flat=True).distinct()[:5]

    context = {
        'category': category,
        'categories': categories,
        'books': books_page,
        'page': page,
        'wishlist_book_ids': wishlist_book_ids,
        'distinct_authors': distinct_authors,
        'distinct_publishers': distinct_publishers,
        'distinct_languages': distinct_languages,
        
        # Parameter preservation
        'query': query,
        'category_slugs': category_slugs,
        'author_filter': author_filter,
        'publisher_filter': publisher_filter,
        'language_filter': language_filter,
        'rating_filter': rating_filter,
        'price_min': price_min,
        'price_max': price_max,
        'in_stock_only': in_stock_only,
        'sort_by': sort_by,
    }
    return render(request, 'books/book/list.html', context)


def book_search(request):
    """Search view redirects to book_list which processes filtering and search query."""
    return book_list(request)


def book_detail(request, id, slug):
    """View for displaying a single book's details, specs, and reviews."""
    book = get_object_or_404(Book, id=id, slug=slug, available=True)
    
    # Get related books
    related_books = Book.objects.filter(
        category=book.category,
        available=True
    ).exclude(id=book.id)[:4]
    
    # Fetch reviews
    reviews = book.reviews.all()
    
    wishlist_book_ids = []
    if request.user.is_authenticated:
        wishlist, _ = Wishlist.objects.get_or_create(user=request.user)
        wishlist_book_ids = list(wishlist.books.values_list('id', flat=True))
        
    context = {
        'book': book,
        'related_books': related_books,
        'reviews': reviews,
        'wishlist_book_ids': wishlist_book_ids,
    }
    return render(request, 'books/book/detail.html', context)


@login_required
def wishlist_detail(request):
    """View to display the user's wishlist."""
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    books = wishlist.books.all()
    cart_product_form = CartAddProductForm()
    
    return render(request, 'books/wishlist.html', {
        'wishlist': wishlist,
        'books': books,
        'cart_product_form': cart_product_form,
    })


@login_required
@require_POST
def wishlist_toggle(request, book_id):
    """View to toggle a book in the user's wishlist (AJAX or standard request)."""
    book = get_object_or_404(Book, id=book_id, available=True)
    wishlist, created = Wishlist.objects.get_or_create(user=request.user)
    
    if book in wishlist.books.all():
        wishlist.books.remove(book)
        added = False
        message = _(f'"{book.title}" removed from your wishlist.')
    else:
        wishlist.books.add(book)
        added = True
        message = _(f'"{book.title}" added to your wishlist.')
        
    # Check if request is AJAX
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'status': 'success',
            'added': added,
            'message': message,
            'count': wishlist.books.count()
        })
        
    messages.success(request, message)
    return redirect(request.META.get('HTTP_REFERER', 'books:book_list'))


def assistant_chat(request):
    """View to handle AI assistant chat requests with context-aware database lookups."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Method not allowed'}, status=405)
        
    try:
        data = json.loads(request.body)
        message = data.get('message', '').strip()
    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON data'}, status=400)
        
    if not message:
        return JsonResponse({'response': "I didn't catch that. Could you please say it again?"})
        
    # Maintain simple message history in session (limit to last 20 messages)
    history = request.session.get('assistant_history', [])
    history.append({'role': 'user', 'content': message})
    if len(history) > 20:
        history = history[-20:]
        
    response_text = ""
    query_clean = message.lower().strip()
    
    # 1. Greetings
    if any(greet in query_clean for greet in ['hi', 'hello', 'hey', 'greetings', 'sup', 'yo']):
        response_text = "Greetings! I'm your interactive Bookstore assistant. I can suggest books, lookup prices, check inventory, list categories, or inspect your shopping cart. How can I help you today?"
        
    # 2. Cart Inspection
    elif 'cart' in query_clean or 'basket' in query_clean:
        from cart.cart import Cart
        cart = Cart(request)
        if len(cart) > 0:
            items_str = []
            for item in cart:
                items_str.append(f"• **{item['product'].title}** (Qty: {item['quantity']}) - ₹{item['price']}")
            response_text = f"You currently have {len(cart)} item(s) in your cart:\n\n" + "\n".join(items_str) + f"\n\nTotal Price: **₹{cart.get_total_price()}**.\n[Go to Cart Detail](/cart/)"
        else:
            response_text = "Your shopping cart is empty right now! Browse our catalog to add books."
            
    # 3. Recommendations by Category or generic
    elif 'recommend' in query_clean or 'suggest' in query_clean:
        matched_cat = None
        for cat in Category.objects.all():
            if cat.name.lower() in query_clean:
                matched_cat = cat
                break
                
        if matched_cat:
            books = Book.objects.filter(category=matched_cat, available=True).order_by('-rating')[:3]
            if books.exists():
                books_str = [f"• [{b.title}]({b.get_absolute_url()}) by {b.author} - **₹{b.price}** ({b.rating}★)" for b in books]
                response_text = f"Here are top recommendations in **{matched_cat.name}**:\n\n" + "\n".join(books_str)
            else:
                response_text = f"We don't have any in-stock books in {matched_cat.name} right now."
        else:
            # Generic recommendations (featured / best seller)
            books = Book.objects.filter(best_seller=True, available=True)[:3]
            books_str = [f"• [{b.title}]({b.get_absolute_url()}) by {b.author} - **₹{b.price}**" for b in books]
            response_text = "Here are some of our **Best Sellers** that you might enjoy:\n\n" + "\n".join(books_str) + "\n\nTry asking for a specific category like 'Recommend a Web Development book'!"
            
    # 4. Best Sellers / Trending
    elif 'best seller' in query_clean or 'trending' in query_clean or 'popular' in query_clean:
        books = Book.objects.filter(best_seller=True, available=True)[:4]
        books_str = [f"• [{b.title}]({b.get_absolute_url()}) by {b.author} (₹{b.price})" for b in books]
        response_text = "Here are current **Best Sellers & Trending** titles:\n\n" + "\n".join(books_str)
        
    # 5. Price Enquiries
    elif 'price' in query_clean or 'how much' in query_clean or 'cost' in query_clean:
        found_book = None
        for b in Book.objects.all():
            if b.title.lower() in query_clean:
                found_book = b
                break
        if found_book:
            response_text = f"The price of **{found_book.title}** is **₹{found_book.price}**."
            if found_book.discount > 0:
                disc_price = found_book.price * (1 - found_book.discount / 100)
                response_text += f" It currently has a **{found_book.discount}% discount**, making it just **₹{disc_price:.2f}**!"
            else:
                response_text += " There is no active discount on this title right now."
            response_text += f"\n[View Book Page]({found_book.get_absolute_url()})"
        else:
            response_text = "Which book title would you like to check the price of? (e.g., 'price of Clean Code')"
            
    # 6. Stock & Inventory Check
    elif 'stock' in query_clean or 'inventory' in query_clean or 'copies' in query_clean:
        found_book = None
        for b in Book.objects.all():
            if b.title.lower() in query_clean:
                found_book = b
                break
        if found_book:
            if found_book.in_stock:
                response_text = f"Yes! **{found_book.title}** is in stock. We have **{found_book.stock}** copy/copies ready to ship."
            else:
                response_text = f"Sorry, **{found_book.title}** is currently out of stock. You can wishlist it to get notified of restocks."
        else:
            response_text = "Which book would you like to check inventory for? (e.g., 'is Clean Code in stock?')"
            
    # 7. Category List
    elif 'categories' in query_clean or 'genres' in query_clean or 'category list' in query_clean:
        cats = [f"• {c.name}" for c in Category.objects.all()[:12]]
        response_text = "We offer books across 37 categories, including:\n\n" + "\n".join(cats) + "\n\nAnd much more! Check the category panel on our store page to explore."
        
    # 8. Help / Commands list
    elif 'help' in query_clean or 'what can you do' in query_clean:
        response_text = "I can assist you with:\n\n" \
                        "1. **Searching Books**: 'Find Pythonic Thinking'\n" \
                        "2. **Recommendations**: 'Recommend a Science book' or 'Best sellers'\n" \
                        "3. **Prices**: 'How much is Steve Jobs Biography?'\n" \
                        "4. **Inventory**: 'Is Clean Code in stock?'\n" \
                        "5. **Cart**: 'Check my cart'\n" \
                        "6. **Categories**: 'Show categories'\n\n" \
                        "Just type your question below!"
                        
    # 9. Search books
    elif 'find' in query_clean or 'search' in query_clean or 'lookup' in query_clean:
        search_term = query_clean.replace('find', '').replace('search', '').replace('lookup', '').replace('for', '').strip()
        if search_term:
            books = Book.objects.filter(
                Q(title__icontains=search_term) |
                Q(author__icontains=search_term) |
                Q(tags__icontains=search_term)
            )[:3]
            if books.exists():
                books_str = [f"• [{b.title}]({b.get_absolute_url()}) by {b.author} (₹{b.price})" for b in books]
                response_text = f"I found the following matches for '{search_term}':\n\n" + "\n".join(books_str)
            else:
                response_text = f"I couldn't find any books matching '{search_term}'."
        else:
            response_text = "What would you like to search for? (e.g. 'find programming')"
            
    # 10. Fallback search by title
    else:
        # Fallback - check if there's a book title matching
        found_book = None
        for b in Book.objects.all():
            if b.title.lower() in query_clean:
                found_book = b
                break
        if found_book:
            response_text = f"Are you asking about **{found_book.title}** by {found_book.author}? It costs **₹{found_book.price}** and is " \
                            f"{'in stock' if found_book.in_stock else 'out of stock'}. [View details]({found_book.get_absolute_url()})"
        else:
            response_text = "I'm not sure how to help with that. Could you please rephrase, or type 'help' to see available commands?"

    history.append({'role': 'assistant', 'content': response_text})
    request.session['assistant_history'] = history
    
    return JsonResponse({'response': response_text})


def about_view(request):
    """View to display the bookstore about/story page."""
    return render(request, 'about.html')


def contact_view(request):
    """View to display and handle the contact form submission."""
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        subject = request.POST.get('subject', '').strip()
        message = request.POST.get('message', '').strip()
        
        if name and email and subject and message:
            from accounts.models import ContactMessage
            ContactMessage.objects.create(
                name=name,
                email=email,
                subject=subject,
                message=message
            )
            messages.success(request, _("Your message has been sent successfully. We will get back to you shortly!"))
            return redirect('books:contact')
        else:
            messages.error(request, _("Please fill in all fields before submitting."))
            
    return render(request, 'contact.html')


def qa_view(request):
    """View to display all FAQs with accordion layout and helpful votes."""
    faqs = FAQ.objects.all()
    
    # Filter by category if requested
    cat_filter = request.GET.get('cat')
    if cat_filter in ['general', 'orders', 'shipping', 'returns', 'payment']:
        faqs = faqs.filter(category=cat_filter)
        
    query = request.GET.get('q', '').strip()
    if query:
        faqs = faqs.filter(Q(question__icontains=query) | Q(answer__icontains=query))
        
    return render(request, 'books/qa.html', {'faqs': faqs, 'cat_filter': cat_filter, 'query': query})


def faq_vote(request, faq_id):
    """View to increment helpful vote on an FAQ via AJAX."""
    faq = get_object_or_404(FAQ, id=faq_id)
    faq.helpful_votes += 1
    faq.save()
    return JsonResponse({'status': 'success', 'votes': faq.helpful_votes})


@user_passes_test(lambda u: u.is_staff)
def admin_dashboard(request):
    """Staff analytical dashboard displaying revenue, inventory warnings, and Chart.js statistics."""
    total_books = Book.objects.count()
    low_stock_books = Book.objects.filter(stock__lt=10).order_by('stock')
    low_stock_count = low_stock_books.count()
    
    total_orders = Order.objects.count()
    
    # Revenue aggregation (OrderItem price * quantity - Order discount_amount)
    total_revenue_items = OrderItem.objects.exclude(order__status='cancelled').aggregate(
        total=Sum(F('price') * F('quantity'))
    )['total'] or 0.00
    
    total_discounts = Order.objects.exclude(status='cancelled').aggregate(
        total=Sum('discount_amount')
    )['total'] or 0.00
    
    total_revenue = max(float(total_revenue_items) - float(total_discounts), 0.00)
    
    # Orders by status
    status_counts = Order.objects.values('status').annotate(count=Count('id'))
    status_dict = {item['status']: item['count'] for item in status_counts}
    
    # Category distributions
    category_counts = Book.objects.values('category__name').annotate(count=Count('id')).order_by('-count')
    category_names = [item['category__name'] for item in category_counts]
    category_books = [item['count'] for item in category_counts]
    
    # Sales over time (last 7 days)
    sales_over_time = OrderItem.objects.exclude(order__status='cancelled')\
        .annotate(date=TruncDate('order__created_at'))\
        .values('date')\
        .annotate(total=Sum(F('price') * F('quantity')))\
        .order_by('date')[:7]
        
    sales_dates = [item['date'].strftime('%Y-%m-%d') for item in sales_over_time if item['date']]
    sales_amounts = [float(item['total'] or 0) for item in sales_over_time]
    
    context = {
        'total_books': total_books,
        'low_stock_count': low_stock_count,
        'low_stock_books': low_stock_books[:10],
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'status_dict': status_dict,
        
        # Chart.js parameters
        'category_names_json': json.dumps(category_names[:10]),
        'category_books_json': json.dumps(category_books[:10]),
        'sales_dates_json': json.dumps(sales_dates),
        'sales_amounts_json': json.dumps(sales_amounts),
    }
    return render(request, 'books/admin_dashboard.html', context)


def blog_list(request):
    """View to list all blog posts."""
    posts = BlogPost.objects.all().order_by('-published_date')
    return render(request, 'blog/list.html', {'posts': posts})


def blog_detail(request, slug):
    """View to show details of a blog post."""
    post = get_object_or_404(BlogPost, slug=slug)
    recent_posts = BlogPost.objects.exclude(id=post.id).order_by('-published_date')[:3]
    return render(request, 'blog/detail.html', {'post': post, 'recent_posts': recent_posts})


def authors_list(request):
    """View to list all unique authors in the store."""
    authors = Book.objects.values_list('author', flat=True).distinct().order_by('author')
    return render(request, 'books/authors.html', {'authors': authors})


def publishers_list(request):
    """View to list all unique publishers."""
    publishers = Book.objects.values_list('publisher', flat=True).distinct().order_by('publisher')
    publishers = [p for p in publishers if p]
    return render(request, 'books/publishers.html', {'publishers': publishers})


def offers_list(request):
    """View to list discounted books."""
    books = Book.objects.filter(discount__gt=0, available=True).order_by('-discount')
    return render(request, 'books/offers.html', {'books': books})


def privacy_policy(request):
    return render(request, 'privacy.html')


def terms_conditions(request):
    return render(request, 'terms.html')


def help_center(request):
    return render(request, 'help.html')


def returns_policy(request):
    return render(request, 'returns.html')


def shipping_policy(request):
    return render(request, 'shipping.html')


@user_passes_test(lambda u: u.is_staff)
def export_books_csv(request):
    """Export the current bookstore catalog as a CSV report."""
    import csv
    from django.http import HttpResponse
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="bookstore_catalog.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['ID', 'Title', 'Author', 'Publisher', 'Category', 'Price', 'Discount %', 'Rating', 'Stock', 'Format'])
    
    books = Book.objects.all().select_related('category')
    for b in books:
        writer.writerow([b.id, b.title, b.author, b.publisher, b.category.name, b.price, b.discount, b.rating, b.stock, b.format])
        
    return response


@user_passes_test(lambda u: u.is_staff)
def export_orders_csv(request):
    """Export the list of orders as a CSV report."""
    import csv
    from django.http import HttpResponse
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="bookstore_orders.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Order ID', 'Date Placed', 'Customer Name', 'Customer Email', 'Billing Address', 'Discount Amt', 'Total Cost', 'Payment ID', 'Status'])
    
    orders = Order.objects.all().order_by('-created_at')
    for o in orders:
        writer.writerow([o.id, o.created_at.strftime('%Y-%m-%d %H:%M'), f"{o.first_name} {o.last_name}", o.email, f"{o.address}, {o.city}", o.discount_amount, o.get_total_cost(), o.payment_id, o.status])
        
    return response
