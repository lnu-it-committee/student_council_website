export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

export const DOCUMENT_CATEGORIES = ['Положення', 'Протоколи', 'Звіти', 'Кошториси'] as const;

export type DocumentCategory = (typeof DOCUMENT_CATEGORIES)[number];

export interface DocumentItem {
  id: number | string;
  title: string;
  category: DocumentCategory;
  file_url: string;
  published_at: string;
}

export const MOCK_DOCUMENTS: DocumentItem[] = [
  {
    id: 'mock-doc-1',
    title: 'Положення про Студентську раду факультету прикладної математики та інформатики',
    category: 'Положення',
    file_url: 'https://ami.lnu.edu.ua/wp-content/uploads/polozhennya-studrada-fpmi.pdf',
    published_at: '2026-02-15T10:00:00Z',
  },
  {
    id: 'mock-doc-2',
    title: 'Положення про ІТ-комітет Студентської ради ФПМІ',
    category: 'Положення',
    file_url: 'https://ami.lnu.edu.ua/wp-content/uploads/polozhennya-it-komitet.pdf',
    published_at: '2026-03-04T12:30:00Z',
  },
  {
    id: 'mock-doc-3',
    title: 'Протокол засідання Студентської ради ФПМІ №14',
    category: 'Протоколи',
    file_url: 'https://ami.lnu.edu.ua/wp-content/uploads/protokol-14.pdf',
    published_at: '2026-04-18T17:45:00Z',
  },
  {
    id: 'mock-doc-4',
    title: 'Протокол звітно-виборчої конференції студентів ФПМІ',
    category: 'Протоколи',
    file_url: 'https://ami.lnu.edu.ua/wp-content/uploads/protokol-konferenciya-2026.pdf',
    published_at: '2026-03-27T15:00:00Z',
  },
  {
    id: 'mock-doc-5',
    title: 'Річний звіт про діяльність Студентської ради ФПМІ за 2025/2026 н.р.',
    category: 'Звіти',
    file_url: 'https://ami.lnu.edu.ua/wp-content/uploads/zvit-2025-2026.pdf',
    published_at: '2026-05-02T14:00:00Z',
  },
  {
    id: 'mock-doc-6',
    title: 'Кошторис організації Дня прикладника та благодійного ярмарку 2026',
    category: 'Кошториси',
    file_url: 'https://ami.lnu.edu.ua/wp-content/uploads/koshtorys-den-prykladnyka-2026.pdf',
    published_at: '2026-04-29T11:20:00Z',
  },
];

function isDocumentCategory(value: unknown): value is DocumentCategory {
  return typeof value === 'string' && (DOCUMENT_CATEGORIES as readonly string[]).includes(value);
}

function normalizeDocumentItem(raw: Record<string, unknown>): DocumentItem | null {
  const id = typeof raw.id === 'number' || typeof raw.id === 'string' ? raw.id : null;
  const title = typeof raw.title === 'string' ? raw.title.trim() : '';
  const fileUrl = typeof raw.file_url === 'string' ? raw.file_url.trim() : '';
  if (id === null || !title || !fileUrl) return null;

  return {
    id,
    title,
    category: isDocumentCategory(raw.category) ? raw.category : 'Положення',
    file_url: fileUrl,
    published_at:
      typeof raw.published_at === 'string' && raw.published_at.trim()
        ? raw.published_at
        : new Date().toISOString(),
  };
}

export function formatDocumentDate(value: string | null | undefined): string | null {
  if (!value) return null;
  const parsed = new Date(value);
  if (Number.isNaN(parsed.getTime())) return null;

  return new Intl.DateTimeFormat('uk-UA', {
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }).format(parsed);
}

/**
 * Queries `GET /documents` (optionally filtered by category).
 * Returns `null` when the backend is unreachable or the endpoint is unavailable.
 */
export async function fetchDocumentsFromApi(
  category?: DocumentCategory,
): Promise<DocumentItem[] | null> {
  try {
    const query = category ? `?category=${encodeURIComponent(category)}` : '';
    const res = await fetch(`${API_URL}/documents${query}`, { cache: 'no-store' });
    if (!res.ok) {
      return null;
    }

    const data: unknown = await res.json();
    const list = Array.isArray(data)
      ? data
      : data && typeof data === 'object' && Array.isArray((data as { items?: unknown }).items)
        ? (data as { items: unknown[] }).items
        : [];

    return list
      .filter((item): item is Record<string, unknown> => Boolean(item && typeof item === 'object'))
      .map(normalizeDocumentItem)
      .filter((item): item is DocumentItem => item !== null);
  } catch {
    return null;
  }
}

/**
 * Fetches documents from the backend API, falling back to typed mock data until the API is ready.
 */
export async function getDocuments(category?: DocumentCategory): Promise<DocumentItem[]> {
  const apiDocs = await fetchDocumentsFromApi(category);
  if (apiDocs !== null) {
    return apiDocs;
  }
  return category ? MOCK_DOCUMENTS.filter((doc) => doc.category === category) : MOCK_DOCUMENTS;
}
