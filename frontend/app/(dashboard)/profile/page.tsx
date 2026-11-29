'use client';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import { useAuthStore } from '@/store/authStore';
import { useAuth } from '@/hooks/useAuth';
import { api, getErrorMessage } from '@/lib/api';
import { formatDate, STATUS_COLORS, cn } from '@/lib/utils';
import toast from 'react-hot-toast';

const profileSchema = z.object({
  first_name: z.string().min(1),
  last_name: z.string().min(1),
  phone: z.string().optional(),
  department: z.string().optional(),
  job_title: z.string().optional(),
});

const passwordSchema = z.object({
  current_password: z.string().min(1, 'Current password is required'),
  new_password: z.string().min(8, 'Min 8 characters'),
  new_password_confirm: z.string(),
}).refine((d) => d.new_password === d.new_password_confirm, {
  message: 'Passwords do not match', path: ['new_password_confirm'],
});

type ProfileForm = z.infer<typeof profileSchema>;
type PasswordForm = z.infer<typeof passwordSchema>;

export default function ProfilePage() {
  const { user, updateUser } = useAuthStore();
  const { changePassword } = useAuth();
  const [savingProfile, setSavingProfile] = useState(false);
  const [savingPwd, setSavingPwd] = useState(false);

  const { register: regP, handleSubmit: hP, formState: { errors: eP } } = useForm<ProfileForm>({
    resolver: zodResolver(profileSchema),
    defaultValues: {
      first_name: user?.first_name || '',
      last_name: user?.last_name || '',
      phone: user?.phone || '',
      department: user?.department || '',
      job_title: user?.job_title || '',
    },
  });

  const { register: regPwd, handleSubmit: hPwd, reset: resetPwd, formState: { errors: ePwd } } = useForm<PasswordForm>({
    resolver: zodResolver(passwordSchema),
  });

  async function saveProfile(data: ProfileForm) {
    setSavingProfile(true);
    try {
      const res = await api.patch(`/users/${user?.id}/`, data);
      updateUser(res.data.data);
      toast.success('Profile updated.');
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setSavingProfile(false);
    }
  }

  async function savePassword(data: PasswordForm) {
    setSavingPwd(true);
    try {
      await changePassword(data.current_password, data.new_password, data.new_password_confirm);
      toast.success('Password changed successfully.');
      resetPwd();
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setSavingPwd(false);
    }
  }

  return (
    <div className="max-w-2xl">
      <h1 className="text-2xl font-bold text-gray-900 mb-6">My Profile</h1>

      {/* Profile card */}
      <div className="card mb-5">
        <div className="flex items-center gap-4 mb-6">
          <div className="w-16 h-16 rounded-full bg-primary-500 flex items-center justify-center text-white text-xl font-bold">
            {user?.first_name?.[0]}{user?.last_name?.[0]}
          </div>
          <div>
            <h2 className="font-bold text-gray-900 text-lg">{user?.full_name}</h2>
            <p className="text-gray-500 text-sm">{user?.email}</p>
            <div className="flex items-center gap-2 mt-1">
              {user?.roles?.map((r) => (
                <span key={r.id} className="badge bg-primary-50 text-primary-700">{r.name}</span>
              ))}
              <span className={cn('badge', STATUS_COLORS[user?.status || 'active'])}>{user?.status}</span>
            </div>
          </div>
        </div>

        <form onSubmit={hP(saveProfile)} className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">First name</label>
            <input {...regP('first_name')} className="input" />
            {eP.first_name && <p className="mt-1 text-xs text-red-500">{eP.first_name.message}</p>}
          </div>
          <div>
            <label className="label">Last name</label>
            <input {...regP('last_name')} className="input" />
            {eP.last_name && <p className="mt-1 text-xs text-red-500">{eP.last_name.message}</p>}
          </div>
          <div>
            <label className="label">Phone</label>
            <input {...regP('phone')} className="input" />
          </div>
          <div>
            <label className="label">Department</label>
            <input {...regP('department')} className="input" />
          </div>
          <div className="col-span-2">
            <label className="label">Job title</label>
            <input {...regP('job_title')} className="input" />
          </div>
          <div className="col-span-2 flex justify-end">
            <button type="submit" className="btn-primary" disabled={savingProfile}>
              {savingProfile ? <span className="spinner" /> : 'Save changes'}
            </button>
          </div>
        </form>
      </div>

      {/* Change password */}
      <div className="card">
        <h2 className="font-semibold text-gray-900 mb-4">Change password</h2>
        <form onSubmit={hPwd(savePassword)} className="space-y-4">
          <div>
            <label className="label">Current password</label>
            <input {...regPwd('current_password')} type="password" className="input" />
            {ePwd.current_password && <p className="mt-1 text-xs text-red-500">{ePwd.current_password.message}</p>}
          </div>
          <div>
            <label className="label">New password</label>
            <input {...regPwd('new_password')} type="password" className="input" />
            {ePwd.new_password && <p className="mt-1 text-xs text-red-500">{ePwd.new_password.message}</p>}
          </div>
          <div>
            <label className="label">Confirm new password</label>
            <input {...regPwd('new_password_confirm')} type="password" className="input" />
            {ePwd.new_password_confirm && <p className="mt-1 text-xs text-red-500">{ePwd.new_password_confirm.message}</p>}
          </div>
          <div className="flex justify-end">
            <button type="submit" className="btn-primary" disabled={savingPwd}>
              {savingPwd ? <span className="spinner" /> : 'Update password'}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
