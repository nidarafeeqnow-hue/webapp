from django.urls import path

from . import views

app_name = "payments"

urlpatterns = [
    path("mock/<int:order_id>/", views.mock_payment, name="mock"),
    path("mock/<int:order_id>/complete/", views.complete_payment, name="complete"),
]
