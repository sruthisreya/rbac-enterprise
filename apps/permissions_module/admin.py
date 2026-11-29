from django.contrib import admin
from .models import Permission


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    list_display = ['codename', 'module', 'action', 'is_active', 'created_at']
    list_filter = ['action', 'is_active', 'module']
    search_fields = ['codename', 'module__name']
    readonly_fields = ['codename', 'created_at']
