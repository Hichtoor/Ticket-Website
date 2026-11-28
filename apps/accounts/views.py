from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login, logout
from django.shortcuts import redirect, render, resolve_url
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from apps.events.models import Event

from .forms import LoginForm, RegisterForm

AUTH_BACKEND = "apps.accounts.backends.PhoneOrEmailBackend"


def _redirect_target(request):
    """Return a safe post-login URL taken from ?next= / hidden input."""
    candidate = request.POST.get("next") or request.GET.get("next") or ""
    if candidate and url_has_allowed_host_and_scheme(
        candidate,
        allowed_hosts={request.get_host()},
        require_https=request.is_secure(),
    ):
        return candidate
    return resolve_url(settings.LOGIN_REDIRECT_URL)


def _auth_context(request, form):
    showcase = Event.objects.published().upcoming().select_related("category")[:3]
    return {
        "form": form,
        "next": request.POST.get("next") or request.GET.get("next") or "",
        "showcase_events": showcase,
    }


@require_http_methods(["GET", "POST"])
def login_view(request):
    if request.user.is_authenticated:
        return redirect(_redirect_target(request))

    if request.method == "POST":
        form = LoginForm(request.POST, request=request)
        if form.is_valid():
            login(request, form.user)
            if not form.cleaned_data["remember"]:
                request.session.set_expiry(0)  # expires when the browser closes
            return redirect(_redirect_target(request))
    else:
        form = LoginForm(request=request)

    return render(request, "accounts/login.html", _auth_context(request, form))


@require_http_methods(["GET", "POST"])
def register_view(request):
    if request.user.is_authenticated:
        return redirect(_redirect_target(request))

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user, backend=AUTH_BACKEND)
            messages.success(request, "Your account has been created.")
            return redirect(_redirect_target(request))
    else:
        form = RegisterForm()

    return render(request, "accounts/register.html", _auth_context(request, form))


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "You have been signed out.")
    return redirect(settings.LOGOUT_REDIRECT_URL)
