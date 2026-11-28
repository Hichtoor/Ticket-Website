from django.contrib import admin

from .models import Ticket


@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    list_display = ("code", "user", "event", "created_at")
    list_select_related = ("user", "event")
    list_filter = ("event",)
    search_fields = ("code", "user__phone", "user__full_name", "event__title")
    autocomplete_fields = ("user", "event")
    readonly_fields = ("code", "created_at")
    date_hierarchy = "created_at"
