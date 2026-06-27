from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'books', views.BookViewSet, basename='api_book')
router.register(r'categories', views.CategoryViewSet, basename='api_category')
router.register(r'reviews', views.ReviewViewSet, basename='api_review')

urlpatterns = [
    path('docs/', views.api_docs_view, name='api_docs'),
    path('', include(router.urls)),
]
