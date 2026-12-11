from urllib.parse import quote
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import Q
from django.contrib import messages
from django.views.decorators.http import require_POST
from django.db import transaction
from .models import Category, Product, Testimonial, Order, OrderItem


def _clean_cart_data(request):
    """Return a safe product-ID-to-quantity cart dictionary."""
    raw_cart = request.session.get("cart", {})

    if not isinstance(raw_cart, dict):
        return {}

    cleaned = {}

    for product_id, quantity in raw_cart.items():
        try:
            product_id = str(int(product_id))
            quantity = max(1, min(int(quantity), 99))
        except (TypeError, ValueError):
            continue

        cleaned[product_id] = quantity

    return cleaned


def _clean_wishlist_data(request):
    """Return unique, valid product IDs from the session wishlist."""
    raw_wishlist = request.session.get("wishlist", [])

    if not isinstance(raw_wishlist, list):
        return []

    cleaned = []

    for product_id in raw_wishlist:
        try:
            product_id = str(int(product_id))
        except (TypeError, ValueError):
            continue

        if product_id not in cleaned:
            cleaned.append(product_id)

    return cleaned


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
            Category,
            slug=category_slug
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

    main_image = (
        product.images.filter(is_main=True).first()
        or product.images.first()
    )

    context = {
        "categories": Category.objects.all(),
        "product": product,
        "main_image": main_image,
        "related_products": (
            Product.objects.filter(
                category=product.category,
                in_stock=True,
            )
            .exclude(pk=product.pk)
            .select_related("category")
            .prefetch_related("images")[:4]
        ),
    }

    return render(request, "shop/product_detail.html", context)


@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(
        Product,
        pk=product_id,
        in_stock=True,
    )

    try:
        quantity = int(request.POST.get("quantity", 1))
    except (TypeError, ValueError):
        quantity = 1

    quantity = max(1, min(quantity, 99))

    cart_data = _clean_cart_data(request)
    product_id = str(product.id)

    cart_data[product_id] = min(
        cart_data.get(product_id, 0) + quantity,
        99,
    )

    request.session["cart"] = cart_data
    request.session.modified = True

    messages.success(
        request,
        f"{product.name} added to your cart."
    )

    return redirect("shop:cart")


@require_POST
def remove_from_cart(request, product_id):
    cart_data = _clean_cart_data(request)
    cart_data.pop(str(product_id), None)

    request.session["cart"] = cart_data
    request.session.modified = True

    messages.success(request, "Product removed from your cart.")

    return redirect("shop:cart")


@require_POST
def update_cart(request, product_id):
    cart_data = _clean_cart_data(request)
    product_id = str(product_id)

    if product_id in cart_data:
        try:
            quantity = int(request.POST.get("quantity", 1))
        except (TypeError, ValueError):
            quantity = 1

        if quantity <= 0:
            cart_data.pop(product_id, None)
        else:
            cart_data[product_id] = min(quantity, 99)

    request.session["cart"] = cart_data
    request.session.modified = True

    return redirect("shop:cart")



def cart(request):
    cart_data = _clean_cart_data(request)
    request.session["cart"] = cart_data

    products = (
        Product.objects.filter(
            id__in=cart_data.keys(),
            in_stock=True,
        )
        .select_related("category")
        .prefetch_related("images")
    )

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

    featured_products = (
        Product.objects.filter(
            featured=True,
            in_stock=True,
        )
        .exclude(id__in=cart_data.keys())
        .select_related("category")
        .prefetch_related("images")[:8]
    )

    # Build a WhatsApp message using the actual cart contents.
    whatsapp_url = ""

    if items:
        message_lines = [
            "Hello Gift Bridals!",
            "",
            "I would like to place an order for the following products:",
            "",
        ]

        for index, item in enumerate(items, start=1):
            product = item["product"]
            quantity = item["quantity"]
            subtotal = item["subtotal"]

            message_lines.extend([
                f"{index}. {product.name}",
                f"   Quantity: {quantity}",
                f"   Unit price: NGN {product.price:,.2f}",
                f"   Subtotal: NGN {subtotal:,.2f}",
                "",
            ])

        message_lines.extend([
            "--------------------------------",
            f"ORDER TOTAL: NGN {total:,.2f}",
            "--------------------------------",
            "",
            "Please confirm product availability and delivery charges.",
            "",
            "I will provide my delivery details after confirmation.",
            "",
            "Thank you!",
        ])

        whatsapp_message = "\n".join(message_lines)

        whatsapp_url = (
            "https://wa.me/2348145669915?text="
            + quote(whatsapp_message, safe="")
        )

    context = {
        "items": items,
        "total": total,
        "featured_products": featured_products,
        "whatsapp_url": whatsapp_url,
    }

    return render(request, "shop/cart.html", context)


def checkout(request):
    cart_data = _clean_cart_data(request)

    if not cart_data:
        messages.warning(request, "Your cart is empty.")
        return redirect("shop:cart")

    products = Product.objects.filter(
        id__in=cart_data.keys(),
        in_stock=True,
    ).select_related("category")

    product_map = {str(product.id): product for product in products}

    # Check that every cart product still exists and is available.
    if len(product_map) != len(cart_data):
        messages.error(
            request,
            "Some products in your cart are unavailable. Please review your cart."
        )
        return redirect("shop:cart")

    items = []
    total = 0

    for product_id, quantity in cart_data.items():
        product = product_map[product_id]
        subtotal = product.price * quantity
        total += subtotal

        items.append({
            "product": product,
            "quantity": quantity,
            "subtotal": subtotal,
        })

    if request.method == "POST":
        customer_name = request.POST.get("customer_name", "").strip()
        phone = request.POST.get("phone", "").strip()
        email = request.POST.get("email", "").strip()
        address = request.POST.get("address", "").strip()
        city = request.POST.get("city", "").strip()
        state = request.POST.get("state", "").strip()

        errors = []

        if len(customer_name) < 2:
            errors.append("Enter your full name.")

        phone_digits = "".join(
            character for character in phone
            if character.isdigit()
        )

        if len(phone_digits) < 7 or len(phone_digits) > 15:
            errors.append("Enter a valid phone number.")

        if not address:
            errors.append("Enter your delivery address.")

        if not city:
            errors.append("Enter your city.")

        if not state:
            errors.append("Enter your state.")

        if errors:
            for error in errors:
                messages.error(request, error)

            return render(request, "shop/checkout.html", {
                "items": items,
                "total": total,
                "form_data": request.POST,
            })

        delivery_address = f"{address}\n{city}, {state}"

        # Save the order and its products together.
        with transaction.atomic():
            order = Order.objects.create(
                customer_name=customer_name,
                phone=phone,
                email=email,
                address=delivery_address,
                payment_method="delivery",
                payment_status="pending",
                status="new",
                total=total,
            )

            for item in items:
                OrderItem.objects.create(
                    order=order,
                    product=item["product"],
                    quantity=item["quantity"],
                    price=item["product"].price,
                )

        # Prepare the customer's WhatsApp order message.
        message_lines = [
            "Hello Gift Bridals!",
            "",
            f"Order Reference: GB-{order.id}",
            "",
            "CUSTOMER DETAILS",
            f"Name: {customer_name}",
            f"Phone: {phone}",
            f"Email: {email or 'Not provided'}",
            f"Delivery Address: {address}",
            f"City: {city}",
            f"State: {state}",
            "",
            "ORDER DETAILS",
            "",
        ]

        for index, item in enumerate(items, start=1):
            product = item["product"]

            message_lines.extend([
                f"{index}. {product.name}",
                f"Quantity: {item['quantity']}",
                f"Unit Price: NGN {product.price:,.2f}",
                f"Subtotal: NGN {item['subtotal']:,.2f}",
                "",
            ])

        message_lines.extend([
            "------------------------------",
            f"ORDER TOTAL: NGN {total:,.2f}",
            "------------------------------",
            "",
            "Payment status: Pending",
            "Payment method: To be confirmed",
            "",
            "Please confirm product availability and delivery charges.",
            "Thank you!",
        ])

        whatsapp_message = "\n".join(message_lines)

        whatsapp_url = (
            "https://wa.me/2348145669915?text="
            + quote(whatsapp_message, safe="")
        )

        # Clear the cart only after the order has been saved.
        request.session["cart"] = {}
        request.session.modified = True

        return redirect(whatsapp_url)

    return render(request, "shop/checkout.html", {
        "items": items,
        "total": total,
        "form_data": {},
    })

@require_POST
def toggle_wishlist(request, product_id):
    product = get_object_or_404(
        Product,
        pk=product_id,
        in_stock=True,
    )

    wishlist_data = _clean_wishlist_data(request)
    product_id = str(product.id)

    if product_id in wishlist_data:
        wishlist_data.remove(product_id)
        messages.info(request, "Product removed from your wishlist.")
    else:
        wishlist_data.append(product_id)
        messages.success(request, "Product saved to your wishlist.")

    request.session["wishlist"] = wishlist_data
    request.session.modified = True

    return redirect("shop:wishlist")


def wishlist(request):
    wishlist_ids = _clean_wishlist_data(request)
    request.session["wishlist"] = wishlist_ids

    products = (
        Product.objects.filter(
            id__in=wishlist_ids,
            in_stock=True,
        )
        .select_related("category")
        .prefetch_related("images")
    )

    return render(request, "shop/wishlist.html", {
        "products": products,
    })
