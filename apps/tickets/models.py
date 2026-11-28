import uuid

from django.conf import settings
from django.db import models


class Ticket(models.Model):
    """A reserved ticket. Each user can hold one ticket per event."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="tickets"
    )
    event = models.ForeignKey("events.Event", on_delete=models.PROTECT, related_name="tickets")
    code = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "event"], name="unique_ticket_per_user_per_event"
            ),
        ]

    def __str__(self):
        return f"{self.event} - {self.user}"
