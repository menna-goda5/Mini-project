"""
Models for the authentication app.

We reuse Django's built-in `User` model (table: auth_user) for
username/password authentication - it already stores username,
a securely-hashed password, email, etc. in PostgreSQL.

UserProfile simply extends it with extra fields needed for
Google Sign-In (so we can tell whether a user signed up with a
password, with Google, or both).
"""

from django.contrib.auth.models import User
from django.db import models


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    google_id = models.CharField(max_length=255, blank=True, null=True, unique=True)
    auth_provider = models.CharField(
        max_length=20,
        choices=[('password', 'Password'), ('google', 'Google')],
        default='password',
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} ({self.auth_provider})"
