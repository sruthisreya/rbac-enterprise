/**
 * Convenience hook for permission checks in components.
 * Keeps permission logic out of JSX.
 */
import { useAuthStore } from '@/store/authStore';

export function usePermission() {
  const { hasPermission, hasAnyPermission, hasRole, isSuperAdmin, canAccess, user } = useAuthStore();

  return {
    can: hasPermission,
    canAny: hasAnyPermission,
    hasRole,
    isSuper: isSuperAdmin(),
    canAccess,
    user,
    // Shorthand for common module-level checks
    canViewUsers:   hasPermission('user_management.view'),
    canCreateUsers: hasPermission('user_management.create'),
    canEditUsers:   hasPermission('user_management.edit'),
    canDeleteUsers: hasPermission('user_management.delete'),
    canViewRoles:   hasPermission('role_management.view'),
    canCreateRoles: hasPermission('role_management.create'),
    canEditRoles:   hasPermission('role_management.edit'),
    canDeleteRoles: hasPermission('role_management.delete'),
    canViewReports: hasPermission('reports.view'),
    canExportReports: hasPermission('reports.export'),
    canViewSettings: hasPermission('settings.view'),
    canEditSettings: hasPermission('settings.edit'),
  };
}
