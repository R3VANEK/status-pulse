from rest_framework import serializers

from accounts.infrastructure.models import User as UserModel


class CredentialsSerializer(serializers.Serializer):
    """Request body of /registration."""

    email = serializers.CharField(max_length=254)
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    username = serializers.CharField(max_length=150, required=False)
    firstName = serializers.CharField(max_length=150, required=False, allow_blank=True)
    surname = serializers.CharField(max_length=150, required=False, allow_blank=True)
    phoneNumber = serializers.CharField(max_length=20, required=False, allow_blank=True)

    def validate_username(self, value):
        if UserModel.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("This username is already taken.")
        return value


class LoginSerializer(serializers.Serializer):
    """Accept the old email key and the username/email identifier used by the UI."""

    identifier = serializers.CharField(max_length=254, required=False)
    email = serializers.CharField(max_length=254, required=False)
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        identifier = attrs.get("identifier") or attrs.get("email")
        if not identifier:
            raise serializers.ValidationError({"identifier": "This field is required."})
        attrs["identifier"] = identifier
        return attrs


class RefreshSerializer(serializers.Serializer):
    """Request body of /refresh."""

    refresh = serializers.CharField()


class AuthStatusSerializer(serializers.Serializer):
    """Response body for a session created in HttpOnly cookies."""

    authenticated = serializers.BooleanField(read_only=True)
