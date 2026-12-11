
def cart_wishlist_counts(request):
    raw_cart = request.session.get("cart", {})
    raw_wishlist = request.session.get("wishlist", [])

    cart_count = 0
    wishlist_count = 0

    if isinstance(raw_cart, dict):
        for quantity in raw_cart.values():
            try:
                cart_count += max(0, int(quantity))
            except (TypeError, ValueError):
                continue

    if isinstance(raw_wishlist, list):
        wishlist_count = len(set(
            str(item) for item in raw_wishlist
        ))

    return {
        "cart_count": cart_count,
        "wishlist_count": wishlist_count,
    }
