import { API_URL } from './auth';

export { API_URL };

export const USE_MOCK_FALLBACK =
  process.env.NODE_ENV === 'development' || process.env.NEXT_PUBLIC_USE_MOCKS === 'true';

/**
 * Resolves the backend base URL.
 * Uses `INTERNAL_API_URL` on the server (for Docker SSR) and `NEXT_PUBLIC_API_URL` in the browser.
 */
export function getApiBaseUrl(): string {
  return typeof window === 'undefined' ? (process.env.INTERNAL_API_URL ?? API_URL) : API_URL;
}

/**
 * Validates that a URL string uses `http:` or `https:`, rejecting `javascript:` or malformed URLs.
 */
export function toSafeHttpUrl(value: unknown): string | null {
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

/**
 * Extracts object records from either a plain JSON array or `{ items: [...] }`.
 */
export function extractApiList(data: unknown): Record<string, unknown>[] {
  const list = Array.isArray(data)
    ? data
    : data && typeof data === 'object' && Array.isArray((data as { items?: unknown }).items)
      ? (data as { items: unknown[] }).items
      : [];

  return list.filter(
    (item): item is Record<string, unknown> => Boolean(item && typeof item === 'object'),
  );
}
