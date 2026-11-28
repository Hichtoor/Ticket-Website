from django.contrib.auth.models import AbstractBaseUser, PermissionsMixin
from django.db import models
from django.utils import timezone

from apps.core.utils import normalize_digits
from apps.core.validators import phone_validator

from .managers import UserManager


class User(AbstractBaseUser, PermissionsMixin):
    """Site user identified by mobile number; email is optional."""

    phone = models.CharField(
        "mobile number", max_length=11, unique=True, validators=[phone_validator]
    )
    email = models.EmailField(unique=True, null=True, blank=True)
    full_name = models.CharField(max_length=150)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    objects = UserManager()

    USERNAME_FIELD = "phone"
    EMAIL_FIELD = "email"
    REQUIRED_FIELDS = ["full_name"]

    class Meta:
        ordering = ["-date_joined"]

    def __str__(self):
        return f"{self.full_name} ({self.phone})"

    def get_full_name(self):
        return self.full_name

    def get_short_name(self):
        return self.full_name

    def save(self, *args, **kwargs):
        self.phone = normalize_digits(self.phone).strip()
        self.email = self.email.strip().lower() if self.email else None
        super().save(*args, **kwargs)
