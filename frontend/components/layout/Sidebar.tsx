'use client';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useAuthStore } from '@/store/authStore';
import { cn } from '@/lib/utils';
import {
  LayoutDashboard, Users, Shield, Key, BarChart2,
  Settings, Package, ShoppingCart, UsersRound, LogOut, ChevronRight,
} from 'lucide-react';

const ICON_MAP: Record<string, React.ComponentType<{ className?: string }>> = {
  LayoutDashboard, Users, Shield, Key, BarChart: BarChart2,
  Settings, Package, ShoppingCart, UsersRound,
};

const ROUTE_MAP: Record<string, string> = {
  dashboard:            '/dashboard',
  user_management:      '/users',
  role_management:      '/roles',
  permission_management:'/permissions',
  reports:              '/reports',
  settings:             '/settings',
  products:             '/products',
  orders:               '/orders',
  team:                 '/team',
};

export default function Sidebar() {
  const pathname = usePathname();
  const { user, isSuperAdmin, canAccess } = useAuthStore();
  const logout = useAuthStore((s) => s.logout);

  const modules = user?.accessible_modules || [];
  const isSuper = isSuperAdmin();

  return (
    <aside className="fixed inset-y-0 left-0 z-30 w-[var(--sidebar-width)] bg-sidebar-bg flex flex-col">
      {/* Logo */}
      <div className="flex items-center gap-3 px-5 py-5 border-b border-white/10">
        <div className="w-8 h-8 bg-primary-500 rounded-lg flex items-center justify-center">
          <Shield className="w-5 h-5 text-white" />
        </div>
        <div>
          <span className="text-white font-bold text-sm">RBAC Enterprise</span>
          <p className="text-xs text-sidebar-text">v1.0</p>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-1">
        {modules.map((mod) => {
          const href = ROUTE_MAP[mod.codename] || `/${mod.codename}`;
          const IconComp = ICON_MAP[mod.icon] || LayoutDashboard;
          const isActive = pathname === href || pathname.startsWith(href + '/');

          return (
            <Link
              key={mod.id}
              href={href}
              className={cn('sidebar-link', isActive && 'active')}
            >
              <IconComp className="w-5 h-5 flex-shrink-0" />
              <span className="text-sm font-medium">{mod.name}</span>
              {isActive && <ChevronRight className="w-4 h-4 ml-auto opacity-70" />}
            </Link>
          );
        })}
      </nav>

      {/* User + Logout */}
      <div className="border-t border-white/10 p-3">
        <Link href="/profile" className="flex items-center gap-3 px-3 py-2 rounded-lg hover:bg-sidebar-hover transition-colors">
          <div className="w-8 h-8 rounded-full bg-primary-500 flex items-center justify-center text-white text-xs font-bold">
            {user?.first_name?.[0]}{user?.last_name?.[0]}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-white text-sm font-medium truncate">{user?.full_name}</p>
            <p className="text-sidebar-text text-xs truncate">{user?.roles?.[0]?.name || 'User'}</p>
          </div>
        </Link>
        <button
          onClick={() => {
            document.cookie = 'rbac_logged_in=; path=/; max-age=0';
            logout();
            window.location.href = '/login';
          }}
          className="sidebar-link w-full mt-1"
        >
          <LogOut className="w-5 h-5 flex-shrink-0" />
          <span className="text-sm">Sign out</span>
        </button>
      </div>
    </aside>
  );
}
