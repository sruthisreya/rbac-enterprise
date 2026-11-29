"""
Reusable DRF permission classes for role and permission checking.
Use these on any ViewSet instead of writing per-view authorization logic.

Usage examples:
    permission_classes = [IsAuthenticated, HasPermission('user_management', 'view')]
    permission_classes = [IsAuthenticated, HasRole('Super Admin', 'Admin')]
    permission_classes = [IsAuthenticated, IsSuperAdmin]
"""
from rest_framework.permissions import BasePermission


class IsSuperAdmin(BasePermission):
    """Allow access only to Super Admins (or Django superusers)."""
    message = 'Super Admin access required.'

    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_super_admin())


class IsAdminOrSuperAdmin(BasePermission):
    """Allow access to Admins and Super Admins."""
    message = 'Admin access required.'

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        return request.user.is_super_admin() or request.user.has_role('Admin')


class IsActiveUser(BasePermission):
    """Ensure the user account is active (not deactivated or suspended)."""
    message = 'Your account is inactive or suspended.'

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.is_active
            and request.user.status == 'active'
        )


class HasPermission(BasePermission):
    """
    Factory: returns a permission class that checks for a specific module+action.

    Example:
        HasPermission('user_management', 'create')
    """
    message = 'You do not have permission to perform this action.'

    def __init_subclass__(cls, module_codename=None, action=None, **kwargs):
        super().__init_subclass__(**kwargs)
        cls._module = module_codename
        cls._action = action

    def __init__(self, module_codename=None, action=None):
        # Support both class-level and instance-level configuration
        self._module = module_codename or getattr(self.__class__, '_module', None)
        self._action = action or getattr(self.__class__, '_action', None)

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        # Super admins bypass all permission checks
        if request.user.is_super_admin():
            return True
        if not self._module or not self._action:
            return False
        return request.user.has_permission(self._module, self._action)


class HasRole(BasePermission):
    """
    Factory: returns a permission class that checks if user has ANY of the given roles.

    Example:
        HasRole('Manager', 'Admin')
    """
    message = 'You do not have the required role.'

    def __init__(self, *role_names):
        self._roles = role_names

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.user.is_super_admin():
            return True
        return any(request.user.has_role(role) for role in self._roles)


def permission_required(module_codename, action):
    """
    Shorthand factory that returns a fully configured HasPermission class.
    Avoids instantiation boilerplate in ViewSets.

    Usage:
        permission_classes = [IsAuthenticated, permission_required('reports', 'export')]
    """
    class _Permission(HasPermission):
        pass
    _Permission._module = module_codename
    _Permission._action = action
    return _Permission
