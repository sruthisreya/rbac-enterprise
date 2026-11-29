"""
Role management views.
"""
from rest_framework import status, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from apps.authentication.permissions import HasPermission
from apps.permissions_module.models import Permission
from .models import Role, RolePermission
from .serializers import (
    RoleListSerializer, RoleDetailSerializer,
    CreateRoleSerializer, UpdateRoleSerializer,
    AssignPermissionsSerializer,
)


def _success(data=None, message='', status_code=status.HTTP_200_OK):
    payload = {'success': True, 'message': message}
    if data is not None:
        payload['data'] = data
    return Response(payload, status=status_code)


class RoleViewSet(ModelViewSet):
    queryset = Role.objects.all().prefetch_related('role_permissions__permission__module')
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['name', 'description']
    ordering_fields = ['name', 'created_at']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated(), HasPermission('role_management', 'view')]
        if self.action == 'create':
            return [IsAuthenticated(), HasPermission('role_management', 'create')]
        if self.action in ['update', 'partial_update', 'assign_permissions', 'remove_permission', 'toggle_status']:
            return [IsAuthenticated(), HasPermission('role_management', 'edit')]
        if self.action == 'destroy':
            return [IsAuthenticated(), HasPermission('role_management', 'delete')]
        return [IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'create':
            return CreateRoleSerializer
        if self.action in ['update', 'partial_update']:
            return UpdateRoleSerializer
        if self.action == 'retrieve':
            return RoleDetailSerializer
        return RoleListSerializer

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        serializer = RoleListSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        role = self.get_object()
        return _success(data=RoleDetailSerializer(role).data)

    def create(self, request, *args, **kwargs):
        serializer = CreateRoleSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        role = serializer.save()
        return _success(
            data=RoleDetailSerializer(role).data,
            message='Role created successfully.',
            status_code=status.HTTP_201_CREATED,
        )

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)
        role = self.get_object()
        if role.is_system and not request.user.is_superuser:
            return Response({'success': False, 'message': 'System roles cannot be modified.'}, status=403)
        serializer = UpdateRoleSerializer(role, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return _success(data=RoleDetailSerializer(role).data, message='Role updated.')

    def destroy(self, request, *args, **kwargs):
        role = self.get_object()
        if role.is_system:
            return Response({'success': False, 'message': 'System roles cannot be deleted.'}, status=403)
        if role.user_roles.filter(is_active=True).exists():
            return Response(
                {'success': False, 'message': 'Cannot delete a role that is assigned to active users.'},
                status=400
            )
        role.delete()
        return _success(message='Role deleted.')

    @action(detail=True, methods=['post'], url_path='assign-permissions')
    def assign_permissions(self, request, pk=None):
        role = self.get_object()
        serializer = AssignPermissionsSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        perm_ids = serializer.validated_data['permission_ids']

        for perm_id in perm_ids:
            perm = Permission.objects.get(id=perm_id)
            RolePermission.objects.get_or_create(
                role=role, permission=perm,
                defaults={'granted_by': request.user, 'is_active': True}
            )
        # Reactivate any previously deactivated
        RolePermission.objects.filter(role=role, permission_id__in=perm_ids).update(is_active=True)
        return _success(data=RoleDetailSerializer(role).data, message='Permissions assigned.')

    @action(detail=True, methods=['delete'], url_path=r'remove-permission/(?P<permission_id>[^/.]+)')
    def remove_permission(self, request, pk=None, permission_id=None):
        role = self.get_object()
        try:
            rp = RolePermission.objects.get(role=role, permission_id=permission_id)
            rp.delete()
        except RolePermission.DoesNotExist:
            return Response({'success': False, 'message': 'Permission not assigned to this role.'}, status=404)
        return _success(message='Permission removed from role.')

    @action(detail=True, methods=['post'], url_path='toggle-status')
    def toggle_status(self, request, pk=None):
        role = self.get_object()
        if role.is_system:
            return Response({'success': False, 'message': 'Cannot toggle system role status.'}, status=403)
        role.is_active = not role.is_active
        role.save(update_fields=['is_active', 'updated_at'])
        return _success(message=f'Role {"activated" if role.is_active else "deactivated"}.')
