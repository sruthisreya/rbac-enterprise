"""
Module model — represents a functional area of the application
(e.g. User Management, Role Management, Reports).
"""
import uuid
from django.db import models


class Module(models.Model):
    """A functional module visible in the sidebar navigation."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    codename = models.SlugField(max_length=100, unique=True, db_index=True)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=50, blank=True, help_text='Icon class or name for the frontend')
    parent = models.ForeignKey(
        'self', null=True, blank=True,
        on_delete=models.SET_NULL, related_name='children'
    )
    order = models.PositiveSmallIntegerField(default=0, help_text='Display order in navigation')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'modules'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name
