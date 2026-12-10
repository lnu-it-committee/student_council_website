import { API_URL } from './auth';

export interface MemberItem {
  id: number | string;
  name: string;
  group: string;
  role: string;
  committee: string | null;
  bio: string;
  photo_url: string | null;
  telegram_url: string | null;
  display_order: number;
}

export interface CommitteeInfo {
  name: string;
  glyph: string;
  description: string;
  defaultHead: string;
}

export const COMMITTEES: readonly CommitteeInfo[] = [
  {
    name: 'ІТ-комітет',
    glyph: '</>',
    description:
      'Розробляємо та підтримуємо цифрові сервіси факультету, сайт студради, Telegram-ботів і технічну частину хакатонів.',
    defaultHead: 'Голова ІТ-комітету',
  },
  {
    name: 'Пресцентр',
    glyph: '✎',
    description:
      'Ведемо соцмережі, готуємо візуал і фотозвіти подій, інформуємо студентів про важливі можливості та дедлайни.',
    defaultHead: 'Голова пресцентру',
  },
  {
    name: 'Культурно-масовий комітет',
    glyph: '★',
    description:
      'Організовуємо День прикладника, квести, вечори настільних ігор, благодійні ярмарки та творчі вечори.',
    defaultHead: 'Голова культурно-масового комітету',
  },
  {
    name: 'Спортивний комітет',
    glyph: '⚡',
    description:
      'Проводимо факультетські турніри з мініфутболу, волейболу, настільного тенісу та кіберспорту, координуємо збірні ФПМІ.',
    defaultHead: 'Голова спортивного комітету',
  },
  {
    name: 'Науковий комітет',
    glyph: '∑',
    description:
      'Сприяємо участі студентів у наукових конференціях, олімпіадах і воркшопах, допомагаємо першокурсникам адаптуватися до навчання.',
    defaultHead: 'Голова наукового комітету',
  },
] as const;

const USE_MOCK_FALLBACK =
  process.env.NODE_ENV === 'development' || process.env.NEXT_PUBLIC_USE_MOCKS === 'true';

export const MOCK_MEMBERS: MemberItem[] = [
  {
    id: 'mock-member-1',
    name: 'Софія Ковальчук',
    group: 'ПМІ-31',
    role: 'Голова Студентської ради',
    committee: null,
    bio: 'Координує роботу всіх комітетів, представляє інтереси студентів на вченій раді факультету та відповідає за комунікацію з адміністрацією.',
    photo_url: null,
    telegram_url: 'https://t.me/Solkafa',
    display_order: 1,
  },
  {
    id: 'mock-member-2',
    name: 'Максим Мельник',
    group: 'ПМІ-32',
    role: 'Заступник голови студради',
    committee: null,
    bio: 'Допомагає в операційному управлінні проєктами, опікується співпрацею з партнерами та підтримкою студентських ініціатив.',
    photo_url: null,
    telegram_url: null,
    display_order: 2,
  },
  {
    id: 'mock-member-3',
    name: 'Анна Бондаренко',
    group: 'ПМА-21',
    role: 'Секретар студради',
    committee: null,
    bio: 'Веде протоколи засідань, документообіг та стежить за прозорістю звітності студентського самоврядування.',
    photo_url: null,
    telegram_url: null,
    display_order: 3,
  },
  {
    id: 'mock-member-4',
    name: 'Денис Литвин',
    group: 'ПМІ-21',
    role: 'Голова ІТ-комітету',
    committee: 'ІТ-комітет',
    bio: 'Відповідає за розробку вебпорталу студради, автоматизацію сервісів та проведення факультетських хакатонів.',
    photo_url: null,
    telegram_url: null,
    display_order: 4,
  },
  {
    id: 'mock-member-5',
    name: 'Вікторія Савченко',
    group: 'ПМІ-23',
    role: 'Голова пресцентру',
    committee: 'Пресцентр',
    bio: 'Координує контент-план, дизайн афіш та інформаційний супровід усіх подій факультету.',
    photo_url: null,
    telegram_url: null,
    display_order: 5,
  },
  {
    id: 'mock-member-6',
    name: 'Тарас Гаврилюк',
    group: 'ПМП-22',
    role: 'Голова культурно-масового комітету',
    committee: 'Культурно-масовий комітет',
    bio: 'Генерує ідеї дозвілля для студентів та організовує головні традиційні свята ФПМІ.',
    photo_url: null,
    telegram_url: null,
    display_order: 6,
  },
];

function getApiBaseUrl(): string {
  return typeof window === 'undefined' ? (process.env.INTERNAL_API_URL ?? API_URL) : API_URL;
}

function toSafeHttpUrl(value: unknown): string | null {
  if (typeof value !== 'string') return null;
  const trimmed = value.trim();
  if (!trimmed) return null;
  try {
    const parsed = new URL(trimmed);
    return parsed.protocol === 'http:' || parsed.protocol === 'https:' ? parsed.toString() : null;
  } catch {
    return null;
  }
}

function normalizeMember(raw: Record<string, unknown>): MemberItem | null {
  const id = typeof raw.id === 'number' || typeof raw.id === 'string' ? raw.id : null;
  const name = typeof raw.name === 'string' ? raw.name.trim() : '';
  const group = typeof raw.group === 'string' ? raw.group.trim() : '';
  const role = typeof raw.role === 'string' ? raw.role.trim() : '';
  if (id === null || !name || !role) return null;

  return {
    id,
    name,
    group,
    role,
    committee:
      typeof raw.committee === 'string' && raw.committee.trim() ? raw.committee.trim() : null,
    bio: typeof raw.bio === 'string' ? raw.bio.trim() : '',
    photo_url: toSafeHttpUrl(raw.photo_url),
    telegram_url: toSafeHttpUrl(raw.telegram_url),
    display_order: typeof raw.display_order === 'number' ? raw.display_order : 0,
  };
}

/**
 * Fetches student council members from `GET /members`, sorted by `display_order`.
 * Falls back to typed mock data in development when the backend is unavailable.
 */
export async function getMembers(): Promise<MemberItem[]> {
  try {
    const res = await fetch(`${getApiBaseUrl()}/members`, { cache: 'no-store' });
    if (!res.ok) {
      return USE_MOCK_FALLBACK ? MOCK_MEMBERS : [];
    }

    const data: unknown = await res.json();
    const list = Array.isArray(data)
      ? data
      : data && typeof data === 'object' && Array.isArray((data as { items?: unknown }).items)
        ? (data as { items: unknown[] }).items
        : [];

    return list
      .filter((item): item is Record<string, unknown> => Boolean(item && typeof item === 'object'))
      .map(normalizeMember)
      .filter((item): item is MemberItem => item !== null)
      .sort((a, b) => a.display_order - b.display_order);
  } catch {
    return USE_MOCK_FALLBACK ? MOCK_MEMBERS : [];
  }
}
