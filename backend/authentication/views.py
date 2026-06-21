"""
API views consumed by the Flutter app.

Endpoints (all under /api/auth/):
  POST register/       -> create a demo user (username + password)
  POST login/           -> validate username/password against PostgreSQL
  POST google-login/    -> verify a Google ID token and log the user in
  POST logout/          -> delete the auth token
  GET  me/               -> return the currently logged-in user's info
"""

from django.contrib.auth import authenticate
from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.authtoken.models import Token
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from .models import UserProfile
from .serializers import GoogleLoginSerializer, LoginSerializer, RegisterSerializer


@api_view(['POST'])
@permission_classes([AllowAny])
def register_view(request):
    """
    Creates a new user with a username and password.
    Useful for quickly creating a test account to log in with.
    """
    serializer = RegisterSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'success': False, 'message': 'Invalid data.', 'errors': serializer.errors},
            status=status.HTTP_400_BAD_REQUEST,
        )

    data = serializer.validated_data
    user = User.objects.create_user(
        username=data['username'],
        password=data['password'],
        email=data.get('email', ''),
    )
    UserProfile.objects.create(user=user, auth_provider='password')
    token, _ = Token.objects.get_or_create(user=user)

    return Response(
        {
            'success': True,
            'message': 'User registered successfully.',
            'token': token.key,
            'user': {'id': user.id, 'username': user.username, 'email': user.email},
        },
        status=status.HTTP_201_CREATED,
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def login_view(request):
    """
    Validates username/password credentials against PostgreSQL
    (via Django's auth system) and returns an auth token on success.
    """
    serializer = LoginSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'success': False, 'message': 'Username and password are required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    username = serializer.validated_data['username']
    password = serializer.validated_data['password']

    # authenticate() checks the username + hashed password against the DB
    user = authenticate(request, username=username, password=password)

    if user is None:
        return Response(
            {'success': False, 'message': 'Invalid username or password.'},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    token, _ = Token.objects.get_or_create(user=user)

    return Response(
        {
            'success': True,
            'message': 'Login successful.',
            'token': token.key,
            'user': {'id': user.id, 'username': user.username, 'email': user.email},
        },
        status=status.HTTP_200_OK,
    )


@api_view(['POST'])
@permission_classes([AllowAny])
def google_login_view(request):
    """
    Verifies the Google ID token sent by the Flutter app (after the user
    signs in with the google_sign_in package), then logs the user in -
    creating an account automatically the first time they sign in.
    """
    from django.conf import settings
    from google.oauth2 import id_token as google_id_token
    from google.auth.transport import requests as google_requests

    serializer = GoogleLoginSerializer(data=request.data)
    if not serializer.is_valid():
        return Response(
            {'success': False, 'message': 'A Google id_token is required.'},
            status=status.HTTP_400_BAD_REQUEST,
        )

    token_str = serializer.validated_data['id_token']

    try:
        idinfo = google_id_token.verify_oauth2_token(
            token_str, google_requests.Request(), settings.GOOGLE_CLIENT_ID
        )
    except ValueError:
        return Response(
            {'success': False, 'message': 'Invalid Google token.'},
            status=status.HTTP_401_UNAUTHORIZED,
        )

    google_id = idinfo['sub']
    email = idinfo.get('email', '')
    name = idinfo.get('name', email.split('@')[0] if email else f'google_{google_id[:8]}')

    # Find an existing profile linked to this Google account, or create one
    profile = UserProfile.objects.filter(google_id=google_id).first()

    if profile:
        user = profile.user
    else:
        # First time this Google account logs in -> create a local user record
        username = email if email else f'google_{google_id[:8]}'
        user, _ = User.objects.get_or_create(
            username=username, defaults={'email': email, 'first_name': name}
        )
        UserProfile.objects.update_or_create(
            user=user, defaults={'google_id': google_id, 'auth_provider': 'google'}
        )

    token, _ = Token.objects.get_or_create(user=user)

    return Response(
        {
            'success': True,
            'message': 'Google login successful.',
            'token': token.key,
            'user': {'id': user.id, 'username': user.username, 'email': user.email},
        },
        status=status.HTTP_200_OK,
    )


@api_view(['POST'])
@permission_classes([IsAuthenticated])
def logout_view(request):
    """Deletes the user's auth token, effectively logging them out."""
    request.user.auth_token.delete()
    return Response({'success': True, 'message': 'Logged out.'}, status=status.HTTP_200_OK)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def me_view(request):
    """Returns the currently authenticated user's info (used by the Home screen)."""
    user = request.user
    return Response(
        {'success': True, 'user': {'id': user.id, 'username': user.username, 'email': user.email}}
    )
