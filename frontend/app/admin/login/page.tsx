'use client';

import { useEffect, useState, useSyncExternalStore, type FormEvent } from 'react';
import { useRouter } from 'next/navigation';
import { getToken, login } from '@/lib/auth';

const TORN = {
  clipPath:
    'polygon(0 3%,4% 0,9% 2%,15% 0,22% 3%,30% 0,38% 2%,46% 0,55% 3%,63% 0,72% 2%,80% 0,88% 3%,95% 0,100% 2%,100% 97%,95% 100%,88% 97%,80% 100%,72% 98%,63% 100%,55% 97%,46% 100%,38% 98%,30% 100%,22% 97%,15% 100%,9% 98%,4% 100%,0 97%)',
};

const INPUT =
  'w-full border-2 border-[#212842] bg-[#fff8e8] px-3 py-2.5 text-[#212842] outline-none focus:ring-2 focus:ring-[#212842]/40';

const emptySubscribe = () => () => {};

export default function AdminLoginPage() {
  const router = useRouter();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const queryError = useSyncExternalStore(
    emptySubscribe,
    () => new URLSearchParams(window.location.search).get('error') ?? '',
    () => '',
  );
  const [submitError, setSubmitError] = useState<string | null>(null);
  const error = submitError ?? queryError;
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    if (getToken()) {
      router.replace('/admin');
    }
  }, [router]);

  async function onSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setSubmitError('');
    setBusy(true);
    try {
      await login(email.trim(), password);
      router.replace('/admin');
    } catch (err) {
      setSubmitError(err instanceof Error ? err.message : 'Не вдалося увійти');
      setBusy(false);
    }
  }

  return (
    <section className="mx-auto flex min-h-[70vh] max-w-md items-center px-5 py-16">
      <div className="relative w-full">
        <div
          aria-hidden="true"
          className="absolute -top-3 left-1/2 z-10 h-6 w-20 -translate-x-1/2 -rotate-3 bg-[#d8c79e]/80"
        />
        <div style={TORN} className="bg-[#F0E7D5] px-7 py-9 text-[#212842]">
          <span className="inline-block -rotate-3 rounded-full border-2 border-dashed border-[#212842] px-4 py-1 font-[family-name:var(--font-bona)] text-sm font-bold">
            тільки для адмінів
          </span>
          <h1 className="mt-4 font-[family-name:var(--font-bona)] text-4xl font-bold leading-tight">
            Вхід в адмінку
          </h1>

          <form onSubmit={onSubmit} className="mt-6 space-y-4">
            <label className="block">
              <span className="mb-1 block text-sm font-bold">Email</span>
              <input
                type="email"
                required
                autoComplete="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className={INPUT}
              />
            </label>

            <label className="block">
              <span className="mb-1 block text-sm font-bold">Пароль</span>
              <input
                type="password"
                required
                autoComplete="current-password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className={INPUT}
              />
            </label>

            {error && (
              <p role="alert" className="border-2 border-dashed border-[#212842] px-3 py-2 text-sm font-bold">
                ⚠ {error}
              </p>
            )}

            <button
              type="submit"
              disabled={busy}
              className="w-full -rotate-1 bg-[#212842] px-6 py-3 font-bold text-[#F0E7D5] transition-transform hover:rotate-0 disabled:opacity-60"
            >
              {busy ? 'Входимо…' : 'Увійти'}
            </button>
          </form>
        </div>
      </div>
    </section>
  );
}