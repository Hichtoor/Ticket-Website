from datetime import date, datetime

from django.template import Context, Template
from django.test import SimpleTestCase
from django.utils import timezone

from apps.core.forms import PhoneField
from apps.core.jalali import gregorian_to_jalali, jalali_weekday_name
from apps.core.utils import normalize_digits


class JalaliTests(SimpleTestCase):
    def test_known_dates(self):
        self.assertEqual(gregorian_to_jalali(2024, 3, 20), (1403, 1, 1))
        self.assertEqual(gregorian_to_jalali(2025, 3, 21), (1404, 1, 1))
        self.assertEqual(gregorian_to_jalali(2026, 3, 21), (1405, 1, 1))
        self.assertEqual(gregorian_to_jalali(2026, 12, 10), (1405, 9, 19))
        self.assertEqual(gregorian_to_jalali(2026, 12, 17), (1405, 9, 26))
        self.assertEqual(gregorian_to_jalali(2027, 1, 7), (1405, 10, 17))

    def test_weekday_names(self):
        self.assertEqual(jalali_weekday_name(date(2026, 12, 10)), "پنجشنبه")  # Thursday
        self.assertEqual(jalali_weekday_name(date(2026, 12, 12)), "شنبه")  # Saturday
        self.assertEqual(jalali_weekday_name(date(2026, 12, 11)), "جمعه")  # Friday

    def test_template_filters_use_local_time(self):
        value = timezone.make_aware(datetime(2026, 12, 10, 9, 0))
        html = Template(
            "{% load jalali_tags %}{{ v|jalali_day }}|{{ v|jalali_month }}|{{ v|jalali_year }}|{{ v|jalali_weekday }}"
        ).render(Context({"v": value}))
        self.assertEqual(html, "19|آذر|1405|پنجشنبه")


class DigitTests(SimpleTestCase):
    def test_normalize_digits(self):
        self.assertEqual(normalize_digits("۰۹۱۲۳۴۵۶۷۸۹"), "09123456789")
        self.assertEqual(normalize_digits("٠٩١٢"), "0912")
        self.assertEqual(normalize_digits("abc123"), "abc123")

    def test_phone_field_accepts_persian_digits(self):
        self.assertEqual(PhoneField().clean("۰۹۱۲۳۴۵۶۷۸۹"), "09123456789")
