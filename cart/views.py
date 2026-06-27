from django.shortcuts import render, redirect, get_object_or_404
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.utils.translation import gettext_lazy as _

from books.models import Book
from .cart import Cart
from .forms import CartAddProductForm, CartUpdateProductForm


@require_POST
def cart_add(request, product_id):
    """Add a product to the cart or update its quantity."""
    cart = Cart(request)
    product = get_object_or_404(Book, id=product_id, available=True)
    form = CartAddProductForm(request.POST)
    
    if form.is_valid():
        cd = form.cleaned_data
        cart.add(
            product=product,
            quantity=cd['quantity'],
            override_quantity=cd['override']
        )
        messages.success(request, _('Product added to cart successfully.'))
    
    # Redirect to the previous page or cart detail
    return redirect('cart:cart_detail')


@require_POST
def cart_remove(request, product_id):
    """Remove a product from the cart."""
    cart = Cart(request)
    product = get_object_or_404(Book, id=product_id)
    cart.remove(product)
    messages.success(request, _('Product removed from cart.'))
    return redirect('cart:cart_detail')


def cart_detail(request):
    """Display the cart and its items."""
    cart = Cart(request)
    
    # Update quantities in cart
    for item in cart:
        item['update_quantity_form'] = CartUpdateProductForm(initial={
            'quantity': item['quantity'],
            'override': True
        })
    
    return render(request, 'cart/detail.html', {'cart': cart})


@require_POST
def cart_update(request, product_id):
    """Update the quantity of a product in the cart."""
    cart = Cart(request)
    product = get_object_or_404(Book, id=product_id, available=True)
    form = CartUpdateProductForm(request.POST)
    
    if form.is_valid():
        cd = form.cleaned_data
        cart.add(
            product=product,
            quantity=cd['quantity'],
            override_quantity=True
        )
        messages.success(request, _('Cart updated successfully.'))
    
    return redirect('cart:cart_detail')


def cart_clear(request):
    """Clear the cart."""
    cart = Cart(request)
    cart.clear()
    messages.success(request, _('Your cart has been cleared.'))
    return redirect('books:book_list')
