import type { Metadata } from 'next';
import Link from 'next/link';
import FeedbackForm from '@/app/components/FeedbackForm';

export const metadata: Metadata = {
  title: 'Контакти',
  description:
    'Контакти Студентської ради ФПМІ ЛНУ імені Івана Франка та форма для запитань, ідей і звернень.',
};

const CONTACT_CHANNELS = [
  {
    label: 'Аудиторія',
    value: 'ауд. 268а, вул. Університетська 1 (головний корпус ЛНУ)',
    href: null,
  },
  {
    label: 'Електронна пошта',
    value: 'fpmi.studrada@gmail.com',
    href: 'mailto:fpmi.studrada@gmail.com',
  },
  {
    label: 'Telegram голови студради',
    value: '@Solkafa',
    href: 'https://t.me/Solkafa',
  },
  {
    label: 'Instagram факультету',
    value: '@ami_lnu',
    href: 'https://www.instagram.com/ami_lnu/',
  },
  {
    label: 'Сторінка на сайті ФПМІ',
    value: 'ami.lnu.edu.ua/students/government',
    href: 'https://ami.lnu.edu.ua/students/government',
  },
] as const;

export default function ContactsPage() {
  return (
    <section
      aria-labelledby="contacts-page-title"
      className="mx-auto max-w-[1080px] px-5 py-12 sm:py-16"
    >
      <div className="mb-10 border-b border-dashed border-[#f0e7d5]/35 pb-6">
        <Link
          href="/"
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#F0E7D5]/80 hover:text-[#F0E7D5] hover:underline"
        >
          ← На головну
        </Link>
        <p className="mt-5 text-xs font-semibold uppercase tracking-[0.28em] text-[#F0E7D5]/75">
          Звʼязок зі студрадою
        </p>
        <h1
          id="contacts-page-title"
          className="mt-2 font-[family-name:var(--font-bona)] text-4xl font-bold sm:text-5xl"
        >
          Контакти та звернення
        </h1>
        <p className="mt-3 max-w-2xl text-base text-[#F0E7D5]/85">
          Маєш питання щодо навчання, стипендії, гуртожитку чи хочеш долучитися до наших проєктів?
          Зайди в аудиторію 268а, напиши в соцмережах або скористайся формою поруч.
        </p>
      </div>

      <div className="grid gap-10 lg:grid-cols-[0.95fr_1.15fr] lg:items-start">
        <div className="space-y-6">
          <div className="border-2 border-dashed border-[#F0E7D5]/50 p-6">
            <h2 className="font-[family-name:var(--font-bona)] text-2xl font-bold">
              Де нас знайти
            </h2>
            <dl className="mt-5 space-y-4">
              {CONTACT_CHANNELS.map(({ label, value, href }) => (
                <div key={label} className="border-b border-dashed border-[#f0e7d5]/25 pb-3 last:border-b-0 last:pb-0">
                  <dt className="text-xs font-semibold uppercase tracking-wider text-[#F0E7D5]/70">
                    {label}
                  </dt>
                  <dd className="mt-1 text-base font-bold">
                    {href ? (
                      <a
                        href={href}
                        target={href.startsWith('http') ? '_blank' : undefined}
                        rel={href.startsWith('http') ? 'noopener noreferrer' : undefined}
                        className="underline decoration-dashed underline-offset-4 hover:decoration-solid"
                      >
                        {value}
                      </a>
                    ) : (
                      value
                    )}
                  </dd>
                </div>
              ))}
            </dl>
          </div>

          <div className="border-2 border-[#F0E7D5]/40 bg-[#F0E7D5]/5 p-5 text-sm leading-relaxed text-[#F0E7D5]/85">
            <p className="font-[family-name:var(--font-bona)] text-lg font-bold text-[#F0E7D5]">
              Швидкий відгук
            </p>
            <p className="mt-1.5">
              Усі звернення з форми автоматично передаються команді студради в Telegram. Зазвичай ми
              відповідаємо протягом 1–2 робочих днів.
            </p>
          </div>
        </div>

        <FeedbackForm />
      </div>
    </section>
  );
}
