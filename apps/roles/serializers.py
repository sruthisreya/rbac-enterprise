from rest_framework import serializers
from django.utils.text import slugify
from .models import Role, UserRole, RolePermission
from apps.permissions_module.models import Permission


class PermissionMinimalSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    codename = serializers.CharField()
    action = serializers.CharField()
    module_name = serializers.SerializerMethodField()

    def get_module_name(self, obj):
        return obj.module.name if hasattr(obj, 'module') else ''


class RoleListSerializer(serializers.ModelSerializer):
    permission_count = serializers.SerializerMethodField()
    user_count = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ['id', 'name', 'codename', 'description', 'is_system', 'is_active',
                  'permission_count', 'user_count', 'created_at']

    def get_permission_count(self, obj):
        return obj.role_permissions.filter(is_active=True).count()

    def get_user_count(self, obj):
        return obj.user_roles.filter(is_active=True).count()


class RoleDetailSerializer(serializers.ModelSerializer):
    permissions = serializers.SerializerMethodField()

    class Meta:
        model = Role
        fields = ['id', 'name', 'codename', 'description', 'is_system', 'is_active',
                  'permissions', 'created_at', 'updated_at']

    def get_permissions(self, obj):
        rp = obj.role_permissions.filter(is_active=True).select_related('permission__module')
        return [
            {
                'id': str(r.permission.id),
                'codename': r.permission.codename,
                'action': r.permission.action,
                'module': r.permission.module.name,
                'module_codename': r.permission.module.codename,
            }
            for r in rp
        ]


class CreateRoleSerializer(serializers.ModelSerializer):
    permission_ids = serializers.ListField(
        child=serializers.UUIDField(), write_only=True, required=False, default=list
    )

    class Meta:
        model = Role
        fields = ['name', 'description', 'permission_ids']

    def validate_name(self, value):
        if Role.objects.filter(name__iexact=value).exists():
            raise serializers.ValidationError('A role with this name already exists.')
        return value

    def create(self, validated_data):
        permission_ids = validated_data.pop('permission_ids', [])
        requester = self.context['request'].user

        # Auto-generate codename
        validated_data['codename'] = slugify(validated_data['name']).replace('-', '_')
        validated_data['created_by'] = requester

        role = Role.objects.create(**validated_data)

        for perm_id in permission_ids:
            try:
                perm = Permission.objects.get(id=perm_id, is_active=True)
                RolePermission.objects.get_or_create(role=role, permission=perm, defaults={'granted_by': requester})
            except Permission.DoesNotExist:
                pass

        return role


class UpdateRoleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ['name', 'description', 'is_active']


class AssignPermissionsSerializer(serializers.Serializer):
    permission_ids = serializers.ListField(child=serializers.UUIDField(), min_length=1)

    def validate_permission_ids(self, value):
        perms = Permission.objects.filter(id__in=value, is_active=True)
        if perms.count() != len(value):
            raise serializers.ValidationError('One or more permission IDs are invalid.')
        return value
