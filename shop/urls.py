
from django.urls import path

from . import views

app_name = "shop"

urlpatterns = [
    path("", views.home, name="home"),
    path("collections/", views.product_list, name="product_list"),
    path(
        "collections/<slug:category_slug>/",
        views.product_list,
        name="category_products",
    ),
    path(
        "product/<slug:slug>/",
        views.product_detail,
        name="product_detail",
    ),
]
