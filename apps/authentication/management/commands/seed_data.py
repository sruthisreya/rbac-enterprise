"""
Management command: seed_data
Seeds initial modules, permissions, roles, and a super admin user.

Usage:
    python3 manage.py seed_data
    python3 manage.py seed_data --superadmin-email admin@company.com --superadmin-password Admin@123
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction

User = get_user_model()

# ─── Seed data definitions ─────────────────────────────────────────────────────

MODULES = [
    {'name': 'Dashboard',          'codename': 'dashboard',           'icon': 'LayoutDashboard', 'order': 1},
    {'name': 'User Management',    'codename': 'user_management',     'icon': 'Users',           'order': 2},
    {'name': 'Role Management',    'codename': 'role_management',     'icon': 'Shield',          'order': 3},
    {'name': 'Permission Management','codename':'permission_management','icon': 'Key',            'order': 4},
    {'name': 'Reports',            'codename': 'reports',             'icon': 'BarChart',        'order': 5},
    {'name': 'Settings',           'codename': 'settings',            'icon': 'Settings',        'order': 6},
    {'name': 'Products',           'codename': 'products',            'icon': 'Package',         'order': 7},
    {'name': 'Orders',             'codename': 'orders',              'icon': 'ShoppingCart',    'order': 8},
    {'name': 'Team',               'codename': 'team',                'icon': 'UsersRound',      'order': 9},
]

MODULE_PERMISSIONS = {
    'dashboard':            ['view'],
    'user_management':      ['view', 'create', 'edit', 'delete'],
    'role_management':      ['view', 'create', 'edit', 'delete'],
    'permission_management':['view', 'create', 'edit', 'delete'],
    'reports':              ['view', 'export'],
    'settings':             ['view', 'edit'],
    'products':             ['view', 'create', 'edit', 'delete'],
    'orders':               ['view', 'create', 'edit', 'cancel'],
    'team':                 ['view', 'create', 'edit', 'delete'],
}

ROLES = [
    {
        'name': 'Super Admin',
        'codename': 'super_admin',
        'description': 'Complete system access — all modules and permissions.',
        'is_system': True,
        'permissions': '__all__',
    },
    {
        'name': 'Admin',
        'codename': 'admin',
        'description': 'User, role and permission management.',
        'is_system': True,
        'permissions': [
            'dashboard.view',
            'user_management.view', 'user_management.create', 'user_management.edit', 'user_management.delete',
            'role_management.view', 'role_management.create', 'role_management.edit', 'role_management.delete',
            'permission_management.view', 'permission_management.create', 'permission_management.edit',
            'reports.view', 'reports.export',
            'settings.view', 'settings.edit',
        ],
    },
    {
        'name': 'Manager',
        'codename': 'manager',
        'description': 'Team management and reports.',
        'is_system': True,
        'permissions': [
            'dashboard.view',
            'team.view', 'team.create', 'team.edit',
            'reports.view', 'reports.export',
            'user_management.view',
            'products.view',
            'orders.view',
        ],
    },
    {
        'name': 'Employee',
        'codename': 'employee',
        'description': 'Assigned operational modules.',
        'is_system': True,
        'permissions': [
            'dashboard.view',
            'products.view', 'products.create', 'products.edit',
            'orders.view', 'orders.create',
        ],
    },
    {
        'name': 'Customer',
        'codename': 'customer',
        'description': 'Customer-facing modules.',
        'is_system': True,
        'permissions': [
            'dashboard.view',
            'products.view',
            'orders.view', 'orders.create', 'orders.cancel',
        ],
    },
]


class Command(BaseCommand):
    help = 'Seed database with initial modules, permissions, roles, and super admin user.'

    def add_arguments(self, parser):
        parser.add_argument('--superadmin-email', default='admin@rbac-enterprise.com')
        parser.add_argument('--superadmin-password', default='Admin@12345')
        parser.add_argument('--superadmin-first-name', default='Super')
        parser.add_argument('--superadmin-last-name', default='Admin')
        parser.add_argument('--reset', action='store_true', help='Clear existing seed data first.')

    def handle(self, *args, **options):
        self.stdout.write(self.style.MIGRATE_HEADING('\n🌱 Seeding RBAC data...\n'))

        with transaction.atomic():
            self._seed_modules()
            self._seed_permissions()
            self._seed_roles()
            self._seed_super_admin(options)

        self.stdout.write(self.style.SUCCESS('\n✅ Seeding complete.\n'))

    def _seed_modules(self):
        from apps.modules.models import Module
        self.stdout.write('  → Modules...')
        for data in MODULES:
            module, created = Module.objects.get_or_create(
                codename=data['codename'],
                defaults={
                    'name': data['name'],
                    'icon': data.get('icon', ''),
                    'order': data.get('order', 0),
                }
            )
            if created:
                self.stdout.write(f'     Created: {module.name}')

    def _seed_permissions(self):
        from apps.modules.models import Module
        from apps.permissions_module.models import Permission
        self.stdout.write('  → Permissions...')
        count = 0
        for module_codename, actions in MODULE_PERMISSIONS.items():
            try:
                module = Module.objects.get(codename=module_codename)
            except Module.DoesNotExist:
                self.stdout.write(self.style.WARNING(f'     Module not found: {module_codename}'))
                continue
            for action in actions:
                _, created = Permission.objects.get_or_create(
                    module=module,
                    action=action,
                )
                if created:
                    count += 1
        self.stdout.write(f'     Created {count} new permissions.')

    def _seed_roles(self):
        from apps.permissions_module.models import Permission
        from apps.roles.models import Role, RolePermission
        self.stdout.write('  → Roles...')

        all_permissions = {p.codename: p for p in Permission.objects.select_related('module')}

        for role_data in ROLES:
            role, created = Role.objects.get_or_create(
                codename=role_data['codename'],
                defaults={
                    'name': role_data['name'],
                    'description': role_data['description'],
                    'is_system': role_data['is_system'],
                }
            )
            if created:
                self.stdout.write(f'     Created role: {role.name}')

            # Assign permissions
            if role_data['permissions'] == '__all__':
                perms_to_assign = list(all_permissions.values())
            else:
                perms_to_assign = [all_permissions[c] for c in role_data['permissions'] if c in all_permissions]

            for perm in perms_to_assign:
                RolePermission.objects.get_or_create(role=role, permission=perm)

            self.stdout.write(f'     {role.name}: {len(perms_to_assign)} permissions assigned.')

    def _seed_super_admin(self, options):
        from apps.roles.models import Role, UserRole
        self.stdout.write('  → Super Admin user...')
        email = options['superadmin_email']
        password = options['superadmin_password']

        user, created = User.objects.get_or_create(
            email=email,
            defaults={
                'first_name': options['superadmin_first_name'],
                'last_name': options['superadmin_last_name'],
                'is_staff': True,
                'is_superuser': True,
                'is_active': True,
                'is_verified': True,
            }
        )

        if created:
            user.set_password(password)
            user.save()
            self.stdout.write(f'     Created super admin: {email}')
        else:
            self.stdout.write(f'     Super admin already exists: {email}')

        # Assign Super Admin role
        try:
            role = Role.objects.get(codename='super_admin')
            UserRole.objects.get_or_create(user=user, role=role)
            self.stdout.write(f'     Role assigned: {role.name}')
        except Role.DoesNotExist:
            pass

        self.stdout.write(self.style.SUCCESS(f'\n  ✅ Login: {email} / {password}'))
