"""
User management views.
All endpoints require authentication. Write operations require Admin/SuperAdmin.
"""
from django.contrib.auth import get_user_model
from rest_framework import status, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from django_filters.rest_framework import DjangoFilterBackend

from apps.authentication.permissions import IsAdminOrSuperAdmin, HasPermission, IsSuperAdmin
from apps.roles.models import Role, UserRole
from .filters import UserFilter
from .serializers import (
    UserListSerializer, UserProfileSerializer,
    CreateUserSerializer, UpdateUserSerializer,
    AdminUpdateUserSerializer, AssignRolesSerializer,
)

User = get_user_model()


def _success(data=None, message='', status_code=status.HTTP_200_OK):
    payload = {'success': True, 'message': message}
    if data is not None:
        payload['data'] = data
    return Response(payload, status=status_code)


class UserViewSet(ModelViewSet):
    """
    /api/v1/users/
    list, create, retrieve, update, partial_update, destroy — plus custom actions.
    """
    queryset = User.objects.all().prefetch_related(
        'user_roles__role'
    ).order_by('-created_at')
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_class = UserFilter
    search_fields = ['email', 'first_name', 'last_name', 'phone', 'department']
    ordering_fields = ['created_at', 'email', 'first_name', 'last_name', 'status']
    ordering = ['-created_at']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated(), HasPermission('user_management', 'view')]
        if self.action == 'create':
            return [IsAuthenticated(), HasPermission('user_management', 'create')]
        if self.action in ['update', 'partial_update', 'activate', 'deactivate', 'assign_roles', 'remove_role']:
            return [IsAuthenticated(), HasPermission('user_management', 'edit')]
        if self.action == 'destroy':
            return [IsAuthenticated(), HasPermission('user_management', 'delete')]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'create':
            return CreateUserSerializer
        if self.action in ['update', 'partial_update']:
            # Admins/super admins get the extended serializer
            if self.request.user.is_super_admin() or self.request.user.has_role('Admin'):
                return AdminUpdateUserSerializer
            return UpdateUserSerializer
        return UserListSerializer

    def get_object(self):
        obj = super().get_object()
        # Prevent non-superadmins from viewing/editing superusers
        if obj.is_superuser and not self.request.user.is_superuser:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied('You cannot manage this account.')
        return obj

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        # Exclude Django superusers from non-superuser views
        if not request.user.is_superuser:
            queryset = queryset.filter(is_superuser=False)
        page = self.paginate_queryset(queryset)
        serializer = UserListSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        user = self.get_object()
        serializer = UserProfileSerializer(user)
        return _success(data=serializer.data)

    def create(self, request, *args, **kwargs):
        serializer = CreateUserSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return _success(
            data=UserProfileSerializer(user).data,
            message='User created successfully.',
            status_code=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        user = self.get_object()
        serializer = self.get_serializer(user, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return _success(data=UserProfileSerializer(user).data, message='User updated.')

    def destroy(self, request, *args, **kwargs):
        user = self.get_object()
        if user == request.user:
            return Response({'success': False, 'message': 'You cannot delete your own account.'}, status=400)
        user.delete()
        return _success(message='User deleted.')

    @action(detail=True, methods=['post'], url_path='activate')
    def activate(self, request, pk=None):
        user = self.get_object()
        user.activate()
        return _success(message=f'{user.full_name} has been activated.')

    @action(detail=True, methods=['post'], url_path='deactivate')
    def deactivate(self, request, pk=None):
        user = self.get_object()
        if user == request.user:
            return Response({'success': False, 'message': 'You cannot deactivate yourself.'}, status=400)
        user.deactivate()
        return _success(message=f'{user.full_name} has been deactivated.')

    @action(detail=True, methods=['post'], url_path='assign-roles')
    def assign_roles(self, request, pk=None):
        user = self.get_object()
        serializer = AssignRolesSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        role_ids = serializer.validated_data['role_ids']

        # Prevent privilege escalation: non-superadmins cannot assign Super Admin role
        if not request.user.is_superuser:
            super_admin_roles = Role.objects.filter(id__in=role_ids, codename='super_admin')
            if super_admin_roles.exists():
                return Response({'success': False, 'message': 'You cannot assign Super Admin role.'}, status=403)

        for role_id in role_ids:
            role = Role.objects.get(id=role_id)
            UserRole.objects.get_or_create(user=user, role=role, defaults={'assigned_by': request.user})

        # Reactivate any previously deactivated assignments
        UserRole.objects.filter(user=user, role_id__in=role_ids).update(is_active=True)
        return _success(data=UserProfileSerializer(user).data, message='Roles assigned successfully.')

    @action(detail=True, methods=['delete'], url_path=r'remove-role/(?P<role_id>[^/.]+)')
    def remove_role(self, request, pk=None, role_id=None):
        user = self.get_object()
        try:
            ur = UserRole.objects.get(user=user, role_id=role_id)
            ur.delete()
        except UserRole.DoesNotExist:
            return Response({'success': False, 'message': 'Role assignment not found.'}, status=404)
        return _success(message='Role removed from user.')

    @action(detail=True, methods=['get'], url_path='permissions')
    def user_permissions(self, request, pk=None):
        user = self.get_object()
        if user.is_super_admin():
            return _success(data={'permissions': ['*'], 'is_super_admin': True})
        permissions = list(user.get_permissions().values('codename', 'module__name', 'action'))
        return _success(data={'permissions': permissions, 'is_super_admin': False})
