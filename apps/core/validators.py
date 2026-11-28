from django.core.validators import RegexValidator

phone_validator = RegexValidator(
    regex=r"^09[0-9]{9}$",
    message="Enter a valid mobile number, for example 09123456789.",
    code="invalid_phone",
)
