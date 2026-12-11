from django.conf import settings
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from django.core.mail import send_mail
from django.template.loader import render_to_string
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

COOKIE_OPTIONS = {"httponly": True, "secure": False, "samesite": "Lax"}


def get_activation_data(user):
    """Returns the base64 encoded user id and an activation token."""
    uid = urlsafe_base64_encode(force_bytes(user.pk))
    token = default_token_generator.make_token(user)
    return uid, token


def build_activation_link(uid, token):
    """Builds the frontend link that activates the account."""
    return f"{settings.FRONTEND_URL}/pages/auth/activate.html?uid={uid}&token={token}"


def send_html_email(subject, template, email, link):
    """Renders an HTML template and sends it with a plain text fallback."""
    html = render_to_string(template, {"email": email, "link": link})
    send_mail(
        subject=subject,
        message=f"{subject}: {link}",
        from_email=None,
        recipient_list=[email],
        html_message=html,
    )


def send_activation_email(email, link):
    """Sends the account activation email."""
    send_html_email("Confirm your email", "emails/activation_email.html", email, link)


def send_reset_email(email, link):
    """Sends the password reset email."""
    send_html_email(
        "Reset your Password", "emails/password_reset_email.html", email, link
    )


def get_user_from_uid(uidb64):
    """Returns the user for an encoded id or None if invalid."""
    try:
        user_id = urlsafe_base64_decode(uidb64).decode()
        return User.objects.get(pk=user_id)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        return None


def set_access_cookie(response, access_token):
    """Stores the access token as HttpOnly cookie."""
    response.set_cookie("access_token", access_token, **COOKIE_OPTIONS)


def set_auth_cookies(response, refresh):
    """Stores the access and refresh token as HttpOnly cookies."""
    set_access_cookie(response, str(refresh.access_token))
    response.set_cookie("refresh_token", str(refresh), **COOKIE_OPTIONS)


def delete_auth_cookies(response):
    """Removes both JWT cookies from the client."""
    response.delete_cookie("access_token", samesite="Lax")
    response.delete_cookie("refresh_token", samesite="Lax")


def blacklist_refresh_token(raw_token):
    """Puts the refresh token on the blacklist if it is still valid."""
    try:
        RefreshToken(raw_token).blacklist()
    except TokenError:
        pass


def build_reset_link(uid, token):
    """Builds the frontend link for the password reset page."""
    page = f"{settings.FRONTEND_URL}/pages/auth/confirm_password.html"
    return f"{page}?uid={uid}&token={token}"


def get_new_access_token(raw_token):
    """Returns a new access token or None if the refresh token is invalid."""
    try:
        return str(RefreshToken(raw_token).access_token)
    except TokenError:
        return None
