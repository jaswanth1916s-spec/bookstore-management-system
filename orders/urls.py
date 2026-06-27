from django.urls import path

from . import views

app_name = "orders"

urlpatterns = [
    path("create/", views.order_create, name="order_create"),
    path("", views.order_list, name="order_list"),
    path("coupon/apply/", views.coupon_apply, name="coupon_apply"),
    path("payment/<int:order_id>/", views.order_payment, name="order_payment"),
    path("invoice/<int:order_id>/", views.order_invoice, name="order_invoice"),
    path("tracking/", views.order_tracking, name="order_tracking"),
]
