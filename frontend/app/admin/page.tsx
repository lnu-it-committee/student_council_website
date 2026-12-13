'use client';

import { useCallback, useEffect, useState, useSyncExternalStore, type FormEvent, type ReactNode } from 'react';
import { useRouter } from 'next/navigation';
import { ApiError, authFetch, clearToken, getToken } from '@/lib/auth';
import {
  createNews,
  formatNewsDate,
  SOURCE_LABELS,
  syncNews,
  type NewsItem,
} from '@/lib/api';

type Id = number | string;

type AdminItem = {
  id: Id;
  email: string;
};

type Tab = 'news' | 'admins';

type TabProps = {
  reload: () => Promise<void>;
  fail: (e: unknown) => void;
  clearError: () => void;
};

const TORN = {
  clipPath:
    'polygon(0 3%,4% 0,9% 2%,15% 0,22% 3%,30% 0,38% 2%,46% 0,55% 3%,63% 0,72% 2%,80% 0,88% 3%,95% 0,100% 2%,100% 97%,95% 100%,88% 97%,80% 100%,72% 98%,63% 100%,55% 97%,46% 100%,38% 98%,30% 100%,22% 97%,15% 100%,9% 98%,4% 100%,0 97%)',
};

const INPUT =
  'w-full border-2 border-[#212842] bg-[#fff8e8] px-3 py-2.5 text-[#212842] outline-none focus:ring-2 focus:ring-[#212842]/40';

const PRIMARY =
  'bg-[#212842] px-6 py-3 font-bold text-[#F0E7D5] transition-transform hover:-rotate-1 disabled:opacity-60';

const DELETE =
  'shrink-0 border-2 border-[#212842] px-3 py-1 text-sm font-bold transition-colors hover:bg-[#212842] hover:text-[#F0E7D5] disabled:opacity-60';

function Paper({ children }: { children: ReactNode }) {
  return (
    <div className="relative">
      <div
        aria-hidden="true"
        className="absolute -top-3 left-1/2 z-10 h-6 w-20 -translate-x-1/2 -rotate-3 bg-[#d8c79e]/80"
      />
      <div style={TORN} className="bg-[#F0E7D5] p-6 text-[#212842] sm:p-8">
        {children}
      </div>
    </div>
  );
}

function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="block">
      <span className="mb-1 block text-sm font-bold">{label}</span>
      {children}
    </label>
  );
}

function NewsTab({ items, reload, fail, clearError }: TabProps & { items: NewsItem[] }) {
  const [title, setTitle] = useState('');
  const [content, setContent] = useState('');
  const [imageUrl, setImageUrl] = useState('');
  const [eventDate, setEventDate] = useState('');
  const [busy, setBusy] = useState(false);
  const [syncing, setSyncing] = useState(false);
  const [syncMessage, setSyncMessage] = useState('');
  const [deleting, setDeleting] = useState<Id | null>(null);

  async function create(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    clearError();
    setBusy(true);
    setSyncMessage('');
    try {
      await createNews({
        title: title.trim(),
        content: content.trim(),
        image_url: imageUrl.trim() || null,
        event_date: eventDate ? new Date(eventDate).toISOString() : null,
      });
      setTitle('');
      setContent('');
      setImageUrl('');
      setEventDate('');
      await reload();
    } catch (err) {
      fail(err);
    } finally {
      setBusy(false);
    }
  }

  async function sync() {
    clearError();
    setSyncing(true);
    setSyncMessage('');
    try {
      const result = await syncNews();
      const count = result?.synced ?? result?.added ?? result?.created;
      setSyncMessage(
        result?.message ??
          (typeof count === 'number'
            ? `Синхронізацію завершено (оновлено: ${count}).`
            : 'Синхронізацію новин успішно виконано.'),
      );
      await reload();
    } catch (err) {
      if (err instanceof ApiError && (err.status === 404 || err.status === 405)) {
        fail(new Error('Автоматична синхронізація новин наразі ще налаштовується на сервері.'));
      } else {
        fail(err);
      }
    } finally {
      setSyncing(false);
    }
  }

  async function remove(item: NewsItem) {
    if (!window.confirm(`Видалити новину «${item.title}»?`)) return;
    clearError();
    setDeleting(item.id);
    setSyncMessage('');
    try {
      await authFetch(`/news/${item.id}`, { method: 'DELETE' });
      await reload();
    } catch (err) {
      fail(err);
    } finally {
      setDeleting(null);
    }
  }

  return (
    <div className="grid gap-10 lg:grid-cols-[1fr_1.2fr]">
      <Paper>
        <h2 className="font-[family-name:var(--font-bona)] text-2xl font-bold">Нова новина</h2>
        <form onSubmit={create} className="mt-5 space-y-4">
          <Field label="Заголовок">
            <input
              required
              value={title}
              onChange={(e) => {
                clearError();
                setTitle(e.target.value);
              }}
              className={INPUT}
            />
          </Field>
          <Field label="Посилання на фото (необовʼязково)">
            <input
              type="url"
              placeholder="https://example.com/photo.jpg"
              value={imageUrl}
              onChange={(e) => {
                clearError();
                setImageUrl(e.target.value);
              }}
              className={INPUT}
            />
          </Field>
          <Field label="Дата події (необовʼязково)">
            <input
              type="datetime-local"
              value={eventDate}
              onChange={(e) => {
                clearError();
                setEventDate(e.target.value);
              }}
              className={INPUT}
            />
          </Field>
          <Field label="Текст">
            <textarea
              required
              rows={6}
              value={content}
              onChange={(e) => {
                clearError();
                setContent(e.target.value);
              }}
              className={INPUT}
            />
          </Field>
          <button type="submit" disabled={busy} className={PRIMARY}>
            {busy ? 'Публікуємо…' : 'Опублікувати'}
          </button>
        </form>
      </Paper>

      <div>
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <h2 className="font-[family-name:var(--font-bona)] text-2xl font-bold">
            Опубліковані новини
          </h2>
          <button
            type="button"
            disabled={syncing}
            onClick={sync}
            className="border-2 border-[#F0E7D5] px-4 py-2 text-sm font-bold text-[#F0E7D5] transition-colors hover:bg-[#F0E7D5] hover:text-[#212842] disabled:opacity-60"
          >
            {syncing ? 'Синхронізуємо…' : 'Синхронізувати новини'}
          </button>
        </div>

        {syncMessage && (
          <p
            role="status"
            className="mb-4 border-2 border-dashed border-[#F0E7D5] px-4 py-2.5 text-sm font-bold"
          >
            ✓ {syncMessage}
          </p>
        )}

        {items.length === 0 ? (
          <p className="opacity-80">Новин поки немає.</p>
        ) : (
          <ul className="space-y-3">
            {items.map((item) => {
              const eventDateText = formatNewsDate(item.event_date, true);
              const sourceLabel = item.source ? SOURCE_LABELS[item.source] : null;

              return (
                <li
                  key={item.id}
                  className="flex items-start justify-between gap-4 bg-[#F0E7D5] p-4 text-[#212842]"
                >
                  <div className="min-w-0">
                    <div className="mb-1 flex flex-wrap items-center gap-2 text-xs font-bold">
                      {sourceLabel && (
                        <span className="border border-[#212842] px-1.5 py-0.5 uppercase">
                          {sourceLabel}
                        </span>
                      )}
                      {eventDateText && (
                        <span className="bg-[#212842] px-1.5 py-0.5 text-[#F0E7D5]">
                          {eventDateText}
                        </span>
                      )}
                      {item.image_url && <span className="opacity-75">📷 Фото</span>}
                    </div>
                    <p className="break-words font-[family-name:var(--font-bona)] text-lg font-bold">
                      {item.title}
                    </p>
                    {item.content && (
                      <p className="mt-1 line-clamp-2 break-words text-sm">{item.content}</p>
                    )}
                  </div>
                  <button
                    type="button"
                    disabled={deleting === item.id}
                    onClick={() => remove(item)}
                    className={DELETE}
                  >
                    Видалити
                  </button>
                </li>
              );
            })}
          </ul>
        )}
      </div>
    </div>
  );
}

function AdminsTab({ items, reload, fail, clearError }: TabProps & { items: AdminItem[] }) {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [busy, setBusy] = useState(false);
  const [deleting, setDeleting] = useState<Id | null>(null);

  async function create(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    clearError();
    setBusy(true);
    try {
      await authFetch('/admins', {
        method: 'POST',
        body: JSON.stringify({ email: email.trim(), password }),
      });
      setEmail('');
      setPassword('');
      await reload();
    } catch (err) {
      fail(err);
    } finally {
      setBusy(false);
    }
  }

  async function remove(item: AdminItem) {
    if (!window.confirm(`Видалити адміністратора ${item.email}?`)) return;
    clearError();
    setDeleting(item.id);
    try {
      await authFetch(`/admins/${item.id}`, { method: 'DELETE' });
      await reload();
    } catch (err) {
      fail(err);
    } finally {
      setDeleting(null);
    }
  }

  return (
    <div className="grid gap-10 lg:grid-cols-[1fr_1.2fr]">
      <Paper>
        <h2 className="font-[family-name:var(--font-bona)] text-2xl font-bold">
          Новий адміністратор
        </h2>
        <form onSubmit={create} className="mt-5 space-y-4">
          <Field label="Email">
            <input
              type="email"
              required
              autoComplete="off"
              value={email}
              onChange={(e) => {
                clearError();
                setEmail(e.target.value);
              }}
              className={INPUT}
            />
          </Field>
          <Field label="Пароль">
            <input
              type="password"
              required
              minLength={8}
              autoComplete="new-password"
              value={password}
              onChange={(e) => {
                clearError();
                setPassword(e.target.value);
              }}
              className={INPUT}
            />
          </Field>
          <button type="submit" disabled={busy} className={PRIMARY}>
            {busy ? 'Додаємо…' : 'Додати'}
          </button>
        </form>
      </Paper>

      <div>
        <h2 className="mb-4 font-[family-name:var(--font-bona)] text-2xl font-bold">
          Поточні адміністратори
        </h2>
        {items.length === 0 ? (
          <p className="opacity-80">Адміністраторів поки немає.</p>
        ) : (
          <ul className="space-y-3">
            {items.map((item) => (
              <li
                key={item.id}
                className="flex items-center justify-between gap-4 bg-[#F0E7D5] p-4 text-[#212842]"
              >
                <p className="min-w-0 break-words font-bold">{item.email}</p>
                <button
                  type="button"
                  disabled={deleting === item.id}
                  onClick={() => remove(item)}
                  className={DELETE}
                >
                  Видалити
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}

const emptySubscribe = () => () => {};

export default function AdminPage() {
  const router = useRouter();
  const hasToken = useSyncExternalStore(
    emptySubscribe,
    () => Boolean(getToken()),
    () => false,
  );
  const [tab, setTab] = useState<Tab>('news');
  const [news, setNews] = useState<NewsItem[]>([]);
  const [admins, setAdmins] = useState<AdminItem[]>([]);
  const [error, setError] = useState('');

  const fail = useCallback((e: unknown) => {
    if (e instanceof ApiError && e.status === 401) {
      // Full navigation ensures proxy.ts sees the cleared token cookie without router cache.
      // eslint-disable-next-line @next/next/no-location-assign-relative-destination
      window.location.assign(`/admin/login?error=${encodeURIComponent(e.message)}`);
      return;
    }
    setError(e instanceof Error ? e.message : 'Щось пішло не так');
  }, []);

  const clearError = useCallback(() => setError(''), []);

  const loadNews = useCallback(async () => {
    try {
      setNews(await authFetch<NewsItem[]>('/news'));
      setError('');
    } catch (e) {
      fail(e);
    }
  }, [fail]);

  const loadAdmins = useCallback(async () => {
    try {
      setAdmins(await authFetch<AdminItem[]>('/admins'));
      setError('');
    } catch (e) {
      fail(e);
    }
  }, [fail]);

  useEffect(() => {
    if (!hasToken) {
      router.replace('/admin/login');
      return;
    }
    let active = true;
    Promise.all([authFetch<NewsItem[]>('/news'), authFetch<AdminItem[]>('/admins')])
      .then(([newsData, adminsData]) => {
        if (!active) return;
        setNews(newsData);
        setAdmins(adminsData);
        setError('');
      })
      .catch((e: unknown) => {
        if (active) fail(e);
      });
    return () => {
      active = false;
    };
  }, [hasToken, router, fail]);

  function logout() {
    clearToken();
    // Full navigation bypasses any prefetched proxy.ts redirect (/admin/login -> /admin).
    // eslint-disable-next-line @next/next/no-location-assign-relative-destination
    window.location.assign('/admin/login');
  }

  if (!hasToken) return null;

  const tabClass = (active: boolean) =>
    `px-5 py-2 font-[family-name:var(--font-bona)] text-lg font-bold transition-transform ${
      active
        ? '-rotate-1 bg-[#F0E7D5] text-[#212842]'
        : 'border-2 border-[#F0E7D5] hover:rotate-1'
    }`;

  return (
    <section className="mx-auto max-w-5xl px-5 py-12">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="font-[family-name:var(--font-bona)] text-4xl font-bold sm:text-5xl">
          Адмін-панель
        </h1>
        <button
          type="button"
          onClick={logout}
          className="border-2 border-[#F0E7D5] px-4 py-2 text-sm font-bold transition-colors hover:bg-[#F0E7D5] hover:text-[#212842]"
        >
          Вийти
        </button>
      </div>

      <div role="tablist" aria-label="Розділи адмін-панелі" className="mt-8 flex flex-wrap gap-3">
        <button
          type="button"
          role="tab"
          aria-selected={tab === 'news'}
          onClick={() => {
            clearError();
            setTab('news');
          }}
          className={tabClass(tab === 'news')}
        >
          Новини
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={tab === 'admins'}
          onClick={() => {
            clearError();
            setTab('admins');
          }}
          className={tabClass(tab === 'admins')}
        >
          Адміністратори
        </button>
      </div>

      {error && (
        <p
          role="alert"
          className="mt-6 border-2 border-dashed border-[#F0E7D5] px-4 py-3 text-sm font-bold"
        >
          ⚠ {error}
        </p>
      )}

      <div className="mt-10">
        {tab === 'news' ? (
          <NewsTab items={news} reload={loadNews} fail={fail} clearError={clearError} />
        ) : (
          <AdminsTab items={admins} reload={loadAdmins} fail={fail} clearError={clearError} />
        )}
      </div>
    </section>
  );
}