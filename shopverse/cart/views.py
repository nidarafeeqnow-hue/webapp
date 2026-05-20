from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from products.models import Product

from .models import Cart, CartItem, Coupon


def get_cart(user):
    cart, _ = Cart.objects.get_or_create(user=user)
    return cart


@login_required
def cart_detail(request):
    cart = get_cart(request.user)
    return render(request, "cart/detail.html", {"cart": cart})


@login_required
@require_POST
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, pk=product_id, active=True)
    quantity = max(int(request.POST.get("quantity", 1)), 1)
    cart = get_cart(request.user)
    item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    item.quantity = min(quantity if created else item.quantity + quantity, product.stock)
    item.save()
    payload = {"count": sum(i.quantity for i in cart.items.all()), "total": str(cart.total), "message": "Added to cart."}
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse(payload)
    messages.success(request, "Product added to cart.")
    return redirect("cart:detail")


@login_required
@require_POST
def update_cart_item(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, cart__user=request.user)
    quantity = max(int(request.POST.get("quantity", 1)), 1)
    item.quantity = min(quantity, item.product.stock)
    item.save()
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"line_total": str(item.line_total), "cart_total": str(item.cart.total), "quantity": item.quantity})
    return redirect("cart:detail")


@login_required
def remove_cart_item(request, item_id):
    item = get_object_or_404(CartItem, pk=item_id, cart__user=request.user)
    item.delete()
    messages.success(request, "Item removed from cart.")
    return redirect("cart:detail")


@login_required
@require_POST
def apply_coupon(request):
    cart = get_cart(request.user)
    code = request.POST.get("code", "").strip().upper()
    coupon = Coupon.objects.filter(code=code, active=True).first()
    if coupon:
        cart.coupon = coupon
        cart.save()
        messages.success(request, f"Coupon {coupon.code} applied.")
    else:
        messages.error(request, "Coupon is invalid or expired.")
    return redirect("cart:detail")
