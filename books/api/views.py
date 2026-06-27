from rest_framework import viewsets, filters
from django.shortcuts import render
from books.models import Book, Category, Review
from .serializers import BookSerializer, CategorySerializer, ReviewSerializer


class BookViewSet(viewsets.ModelViewSet):
    """API endpoint that allows books to be viewed or edited."""
    queryset = Book.objects.all().order_by('-created_at')
    serializer_class = BookSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['title', 'author', 'description', 'tags']
    ordering_fields = ['price', 'rating', 'created_at']

    def get_queryset(self):
        queryset = self.queryset
        category_slug = self.request.query_params.get('category')
        if category_slug:
            queryset = queryset.filter(category__slug=category_slug)
        featured = self.request.query_params.get('featured')
        if featured in ['true', '1']:
            queryset = queryset.filter(featured=True)
        return queryset


class CategoryViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint that allows categories to be viewed in read-only mode."""
    queryset = Category.objects.all().order_by('name')
    serializer_class = CategorySerializer


class ReviewViewSet(viewsets.ModelViewSet):
    """API endpoint that allows reviews to be viewed or submitted."""
    queryset = Review.objects.all().order_by('-created_at')
    serializer_class = ReviewSerializer

    def get_queryset(self):
        book_id = self.request.query_params.get('book_id')
        if book_id:
            return self.queryset.filter(book_id=book_id)
        return self.queryset


def api_docs_view(request):
    """Render a premium developer API documentation board."""
    return render(request, "books/api_docs.html")
