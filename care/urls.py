from django.urls import path

from . import views

urlpatterns = [
    path("", views.home),
    path("health", views.health),
    path("login", views.login, name="login"),
    path("packages", views.packages, name="packages"),
    path("packages/buy", views.buy, name="buy"),
    path("orders", views.orders, name="orders"),
    path("orders/export", views.orders_export, name="orders_export"),
    path("orders/export.csv", views.orders_export_csv, name="orders_export_csv"),
    path("orders/<int:order_id>", views.order_detail, name="order_detail"),
    path("orders/<int:order_id>/refund/<int:item_id>", views.refund, name="refund"),
    path("sms", views.sms_inbox, name="sms"),
    path("onboarding/<int:step>", views.onboarding, name="onboarding"),
    path("api/test/orders", views.api_create_order),
    path("api/orders/<int:order_id>", views.api_order),
]
