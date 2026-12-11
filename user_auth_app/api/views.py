import django_rq
from django.contrib.auth.models import User
from django.contrib.auth.tokens import default_token_generator
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken

from user_auth_app.utils import (
    blacklist_refresh_token,
    build_activation_link,
    build_reset_link,
    delete_auth_cookies,
    get_activation_data,
    get_new_access_token,
    get_user_from_uid,
    send_activation_email,
    send_reset_email,
    set_access_cookie,
    set_auth_cookies,
)
from .serializers import (
    LoginSerializer,
    PasswordConfirmSerializer,
    PasswordResetSerializer,
    RegistrationSerializer,
)

MISSING_TOKEN = {"detail": "Refresh token missing."}
INVALID_TOKEN = {"detail": "Invalid refresh token."}
LOGOUT_SUCCESS = {
    "detail": "Logout successful! All tokens will be deleted. "
    "Refresh token is now invalid."
}
ACTIVATION_FAILED = {"message": "Activation failed."}
ACTIVATION_SUCCESS = {"message": "Account successfully activated."}
RESET_SENT = {"detail": "An email has been sent to reset your password."}
RESET_FAILED = {"detail": "Reset failed."}
RESET_SUCCESS = {"detail": "Your Password has been successfully reset."}


class RegistrationView(APIView):
    """Registers a new inactive user and sends an activation email."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = RegistrationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        uid, token = get_activation_data(user)
        link = build_activation_link(uid, token)
        django_rq.enqueue(send_activation_email, user.email, link)
        data = {"user": {"id": user.id, "email": user.email}, "token": token}
        return Response(data, status=status.HTTP_201_CREATED)


class ActivateAccountView(APIView):
    """Activates a user account with the uid and token from the email."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, uidb64, token):
        user = get_user_from_uid(uidb64)
        if user is None or not default_token_generator.check_token(user, token):
            return Response(ACTIVATION_FAILED, status=status.HTTP_400_BAD_REQUEST)
        user.is_active = True
        user.save()
        return Response(ACTIVATION_SUCCESS, status=status.HTTP_200_OK)


class LoginView(APIView):
    """Logs a user in and sets the JWT cookies."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data["user"]
        user_data = {"id": user.id, "username": user.username}
        data = {"detail": "Login successful", "user": user_data}
        response = Response(data, status=status.HTTP_200_OK)
        set_auth_cookies(response, RefreshToken.for_user(user))
        return response


class LogoutView(APIView):
    """Blacklists the refresh token and deletes the JWT cookies."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        refresh_token = request.COOKIES.get("refresh_token")
        if refresh_token is None:
            return Response(MISSING_TOKEN, status=status.HTTP_400_BAD_REQUEST)
        blacklist_refresh_token(refresh_token)
        response = Response(LOGOUT_SUCCESS, status=status.HTTP_200_OK)
        delete_auth_cookies(response)
        return response


class CookieTokenRefreshView(APIView):
    """Issues a new access token from the refresh token cookie."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        refresh_token = request.COOKIES.get("refresh_token")
        if refresh_token is None:
            return Response(MISSING_TOKEN, status=status.HTTP_400_BAD_REQUEST)
        access_token = get_new_access_token(refresh_token)
        if access_token is None:
            return Response(INVALID_TOKEN, status=status.HTTP_401_UNAUTHORIZED)
        data = {"detail": "Token refreshed", "access": access_token}
        response = Response(data, status=status.HTTP_200_OK)
        set_access_cookie(response, access_token)
        return response


class PasswordResetView(APIView):
    """Sends a password reset link if the email belongs to a user."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = PasswordResetSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = User.objects.filter(email=serializer.validated_data["email"]).first()
        if user is not None:
            uid, token = get_activation_data(user)
            link = build_reset_link(uid, token)
            django_rq.enqueue(send_reset_email, user.email, link)
        return Response(RESET_SENT, status=status.HTTP_200_OK)


class PasswordConfirmView(APIView):
    """Sets a new password with the uid and token from the email."""

    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request, uidb64, token):
        user = get_user_from_uid(uidb64)
        if user is None or not default_token_generator.check_token(user, token):
            return Response(RESET_FAILED, status=status.HTTP_400_BAD_REQUEST)
        serializer = PasswordConfirmSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user.set_password(serializer.validated_data["new_password"])
        user.save()
        return Response(RESET_SUCCESS, status=status.HTTP_200_OK)
