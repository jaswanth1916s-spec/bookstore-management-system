from django.contrib import admin
from django.utils.translation import gettext_lazy as _
from django.utils.html import format_html
from .models import Category, Book


class CategoryAdmin(admin.ModelAdmin):
    """Admin for the Category model."""
    list_display = ('name', 'slug', 'created_at', 'updated_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    readonly_fields = ('created_at', 'updated_at')
    
    fieldsets = (
        (None, {
            'fields': ('name', 'slug', 'description')
        }),
        (_('Metadata'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


class BookAdmin(admin.ModelAdmin):
    """Admin for the Book model."""
    list_display = (
        'title', 'author', 'category', 'price', 
        'stock', 'available', 'created_at', 'book_cover'
    )
    list_filter = ('available', 'created_at', 'updated_at', 'category')
    search_fields = ('title', 'author', 'description')
    list_editable = ('price', 'stock', 'available')
    prepopulated_fields = {'slug': ('title',)}
    readonly_fields = ('created_at', 'updated_at', 'book_cover_preview')
    raw_id_fields = ('category',)
    date_hierarchy = 'created_at'
    
    fieldsets = (
        (None, {
            'fields': ('category', 'title', 'slug', 'author', 'description')
        }),
        (_('Pricing & Inventory'), {
            'fields': ('price', 'stock', 'available')
        }),
        (_('Images'), {
            'fields': ('cover_image', 'book_cover_preview')
        }),
        (_('Metadata'), {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def book_cover(self, obj):
        if obj.cover_image:
            return format_html(
                '<img src="{}" style="max-height: 50px;" />',
                obj.cover_image.url
            )
        return "-"
    book_cover.short_description = 'Cover'
    book_cover.allow_tags = True
    
    def book_cover_preview(self, obj):
        if obj.cover_image:
            return format_html(
                '<img src="{}" style="max-height: 200px;" />',
                obj.cover_image.url
            )
        return "No cover image"
    book_cover_preview.short_description = 'Cover Preview'
    book_cover_preview.allow_tags = True


# Register models
admin.site.register(Category, CategoryAdmin)
admin.site.register(Book, BookAdmin)
