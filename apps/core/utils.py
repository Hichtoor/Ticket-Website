"""Small helpers shared by several apps."""

_DIGIT_TABLE = str.maketrans(
    "۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩",
    "01234567890123456789",
)


def normalize_digits(value):
    """Convert Persian and Arabic-Indic digits to Latin digits."""
    if value is None:
        return value
    return str(value).translate(_DIGIT_TABLE)
