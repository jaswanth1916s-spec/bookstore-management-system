from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.shortcuts import render, redirect, get_object_or_404
from django.utils.translation import gettext_lazy as _
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.utils import timezone
from decimal import Decimal
import json

from .models import Order, OrderItem, Coupon
from .forms import OrderCreateForm
from cart.cart import Cart


@login_required
def order_list(request):
    """Simple 'My Orders' page for the logged-in user."""
    orders = Order.objects.filter(email=request.user.email).order_by("-created_at")
    return render(request, "orders/order_list.html", {"orders": orders})


def order_create(request):
    """
    Create an order from the current session cart.
    Applies discount coupons if active in the session.
    """
    cart = Cart(request)
    if len(cart) == 0:
        messages.info(request, _("Your cart is empty."))
        return redirect("books:book_list")

    if request.method == "POST":
        form = OrderCreateForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                # Validate stock just before creating the order.
                for item in cart:
                    book = item["product"]
                    qty = int(item["quantity"])
                    if not book.available or book.stock < qty:
                        messages.error(
                            request,
                            _(
                                "Not enough stock for %(title)s. Please update your cart."
                            )
                            % {"title": book.title},
                        )
                        return redirect("cart:cart_detail")

                order = form.save(commit=False)
                if request.user.is_authenticated:
                    order.user = request.user
                
                # Apply Coupon details if present in session
                coupon_id = request.session.get('coupon_id')
                if coupon_id:
                    try:
                        coupon = Coupon.objects.get(id=coupon_id)
                        order.coupon = coupon
                        cart_total = cart.get_total_price()
                        order.discount_amount = (cart_total * coupon.discount_percent) / Decimal('100.00')
                    except Coupon.DoesNotExist:
                        pass
                
                order.save()

                # Create order items and decrement inventory.
                for item in cart:
                    book = item["product"]
                    qty = int(item["quantity"])
                    OrderItem.objects.create(
                        order=order,
                        book=book,
                        price=item["price"],
                        quantity=qty,
                    )
                    book.stock = max(0, book.stock - qty)
                    if book.stock == 0:
                        book.available = False
                    book.save(update_fields=["stock", "available"])

            # Delete the coupon session after use
            if 'coupon_id' in request.session:
                del request.session['coupon_id']
                
            return redirect('orders:order_payment', order_id=order.id)
    else:
        initial = {}
        if request.user.is_authenticated:
            initial = {
                "first_name": request.user.first_name,
                "last_name": request.user.last_name,
                "email": request.user.email,
                "phone": getattr(request.user.profile, "phone_number", "") if hasattr(request.user, "profile") else "",
            }
        form = OrderCreateForm(initial=initial)

    # Fetch applied coupon details
    coupon_id = request.session.get('coupon_id')
    coupon = None
    discount = Decimal('0.00')
    if coupon_id:
        try:
            coupon = Coupon.objects.get(id=coupon_id)
            discount = (cart.get_total_price() * coupon.discount_percent) / Decimal('100.00')
        except Coupon.DoesNotExist:
            pass

    return render(request, "orders/order_create.html", {
        "cart": cart,
        "form": form,
        "coupon": coupon,
        "discount": discount,
        "total": max(cart.get_total_price() - discount, Decimal('0.00'))
    })


@require_POST
def coupon_apply(request):
    """AJAX endpoint to apply a coupon code and store it in session."""
    try:
        data = json.loads(request.body)
        code = data.get('code', '').strip().upper()
    except json.JSONDecodeError:
        return JsonResponse({'status': 'error', 'message': 'Invalid data'}, status=400)

    now = timezone.now()
    try:
        coupon = Coupon.objects.get(code__iexact=code, active=True, valid_from__lte=now, valid_to__gte=now)
        request.session['coupon_id'] = coupon.id
        return JsonResponse({
            'status': 'success',
            'code': coupon.code,
            'discount_percent': float(coupon.discount_percent),
            'message': f"Coupon '{coupon.code}' applied successfully!"
        })
    except Coupon.DoesNotExist:
        if 'coupon_id' in request.session:
            del request.session['coupon_id']
        return JsonResponse({'status': 'error', 'message': 'Invalid or expired coupon code'})


def order_payment(request, order_id):
    """Simulated payment gateway screen to process order transaction."""
    order = get_object_or_404(Order, id=order_id)
    
    if request.method == 'POST':
        payment_method = request.POST.get('payment_method', 'Stripe')
        payment_id = f"pay_{payment_method.lower()}_{order_id}_{int(timezone.now().timestamp())}"
        
        with transaction.atomic():
            order.status = 'processing'
            order.payment_id = payment_id
            order.save()
            
        # Success! Clear cart
        cart = Cart(request)
        cart.clear()
        
        messages.success(request, f"Simulated payment authorized successfully via {payment_method}!")
        return render(request, "orders/order_created.html", {"order": order})
        
    return render(request, "orders/order_payment.html", {"order": order})


def order_invoice(request, order_id):
    """Printable invoice details."""
    order = get_object_or_404(Order, id=order_id)
    
    # Authorize invoice viewing
    if not request.user.is_staff and order.email != request.user.email:
        messages.error(request, "You are not authorized to view this invoice.")
        return redirect('books:book_list')
        
    return render(request, "orders/order_invoice.html", {"order": order})


def order_tracking(request):
    """View to track order shipment status using Order ID and email validation."""
    order = None
    error_message = None
    
    if request.method == 'POST':
        order_id = request.POST.get('order_id', '').strip()
        email = request.POST.get('email', '').strip()
        
        if order_id and email:
            try:
                order = Order.objects.get(id=int(order_id), email__iexact=email)
            except (ValueError, Order.DoesNotExist):
                error_message = _("No order found with the provided ID and email address.")
        else:
            error_message = _("Please fill in both fields.")
            
    return render(request, "orders/tracking.html", {
        "order": order,
        "error_message": error_message
    })
