from django.urls import path

from . import views

app_name = "products"

urlpatterns = [
    path("", views.home, name="home"),
    path("shop/", views.product_list, name="list"),
    path("shop/<slug:slug>/", views.product_detail, name="detail"),
    path("wishlist/", views.wishlist, name="wishlist"),
    path("wishlist/toggle/<int:product_id>/", views.toggle_wishlist, name="toggle_wishlist"),
    path("newsletter/", views.newsletter, name="newsletter"),
    path("contact/", views.contact, name="contact"),
    path("faq/", views.faq, name="faq"),
    path("dashboard/admin/", views.admin_dashboard, name="admin_dashboard"),
    path("api/products/", views.ProductListApi.as_view(), name="api_products"),
]
