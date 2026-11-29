from rest_framework import serializers
from apps.modules.models import Module
from .models import Permission


class PermissionSerializer(serializers.ModelSerializer):
    module_name = serializers.CharField(source='module.name', read_only=True)
    module_codename = serializers.CharField(source='module.codename', read_only=True)

    class Meta:
        model = Permission
        fields = ['id', 'module', 'module_name', 'module_codename',
                  'action', 'codename', 'description', 'is_active', 'created_at']
        read_only_fields = ['codename', 'created_at']


class CreatePermissionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permission
        fields = ['module', 'action', 'description']

    def validate(self, attrs):
        if Permission.objects.filter(module=attrs['module'], action=attrs['action']).exists():
            raise serializers.ValidationError(
                f"Permission '{attrs['action']}' on '{attrs['module'].name}' already exists."
            )
        return attrs


class PermissionsByModuleSerializer(serializers.Serializer):
    """Group permissions by module — used in role assignment UI."""
    module_id = serializers.UUIDField(source='id')
    module_name = serializers.CharField(source='name')
    module_codename = serializers.CharField(source='codename')
    permissions = serializers.SerializerMethodField()

    def get_permissions(self, module):
        perms = module.permissions.filter(is_active=True)
        return PermissionSerializer(perms, many=True).data
