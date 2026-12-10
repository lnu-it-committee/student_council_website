import type { Metadata } from 'next';
import Link from 'next/link';
import DocumentsBrowser from './DocumentsBrowser';
import { getDocuments } from '@/lib/documents';

export const dynamic = 'force-dynamic';

export const metadata: Metadata = {
  title: 'Документи',
  description:
    'Офіційні документи Студентської ради ФПМІ ЛНУ: положення, протоколи засідань, звіти та кошториси.',
};

export default async function DocumentsPage() {
  const initialDocuments = await getDocuments();

  return (
    <section
      aria-labelledby="documents-page-title"
      className="mx-auto max-w-[1080px] px-5 py-12 sm:py-16"
    >
      <div className="mb-8">
        <Link
          href="/"
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#F0E7D5]/80 hover:text-[#F0E7D5] hover:underline"
        >
          ← На головну
        </Link>
        <p className="mt-5 text-xs font-semibold uppercase tracking-[0.28em] text-[#F0E7D5]/75">
          Прозорість та відкритість
        </p>
        <h1
          id="documents-page-title"
          className="mt-2 font-[family-name:var(--font-bona)] text-4xl font-bold sm:text-5xl"
        >
          Документація студради
        </h1>
        <p className="mt-3 max-w-2xl text-base text-[#F0E7D5]/85">
          Відкритий архів положень, протоколів засідань, річних звітів і кошторисів Студентської
          ради ФПМІ. Оберіть категорію або скористайтеся пошуком.
        </p>
      </div>

      <DocumentsBrowser initialDocuments={initialDocuments} />
    </section>
  );
}
