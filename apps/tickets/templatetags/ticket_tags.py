import segno
from django import template
from django.utils.safestring import mark_safe

register = template.Library()


@register.filter
def qr_svg(value):
    """Render `value` (a ticket code) as an inline SVG QR code."""
    qr = segno.make(str(value), error="m", micro=False)
    svg = qr.svg_inline(
        scale=4,
        border=4,
        dark="#1f1230",
        light="#ffffff",
        omitsize=True,
        svgclass="qr-code",
        title="Ticket QR code",
    )
    return mark_safe(svg)
