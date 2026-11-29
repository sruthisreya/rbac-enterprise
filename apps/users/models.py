"""
Custom User model with profile fields.
"""
import uuid
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UserManager(BaseUserManager):
    """Manager for the custom User model."""

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError('Email is required.')
        email = self.normalize_email(email)
        extra_fields.setdefault('is_active', True)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('is_verified', True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """
    Enterprise user model using email as the unique identifier.
    Roles and permissions are managed via the RBAC tables,
    not Django's built-in groups/permissions.
    """

    class Status(models.TextChoices):
        ACTIVE = 'active', 'Active'
        INACTIVE = 'inactive', 'Inactive'
        SUSPENDED = 'suspended', 'Suspended'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_index=True)
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20, blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    department = models.CharField(max_length=150, blank=True, null=True)
    job_title = models.CharField(max_length=150, blank=True, null=True)

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.ACTIVE, db_index=True)
    is_verified = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)       # Django admin access
    is_active = models.BooleanField(default=True)       # Django auth gate

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login_ip = models.GenericIPAddressField(blank=True, null=True)

    objects = UserManager()

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        db_table = 'users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email', 'status']),
            models.Index(fields=['status', 'is_active']),
        ]

    def __str__(self):
        return f'{self.full_name} <{self.email}>'

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'.strip()

    def activate(self):
        self.status = self.Status.ACTIVE
        self.is_active = True
        self.save(update_fields=['status', 'is_active', 'updated_at'])

    def deactivate(self):
        self.status = self.Status.INACTIVE
        self.is_active = False
        self.save(update_fields=['status', 'is_active', 'updated_at'])

    def get_roles(self):
        """Return all active roles assigned to this user."""
        return self.user_roles.filter(is_active=True).select_related('role')

    def get_role_names(self):
        return list(self.user_roles.filter(is_active=True).values_list('role__name', flat=True))

    def get_permissions(self):
        """Return all permissions this user has through any active role."""
        from apps.permissions_module.models import Permission
        return Permission.objects.filter(
            role_permissions__role__user_roles__user=self,
            role_permissions__role__user_roles__is_active=True,
            role_permissions__role__is_active=True,
            role_permissions__is_active=True,
            is_active=True,
        ).distinct()

    def has_permission(self, module_codename, action):
        """
        Check if this user has a specific permission (module + action).
        Example: user.has_permission('user_management', 'create')
        """
        return self.get_permissions().filter(
            module__codename=module_codename,
            action=action,
        ).exists()

    def has_role(self, role_name):
        return self.user_roles.filter(role__name__iexact=role_name, is_active=True).exists()

    def is_super_admin(self):
        return self.is_superuser or self.has_role('Super Admin')
