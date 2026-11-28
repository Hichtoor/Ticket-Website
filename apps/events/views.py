from django.shortcuts import render

from apps.tickets.selectors import owned_event_ids

from .models import Category, Event


def home(request):
    events = list(
        Event.objects.published()
        .upcoming()
        .with_sold_count()
        .select_related("category")
    )
    categories = Category.objects.filter(pk__in={event.category_id for event in events})
    context = {
        "events": events,
        "featured_event": events[0] if events else None,
        "categories": categories,
        "owned_event_ids": owned_event_ids(request.user),
    }
    return render(request, "events/home.html", context)
