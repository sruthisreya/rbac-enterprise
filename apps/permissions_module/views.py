from rest_framework import status, filters
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet
from rest_framework.views import APIView

from apps.authentication.permissions import HasPermission, IsAdminOrSuperAdmin
from apps.modules.models import Module
from .models import Permission
from .serializers import PermissionSerializer, CreatePermissionSerializer, PermissionsByModuleSerializer


def _success(data=None, message='', status_code=status.HTTP_200_OK):
    payload = {'success': True, 'message': message}
    if data is not None:
        payload['data'] = data
    return Response(payload, status=status_code)


class PermissionViewSet(ModelViewSet):
    queryset = Permission.objects.select_related('module').all()
    filter_backends = [filters.SearchFilter]
    search_fields = ['codename', 'module__name', 'action']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated(), HasPermission('permission_management', 'view')]
        return [IsAuthenticated(), IsAdminOrSuperAdmin()]

    def get_serializer_class(self):
        if self.action == 'create':
            return CreatePermissionSerializer
        return PermissionSerializer

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        page = self.paginate_queryset(queryset)
        serializer = PermissionSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        return _success(data=PermissionSerializer(self.get_object()).data)

    def create(self, request, *args, **kwargs):
        serializer = CreatePermissionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        perm = serializer.save()
        return _success(
            data=PermissionSerializer(perm).data,
            message='Permission created.',
            status_code=status.HTTP_201_CREATED,
        )

    def destroy(self, request, *args, **kwargs):
        perm = self.get_object()
        # Check no active role uses this permission
        if perm.role_permissions.filter(is_active=True).exists():
            return Response(
                {'success': False, 'message': 'Cannot delete a permission assigned to active roles.'},
                status=400
            )
        perm.delete()
        return _success(message='Permission deleted.')


class PermissionsByModuleView(APIView):
    """GET /api/v1/permissions/by-module/ — returns all permissions grouped by module."""
    permission_classes = [IsAuthenticated]

    def get(self, request):
        modules = Module.objects.filter(is_active=True).prefetch_related('permissions').order_by('order')
        serializer = PermissionsByModuleSerializer(modules, many=True)
        return _success(data=serializer.data)
