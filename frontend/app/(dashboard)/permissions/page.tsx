'use client';
import { useQuery } from '@tanstack/react-query';
import { api } from '@/lib/api';
import { usePermission } from '@/hooks/usePermission';
import { PermissionsByModule } from '@/types';
import { ACTION_COLORS, cn } from '@/lib/utils';

export default function PermissionsPage() {
  const { can, isSuper } = usePermission();
  const canView = can('permission_management.view') || isSuper;

  const { data, isLoading } = useQuery({
    queryKey: ['permissions-by-module'],
    queryFn: () => api.get<{ data: PermissionsByModule[] }>('/permissions/by-module/').then((r) => r.data.data),
    enabled: canView,
  });

  if (!canView) {
    return <div className="card text-center py-16"><p className="text-gray-500">You do not have permission to view permissions.</p></div>;
  }

  return (
    <div>
      <div className="mb-6">
        <h1 className="text-2xl font-bold text-gray-900">Permissions</h1>
        <p className="text-gray-500 text-sm mt-0.5">All permissions grouped by module</p>
      </div>

      {isLoading ? (
        <div className="card py-16 text-center text-gray-400">Loading…</div>
      ) : (
        <div className="space-y-4">
          {data?.map((module) => (
            <div key={module.module_id} className="card">
              <div className="flex items-center gap-3 mb-4">
                <div className="w-9 h-9 bg-primary-100 rounded-lg flex items-center justify-center">
                  <span className="text-primary-700 font-bold text-sm">{module.module_name[0]}</span>
                </div>
                <div>
                  <h2 className="font-semibold text-gray-900">{module.module_name}</h2>
                  <p className="text-xs text-gray-400 font-mono">{module.module_codename}</p>
                </div>
                <span className="ml-auto badge bg-gray-100 text-gray-600">
                  {module.permissions.length} permissions
                </span>
              </div>
              <div className="flex flex-wrap gap-2">
                {module.permissions.map((perm) => (
                  <div key={perm.id}
                    className={cn('badge', ACTION_COLORS[perm.action] || 'bg-gray-100 text-gray-600', 'gap-1.5')}>
                    <span className="font-semibold capitalize">{perm.action}</span>
                    <span className="opacity-60 font-mono text-[10px]">{perm.codename}</span>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
