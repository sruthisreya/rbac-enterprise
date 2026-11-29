from django.contrib import admin
from .models import Module


@admin.register(Module)
class ModuleAdmin(admin.ModelAdmin):
    list_display = ['name', 'codename', 'parent', 'order', 'is_active']
    list_filter = ['is_active']
    search_fields = ['name', 'codename']
    ordering = ['order', 'name']
