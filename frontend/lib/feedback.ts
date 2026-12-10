import { API_URL } from './auth';

export interface FeedbackCreatePayload {
  student_name: string | null;
  contact_info: string;
  subject: string;
  message: string;
}

export interface FeedbackResponse {
  id: number;
  student_name: string | null;
  contact_info: string;
  subject: string;
  message: string;
  created_at: string;
  is_resolved: boolean;
}

async function readErrorMessage(res: Response): Promise<string> {
  try {
    const data: unknown = await res.json();
    if (data && typeof data === 'object' && 'detail' in data) {
      const detail = (data as { detail: unknown }).detail;
      if (typeof detail === 'string' && detail.trim()) {
        return detail;
      }
      if (Array.isArray(detail) && typeof detail[0]?.msg === 'string') {
        return detail[0].msg;
      }
    }
  } catch {
    // Ignore non-JSON error bodies
  }
  return 'Не вдалося надіслати звернення. Спробуйте ще раз пізніше.';
}

/**
 * Submits student feedback or question to `POST /feedback`.
 */
export async function submitFeedback(
  payload: FeedbackCreatePayload,
): Promise<FeedbackResponse> {
  let res: Response;
  try {
    res = await fetch(`${API_URL}/feedback`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
  } catch {
    throw new Error('Не вдалося зʼєднатися з сервером. Перевірте підключення.');
  }

  if (!res.ok) {
    throw new Error(await readErrorMessage(res));
  }

  return (await res.json()) as FeedbackResponse;
}
