from django.contrib import admin

from .models import Category, Event


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ("name", "sort_order")
    list_editable = ("sort_order",)
    search_fields = ("name",)


@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = (
        "title", "category", "starts_at", "price", "capacity", "tickets_sold", "is_published",
    )
    list_filter = ("category", "is_published")
    search_fields = ("title", "venue")
    date_hierarchy = "starts_at"

    def get_queryset(self, request):
        return super().get_queryset(request).with_sold_count()

    @admin.display(description="Tickets sold", ordering="sold_count")
    def tickets_sold(self, obj):
        return obj.sold_count
