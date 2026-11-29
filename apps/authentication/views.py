"""
Authentication views: register, login, logout, token refresh,
change password, forgot/reset password, email verification.
"""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.template.loader import render_to_string
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.exceptions import TokenError

from .models import PasswordResetToken, EmailVerificationToken
from .serializers import (
    RegisterSerializer, LoginSerializer, ChangePasswordSerializer,
    ForgotPasswordSerializer, ResetPasswordSerializer,
    VerifyEmailSerializer, LogoutSerializer,
)

User = get_user_model()


def _success(data=None, message='', status_code=status.HTTP_200_OK):
    payload = {'success': True, 'message': message}
    if data is not None:
        payload['data'] = data
    return Response(payload, status=status_code)


class RegisterView(APIView):
    """POST /api/v1/auth/register/"""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()

        # Assign default 'Employee' role
        _assign_default_role(user)

        # Send verification email
        _send_verification_email(user)

        # Issue tokens
        tokens = _get_tokens(user)
        return _success(
            data=tokens,
            message='Registration successful. Please verify your email.',
            status_code=status.HTTP_201_CREATED,
        )


class LoginView(APIView):
    """POST /api/v1/auth/login/"""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = LoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']

        # Store IP
        ip = _get_client_ip(request)
        if ip:
            user.last_login_ip = ip
            user.save(update_fields=['last_login_ip'])

        tokens = _get_tokens(user)
        return _success(data=tokens, message='Login successful.')


class LogoutView(APIView):
    """POST /api/v1/auth/logout/ — blacklist the refresh token."""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = LogoutSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            token = RefreshToken(serializer.validated_data['refresh'])
            token.blacklist()
        except TokenError:
            pass  # Already blacklisted or invalid — still counts as logged out
        return _success(message='Logged out successfully.')


class TokenRefreshView(APIView):
    """POST /api/v1/auth/token/refresh/"""
    permission_classes = [AllowAny]

    def post(self, request):
        refresh_token = request.data.get('refresh')
        if not refresh_token:
            return Response(
                {'success': False, 'message': 'Refresh token is required.'},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            token = RefreshToken(refresh_token)
            access = str(token.access_token)
            new_refresh = str(token)
            return _success(data={'access': access, 'refresh': new_refresh})
        except TokenError as e:
            return Response(
                {'success': False, 'message': str(e)},
                status=status.HTTP_401_UNAUTHORIZED
            )


class ChangePasswordView(APIView):
    """POST /api/v1/auth/change-password/"""
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = ChangePasswordSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = request.user
        user.set_password(serializer.validated_data['new_password'])
        user.save(update_fields=['password'])
        return _success(message='Password changed successfully.')


class ForgotPasswordView(APIView):
    """POST /api/v1/auth/forgot-password/"""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        email = serializer.validated_data['email'].lower().strip()

        try:
            user = User.objects.get(email=email)
            # Invalidate previous tokens
            user.password_reset_tokens.filter(is_used=False).update(is_used=True)
            token_obj = PasswordResetToken.objects.create(user=user)
            _send_password_reset_email(user, token_obj.token)
        except User.DoesNotExist:
            pass  # Don't reveal whether email exists

        return _success(message='If that email exists, a password reset link has been sent.')


class ResetPasswordView(APIView):
    """POST /api/v1/auth/reset-password/"""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = ResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        reset_token = serializer.validated_data['reset_token']
        user = reset_token.user
        user.set_password(serializer.validated_data['new_password'])
        user.save(update_fields=['password'])
        reset_token.is_used = True
        reset_token.save(update_fields=['is_used'])
        return _success(message='Password has been reset successfully. You can now log in.')


class VerifyEmailView(APIView):
    """POST /api/v1/auth/verify-email/"""
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = VerifyEmailSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        token_obj = serializer.validated_data['token']
        user = token_obj.user
        user.is_verified = True
        user.save(update_fields=['is_verified'])
        token_obj.is_used = True
        token_obj.save(update_fields=['is_used'])
        return _success(message='Email verified successfully.')


class MeView(APIView):
    """GET /api/v1/auth/me/ — current user profile with roles and permissions."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        from apps.users.serializers import UserProfileSerializer
        serializer = UserProfileSerializer(request.user)
        return _success(data=serializer.data)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _get_tokens(user):
    refresh = RefreshToken.for_user(user)
    from apps.users.serializers import UserProfileSerializer
    return {
        'access': str(refresh.access_token),
        'refresh': str(refresh),
        'user': UserProfileSerializer(user).data,
    }


def _get_client_ip(request):
    x_forwarded = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded:
        return x_forwarded.split(',')[0].strip()
    return request.META.get('REMOTE_ADDR')


def _assign_default_role(user):
    """Assign 'Employee' role to newly registered users."""
    from apps.roles.models import Role, UserRole
    try:
        role = Role.objects.get(codename='employee')
        UserRole.objects.get_or_create(user=user, role=role)
    except Role.DoesNotExist:
        pass  # Role not seeded yet — safe to ignore during registration


def _send_verification_email(user):
    token_obj = EmailVerificationToken.objects.create(user=user)
    verification_url = f"{settings.FRONTEND_URL}/verify-email?token={token_obj.token}"
    send_mail(
        subject='Verify your email — RBAC Enterprise',
        message=f'Hi {user.first_name},\n\nVerify your email: {verification_url}\n\nThis link expires in 24 hours.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=True,
    )


def _send_password_reset_email(user, token):
    reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
    send_mail(
        subject='Reset your password — RBAC Enterprise',
        message=f'Hi {user.first_name},\n\nReset your password: {reset_url}\n\nThis link expires in 1 hour.',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[user.email],
        fail_silently=True,
    )
