'use client';
import { usePathname } from 'next/navigation';
import Link from 'next/link';
import { Bell, Search } from 'lucide-react';
import { useAuthStore } from '@/store/authStore';

const BREADCRUMB_LABELS: Record<string, string> = {
  dashboard:   'Dashboard',
  users:       'User Management',
  roles:       'Role Management',
  permissions: 'Permission Management',
  reports:     'Reports',
  settings:    'Settings',
  products:    'Products',
  orders:      'Orders',
  team:        'Team',
  profile:     'My Profile',
};

export default function Header() {
  const pathname = usePathname();
  const user = useAuthStore((s) => s.user);
  const segments = pathname.split('/').filter(Boolean);

  return (
    <header className="fixed top-0 right-0 z-20 h-[var(--header-height)]"
      style={{ left: 'var(--sidebar-width)' }}>
      <div className="h-full bg-white border-b border-gray-200 px-6 flex items-center justify-between shadow-sm">
        {/* Breadcrumb */}
        <div className="flex items-center gap-2 text-sm">
          <Link href="/dashboard" className="text-gray-400 hover:text-gray-600">Home</Link>
          {segments.map((seg, i) => {
            const label = BREADCRUMB_LABELS[seg] || seg;
            const isLast = i === segments.length - 1;
            return (
              <span key={seg} className="flex items-center gap-2">
                <span className="text-gray-300">/</span>
                <span className={isLast ? 'text-gray-800 font-medium' : 'text-gray-400'}>
                  {label}
                </span>
              </span>
            );
          })}
        </div>

        {/* Right side */}
        <div className="flex items-center gap-4">
          <button className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100 transition-colors">
            <Search className="w-5 h-5" />
          </button>
          <button className="p-2 text-gray-400 hover:text-gray-600 rounded-lg hover:bg-gray-100 transition-colors relative">
            <Bell className="w-5 h-5" />
          </button>
          <Link href="/profile" className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-full bg-primary-500 flex items-center justify-center text-white text-xs font-bold">
              {user?.first_name?.[0]}{user?.last_name?.[0]}
            </div>
          </Link>
        </div>
      </div>
    </header>
  );
}
