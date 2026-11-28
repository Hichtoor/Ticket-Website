from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

from apps.core.utils import normalize_digits


class PhoneOrEmailBackend(ModelBackend):
    """Authenticate with either the mobile number or the email address."""

    def authenticate(self, request, username=None, password=None, **kwargs):
        UserModel = get_user_model()
        if username is None:
            username = kwargs.get(UserModel.USERNAME_FIELD)
        if not username or password is None:
            return None

        identifier = normalize_digits(username).strip()
        if "@" in identifier:
            lookup = {"email__iexact": identifier}
        else:
            lookup = {"phone": identifier}

        try:
            user = UserModel._default_manager.get(**lookup)
        except (UserModel.DoesNotExist, UserModel.MultipleObjectsReturned):
            # Run the hasher anyway to keep timing similar for unknown users.
            UserModel().set_password(password)
            return None

        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
