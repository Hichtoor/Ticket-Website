from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.tickets.models import Ticket

from .models import Category, Event

User = get_user_model()


def make_event(category, title="Sample event", days=5, capacity=10, **kwargs):
    return Event.objects.create(
        title=title,
        category=category,
        starts_at=timezone.now() + timedelta(days=days),
        venue="Main hall",
        price=kwargs.pop("price", 100000),
        capacity=capacity,
        **kwargs,
    )


class EventModelTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Concert", sort_order=1)
        cls.user = User.objects.create_user(phone="09120000001", password="x", full_name="User One")

    def test_tickets_left_and_flags(self):
        event = make_event(self.category, capacity=2)
        self.assertEqual(event.tickets_left, 2)
        Ticket.objects.create(user=self.user, event=event)
        event = Event.objects.with_sold_count().get(pk=event.pk)
        self.assertEqual(event.sold, 1)
        self.assertEqual(event.tickets_left, 1)
        self.assertTrue(event.is_low_stock)
        self.assertFalse(event.is_sold_out)

    def test_sold_out(self):
        event = make_event(self.category, capacity=0)
        self.assertTrue(event.is_sold_out)

    def test_queryset_filters(self):
        make_event(self.category, title="Upcoming")
        make_event(self.category, title="Past", days=-3)
        make_event(self.category, title="Hidden", is_published=False)
        titles = list(Event.objects.published().upcoming().values_list("title", flat=True))
        self.assertEqual(titles, ["Upcoming"])


class HomeViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Concert", sort_order=1)
        cls.upcoming = make_event(cls.category, title="Upcoming show", days=2)
        make_event(cls.category, title="Past show", days=-2)
        make_event(cls.category, title="Hidden show", is_published=False)

    def test_lists_only_published_upcoming_events(self):
        response = self.client.get(reverse("events:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Upcoming show")
        self.assertNotContains(response, "Past show")
        self.assertNotContains(response, "Hidden show")

    def test_featured_event_is_the_nearest(self):
        make_event(self.category, title="Later show", days=9)
        response = self.client.get(reverse("events:home"))
        self.assertEqual(response.context["featured_event"], self.upcoming)

    def test_sold_out_event_has_no_add_button(self):
        make_event(self.category, title="Full show", days=3, capacity=0)
        response = self.client.get(reverse("events:home"))
        self.assertContains(response, "ظرفیت تکمیل شد")

    def test_anonymous_user_sees_login_link_in_cart(self):
        response = self.client.get(reverse("events:home"))
        self.assertContains(response, reverse("accounts:login"))
        self.assertNotContains(response, 'id="purchaseForm"')

    def test_logged_in_user_sees_purchase_form(self):
        user = User.objects.create_user(phone="09120000002", password="x", full_name="User Two")
        self.client.force_login(user)
        response = self.client.get(reverse("events:home"))
        self.assertContains(response, 'id="purchaseForm"')

    def test_owned_event_shows_view_ticket_link(self):
        user = User.objects.create_user(phone="09120000003", password="x", full_name="User Three")
        Ticket.objects.create(user=user, event=self.upcoming)
        self.client.force_login(user)
        response = self.client.get(reverse("events:home"))
        self.assertIn(self.upcoming.pk, response.context["owned_event_ids"])
        self.assertContains(response, "مشاهده بلیت شما")
