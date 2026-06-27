from django.urls import path
from . import views

app_name = 'books'

urlpatterns = [
    # Book listing and details
    path('', views.book_list, name='book_list'),

    # Search must come before the catch-all category slug
    path('search/', views.book_search, name='book_search'),
    
    # Wishlist routes
    path('wishlist/', views.wishlist_detail, name='wishlist_detail'),
    path('wishlist/toggle/<int:book_id>/', views.wishlist_toggle, name='wishlist_toggle'),
    path('assistant/chat/', views.assistant_chat, name='assistant_chat'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    path('qa/', views.qa_view, name='qa'),
    path('faq/vote/<int:faq_id>/', views.faq_vote, name='faq_vote'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # New Sub-pages & Exporters
    path('blog/', views.blog_list, name='blog_list'),
    path('blog/<slug:slug>/', views.blog_detail, name='blog_detail'),
    path('authors/', views.authors_list, name='authors_list'),
    path('publishers/', views.publishers_list, name='publishers_list'),
    path('offers/', views.offers_list, name='offers_list'),
    path('privacy/', views.privacy_policy, name='privacy_policy'),
    path('terms/', views.terms_conditions, name='terms_conditions'),
    path('help/', views.help_center, name='help_center'),
    path('returns/', views.returns_policy, name='returns_policy'),
    path('shipping/', views.shipping_policy, name='shipping_policy'),
    path('export/books/', views.export_books_csv, name='export_books_csv'),
    path('export/orders/', views.export_orders_csv, name='export_orders_csv'),
    
    path('<slug:category_slug>/', views.book_list, name='book_list_by_category'),
    path('<int:id>/<slug:slug>/', views.book_detail, name='book_detail'),
]
