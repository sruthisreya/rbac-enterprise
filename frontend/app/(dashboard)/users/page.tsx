'use client';
import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api, getErrorMessage } from '@/lib/api';
import { usePermission } from '@/hooks/usePermission';
import { User, PaginatedResponse, FilterParams } from '@/types';
import { formatDate, STATUS_COLORS, cn } from '@/lib/utils';
import toast from 'react-hot-toast';
import { Plus, Search, ChevronLeft, ChevronRight, MoreVertical, UserCheck, UserX, Trash2 } from 'lucide-react';
import Link from 'next/link';

function fetchUsers(params: FilterParams) {
  const qs = new URLSearchParams();
  if (params.search)   qs.set('search', params.search);
  if (params.status)   qs.set('status', params.status);
  if (params.role)     qs.set('role', params.role);
  if (params.page)     qs.set('page', String(params.page));
  if (params.page_size) qs.set('page_size', String(params.page_size));
  return api.get<PaginatedResponse<User>>(`/users/?${qs}`).then((r) => r.data);
}

export default function UsersPage() {
  const qc = useQueryClient();
  const { canCreateUsers, canEditUsers, canDeleteUsers, canViewUsers, isSuper } = usePermission();

  const [params, setParams] = useState<FilterParams>({ page: 1, page_size: 10 });
  const [search, setSearch] = useState('');
  const [openMenu, setOpenMenu] = useState<string | null>(null);
  const [showCreate, setShowCreate] = useState(false);

  const { data, isLoading } = useQuery({
    queryKey: ['users', params],
    queryFn: () => fetchUsers(params),
    enabled: canViewUsers || isSuper,
  });

  const toggleStatus = useMutation({
    mutationFn: ({ id, action }: { id: string; action: 'activate' | 'deactivate' }) =>
      api.post(`/users/${id}/${action}/`),
    onSuccess: (_, { action }) => {
      toast.success(`User ${action}d.`);
      qc.invalidateQueries({ queryKey: ['users'] });
    },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const deleteUser = useMutation({
    mutationFn: (id: string) => api.delete(`/users/${id}/`),
    onSuccess: () => { toast.success('User deleted.'); qc.invalidateQueries({ queryKey: ['users'] }); },
    onError: (err) => toast.error(getErrorMessage(err)),
  });

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    setParams((p) => ({ ...p, search, page: 1 }));
  };

  if (!canViewUsers && !isSuper) {
    return (
      <div className="card text-center py-16">
        <p className="text-gray-500">You do not have permission to view users.</p>
      </div>
    );
  }

  return (
    <div>
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Users</h1>
          <p className="text-gray-500 text-sm mt-0.5">{data?.count ?? 0} total users</p>
        </div>
        {(canCreateUsers || isSuper) && (
          <button onClick={() => setShowCreate(true)} className="btn-primary flex items-center gap-2">
            <Plus className="w-4 h-4" /> Add user
          </button>
        )}
      </div>

      {/* Filters */}
      <div className="card mb-5">
        <form onSubmit={handleSearch} className="flex flex-wrap gap-3">
          <div className="relative flex-1 min-w-48">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
            <input
              className="input pl-9"
              placeholder="Search by name, email, department…"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>
          <select
            className="input w-40"
            onChange={(e) => setParams((p) => ({ ...p, status: e.target.value || undefined, page: 1 }))}
          >
            <option value="">All statuses</option>
            <option value="active">Active</option>
            <option value="inactive">Inactive</option>
            <option value="suspended">Suspended</option>
          </select>
          <button type="submit" className="btn-primary">Search</button>
        </form>
      </div>

      {/* Table */}
      <div className="card p-0 overflow-hidden">
        <div className="overflow-x-auto">
          <table className="w-full">
            <thead className="bg-gray-50 border-b border-gray-100">
              <tr>
                <th className="table-th">User</th>
                <th className="table-th">Role</th>
                <th className="table-th">Department</th>
                <th className="table-th">Status</th>
                <th className="table-th">Verified</th>
                <th className="table-th">Created</th>
                <th className="table-th text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-50">
              {isLoading ? (
                <tr><td colSpan={7} className="table-td text-center text-gray-400 py-12">Loading…</td></tr>
              ) : data?.results?.length === 0 ? (
                <tr><td colSpan={7} className="table-td text-center text-gray-400 py-12">No users found.</td></tr>
              ) : data?.results?.map((user) => (
                <tr key={user.id} className="hover:bg-gray-50 transition-colors">
                  <td className="table-td">
                    <div className="flex items-center gap-3">
                      <div className="w-9 h-9 rounded-full bg-primary-100 flex items-center justify-center text-primary-700 font-semibold text-sm flex-shrink-0">
                        {user.first_name[0]}{user.last_name[0]}
                      </div>
                      <div>
                        <Link href={`/users/${user.id}`} className="font-medium text-gray-900 hover:text-primary-600">
                          {user.full_name}
                        </Link>
                        <p className="text-xs text-gray-400">{user.email}</p>
                      </div>
                    </div>
                  </td>
                  <td className="table-td">
                    <div className="flex flex-wrap gap-1">
                      {user.roles?.map((r) => (
                        <span key={r.id} className="badge bg-primary-50 text-primary-700">{r.name}</span>
                      ))}
                    </div>
                  </td>
                  <td className="table-td text-gray-500">{user.department || '—'}</td>
                  <td className="table-td">
                    <span className={cn('badge', STATUS_COLORS[user.status])}>
                      {user.status}
                    </span>
                  </td>
                  <td className="table-td">
                    <span className={cn('badge', user.is_verified ? 'bg-green-50 text-green-700' : 'bg-yellow-50 text-yellow-700')}>
                      {user.is_verified ? 'Verified' : 'Pending'}
                    </span>
                  </td>
                  <td className="table-td text-gray-500">{formatDate(user.created_at)}</td>
                  <td className="table-td text-right">
                    {(canEditUsers || canDeleteUsers || isSuper) && (
                      <div className="relative inline-block">
                        <button
                          onClick={() => setOpenMenu(openMenu === user.id ? null : user.id)}
                          className="p-1.5 rounded hover:bg-gray-100 text-gray-400"
                        >
                          <MoreVertical className="w-4 h-4" />
                        </button>
                        {openMenu === user.id && (
                          <div className="absolute right-0 mt-1 w-44 bg-white rounded-lg shadow-lg border border-gray-100 z-10 py-1"
                            onMouseLeave={() => setOpenMenu(null)}>
                            <Link href={`/users/${user.id}`}
                              className="flex items-center gap-2 px-3 py-2 text-sm text-gray-700 hover:bg-gray-50">
                              View / Edit
                            </Link>
                            {(canEditUsers || isSuper) && user.status !== 'active' && (
                              <button
                                onClick={() => { toggleStatus.mutate({ id: user.id, action: 'activate' }); setOpenMenu(null); }}
                                className="flex items-center gap-2 px-3 py-2 text-sm text-green-600 hover:bg-gray-50 w-full"
                              >
                                <UserCheck className="w-4 h-4" /> Activate
                              </button>
                            )}
                            {(canEditUsers || isSuper) && user.status === 'active' && (
                              <button
                                onClick={() => { toggleStatus.mutate({ id: user.id, action: 'deactivate' }); setOpenMenu(null); }}
                                className="flex items-center gap-2 px-3 py-2 text-sm text-orange-600 hover:bg-gray-50 w-full"
                              >
                                <UserX className="w-4 h-4" /> Deactivate
                              </button>
                            )}
                            {(canDeleteUsers || isSuper) && (
                              <button
                                onClick={() => { if (confirm('Delete this user?')) deleteUser.mutate(user.id); setOpenMenu(null); }}
                                className="flex items-center gap-2 px-3 py-2 text-sm text-red-600 hover:bg-gray-50 w-full"
                              >
                                <Trash2 className="w-4 h-4" /> Delete
                              </button>
                            )}
                          </div>
                        )}
                      </div>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        {/* Pagination */}
        {data && data.total_pages > 1 && (
          <div className="flex items-center justify-between px-4 py-3 border-t border-gray-100">
            <p className="text-sm text-gray-500">
              Page {data.current_page} of {data.total_pages} · {data.count} total
            </p>
            <div className="flex gap-2">
              <button
                onClick={() => setParams((p) => ({ ...p, page: (p.page || 1) - 1 }))}
                disabled={!data.previous}
                className="p-1.5 rounded border border-gray-200 disabled:opacity-40 hover:bg-gray-50"
              >
                <ChevronLeft className="w-4 h-4" />
              </button>
              <button
                onClick={() => setParams((p) => ({ ...p, page: (p.page || 1) + 1 }))}
                disabled={!data.next}
                className="p-1.5 rounded border border-gray-200 disabled:opacity-40 hover:bg-gray-50"
              >
                <ChevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
