from django.urls import path

from . import views

app_name = "tickets"

urlpatterns = [
    path("", views.my_tickets, name="my_tickets"),
    path("purchase/", views.purchase, name="purchase"),
    path("success/", views.purchase_success, name="success"),
]
