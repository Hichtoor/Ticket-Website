from django.db import IntegrityError, transaction

from apps.events.models import Event

from .models import Ticket


class PurchaseError(Exception):
    """Raised when a purchase cannot be completed. The message is user-facing."""


def purchase_tickets(user, events):
    """Reserve one ticket per event for `user`, all or nothing.

    Rules enforced here (and by a database constraint for the one-per-event rule):
    - only published, upcoming events can be bought;
    - a user can hold a single ticket for each event;
    - an event cannot be oversold.
    """
    event_ids = {event.pk for event in events}
    if not event_ids:
        raise PurchaseError("Select at least one ticket.")

    try:
        with transaction.atomic():
            available = list(
                Event.objects.published()
                .upcoming()
                .filter(pk__in=event_ids)
                .with_sold_count()
                .order_by("starts_at")
            )
            if len(available) != len(event_ids):
                raise PurchaseError("One or more selected events are no longer available.")

            owned = set(
                Ticket.objects.filter(user=user, event_id__in=event_ids).values_list(
                    "event_id", flat=True
                )
            )
            if owned:
                titles = ", ".join(e.title for e in available if e.pk in owned)
                raise PurchaseError(f"You already have a ticket for: {titles}.")

            sold_out = [e.title for e in available if e.tickets_left <= 0]
            if sold_out:
                raise PurchaseError(f"No tickets left for: {', '.join(sold_out)}.")

            return [Ticket.objects.create(user=user, event=event) for event in available]
    except IntegrityError as exc:
        raise PurchaseError("You already have a ticket for one of the selected events.") from exc
