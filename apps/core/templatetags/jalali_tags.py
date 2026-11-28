from datetime import date, datetime

from django import template
from django.utils import timezone

from apps.core.jalali import JALALI_MONTHS, gregorian_to_jalali, jalali_weekday_name

register = template.Library()


def _to_date(value):
    if isinstance(value, datetime):
        if timezone.is_aware(value):
            value = timezone.localtime(value)
        return value.date()
    if isinstance(value, date):
        return value
    return None


@register.filter(expects_localtime=True)
def jalali_day(value):
    d = _to_date(value)
    return "" if d is None else gregorian_to_jalali(d.year, d.month, d.day)[2]


@register.filter(expects_localtime=True)
def jalali_month(value):
    d = _to_date(value)
    return "" if d is None else JALALI_MONTHS[gregorian_to_jalali(d.year, d.month, d.day)[1] - 1]


@register.filter(expects_localtime=True)
def jalali_year(value):
    d = _to_date(value)
    return "" if d is None else gregorian_to_jalali(d.year, d.month, d.day)[0]


@register.filter(expects_localtime=True)
def jalali_weekday(value):
    d = _to_date(value)
    return "" if d is None else jalali_weekday_name(d)
