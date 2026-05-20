from uuid import uuid4

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from orders.models import Order


@login_required
def mock_payment(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    return render(request, "payments/mock.html", {"order": order})


@login_required
@require_POST
def complete_payment(request, order_id):
    order = get_object_or_404(Order, pk=order_id, user=request.user)
    order.status = "paid"
    order.payment_reference = f"DEMO-{uuid4().hex[:12].upper()}"
    order.save(update_fields=["status", "payment_reference"])
    messages.success(request, "Demo payment completed. Your order is confirmed.")
    return redirect("orders:detail", order_id=order.id)
