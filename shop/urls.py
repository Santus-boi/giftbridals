
from django.urls import path
from . import views

app_name = "shop"

urlpatterns = [
    # Homepage
    path("", views.home, name="home"),

    # Product collections
    path("collections/", views.product_list, name="product_list"),
    path(
        "collections/<slug:category_slug>/",
        views.product_list,
        name="category_products",
    ),

    # Product details
    path(
        "product/<slug:slug>/",
        views.product_detail,
        name="product_detail",
    ),

    # Shopping cart
    path("cart/", views.cart, name="cart"),
    path(
        "cart/add/<int:product_id>/",
        views.add_to_cart,
        name="add_to_cart",
    ),
    path(
        "cart/update/<int:product_id>/",
        views.update_cart,
        name="update_cart",
    ),
    path(
        "cart/remove/<int:product_id>/",
        views.remove_from_cart,
        name="remove_from_cart",
    ),

    # Checkout
    path("checkout/", views.checkout, name="checkout"),

    # Wishlist
    path("wishlist/", views.wishlist, name="wishlist"),
    path(
        "wishlist/toggle/<int:product_id>/",
        views.toggle_wishlist,
        name="toggle_wishlist",
    ),
]
