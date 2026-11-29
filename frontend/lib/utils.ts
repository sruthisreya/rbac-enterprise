import { type ClassValue, clsx } from 'clsx';
import { twMerge } from 'tailwind-merge';
import { format, parseISO } from 'date-fns';

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatDate(dateStr: string, fmt = 'MMM d, yyyy'): string {
  try {
    return format(parseISO(dateStr), fmt);
  } catch {
    return dateStr;
  }
}

export function formatDateTime(dateStr: string): string {
  return formatDate(dateStr, 'MMM d, yyyy h:mm a');
}

export function getInitials(name: string): string {
  return name
    .split(' ')
    .map((n) => n[0])
    .join('')
    .toUpperCase()
    .slice(0, 2);
}

export function truncate(str: string, maxLen = 50): string {
  return str.length > maxLen ? str.slice(0, maxLen - 1) + '…' : str;
}

export function buildQueryString(params: Record<string, unknown>): string {
  const qs = Object.entries(params)
    .filter(([, v]) => v !== undefined && v !== null && v !== '')
    .map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(String(v))}`)
    .join('&');
  return qs ? `?${qs}` : '';
}

export const STATUS_COLORS: Record<string, string> = {
  active:    'bg-green-100 text-green-800',
  inactive:  'bg-gray-100 text-gray-700',
  suspended: 'bg-red-100 text-red-700',
};

export const ACTION_COLORS: Record<string, string> = {
  view:    'bg-blue-50 text-blue-700',
  create:  'bg-green-50 text-green-700',
  edit:    'bg-yellow-50 text-yellow-700',
  delete:  'bg-red-50 text-red-700',
  export:  'bg-purple-50 text-purple-700',
  import:  'bg-indigo-50 text-indigo-700',
  approve: 'bg-teal-50 text-teal-700',
  reject:  'bg-orange-50 text-orange-700',
  assign:  'bg-cyan-50 text-cyan-700',
  cancel:  'bg-pink-50 text-pink-700',
};
