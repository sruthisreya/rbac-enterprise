"""
User serializers.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from apps.roles.models import Role, UserRole

User = get_user_model()


class RoleMinimalSerializer(serializers.Serializer):
    id = serializers.UUIDField()
    name = serializers.CharField()
    codename = serializers.CharField()


class UserProfileSerializer(serializers.ModelSerializer):
    """Full profile — returned on login/me. Includes roles and permissions."""
    full_name = serializers.CharField(read_only=True)
    roles = serializers.SerializerMethodField()
    permissions = serializers.SerializerMethodField()
    accessible_modules = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'first_name', 'last_name', 'full_name',
            'phone', 'avatar', 'department', 'job_title',
            'status', 'is_verified', 'created_at', 'last_login_ip',
            'roles', 'permissions', 'accessible_modules',
        ]
        read_only_fields = ['id', 'email', 'created_at', 'last_login_ip']

    def get_roles(self, obj):
        user_roles = obj.user_roles.filter(is_active=True).select_related('role')
        return [{'id': ur.role.id, 'name': ur.role.name, 'codename': ur.role.codename} for ur in user_roles]

    def get_permissions(self, obj):
        if obj.is_super_admin():
            return ['*']  # Wildcard: super admin has all permissions
        return list(obj.get_permissions().values_list('codename', flat=True))

    def get_accessible_modules(self, obj):
        if obj.is_super_admin():
            from apps.modules.models import Module
            modules = Module.objects.filter(is_active=True).order_by('order')
            return [{'id': str(m.id), 'name': m.name, 'codename': m.codename, 'icon': m.icon} for m in modules]

        from apps.modules.models import Module
        module_ids = obj.get_permissions().values_list('module_id', flat=True).distinct()
        modules = Module.objects.filter(id__in=module_ids, is_active=True).order_by('order')
        return [{'id': str(m.id), 'name': m.name, 'codename': m.codename, 'icon': m.icon} for m in modules]


class UserListSerializer(serializers.ModelSerializer):
    """Compact listing — used in paginated user lists."""
    full_name = serializers.CharField(read_only=True)
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            'id', 'email', 'full_name', 'first_name', 'last_name',
            'phone', 'department', 'job_title', 'status', 'is_verified',
            'created_at', 'roles',
        ]

    def get_roles(self, obj):
        return list(obj.user_roles.filter(is_active=True).values_list('role__name', flat=True))


class CreateUserSerializer(serializers.ModelSerializer):
    """Used by admins to create users directly (no self-registration)."""
    password = serializers.CharField(write_only=True, validators=[validate_password])
    role_ids = serializers.ListField(
        child=serializers.UUIDField(), write_only=True, required=False, default=list
    )

    class Meta:
        model = User
        fields = [
            'email', 'first_name', 'last_name', 'phone', 'department',
            'job_title', 'password', 'status', 'role_ids',
        ]

    def create(self, validated_data):
        role_ids = validated_data.pop('role_ids', [])
        requester = self.context['request'].user

        user = User.objects.create_user(**validated_data)

        # Assign roles
        for role_id in role_ids:
            try:
                role = Role.objects.get(id=role_id, is_active=True)
                UserRole.objects.get_or_create(user=user, role=role, defaults={'assigned_by': requester})
            except Role.DoesNotExist:
                pass

        return user


class UpdateUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'department', 'job_title', 'avatar']


class AdminUpdateUserSerializer(serializers.ModelSerializer):
    """Admin-level update — can also change status."""
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'phone', 'department', 'job_title', 'status', 'is_verified']


class AssignRolesSerializer(serializers.Serializer):
    role_ids = serializers.ListField(child=serializers.UUIDField(), min_length=1)

    def validate_role_ids(self, value):
        roles = Role.objects.filter(id__in=value, is_active=True)
        if roles.count() != len(value):
            raise serializers.ValidationError('One or more role IDs are invalid or inactive.')
        return value
