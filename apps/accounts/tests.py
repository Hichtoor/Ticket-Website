from django.contrib.auth import authenticate, get_user_model
from django.test import TestCase
from django.urls import reverse

from .forms import RegisterForm

User = get_user_model()

PASSWORD = "S3cure-pass-phrase"


class UserModelTests(TestCase):
    def test_create_user_normalizes_phone_and_email(self):
        user = User.objects.create_user(
            phone="۰۹۱۲۳۴۵۶۷۸۹", password=PASSWORD, full_name="Sara Ahmadi", email="Sara@Example.COM"
        )
        self.assertEqual(user.phone, "09123456789")
        self.assertEqual(user.email, "sara@example.com")
        self.assertTrue(user.check_password(PASSWORD))

    def test_blank_emails_do_not_collide(self):
        User.objects.create_user(phone="09120000001", password=PASSWORD, full_name="User One")
        User.objects.create_user(phone="09120000002", password=PASSWORD, full_name="User Two")
        self.assertEqual(User.objects.filter(email__isnull=True).count(), 2)

    def test_create_superuser(self):
        admin = User.objects.create_superuser(
            phone="09120000009", password=PASSWORD, full_name="Admin User"
        )
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)


class BackendTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            phone="09123456789", password=PASSWORD, full_name="Sara Ahmadi", email="sara@example.com"
        )

    def test_login_with_phone(self):
        self.assertEqual(authenticate(username="09123456789", password=PASSWORD), self.user)

    def test_login_with_persian_digits(self):
        self.assertEqual(authenticate(username="۰۹۱۲۳۴۵۶۷۸۹", password=PASSWORD), self.user)

    def test_login_with_email_any_case(self):
        self.assertEqual(authenticate(username="SARA@example.com", password=PASSWORD), self.user)

    def test_wrong_password_and_unknown_user(self):
        self.assertIsNone(authenticate(username="09123456789", password="wrong"))
        self.assertIsNone(authenticate(username="09999999999", password=PASSWORD))

    def test_inactive_user_cannot_login(self):
        self.user.is_active = False
        self.user.save()
        self.assertIsNone(authenticate(username="09123456789", password=PASSWORD))


class RegisterFormTests(TestCase):
    def data(self, **overrides):
        data = {
            "full_name": "Sara Ahmadi",
            "phone": "09123456789",
            "email": "",
            "password1": PASSWORD,
            "password2": PASSWORD,
        }
        data.update(overrides)
        return data

    def test_valid_form(self):
        form = RegisterForm(self.data())
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertIsNone(user.email)
        self.assertTrue(user.check_password(PASSWORD))

    def test_phone_must_be_valid(self):
        self.assertIn("phone", RegisterForm(self.data(phone="12345")).errors)

    def test_phone_must_be_unique(self):
        User.objects.create_user(phone="09123456789", password=PASSWORD, full_name="Existing User")
        self.assertIn("phone", RegisterForm(self.data()).errors)

    def test_passwords_must_match(self):
        self.assertIn("password2", RegisterForm(self.data(password2="different-Pass-1")).errors)

    def test_weak_password_rejected(self):
        form = RegisterForm(self.data(password1="12345678", password2="12345678"))
        self.assertIn("password2", form.errors)


class AuthViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_user(
            phone="09123456789", password=PASSWORD, full_name="Sara Ahmadi"
        )

    def test_login_page_renders(self):
        response = self.client.get(reverse("accounts:login"))
        self.assertEqual(response.status_code, 200)

    def test_login_success_redirects_to_next(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"identifier": "09123456789", "password": PASSWORD, "next": reverse("tickets:my_tickets")},
        )
        self.assertRedirects(response, reverse("tickets:my_tickets"))
        self.assertIn("_auth_user_id", self.client.session)

    def test_login_ignores_unsafe_next(self):
        response = self.client.post(
            reverse("accounts:login"),
            {"identifier": "09123456789", "password": PASSWORD, "next": "https://evil.example/"},
        )
        self.assertRedirects(response, reverse("events:home"))

    def test_login_failure_shows_error(self):
        response = self.client.post(
            reverse("accounts:login"), {"identifier": "09123456789", "password": "nope"}
        )
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Invalid mobile number, email or password.")
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_register_creates_user_and_logs_in(self):
        response = self.client.post(
            reverse("accounts:register"),
            {
                "full_name": "Reza Karimi",
                "phone": "09351112233",
                "email": "",
                "password1": PASSWORD,
                "password2": PASSWORD,
            },
        )
        self.assertRedirects(response, reverse("events:home"))
        self.assertTrue(User.objects.filter(phone="09351112233").exists())
        self.assertIn("_auth_user_id", self.client.session)

    def test_logout_requires_post(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse("accounts:logout")).status_code, 405)
        response = self.client.post(reverse("accounts:logout"))
        self.assertRedirects(response, reverse("events:home"))
        self.assertNotIn("_auth_user_id", self.client.session)
