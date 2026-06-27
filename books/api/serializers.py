from rest_framework import serializers
from books.models import Book, Category, Review


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description']


class ReviewSerializer(serializers.ModelSerializer):
    user_email = serializers.ReadOnlyField(source='user.email')

    class Meta:
        model = Review
        fields = ['id', 'book', 'user_email', 'rating', 'comment', 'created_at']


class BookSerializer(serializers.ModelSerializer):
    category_name = serializers.ReadOnlyField(source='category.name')
    reviews = ReviewSerializer(many=True, read_only=True)

    class Meta:
        model = Book
        fields = [
            'id', 'category', 'category_name', 'title', 'slug', 'subtitle', 
            'author', 'publisher', 'publication_date', 'isbn', 'language', 
            'edition', 'subcategory', 'description', 'price', 'discount', 
            'rating', 'reviews_count', 'pages', 'cover_image', 'stock', 
            'available', 'tags', 'format', 'featured', 'trending', 
            'best_seller', 'created_at', 'reviews'
        ]
