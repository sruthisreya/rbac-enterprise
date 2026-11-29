"""
Permission model — a specific action on a specific module.
"""
import uuid
from django.db import models


class Permission(models.Model):
    """
    Granular permission: a named action on a specific module.
    E.g. (User Management, create), (Reports, export).
    """

    class Action(models.TextChoices):
        VIEW = 'view', 'View'
        CREATE = 'create', 'Create'
        EDIT = 'edit', 'Edit'
        DELETE = 'delete', 'Delete'
        EXPORT = 'export', 'Export'
        IMPORT = 'import', 'Import'
        APPROVE = 'approve', 'Approve'
        REJECT = 'reject', 'Reject'
        ASSIGN = 'assign', 'Assign'
        CANCEL = 'cancel', 'Cancel'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    module = models.ForeignKey(
        'modules.Module',
        on_delete=models.CASCADE,
        related_name='permissions'
    )
    action = models.CharField(max_length=20, choices=Action.choices, db_index=True)
    codename = models.CharField(
        max_length=200, unique=True, db_index=True,
        help_text='Auto-generated: <module_codename>.<action>'
    )
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'permissions'
        unique_together = [('module', 'action')]
        ordering = ['module__order', 'module__name', 'action']

    def __str__(self):
        return f'{self.module.name} — {self.get_action_display()}'

    def save(self, *args, **kwargs):
        # Auto-generate codename from module codename + action
        self.codename = f'{self.module.codename}.{self.action}'
        super().save(*args, **kwargs)
