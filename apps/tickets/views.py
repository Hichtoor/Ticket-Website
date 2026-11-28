from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import PurchaseForm
from .selectors import tickets_for_user
from .services import PurchaseError, purchase_tickets

LAST_PURCHASE_SESSION_KEY = "last_purchase_ticket_ids"


@require_POST
def purchase(request):
    if not request.user.is_authenticated:
        messages.info(request, "Please sign in to buy tickets.")
        query = urlencode({"next": reverse("events:home")})
        return redirect(f"{reverse('accounts:login')}?{query}")

    form = PurchaseForm(request.POST)
    if not form.is_valid():
        for error in form.errors.get("event_ids", []):
            messages.error(request, error)
        return redirect("events:home")

    try:
        tickets = purchase_tickets(request.user, form.cleaned_data["event_ids"])
    except PurchaseError as exc:
        messages.error(request, str(exc))
        return redirect("events:home")

    request.session[LAST_PURCHASE_SESSION_KEY] = [ticket.pk for ticket in tickets]
    return redirect("tickets:success")


@login_required
def purchase_success(request):
    ticket_ids = request.session.get(LAST_PURCHASE_SESSION_KEY, [])
    tickets = tickets_for_user(request.user).filter(pk__in=ticket_ids)
    if not ticket_ids or not tickets:
        return redirect("tickets:my_tickets")
    return render(request, "tickets/purchase_success.html", {"tickets": tickets})


@login_required
def my_tickets(request):
    return render(request, "tickets/my_tickets.html", {"tickets": tickets_for_user(request.user)})
