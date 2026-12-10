'use client';

import { useState, type FormEvent } from 'react';
import { submitFeedback } from '@/lib/feedback';

type FieldErrors = {
  contact_info?: string;
  subject?: string;
  message?: string;
};

const INPUT_BASE =
  'w-full border-2 bg-[#fff8e8] px-3.5 py-2.5 text-[#212842] placeholder:text-[#212842]/50 outline-none focus:ring-2';

export default function FeedbackForm() {
  const [studentName, setStudentName] = useState('');
  const [contactInfo, setContactInfo] = useState('');
  const [subject, setSubject] = useState('');
  const [message, setMessage] = useState('');

  const [errors, setErrors] = useState<FieldErrors>({});
  const [busy, setBusy] = useState(false);
  const [submitError, setSubmitError] = useState('');
  const [submitted, setSubmitted] = useState(false);

  function validate(): FieldErrors {
    const next: FieldErrors = {};
    const trimmedContact = contactInfo.trim();
    const trimmedSubject = subject.trim();
    const trimmedMessage = message.trim();

    if (!trimmedContact) {
      next.contact_info = 'Вкажіть Email або Telegram для відповіді.';
    } else if (trimmedContact.length > 255) {
      next.contact_info = 'Контакт не може перевищувати 255 символів.';
    }

    if (!trimmedSubject) {
      next.subject = 'Вкажіть тему запитання або звернення.';
    } else if (trimmedSubject.length > 255) {
      next.subject = 'Тема не може перевищувати 255 символів.';
    }

    if (!trimmedMessage) {
      next.message = 'Напишіть текст повідомлення.';
    } else if (trimmedMessage.length > 5000) {
      next.message = 'Повідомлення не може перевищувати 5000 символів.';
    }

    return next;
  }

  async function handleSubmit(e: FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setSubmitted(false);
    setSubmitError('');

    const validationErrors = validate();
    if (Object.keys(validationErrors).length > 0) {
      setErrors(validationErrors);
      return;
    }

    setErrors({});
    setBusy(true);

    try {
      await submitFeedback({
        student_name: studentName.trim() || null,
        contact_info: contactInfo.trim(),
        subject: subject.trim(),
        message: message.trim(),
      });
      setStudentName('');
      setContactInfo('');
      setSubject('');
      setMessage('');
      setSubmitted(true);
    } catch (err) {
      setSubmitError(
        err instanceof Error ? err.message : 'Не вдалося надіслати звернення.',
      );
    } finally {
      setBusy(false);
    }
  }

  const inputClass = (hasError: boolean) =>
    `${INPUT_BASE} ${
      hasError
        ? 'border-[#9e2a2b] focus:ring-[#9e2a2b]/35'
        : 'border-[#212842] focus:ring-[#212842]/35'
    }`;

  return (
    <div className="relative bg-[#F0E7D5] p-6 text-[#212842] shadow-[8px_10px_0_rgba(0,0,0,0.3)] sm:p-8">
      <div
        aria-hidden="true"
        className="absolute -top-3 left-1/2 z-10 h-6 w-24 -translate-x-1/2 -rotate-2 bg-[#d8c79e]/85"
      />

      <h2 className="font-[family-name:var(--font-bona)] text-2xl font-bold sm:text-3xl">
        Написати студраді
      </h2>
      <p className="mt-2 text-sm text-[#212842]/80">
        Запитайте про навчання, стипендію, гуртожиток або запропонуйте ідею. Можна надіслати
        анонімно — достатньо залишити лише контакт для зворотного звʼязку.
      </p>

      {submitted && (
        <p
          role="status"
          className="mt-5 border-2 border-[#212842] bg-[#fff8e8] px-4 py-3 text-sm font-bold text-[#212842]"
        >
          ✓ Дякуємо! Ваше звернення надіслано
        </p>
      )}

      {submitError && (
        <p
          role="alert"
          className="mt-5 border-2 border-dashed border-[#9e2a2b] bg-[#fff8e8] px-4 py-3 text-sm font-bold text-[#9e2a2b]"
        >
          ⚠ {submitError}
        </p>
      )}

      <form onSubmit={handleSubmit} noValidate className="mt-6 space-y-4">
        <label className="block">
          <span className="mb-1 block text-sm font-bold">
            Ваше імʼя <span className="font-normal opacity-70">(необовʼязково)</span>
          </span>
          <input
            type="text"
            name="student_name"
            maxLength={255}
            placeholder="Наприклад, Олена (або залиште порожнім)"
            value={studentName}
            onChange={(e) => {
              setStudentName(e.target.value);
              setSubmitted(false);
            }}
            className={inputClass(false)}
          />
        </label>

        <label className="block">
          <span className="mb-1 block text-sm font-bold">
            Email або Telegram для відповіді <span aria-hidden="true">*</span>
          </span>
          <input
            type="text"
            name="contact_info"
            required
            maxLength={255}
            placeholder="@username або email@lnu.edu.ua"
            value={contactInfo}
            aria-invalid={Boolean(errors.contact_info)}
            aria-describedby={errors.contact_info ? 'contact-info-error' : undefined}
            onChange={(e) => {
              setContactInfo(e.target.value);
              setSubmitted(false);
              if (errors.contact_info) {
                setErrors((prev) => ({ ...prev, contact_info: undefined }));
              }
            }}
            className={inputClass(Boolean(errors.contact_info))}
          />
          {errors.contact_info && (
            <span id="contact-info-error" role="alert" className="mt-1 block text-xs font-bold text-[#9e2a2b]">
              {errors.contact_info}
            </span>
          )}
        </label>

        <label className="block">
          <span className="mb-1 block text-sm font-bold">
            Тема звернення <span aria-hidden="true">*</span>
          </span>
          <input
            type="text"
            name="subject"
            required
            maxLength={255}
            placeholder="Наприклад, питання щодо поселення чи ідеї події"
            value={subject}
            aria-invalid={Boolean(errors.subject)}
            aria-describedby={errors.subject ? 'subject-error' : undefined}
            onChange={(e) => {
              setSubject(e.target.value);
              setSubmitted(false);
              if (errors.subject) {
                setErrors((prev) => ({ ...prev, subject: undefined }));
              }
            }}
            className={inputClass(Boolean(errors.subject))}
          />
          {errors.subject && (
            <span id="subject-error" role="alert" className="mt-1 block text-xs font-bold text-[#9e2a2b]">
              {errors.subject}
            </span>
          )}
        </label>

        <label className="block">
          <span className="mb-1 block text-sm font-bold">
            Повідомлення <span aria-hidden="true">*</span>
          </span>
          <textarea
            name="message"
            required
            rows={5}
            maxLength={5000}
            placeholder="Опишіть ваше запитання, пропозицію чи проблему…"
            value={message}
            aria-invalid={Boolean(errors.message)}
            aria-describedby={errors.message ? 'message-error' : undefined}
            onChange={(e) => {
              setMessage(e.target.value);
              setSubmitted(false);
              if (errors.message) {
                setErrors((prev) => ({ ...prev, message: undefined }));
              }
            }}
            className={inputClass(Boolean(errors.message))}
          />
          {errors.message && (
            <span id="message-error" role="alert" className="mt-1 block text-xs font-bold text-[#9e2a2b]">
              {errors.message}
            </span>
          )}
        </label>

        <button
          type="submit"
          disabled={busy}
          className="w-full bg-[#212842] px-6 py-3 font-bold text-[#F0E7D5] transition-transform hover:-rotate-1 disabled:opacity-60 sm:w-auto"
        >
          {busy ? 'Надсилаємо…' : 'Надіслати звернення'}
        </button>
      </form>
    </div>
  );
}
