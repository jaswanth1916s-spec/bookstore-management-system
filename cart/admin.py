from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from .models import Cart, CartItem


class CartItemInline(admin.TabularInline):
    """Inline for CartItems in the Cart admin."""
    model = CartItem
    raw_id_fields = ('book',)
    extra = 0
    readonly_fields = ('get_total_price',)
    
    def get_total_price(self, obj):
        return f"${obj.total_price:.2f}"
    get_total_price.short_description = 'Total Price'


class CartAdmin(admin.ModelAdmin):
    """Admin for the Cart model."""
    list_display = ('__str__', 'user', 'created_at', 'updated_at', 'total_items', 'total_price_display')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('user__email', 'user__first_name', 'user__last_name', 'session_key')
    readonly_fields = ('created_at', 'updated_at', 'total_items', 'total_price_display')
    inlines = [CartItemInline]
    
    fieldsets = (
        (None, {
            'fields': ('user', 'session_key')
        }),
        (_('Metadata'), {
            'fields': ('created_at', 'updated_at', 'total_items', 'total_price_display'),
            'classes': ('collapse',)
        }),
    )
    
    def total_price_display(self, obj):
        return f"${obj.total_price:.2f}"
    total_price_display.short_description = 'Total Price'


class CartItemAdmin(admin.ModelAdmin):
    """Admin for the CartItem model."""
    list_display = ('__str__', 'cart', 'book', 'quantity', 'price', 'total_price_display')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('cart__user__email', 'book__title', 'book__author')
    list_select_related = ('cart', 'book')
    raw_id_fields = ('cart', 'book')
    readonly_fields = ('created_at', 'updated_at', 'total_price_display')
    
    fieldsets = (
        (None, {
            'fields': ('cart', 'book', 'quantity', 'price')
        }),
        (_('Metadata'), {
            'fields': ('created_at', 'updated_at', 'total_price_display'),
            'classes': ('collapse',)
        }),
    )
    
    def total_price_display(self, obj):
        return f"${obj.total_price:.2f}"
    total_price_display.short_description = 'Total Price'


# Register models
admin.site.register(Cart, CartAdmin)
admin.site.register(CartItem, CartItemAdmin)
