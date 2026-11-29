from rest_framework import status, filters
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from apps.authentication.permissions import IsAdminOrSuperAdmin
from .models import Module
from .serializers import ModuleSerializer, CreateModuleSerializer


def _success(data=None, message='', status_code=status.HTTP_200_OK):
    payload = {'success': True, 'message': message}
    if data is not None:
        payload['data'] = data
    return Response(payload, status=status_code)


class ModuleViewSet(ModelViewSet):
    queryset = Module.objects.filter(parent=None).prefetch_related('children').order_by('order')
    filter_backends = [filters.SearchFilter]
    search_fields = ['name', 'codename']

    def get_permissions(self):
        if self.action in ['list', 'retrieve']:
            return [IsAuthenticated()]
        return [IsAuthenticated(), IsAdminOrSuperAdmin()]

    def get_serializer_class(self):
        if self.action == 'create':
            return CreateModuleSerializer
        return ModuleSerializer

    def list(self, request, *args, **kwargs):
        queryset = self.filter_queryset(self.get_queryset())
        # Non-admin users see only their accessible modules
        if not request.user.is_super_admin() and not request.user.has_role('Admin'):
            accessible_ids = request.user.get_permissions().values_list('module_id', flat=True).distinct()
            queryset = queryset.filter(id__in=accessible_ids)
        page = self.paginate_queryset(queryset)
        serializer = ModuleSerializer(page, many=True)
        return self.get_paginated_response(serializer.data)

    def retrieve(self, request, *args, **kwargs):
        return _success(data=ModuleSerializer(self.get_object()).data)

    def create(self, request, *args, **kwargs):
        serializer = CreateModuleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        module = serializer.save()
        return _success(
            data=ModuleSerializer(module).data,
            message='Module created.',
            status_code=status.HTTP_201_CREATED,
        )

    def destroy(self, request, *args, **kwargs):
        module = self.get_object()
        if module.permissions.filter(is_active=True).exists():
            return Response(
                {'success': False, 'message': 'Cannot delete a module that has active permissions.'},
                status=400
            )
        module.delete()
        return _success(message='Module deleted.')
