from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render

from orders.models import Order
from products.models import Wishlist

from .forms import ProfileForm, RegisterForm, UserUpdateForm


def register(request):
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Welcome to ShopVerse. Your account is ready.")
            return redirect("accounts:dashboard")
        messages.error(request, "Please correct the highlighted registration errors.")
    else:
        form = RegisterForm()
    return render(request, "accounts/register.html", {"form": form})


@login_required
def dashboard(request):
    orders = Order.objects.filter(user=request.user).order_by("-created_at")[:5]
    wishlist_count = Wishlist.objects.filter(user=request.user).count()
    return render(request, "accounts/dashboard.html", {"orders": orders, "wishlist_count": wishlist_count})


@login_required
def profile(request):
    if request.method == "POST":
        user_form = UserUpdateForm(request.POST, instance=request.user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=request.user.profile)
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect("accounts:profile")
        messages.error(request, "Please review the profile form.")
    else:
        user_form = UserUpdateForm(instance=request.user)
        profile_form = ProfileForm(instance=request.user.profile)
    return render(request, "accounts/profile.html", {"user_form": user_form, "profile_form": profile_form})
