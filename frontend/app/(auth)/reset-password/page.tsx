'use client';
import { useState } from 'react';
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';
import Link from 'next/link';
import { useRouter, useSearchParams } from 'next/navigation';
import { useAuth } from '@/hooks/useAuth';
import { getErrorMessage } from '@/lib/api';
import toast from 'react-hot-toast';

const schema = z.object({
  new_password: z.string().min(8, 'Password must be at least 8 characters'),
  new_password_confirm: z.string(),
}).refine((d) => d.new_password === d.new_password_confirm, {
  message: 'Passwords do not match',
  path: ['new_password_confirm'],
});
type FormData = z.infer<typeof schema>;

export default function ResetPasswordPage() {
  const router = useRouter();
  const params = useSearchParams();
  const token = params.get('token') || '';
  const { resetPassword } = useAuth();
  const [loading, setLoading] = useState(false);

  const { register, handleSubmit, formState: { errors } } = useForm<FormData>({
    resolver: zodResolver(schema),
  });

  async function onSubmit(data: FormData) {
    if (!token) { toast.error('Invalid or missing reset token.'); return; }
    setLoading(true);
    try {
      await resetPassword(token, data.new_password, data.new_password_confirm);
      toast.success('Password reset successfully. You can now log in.');
      router.push('/login');
    } catch (err) {
      toast.error(getErrorMessage(err));
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <h2 className="text-2xl font-bold text-gray-900 mb-1">Set new password</h2>
      <p className="text-sm text-gray-500 mb-6">Choose a strong password for your account.</p>

      <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
        <div>
          <label className="label">New password</label>
          <input {...register('new_password')} type="password" className="input" placeholder="Min 8 characters" />
          {errors.new_password && <p className="mt-1 text-xs text-red-500">{errors.new_password.message}</p>}
        </div>
        <div>
          <label className="label">Confirm new password</label>
          <input {...register('new_password_confirm')} type="password" className="input" placeholder="Repeat password" />
          {errors.new_password_confirm && <p className="mt-1 text-xs text-red-500">{errors.new_password_confirm.message}</p>}
        </div>

        <button type="submit" className="btn-primary w-full" disabled={loading}>
          {loading ? <span className="spinner" /> : 'Reset password'}
        </button>
      </form>

      <p className="mt-4 text-center">
        <Link href="/login" className="text-sm text-primary-600 hover:underline">Back to sign in</Link>
      </p>
    </>
  );
}
