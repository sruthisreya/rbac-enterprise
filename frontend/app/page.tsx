import { redirect } from 'next/navigation';

// Root redirects to dashboard (middleware handles auth gate)
export default function HomePage() {
  redirect('/dashboard');
}
