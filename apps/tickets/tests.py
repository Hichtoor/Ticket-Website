from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.events.models import Category, Event

from .models import Ticket
from .services import PurchaseError, purchase_tickets

User = get_user_model()


def make_event(category, title, days=5, capacity=10, **kwargs):
    return Event.objects.create(
        title=title,
        category=category,
        starts_at=timezone.now() + timedelta(days=days),
        venue="Main hall",
        price=50000,
        capacity=capacity,
        **kwargs,
    )


class TicketTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.category = Category.objects.create(name="Workshop", sort_order=1)
        cls.event = make_event(cls.category, "Photo workshop")
        cls.other_event = make_event(cls.category, "Theatre night", days=8)
        cls.user = User.objects.create_user(phone="09120000001", password="x", full_name="User One")
        cls.user2 = User.objects.create_user(phone="09120000002", password="x", full_name="User Two")


class TicketModelTests(TicketTestCase):
    def test_code_is_unique_and_generated(self):
        a = Ticket.objects.create(user=self.user, event=self.event)
        b = Ticket.objects.create(user=self.user2, event=self.event)
        self.assertNotEqual(a.code, b.code)

    def test_database_blocks_second_ticket_for_same_event(self):
        Ticket.objects.create(user=self.user, event=self.event)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Ticket.objects.create(user=self.user, event=self.event)

    def test_same_user_can_hold_tickets_for_different_events(self):
        Ticket.objects.create(user=self.user, event=self.event)
        Ticket.objects.create(user=self.user, event=self.other_event)
        self.assertEqual(self.user.tickets.count(), 2)


class PurchaseServiceTests(TicketTestCase):
    def test_purchase_creates_one_ticket_per_event(self):
        tickets = purchase_tickets(self.user, Event.objects.filter(pk__in=[self.event.pk, self.other_event.pk]))
        self.assertEqual(len(tickets), 2)
        self.assertEqual(Ticket.objects.filter(user=self.user).count(), 2)

    def test_second_purchase_of_same_event_is_rejected(self):
        purchase_tickets(self.user, Event.objects.filter(pk=self.event.pk))
        with self.assertRaises(PurchaseError):
            purchase_tickets(self.user, Event.objects.filter(pk=self.event.pk))
        self.assertEqual(Ticket.objects.filter(user=self.user, event=self.event).count(), 1)

    def test_purchase_is_all_or_nothing(self):
        purchase_tickets(self.user, Event.objects.filter(pk=self.event.pk))
        with self.assertRaises(PurchaseError):
            purchase_tickets(
                self.user, Event.objects.filter(pk__in=[self.event.pk, self.other_event.pk])
            )
        self.assertFalse(Ticket.objects.filter(user=self.user, event=self.other_event).exists())

    def test_capacity_is_enforced(self):
        small = make_event(self.category, "Tiny event", capacity=1)
        purchase_tickets(self.user, Event.objects.filter(pk=small.pk))
        with self.assertRaises(PurchaseError):
            purchase_tickets(self.user2, Event.objects.filter(pk=small.pk))
        self.assertEqual(small.tickets.count(), 1)

    def test_past_and_unpublished_events_cannot_be_bought(self):
        past = make_event(self.category, "Past event", days=-1)
        hidden = make_event(self.category, "Hidden event", is_published=False)
        for event in (past, hidden):
            with self.assertRaises(PurchaseError):
                purchase_tickets(self.user, Event.objects.filter(pk=event.pk))

    def test_empty_selection_is_rejected(self):
        with self.assertRaises(PurchaseError):
            purchase_tickets(self.user, Event.objects.none())


class PurchaseViewTests(TicketTestCase):
    def test_anonymous_purchase_redirects_to_login(self):
        response = self.client.post(reverse("tickets:purchase"), {"event_ids": [self.event.pk]})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].startswith(reverse("accounts:login")))
        self.assertEqual(Ticket.objects.count(), 0)

    def test_purchase_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("tickets:purchase")).status_code, 405)

    def test_purchase_then_success_page_with_qr(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("tickets:purchase"), {"event_ids": [self.event.pk]})
        self.assertRedirects(response, reverse("tickets:success"))
        ticket = Ticket.objects.get(user=self.user, event=self.event)

        page = self.client.get(reverse("tickets:success"))
        self.assertContains(page, "بلیت شما با موفقیت رزرو شد")
        self.assertContains(page, "جهت ورود به سالن QR code را همراه داشته باشید")
        self.assertContains(page, "qr-code")
        self.assertContains(page, str(ticket.code))

    def test_duplicate_purchase_shows_error_and_keeps_one_ticket(self):
        self.client.force_login(self.user)
        self.client.post(reverse("tickets:purchase"), {"event_ids": [self.event.pk]})
        response = self.client.post(
            reverse("tickets:purchase"), {"event_ids": [self.event.pk]}, follow=True
        )
        self.assertRedirects(response, reverse("events:home"))
        self.assertContains(response, "You already have a ticket for")
        self.assertEqual(Ticket.objects.filter(user=self.user, event=self.event).count(), 1)

    def test_invalid_event_id_is_rejected(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("tickets:purchase"), {"event_ids": ["999999"]})
        self.assertRedirects(response, reverse("events:home"), fetch_redirect_response=False)
        self.assertEqual(Ticket.objects.count(), 0)

    def test_empty_purchase_is_rejected(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse("tickets:purchase"), {})
        self.assertRedirects(response, reverse("events:home"), fetch_redirect_response=False)
        self.assertEqual(Ticket.objects.count(), 0)

    def test_success_page_without_purchase_redirects(self):
        self.client.force_login(self.user)
        self.assertRedirects(
            self.client.get(reverse("tickets:success")),
            reverse("tickets:my_tickets"),
            fetch_redirect_response=False,
        )

    def test_success_page_never_shows_other_users_tickets(self):
        other_ticket = Ticket.objects.create(user=self.user2, event=self.event)
        self.client.force_login(self.user)
        session = self.client.session
        session["last_purchase_ticket_ids"] = [other_ticket.pk]
        session.save()
        response = self.client.get(reverse("tickets:success"))
        self.assertRedirects(response, reverse("tickets:my_tickets"), fetch_redirect_response=False)


class MyTicketsViewTests(TicketTestCase):
    def test_requires_login(self):
        response = self.client.get(reverse("tickets:my_tickets"))
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response["Location"].startswith(reverse("accounts:login")))

    def test_lists_only_own_tickets(self):
        mine = Ticket.objects.create(user=self.user, event=self.event)
        theirs = Ticket.objects.create(user=self.user2, event=self.other_event)
        self.client.force_login(self.user)
        response = self.client.get(reverse("tickets:my_tickets"))
        self.assertContains(response, str(mine.code))
        self.assertNotContains(response, str(theirs.code))
