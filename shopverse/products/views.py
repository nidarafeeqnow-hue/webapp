from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from rest_framework import generics

from orders.models import Order

from .forms import NewsletterForm, ReviewForm
from .models import Category, NewsletterSubscriber, Product, Review, Wishlist
from .serializers import ProductSerializer


def home(request):
    featured = Product.objects.filter(active=True, featured=True)[:8]
    latest = Product.objects.filter(active=True)[:8]
    categories = Category.objects.filter(is_active=True, parent__isnull=True)[:6]
    return render(request, "products/home.html", {"featured": featured, "latest": latest, "categories": categories})


def product_list(request):
    products = Product.objects.filter(active=True).select_related("category")
    categories = Category.objects.filter(is_active=True)
    query = request.GET.get("q", "")
    category_slug = request.GET.get("category", "")
    sort = request.GET.get("sort", "")

    if query:
        products = products.filter(Q(name__icontains=query) | Q(description__icontains=query) | Q(sku__icontains=query))
    if category_slug:
        products = products.filter(category__slug=category_slug)
    if sort == "price_asc":
        products = products.order_by("price")
    elif sort == "price_desc":
        products = products.order_by("-price")
    elif sort == "rating":
        products = sorted(products, key=lambda product: product.average_rating, reverse=True)

    paginator = Paginator(products, 12)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "products/list.html", {"page_obj": page_obj, "categories": categories, "query": query})


def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug, active=True)
    request.session.setdefault("recently_viewed", [])
    recent = [pk for pk in request.session["recently_viewed"] if pk != product.pk][:5]
    request.session["recently_viewed"] = [product.pk] + recent
    related = Product.objects.filter(active=True, category=product.category).exclude(pk=product.pk)[:4]
    recently_viewed = Product.objects.filter(pk__in=recent, active=True)

    if request.method == "POST" and request.user.is_authenticated:
        form = ReviewForm(request.POST)
        if form.is_valid():
            Review.objects.update_or_create(product=product, user=request.user, defaults=form.cleaned_data)
            messages.success(request, "Thanks for your review.")
            return redirect(product.get_absolute_url())
    else:
        form = ReviewForm()

    return render(
        request,
        "products/detail.html",
        {"product": product, "related": related, "recently_viewed": recently_viewed, "review_form": form},
    )


@login_required
def wishlist(request):
    items = Wishlist.objects.filter(user=request.user).select_related("product")
    return render(request, "products/wishlist.html", {"items": items})


@login_required
def toggle_wishlist(request, product_id):
    product = get_object_or_404(Product, pk=product_id, active=True)
    item, created = Wishlist.objects.get_or_create(user=request.user, product=product)
    if not created:
        item.delete()
    if request.headers.get("x-requested-with") == "XMLHttpRequest":
        return JsonResponse({"saved": created})
    messages.success(request, "Wishlist updated.")
    return redirect(request.META.get("HTTP_REFERER", "products:list"))


@require_POST
def newsletter(request):
    form = NewsletterForm(request.POST)
    if form.is_valid():
        NewsletterSubscriber.objects.get_or_create(email=form.cleaned_data["email"])
        messages.success(request, "You are subscribed to product drops and deals.")
    else:
        messages.error(request, "Please enter a valid email address.")
    return redirect(request.META.get("HTTP_REFERER", "products:home"))


def contact(request):
    if request.method == "POST":
        messages.success(request, "Thanks. Our support team will get back to you shortly.")
        return redirect("products:contact")
    return render(request, "pages/contact.html")


def faq(request):
    return render(request, "pages/faq.html")


@staff_member_required
def admin_dashboard(request):
    metrics = {
        "products": Product.objects.count(),
        "orders": Order.objects.count(),
        "revenue": sum(order.total for order in Order.objects.filter(status__in=["paid", "shipped", "delivered"])),
        "subscribers": NewsletterSubscriber.objects.count(),
    }
    recent_orders = Order.objects.select_related("user").order_by("-created_at")[:8]
    low_stock = Product.objects.filter(stock__lte=5).order_by("stock")[:8]
    return render(request, "dashboard/admin_dashboard.html", {"metrics": metrics, "recent_orders": recent_orders, "low_stock": low_stock})


class ProductListApi(generics.ListAPIView):
    queryset = Product.objects.filter(active=True)
    serializer_class = ProductSerializer
