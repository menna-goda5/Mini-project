"""
Serializers validate incoming JSON from the Flutter app before
any business logic in views.py touches it.
"""

from django.contrib.auth.models import User
from rest_framework import serializers


class RegisterSerializer(serializers.Serializer):
    """Used to create a test user (username/password) for this demo project."""
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True, min_length=4)
    email = serializers.EmailField(required=False, allow_blank=True)

    def validate_username(self, value):
        if User.objects.filter(username=value).exists():
            raise serializers.ValidationError("This username is already taken.")
        return value


class LoginSerializer(serializers.Serializer):
    """Used by the Flutter Login screen's username/password form."""
    username = serializers.CharField(max_length=150)
    password = serializers.CharField(write_only=True)


class GoogleLoginSerializer(serializers.Serializer):
    """Used when the Flutter app sends back the Google ID token."""
    id_token = serializers.CharField()
