import { authFetch } from './auth';

export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

export type NewsSource = 'manual' | 'telegram' | 'website';

export interface NewsItem {
  id: number | string;
  title: string;
  content: string;
  image_url: string | null;
  event_date: string | null;
  published_at: string;
  source: NewsSource;
  source_url: string | null;
}

export interface CreateNewsPayload {
  title: string;
  content: string;
  image_url?: string | null;
  event_date?: string | null;
}

export interface SyncNewsResponse {
  synced?: number;
  added?: number;
  created?: number;
  message?: string;
}

export const SOURCE_LABELS: Record<NewsSource, string> = {
  telegram: 'Telegram',
  website: 'Сайт ФПМІ',
  manual: 'Студрада',
};

export const MOCK_NEWS: NewsItem[] = [
  {
    id: 'mock-1',
    title: 'День прикладника 2026: квест, ярмарок та вечірній концерт',
    content:
      'Запрошуємо всіх студентів та викладачів факультету прикладної математики та інформатики на традиційне святкування Дня прикладника!\n\nУ програмі: командний ІТ-квест аудиторіями факультету, благодійний ярмарок на підтримку ЗСУ, фотозона біля головного входу та вечірній акустичний концерт у студентському просторі.',
    image_url: null,
    event_date: '2026-05-15T14:00:00Z',
    published_at: '2026-05-01T10:30:00Z',
    source: 'manual',
    source_url: null,
  },
  {
    id: 'mock-2',
    title: 'Відкрита реєстрація на хакатон FPMI Code Jam',
    content:
      'ІТ-комітет Студентської ради оголошує набір команд на 24-годинний факультетський хакатон FPMI Code Jam. Збирайте команду від 2 до 4 учасників, обирайте трек (Web, AI або Data Science) та позмагайтеся за призовий фонд і менторство від партнерів.\n\nДедлайн реєстрації — вже цієї неділі о 23:59.',
    image_url: null,
    event_date: '2026-05-22T09:00:00Z',
    published_at: '2026-04-28T16:15:00Z',
    source: 'telegram',
    source_url: 'https://t.me/fpmi_lnu',
  },
  {
    id: 'mock-3',
    title: 'Оголошено графік літньої екзаменаційної сесії 2025/2026 н.р.',
    content:
      'На офіційному сайті факультету прикладної математики та інформатики опубліковано затверджений розклад заліків та екзаменів для бакалаврів і магістрів усіх освітніх програм.\n\nПросимо старост академічних груп перевірити відповідність дисциплін та за потреби звернутися до деканату.',
    image_url: null,
    event_date: null,
    published_at: '2026-04-25T11:00:00Z',
    source: 'website',
    source_url: 'https://ami.lnu.edu.ua',
  },
  {
    id: 'mock-4',
    title: 'Турнір з мініфутболу між курсами ФПМІ',
    content:
      'Спортивний комітет запрошує вболівальників та гравців на щорічний кубок факультету з мініфутболу. Матчі відбудуться на спортивному майданчику університету.',
    image_url: null,
    event_date: '2026-05-10T12:00:00Z',
    published_at: '2026-04-20T09:00:00Z',
    source: 'telegram',
    source_url: 'https://t.me/fpmi_lnu',
  },
];

function isNewsSource(value: unknown): value is NewsSource {
  return value === 'manual' || value === 'telegram' || value === 'website';
}

function normalizeNewsItem(raw: Record<string, unknown>): NewsItem {
  const id = typeof raw.id === 'number' || typeof raw.id === 'string' ? raw.id : '';
  return {
    id,
    title: typeof raw.title === 'string' ? raw.title : '',
    content: typeof raw.content === 'string' ? raw.content : '',
    image_url: typeof raw.image_url === 'string' && raw.image_url.trim() ? raw.image_url.trim() : null,
    event_date: typeof raw.event_date === 'string' && raw.event_date.trim() ? raw.event_date : null,
    published_at:
      typeof raw.published_at === 'string' && raw.published_at.trim()
        ? raw.published_at
        : new Date().toISOString(),
    source: isNewsSource(raw.source) ? raw.source : 'manual',
    source_url:
      typeof raw.source_url === 'string' && raw.source_url.trim() ? raw.source_url.trim() : null,
  };
}

export function formatNewsDate(
  value: string | null | undefined,
  includeTime = false,
): string | null {
  if (!value) return null;
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return null;

  return new Intl.DateTimeFormat('uk-UA', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
    ...(includeTime ? { hour: '2-digit', minute: '2-digit' } : {}),
  }).format(parsed);
}

/**
 * Fetches all news and events from the backend API.
 * Falls back to typed mock data when the backend is unavailable or the endpoint is not ready yet.
 */
export async function getNews(): Promise<NewsItem[]> {
  try {
    const res = await fetch(`${API_URL}/news`, { cache: 'no-store' });
    if (!res.ok) {
      if (res.status === 404 || res.status >= 500) {
        return MOCK_NEWS;
      }
      throw new Error(`Failed to fetch news (${res.status})`);
    }

    const data: unknown = await res.json();
    const list = Array.isArray(data)
      ? data
      : data && typeof data === 'object' && Array.isArray((data as { items?: unknown }).items)
        ? (data as { items: unknown[] }).items
        : [];

    return list
      .filter((item): item is Record<string, unknown> => Boolean(item && typeof item === 'object'))
      .map(normalizeNewsItem);
  } catch {
    return MOCK_NEWS;
  }
}

/**
 * Fetches a single news/event record by ID from the backend API.
 * Falls back to matching mock data only when the backend is unreachable or the ID is a mock item.
 */
export async function getNewsById(id: string | number): Promise<NewsItem | null> {
  const stringId = String(id);

  try {
    const res = await fetch(`${API_URL}/news/${encodeURIComponent(stringId)}`, {
      cache: 'no-store',
    });

    if (res.status === 404) {
      return MOCK_NEWS.find((item) => String(item.id) === stringId) ?? null;
    }

    if (!res.ok) {
      if (res.status >= 500) {
        return MOCK_NEWS.find((item) => String(item.id) === stringId) ?? null;
      }
      return null;
    }

    const data: unknown = await res.json();
    if (!data || typeof data !== 'object') return null;
    return normalizeNewsItem(data as Record<string, unknown>);
  } catch {
    return MOCK_NEWS.find((item) => String(item.id) === stringId) ?? null;
  }
}

export function createNews(payload: CreateNewsPayload): Promise<NewsItem> {
  return authFetch<NewsItem>('/news', {
    method: 'POST',
    body: JSON.stringify(payload),
  });
}

export function syncNews(): Promise<SyncNewsResponse | undefined> {
  return authFetch<SyncNewsResponse | undefined>('/news/sync', {
    method: 'POST',
  });
}
