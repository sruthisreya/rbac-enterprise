from rest_framework import serializers
from .models import Module


class ModuleSerializer(serializers.ModelSerializer):
    children = serializers.SerializerMethodField()

    class Meta:
        model = Module
        fields = ['id', 'name', 'codename', 'description', 'icon',
                  'parent', 'order', 'is_active', 'children', 'created_at']
        read_only_fields = ['created_at']

    def get_children(self, obj):
        children = obj.children.filter(is_active=True)
        return ModuleSerializer(children, many=True).data


class CreateModuleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Module
        fields = ['name', 'codename', 'description', 'icon', 'parent', 'order']

    def validate_codename(self, value):
        if Module.objects.filter(codename=value).exists():
            raise serializers.ValidationError('A module with this codename already exists.')
        return value
