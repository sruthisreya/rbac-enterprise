import { useRouter } from 'next/navigation';
import { useAuthStore } from '@/store/authStore';
import { api, getErrorMessage } from '@/lib/api';
import { LoginCredentials, RegisterData, User } from '@/types';
import toast from 'react-hot-toast';

export function useAuth() {
  const router = useRouter();
  const { setAuth, logout: storeLogout, refreshToken, ...authState } = useAuthStore();

  async function login(credentials: LoginCredentials) {
    const res = await api.post('/auth/login/', credentials);
    const { user, access, refresh } = res.data.data;
    setAuth(user as User, access, refresh);
    return user as User;
  }

  async function register(data: RegisterData) {
    const res = await api.post('/auth/register/', data);
    const { user, access, refresh } = res.data.data;
    setAuth(user as User, access, refresh);
    return user as User;
  }

  async function logout() {
    try {
      if (refreshToken) {
        await api.post('/auth/logout/', { refresh: refreshToken });
      }
    } catch {
      // Blacklist failure is non-critical
    } finally {
      storeLogout();
      router.push('/login');
    }
  }

  async function fetchMe() {
    const res = await api.get('/auth/me/');
    const user = res.data.data as User;
    useAuthStore.getState().setUser(user);
    return user;
  }

  async function changePassword(current: string, next: string, confirm: string) {
    await api.post('/auth/change-password/', {
      current_password: current,
      new_password: next,
      new_password_confirm: confirm,
    });
  }

  async function forgotPassword(email: string) {
    await api.post('/auth/forgot-password/', { email });
  }

  async function resetPassword(token: string, newPassword: string, confirm: string) {
    await api.post('/auth/reset-password/', {
      token,
      new_password: newPassword,
      new_password_confirm: confirm,
    });
  }

  async function verifyEmail(token: string) {
    await api.post('/auth/verify-email/', { token });
  }

  return {
    ...authState,
    login,
    register,
    logout,
    fetchMe,
    changePassword,
    forgotPassword,
    resetPassword,
    verifyEmail,
  };
}
