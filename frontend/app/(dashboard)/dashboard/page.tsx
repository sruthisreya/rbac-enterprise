'use client';
import { useEffect, useState } from 'react';
import { useAuthStore } from '@/store/authStore';
import { api } from '@/lib/api';
import { Users, Shield, Key, Activity } from 'lucide-react';

interface Stats {
  total_users: number;
  active_users: number;
  total_roles: number;
  total_permissions: number;
}

export default function DashboardPage() {
  const user = useAuthStore((s) => s.user);
  const isSuper = useAuthStore((s) => s.isSuperAdmin());
  const [stats, setStats] = useState<Stats | null>(null);

  useEffect(() => {
    if (isSuper) {
      Promise.all([
        api.get('/users/?page_size=1'),
        api.get('/roles/?page_size=1'),
        api.get('/permissions/?page_size=1'),
      ]).then(([u, r, p]) => {
        setStats({
          total_users: u.data.count || 0,
          active_users: 0,
          total_roles: r.data.count || 0,
          total_permissions: p.data.count || 0,
        });
      }).catch(() => {});
    }
  }, [isSuper]);

  const statCards = [
    { label: 'Total Users',       value: stats?.total_users ?? '—',       icon: Users,    color: 'bg-blue-500' },
    { label: 'Active Roles',      value: stats?.total_roles ?? '—',       icon: Shield,   color: 'bg-purple-500' },
    { label: 'Permissions',       value: stats?.total_permissions ?? '—', icon: Key,      color: 'bg-green-500' },
    { label: 'Your Permissions',  value: user?.permissions?.length === 1 && user.permissions[0] === '*'
        ? 'All' : user?.permissions?.length ?? 0,                         icon: Activity, color: 'bg-orange-500' },
  ];

  return (
    <div>
      {/* Welcome */}
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">
          Welcome back, {user?.first_name} 👋
        </h1>
        <p className="text-gray-500 mt-1">
          Signed in as{' '}
          <span className="font-medium text-gray-700">
            {user?.roles?.map((r) => r.name).join(', ') || 'User'}
          </span>
        </p>
      </div>

      {/* Stat cards */}
      {isSuper && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5 mb-8">
          {statCards.map((card) => (
            <div key={card.label} className="card flex items-center gap-4">
              <div className={`${card.color} p-3 rounded-xl text-white`}>
                <card.icon className="w-6 h-6" />
              </div>
              <div>
                <p className="text-2xl font-bold text-gray-900">{card.value}</p>
                <p className="text-sm text-gray-500">{card.label}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Accessible modules */}
      <div className="card">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Your accessible modules</h2>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3">
          {user?.accessible_modules?.map((mod) => (
            <div
              key={mod.id}
              className="flex items-center gap-3 p-3 rounded-lg border border-gray-100 hover:border-primary-200 hover:bg-primary-50 transition-colors"
            >
              <div className="w-9 h-9 bg-primary-100 rounded-lg flex items-center justify-center">
                <span className="text-primary-600 text-sm font-bold">{mod.name[0]}</span>
              </div>
              <span className="text-sm font-medium text-gray-700">{mod.name}</span>
            </div>
          )) || (
            <p className="text-gray-400 text-sm col-span-4">No modules assigned.</p>
          )}
        </div>
      </div>

      {/* Permissions */}
      <div className="card mt-5">
        <h2 className="text-lg font-semibold text-gray-900 mb-4">Your permissions</h2>
        {user?.permissions?.[0] === '*' ? (
          <span className="badge bg-purple-100 text-purple-700">All permissions (Super Admin)</span>
        ) : (
          <div className="flex flex-wrap gap-2">
            {user?.permissions?.map((p) => (
              <span key={p} className="badge bg-gray-100 text-gray-700">{p}</span>
            )) || <p className="text-gray-400 text-sm">No permissions assigned.</p>}
          </div>
        )}
      </div>
    </div>
  );
}
