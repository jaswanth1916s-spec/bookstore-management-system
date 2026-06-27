from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from .models import Order, OrderItem


class OrderItemInline(admin.TabularInline):
    """Inline for OrderItems in the Order admin."""
    model = OrderItem
    raw_id_fields = ('book',)
    extra = 0
    readonly_fields = ('get_cost',)
    
    def get_cost(self, obj):
        return f"₹{obj.get_cost():.2f}"
    get_cost.short_description = 'Cost'


class OrderAdmin(admin.ModelAdmin):
    """Admin for the Order model."""
    list_display = (
        'id', 'user', 'first_name', 'last_name', 'email',
        'status', 'paid', 'created_at', 'total_amount_display'
    )
    list_filter = ('status', 'paid', 'created_at', 'updated_at')
    search_fields = (
        'first_name', 'last_name', 'email', 'address',
        'postal_code', 'city', 'payment_id'
    )
    list_editable = ('status', 'paid')
    readonly_fields = (
        'created_at', 'updated_at', 'total_amount_display',
        'user_info', 'shipping_address', 'payment_info'
    )
    inlines = [OrderItemInline]
    
    fieldsets = (
        (_('Customer Information'), {
            'fields': ('user', 'user_info', 'email', 'phone')
        }),
        (_('Shipping Information'), {
            'fields': (
                'first_name', 'last_name', 'shipping_address',
                'postal_code', 'city', 'country'
            )
        }),
        (_('Payment Information'), {
            'fields': ('payment_info', 'payment_id', 'status', 'paid')
        }),
        (_('Metadata'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def user_info(self, obj):
        if obj.user:
            return f"{obj.user.get_full_name()} ({obj.user.email})"
        return "Guest User"
    user_info.short_description = 'User'
    
    def shipping_address(self, obj):
        return format_html(
            '{}<br>{}<br>{}<br>{}',
            obj.address,
            f"{obj.city}, {obj.postal_code}",
            obj.country,
            f"Phone: {obj.phone}"
        )
    shipping_address.short_description = 'Shipping Address'
    shipping_address.allow_tags = True
    
    def payment_info(self, obj):
        if obj.payment_id:
            return f"Payment ID: {obj.payment_id}"
        return "No payment ID"
    payment_info.short_description = 'Payment Information'
    
    def total_amount_display(self, obj):
        return f"₹{obj.total_amount:.2f}"
    total_amount_display.short_description = 'Total Amount'


class OrderItemAdmin(admin.ModelAdmin):
    """Admin for the OrderItem model."""
    list_display = ('__str__', 'order', 'book', 'price', 'quantity', 'cost_display')
    list_filter = ()
    search_fields = ('order__id', 'book__title', 'book__author')
    list_select_related = ('order', 'book')
    raw_id_fields = ('order', 'book')
    readonly_fields = ('cost_display',)
    
    fieldsets = (
        (None, {
            'fields': ('order', 'book', 'price', 'quantity')
        }),
        (_('Metadata'), {
            'fields': ('cost_display',),
            'classes': ('collapse',)
        }),
    )
    
    def cost_display(self, obj):
        return f"₹{obj.get_cost():.2f}"
    cost_display.short_description = 'Cost'


# Register models
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem, OrderItemAdmin)
