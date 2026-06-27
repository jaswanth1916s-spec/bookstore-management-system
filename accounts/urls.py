from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.register, name="register"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("bookmark/add/<int:book_id>/", views.add_bookmark, name="add_bookmark"),
    path("bookmark/delete/<int:bookmark_id>/", views.delete_bookmark, name="delete_bookmark"),
]


