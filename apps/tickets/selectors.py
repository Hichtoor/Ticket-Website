from .models import Ticket


def owned_event_ids(user):
    """IDs of the events the user already holds a ticket for."""
    if not user.is_authenticated:
        return set()
    return set(Ticket.objects.filter(user=user).values_list("event_id", flat=True))


def tickets_for_user(user):
    return (
        Ticket.objects.filter(user=user)
        .select_related("user", "event", "event__category")
        .order_by("event__starts_at")
    )
