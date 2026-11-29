'use client';
import { usePermission } from '@/hooks/usePermission';
import { Settings } from 'lucide-react';

export default function SettingsPage() {
  const { canViewSettings, canEditSettings, isSuper } = usePermission();

  if (!canViewSettings && !isSuper) {
    return <div className="card text-center py-16"><p className="text-gray-500">Access denied.</p></div>;
  }

  return (
    <div className="max-w-2xl">
      <div className="flex items-center gap-3 mb-6">
        <Settings className="w-6 h-6 text-gray-600" />
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
      </div>

      <div className="card">
        <h2 className="font-semibold text-gray-900 mb-4">System Configuration</h2>
        <div className="space-y-4">
          {[
            { label: 'Application Name', value: 'RBAC Enterprise', editable: canEditSettings || isSuper },
            { label: 'Session Timeout', value: '60 minutes', editable: canEditSettings || isSuper },
            { label: 'Password Min Length', value: '8 characters', editable: canEditSettings || isSuper },
            { label: 'Max Login Attempts', value: '5', editable: canEditSettings || isSuper },
          ].map((setting) => (
            <div key={setting.label} className="flex items-center justify-between py-3 border-b border-gray-100 last:border-0">
              <div>
                <p className="text-sm font-medium text-gray-700">{setting.label}</p>
                <p className="text-sm text-gray-500 mt-0.5">{setting.value}</p>
              </div>
              {setting.editable && (
                <button className="btn-secondary text-xs py-1 px-3">Edit</button>
              )}
            </div>
          ))}
        </div>
      </div>

      <div className="card mt-5">
        <h2 className="font-semibold text-gray-900 mb-4">About</h2>
        <div className="space-y-2 text-sm text-gray-600">
          <div className="flex justify-between"><span>Backend</span><span>Django 6.1 + DRF</span></div>
          <div className="flex justify-between"><span>Frontend</span><span>Next.js 14 + TypeScript</span></div>
          <div className="flex justify-between"><span>Auth</span><span>JWT (simplejwt)</span></div>
          <div className="flex justify-between"><span>Database</span><span>SQLite (dev) / PostgreSQL (prod)</span></div>
          <div className="flex justify-between"><span>Version</span><span>1.0.0</span></div>
        </div>
      </div>
    </div>
  );
}
