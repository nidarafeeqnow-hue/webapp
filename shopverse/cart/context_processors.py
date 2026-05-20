def cart_counter(request):
    if not request.user.is_authenticated:
        return {"cart_count": 0}
    cart = getattr(request.user, "cart", None)
    count = sum(item.quantity for item in cart.items.all()) if cart else 0
    return {"cart_count": count}
