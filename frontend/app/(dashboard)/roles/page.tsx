'use client';
import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { api, getErrorMessage } from '@/lib/api';
import { usePermission } from '@/hooks/usePermission';
import { Role, PaginatedResponse } from '@/types';
import { formatDate, cn } from '@/lib/utils';
import toast from 'react-hot-toast';
import { Plus, Shield, Search, Trash2, ToggleLeft, ToggleRight } from 'lucide-react';
import Link from 'next/link';

const createSchema = z.object({
  name: z.string().min(2, 'Name must be at least 2 characters'),
  description: z.string().optional(),
});
type CreateForm = z.infer<typeof createSchema>;

export default function RolesPage() {
  const qc = useQueryClient();
  const { canViewRoles, canCreateRoles, canEditRoles, canDeleteRoles, isSuper } = usePermission();
  const [search, setSearch] = useState('');
  const [showCreate, setShowCreate] = useState(false);

  const { data, isLoading } = useQuery({
    queryKey: ['roles', search],
    queryFn: () => api.get<PaginatedResponse<Role>>(`/roles/?search=${search}`).then((r) => r.data),
    enabled: canViewRoles || isSuper,
  });

  const { register, handleSubmit, reset, formState: { errors } } = useForm<CreateForm>({
    resolver: zodResolver(createSchema),
  });

  const createRole = useMutation({
    mutationFn: (d: CreateForm) => api.post('/roles/', d),
    onSuccess: () => { toast.success('Role created.'); reset(); setShowCreate(false); qc.invalidateQueries({ queryKey: ['roles'] }); },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const toggleRole = useMutation({
    mutationFn: (id: string) => api.post(`/roles/${id}/toggle-status/`),
    onSuccess: () => { toast.success('Role status updated.'); qc.invalidateQueries({ queryKey: ['roles'] }); },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const deleteRole = useMutation({
    mutationFn: (id: string) => api.delete(`/roles/${id}/`),
    onSuccess: () => { toast.success('Role deleted.'); qc.invalidateQueries({ queryKey: ['roles'] }); },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  if (!canViewRoles && !isSuper) {
    return <div className="card text-center py-16"><p className="text-gray-500">You do not have permission to view roles.</p></div>;
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Roles</h1>
          <p className="text-gray-500 text-sm mt-0.5">{data?.count ?? 0} roles configured</p>
        </div>
        {(canCreateRoles || isSuper) && (
          <button onClick={() => setShowCreate(true)} className="btn-primary flex items-center gap-2">
            <Plus className="w-4 h-4" /> New role
          </button>
        )}
      </div>

      {/* Create modal */}
      {showCreate && (
        <div className="fixed inset-0 bg-black/40 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl shadow-xl w-full max-w-md p-6">
            <h2 className="text-lg font-bold text-gray-900 mb-4">Create new role</h2>
            <form onSubmit={handleSubmit((d) => createRole.mutate(d))} className="space-y-4">
              <div>
                <label className="label">Role name</label>
                <input {...register('name')} className="input" placeholder="e.g. Finance Manager" />
                {errors.name && <p className="mt-1 text-xs text-red-500">{errors.name.message}</p>}
              </div>
              <div>
                <label className="label">Description</label>
                <textarea {...register('description')} className="input" rows={2} placeholder="What can this role do?" />
              </div>
              <div className="flex gap-3 pt-2">
                <button type="button" onClick={() => setShowCreate(false)} className="btn-secondary flex-1">Cancel</button>
                <button type="submit" className="btn-primary flex-1" disabled={createRole.isPending}>
                  {createRole.isPending ? <span className="spinner" /> : 'Create'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}

      {/* Search */}
      <div className="card mb-5">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            className="input pl-9 max-w-sm"
            placeholder="Search roles…"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
          />
        </div>
      </div>

      {/* Grid */}
      {isLoading ? (
        <div className="card py-16 text-center text-gray-400">Loading…</div>
      ) : (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {data?.results?.map((role) => (
            <div key={role.id} className="card hover:shadow-md transition-shadow">
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 bg-primary-100 rounded-lg flex items-center justify-center">
                    <Shield className="w-5 h-5 text-primary-600" />
                  </div>
                  <div>
                    <Link href={`/roles/${role.id}`} className="font-semibold text-gray-900 hover:text-primary-600">
                      {role.name}
                    </Link>
                    {role.is_system && (
                      <span className="ml-2 badge bg-blue-50 text-blue-600 text-xs">System</span>
                    )}
                  </div>
                </div>
                <span className={cn('badge', role.is_active ? 'bg-green-50 text-green-700' : 'bg-gray-100 text-gray-500')}>
                  {role.is_active ? 'Active' : 'Inactive'}
                </span>
              </div>

              <p className="text-sm text-gray-500 mb-4 line-clamp-2">{role.description || 'No description.'}</p>

              <div className="flex items-center gap-4 text-xs text-gray-400 mb-4">
                <span>{role.permission_count} permissions</span>
                <span>{role.user_count} users</span>
                <span>{formatDate(role.created_at)}</span>
              </div>

              <div className="flex gap-2">
                <Link href={`/roles/${role.id}`} className="btn-secondary text-xs py-1.5 flex-1 text-center">
                  Manage
                </Link>
                {(canEditRoles || isSuper) && !role.is_system && (
                  <button
                    onClick={() => toggleRole.mutate(role.id)}
                    className="p-1.5 rounded border border-gray-200 hover:bg-gray-50 text-gray-500"
                    title={role.is_active ? 'Deactivate' : 'Activate'}
                  >
                    {role.is_active ? <ToggleRight className="w-4 h-4 text-green-500" /> : <ToggleLeft className="w-4 h-4" />}
                  </button>
                )}
                {(canDeleteRoles || isSuper) && !role.is_system && (
                  <button
                    onClick={() => { if (confirm(`Delete role "${role.name}"?`)) deleteRole.mutate(role.id); }}
                    className="p-1.5 rounded border border-red-100 hover:bg-red-50 text-red-400"
                  >
                    <Trash2 className="w-4 h-4" />
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
