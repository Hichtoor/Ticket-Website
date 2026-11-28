from datetime import datetime

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.events.models import Category, Event

CATEGORIES = ["همایش", "کنسرت", "کارگاه", "تئاتر", "ورزشی", "نمایشگاه"]

# (title, category, (y, m, d, hh, mm), venue, price in Toman, capacity)
EVENTS = [
    ("همایش ملی هوش مصنوعی و آینده آموزش", "همایش", (2026, 12, 10, 9, 0), "سالن همایش‌های دانشگاه", 150000, 38),
    ("شب موسیقی سنتی خراسان", "کنسرت", (2026, 12, 17, 20, 0), "سالن اجتماعات مرکزی", 250000, 120),
    ("کارگاه عکاسی مستند با مدرس مهمان", "کارگاه", (2026, 12, 24, 10, 0), "دانشکده هنر", 100000, 12),
    ("نمایش «شب‌های کویر»", "تئاتر", (2026, 12, 31, 19, 0), "تالار نمایش دانشگاه", 120000, 64),
    ("فینال مسابقات فوتسال جام دانشگاه", "ورزشی", (2027, 1, 7, 16, 0), "سالن ورزشی دانشگاه", 0, 200),
    ("نمایشگاه کتاب و دست‌سازه‌های دانشجویی", "نمایشگاه", (2027, 1, 14, 9, 0), "محوطه مرکزی دانشگاه", 30000, 0),
]


class Command(BaseCommand):
    help = "Create the sample categories and events used by the template design."

    def handle(self, *args, **options):
        categories = {}
        for order, name in enumerate(CATEGORIES, start=1):
            categories[name], _ = Category.objects.get_or_create(
                name=name, defaults={"sort_order": order}
            )

        created = 0
        for title, category, when, venue, price, capacity in EVENTS:
            _, was_created = Event.objects.get_or_create(
                title=title,
                defaults={
                    "category": categories[category],
                    "starts_at": timezone.make_aware(datetime(*when)),
                    "venue": venue,
                    "price": price,
                    "capacity": capacity,
                    "is_published": True,
                },
            )
            created += int(was_created)

        self.stdout.write(self.style.SUCCESS(f"Done. {created} new event(s) created."))
