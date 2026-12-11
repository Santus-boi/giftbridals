
from django.shortcuts import render, get_object_or_404
from django.db.models import Q

from .models import Category, Product, Testimonial


def home(request):
    context = {
        "categories": Category.objects.all(),
        "featured": (
            Product.objects.filter(featured=True, in_stock=True)
            .select_related("category")
            .prefetch_related("images")[:8]
        ),
        "testimonials": Testimonial.objects.all()[:6],
    }
    return render(request, "shop/home.html", context)


def product_list(request, category_slug=None):
    products = (
        Product.objects.filter(in_stock=True)
        .select_related("category")
        .prefetch_related("images")
    )

    categories = Category.objects.all()
    selected_category = None

    if category_slug:
        selected_category = get_object_or_404(
            Category, slug=category_slug
        )
        products = products.filter(category=selected_category)

    search_query = request.GET.get("q", "").strip()

    if search_query:
        products = products.filter(
            Q(name__icontains=search_query)
            | Q(description__icontains=search_query)
            | Q(category__name__icontains=search_query)
        )

    context = {
        "categories": categories,
        "products": products,
        "selected_category": selected_category,
        "search_query": search_query,
    }

    return render(request, "shop/product_list.html", context)


def product_detail(request, slug):
    product = get_object_or_404(
        Product.objects.select_related("category").prefetch_related("images"),
        slug=slug,
        in_stock=True,
    )

    context = {
        "categories": Category.objects.all(),
        "product": product,
        "related_products": (
            Product.objects.filter(
                category=product.category,
                in_stock=True,
            )
            .exclude(pk=product.pk)
            .prefetch_related("images")[:4]
        ),
    }

    return render(request, "shop/product_detail.html", context)
