from django.db import models
from django.db.models import Count
from django.utils import timezone


class Category(models.Model):
    name = models.CharField(max_length=50, unique=True)
    sort_order = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "name"]
        verbose_name_plural = "categories"

    def __str__(self):
        return self.name


class EventQuerySet(models.QuerySet):
    def published(self):
        return self.filter(is_published=True)

    def upcoming(self):
        return self.filter(starts_at__gte=timezone.now())

    def with_sold_count(self):
        return self.annotate(sold_count=Count("tickets"))


class Event(models.Model):
    LOW_STOCK_THRESHOLD = 15

    title = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="events")
    starts_at = models.DateTimeField(db_index=True)
    venue = models.CharField(max_length=200)
    price = models.PositiveIntegerField(default=0, help_text="Price in Toman. 0 means free.")
    capacity = models.PositiveIntegerField(default=0, help_text="Total number of tickets.")
    is_published = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    objects = EventQuerySet.as_manager()

    class Meta:
        ordering = ["starts_at"]
        indexes = [models.Index(fields=["is_published", "starts_at"])]

    def __str__(self):
        return self.title

    @property
    def sold(self):
        """Tickets sold. Uses the `sold_count` annotation when present."""
        annotated = getattr(self, "sold_count", None)
        if annotated is not None:
            return annotated
        return self.tickets.count()

    @property
    def tickets_left(self):
        return max(self.capacity - self.sold, 0)

    @property
    def is_sold_out(self):
        return self.tickets_left == 0

    @property
    def is_low_stock(self):
        return 0 < self.tickets_left <= self.LOW_STOCK_THRESHOLD
