from django import forms

from .utils import normalize_digits
from .validators import phone_validator


class PhoneField(forms.CharField):
    """Mobile number field that accepts Persian/Arabic digits."""

    default_validators = [phone_validator]

    def __init__(self, **kwargs):
        kwargs.setdefault("max_length", 11)
        super().__init__(**kwargs)

    def to_python(self, value):
        value = super().to_python(value)
        if value in self.empty_values:
            return value
        return normalize_digits(value).strip()
