from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework import serializers

GENERIC_ERROR = "Bitte überprüfe deine Eingaben und versuche es erneut."


class RegistrationSerializer(serializers.Serializer):
    """Validates registration data and creates an inactive user."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    confirmed_password = serializers.CharField(write_only=True)

    def validate_email(self, value):
        """Rejects an email that is already registered."""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError(GENERIC_ERROR)
        return value

    def validate(self, data):
        """Checks that both passwords match."""
        if data["password"] != data["confirmed_password"]:
            raise serializers.ValidationError(GENERIC_ERROR)
        return data

    def create(self, validated_data):
        """Creates an inactive user with the email as username."""
        return User.objects.create_user(
            username=validated_data["email"],
            email=validated_data["email"],
            password=validated_data["password"],
            is_active=False,
        )


class LoginSerializer(serializers.Serializer):
    """Validates login data and returns the authenticated user."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, data):
        """Authenticates the user with email and password."""
        user = authenticate(username=data["email"], password=data["password"])
        if user is None:
            raise serializers.ValidationError(GENERIC_ERROR)
        data["user"] = user
        return data


class PasswordResetSerializer(serializers.Serializer):
    """Validates the email for a password reset request."""

    email = serializers.EmailField()


class PasswordConfirmSerializer(serializers.Serializer):
    """Validates the new password and its confirmation."""

    new_password = serializers.CharField(write_only=True)
    confirm_password = serializers.CharField(write_only=True)

    def validate(self, data):
        """Checks that both new passwords match."""
        if data["new_password"] != data["confirm_password"]:
            raise serializers.ValidationError(GENERIC_ERROR)
        return data
