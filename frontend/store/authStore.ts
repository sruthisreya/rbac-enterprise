/**
 * Global auth state via Zustand.
 * Persisted to localStorage so the user stays logged in across reloads.
 */
import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import { User } from '@/types';

interface AuthState {
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  isAuthenticated: boolean;

  setUser: (user: User) => void;
  setTokens: (access: string, refresh: string) => void;
  setAuth: (user: User, access: string, refresh: string) => void;
  updateUser: (partial: Partial<User>) => void;
  logout: () => void;

  // Permission helpers — called throughout the UI
  hasPermission: (codename: string) => boolean;
  hasAnyPermission: (codenames: string[]) => boolean;
  hasRole: (roleName: string) => boolean;
  isSuperAdmin: () => boolean;
  canAccess: (moduleCodename: string) => boolean;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set, get) => ({
      user: null,
      accessToken: null,
      refreshToken: null,
      isAuthenticated: false,

      setUser: (user) => set({ user }),

      setTokens: (access, refresh) =>
        set({ accessToken: access, refreshToken: refresh }),

      setAuth: (user, access, refresh) =>
        set({ user, accessToken: access, refreshToken: refresh, isAuthenticated: true }),

      updateUser: (partial) =>
        set((state) => ({
          user: state.user ? { ...state.user, ...partial } : null,
        })),

      logout: () =>
        set({ user: null, accessToken: null, refreshToken: null, isAuthenticated: false }),

      // ─── Permission helpers ──────────────────────────────────────────────
      hasPermission: (codename) => {
        const { user } = get();
        if (!user) return false;
        const perms = user.permissions;
        if (perms.includes('*')) return true;          // Super admin wildcard
        return perms.includes(codename);
      },

      hasAnyPermission: (codenames) => {
        const { hasPermission } = get();
        return codenames.some(hasPermission);
      },

      hasRole: (roleName) => {
        const { user } = get();
        if (!user) return false;
        return user.roles.some((r) => r.name.toLowerCase() === roleName.toLowerCase());
      },

      isSuperAdmin: () => {
        const { user } = get();
        if (!user) return false;
        return user.permissions.includes('*') || user.roles.some((r) => r.codename === 'super_admin');
      },

      canAccess: (moduleCodename) => {
        const { user } = get();
        if (!user) return false;
        if (get().isSuperAdmin()) return true;
        return user.accessible_modules.some((m) => m.codename === moduleCodename);
      },
    }),
    {
      name: 'rbac-auth-storage',
      storage: createJSONStorage(() =>
        typeof window !== 'undefined' ? localStorage : { getItem: () => null, setItem: () => {}, removeItem: () => {} }
      ),
    }
  )
);
