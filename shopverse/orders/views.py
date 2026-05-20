from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render

from cart.views import get_cart

from .forms import CheckoutForm
from .models import Order, create_order_from_cart


@login_required
def checkout(request):
    cart = get_cart(request.user)
    if not cart.items.exists():
        messages.info(request, "Your cart is empty.")
        return redirect("products:list")

    initial = {
        "full_name": request.user.get_full_name() or request.user.username,
        "email": request.user.email,
        "phone": request.user.profile.phone,
        "address": request.user.profile.address,
        "city": request.user.profile.city,
        "state": request.user.profile.state,
        "postal_code": request.user.profile.postal_code,
    }
    if request.method == "POST":
        form = CheckoutForm(request.POST)
        if form.is_valid():
            try:
                order = create_order_from_cart(request.user, form.cleaned_data, cart)
            except ValueError as exc:
                messages.error(request, str(exc))
                return redirect("cart:detail")
            return redirect("payments:mock", order_id=order.id)
        messages.error(request, "Please fix the checkout details.")
    else:
        form = CheckoutForm(initial=initial)
    return render(request, "orders/checkout.html", {"cart": cart, "form": form})


@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, "orders/history.html", {"orders": orders})


@login_required
def order_detail(request, order_id):
    order = get_object_or_404(Order.objects.prefetch_related("items"), pk=order_id, user=request.user)
    return render(request, "orders/detail.html", {"order": order})
