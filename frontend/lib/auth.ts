export const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000';

const TOKEN_KEY = 'admin_token';

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

export function getToken(): string | null {
  if (typeof document === 'undefined') return null;
  const prefix = `${TOKEN_KEY}=`;
  const found = document.cookie.split('; ').find((c) => c.startsWith(prefix));
  const value = found ? decodeURIComponent(found.slice(prefix.length)).trim() : '';
  return value || null;
}

export function setToken(token: string): void {
  document.cookie = `${TOKEN_KEY}=${encodeURIComponent(token)}; path=/; max-age=86400; SameSite=Lax`;
}

export function clearToken(): void {
  document.cookie = `${TOKEN_KEY}=; path=/; max-age=0; SameSite=Lax`;
}

async function readDetail(res: Response, fallback: string): Promise<string> {
  try {
    const data = await res.json();
    if (typeof data.detail === 'string') return data.detail;
    if (Array.isArray(data.detail) && typeof data.detail[0]?.msg === 'string') {
      return data.detail[0].msg;
    }
    return fallback;
  } catch {
    return fallback;
  }
}

function postLogin(body: string, contentType: string): Promise<Response> {
  return fetch(`${API_URL}/auth/login`, {
    method: 'POST',
    headers: { 'Content-Type': contentType },
    body,
  });
}

export async function login(email: string, password: string): Promise<void> {
  let res: Response;
  try {
    res = await postLogin(JSON.stringify({ email, password }), 'application/json');
    if (res.status === 422) {
      res = await postLogin(
        new URLSearchParams({ username: email, password }).toString(),
        'application/x-www-form-urlencoded',
      );
    }
  } catch {
    throw new ApiError('Не вдалося зʼєднатися з сервером', 0);
  }

  if (!res.ok) {
    const message =
      res.status === 400 || res.status === 401 || res.status === 422
        ? 'Невірний email або пароль'
        : await readDetail(res, 'Помилка сервера, спробуйте пізніше');
    throw new ApiError(message, res.status);
  }

  const data = await res.json();
  const token: unknown = data.access_token ?? data.token;
  if (typeof token !== 'string' || !token) {
    throw new ApiError('Сервер не повернув токен', res.status);
  }
  setToken(token);
}

export async function authFetch<T = void>(
  path: string,
  init: Omit<RequestInit, 'headers'> = {},
): Promise<T> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}${path}`, {
      ...init,
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${getToken() ?? ''}`,
      },
    });
  } catch {
    throw new ApiError('Не вдалося зʼєднатися з сервером', 0);
  }

  if (res.status === 401) {
    clearToken();
    throw new ApiError(`Сервер відхилив токен на ${path}. Увійдіть знову`, 401);
  }
  if (!res.ok) {
    throw new ApiError(await readDetail(res, 'Помилка запиту, спробуйте ще раз'), res.status);
  }

  const text = await res.text();
  return (text ? JSON.parse(text) : undefined) as T;
}