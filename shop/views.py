
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.contrib import messages
from django.views.decorators.http import require_POST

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


def add_to_cart(request, product_id):
    if request.method != "POST":
        return redirect("shop:product_list")

    product = get_object_or_404(
        Product, pk=product_id, in_stock=True
    )

    cart = request.session.get("cart", {})
    product_id = str(product.id)

    quantity = int(request.POST.get("quantity", 1))
    quantity = max(1, min(quantity, 99))

    cart[product_id] = cart.get(product_id, 0) + quantity
    cart[product_id] = min(cart[product_id], 99)

    request.session["cart"] = cart
    request.session.modified = True

    messages.success(request, f"{product.name} added to your cart.")

    return redirect(request.POST.get("next") or "shop:cart")


def remove_from_cart(request, product_id):
    if request.method != "POST":
        return redirect("shop:cart")

    cart = request.session.get("cart", {})
    cart.pop(str(product_id), None)

    request.session["cart"] = cart
    request.session.modified = True

    messages.success(request, "Product removed from your cart.")

    return redirect("shop:cart")


def update_cart(request, product_id):
    if request.method != "POST":
        return redirect("shop:cart")

    cart = request.session.get("cart", {})
    product_id = str(product_id)

    if product_id in cart:
        try:
            quantity = int(request.POST.get("quantity", 1))
        except (TypeError, ValueError):
            quantity = 1

        if quantity <= 0:
            cart.pop(product_id, None)
        else:
            cart[product_id] = min(quantity, 99)

    request.session["cart"] = cart
    request.session.modified = True

    return redirect("shop:cart")


def cart(request):
    cart_data = request.session.get("cart", {})
    products = Product.objects.filter(
        id__in=cart_data.keys(),
        in_stock=True
    ).prefetch_related("images")

    items = []
    total = 0

    for product in products:
        quantity = cart_data.get(str(product.id), 1)
        subtotal = product.price * quantity
        total += subtotal

        items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal,
        })

    return render(request, "shop/cart.html", {
        "items": items,
        "total": total,
    })


@require_POST
def toggle_wishlist(request, product_id):
    product = get_object_or_404(
        Product, pk=product_id, in_stock=True
    )

    wishlist = request.session.get("wishlist", [])
    product_id = str(product.id)

    if product_id in wishlist:
        wishlist.remove(product_id)
        messages.info(request, "Product removed from your wishlist.")
    else:
        wishlist.append(product_id)
        messages.success(request, "Product saved to your wishlist.")

    request.session["wishlist"] = wishlist
    request.session.modified = True

    return redirect(request.POST.get("next") or "shop:wishlist")


def wishlist(request):
    wishlist_ids = request.session.get("wishlist", [])

    products = (
        Product.objects.filter(
            id__in=wishlist_ids,
            in_stock=True
        )
        .select_related("category")
        .prefetch_related("images")
    )

    return render(request, "shop/wishlist.html", {
        "products": products,
    })
