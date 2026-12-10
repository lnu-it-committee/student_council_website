import type { Metadata } from 'next';
import Link from 'next/link';
import { notFound } from 'next/navigation';
import NewsImage from '@/app/components/NewsImage';
import { formatNewsDate, getNewsById, SOURCE_LABELS } from '@/lib/api';

export const dynamic = 'force-dynamic';

type NewsDetailPageProps = {
  params: Promise<{ id: string }>;
};

export async function generateMetadata({ params }: NewsDetailPageProps): Promise<Metadata> {
  const { id } = await params;
  const item = await getNewsById(id);

  if (!item) {
    return { title: 'Новину не знайдено' };
  }

  return {
    title: item.title,
    description: item.content.replace(/\s+/g, ' ').trim().slice(0, 160),
  };
}

export default async function NewsDetailPage({ params }: NewsDetailPageProps) {
  const { id } = await params;
  const item = await getNewsById(id);

  if (!item) {
    notFound();
  }

  const eventDateText = formatNewsDate(item.event_date, true);
  const publishedDateText = formatNewsDate(item.published_at, true);
  const sourceLabel = SOURCE_LABELS[item.source];

  return (
    <article className="mx-auto max-w-4xl px-5 py-12 sm:py-16">
      <div className="mb-8">
        <Link
          href="/news"
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#F0E7D5]/80 hover:text-[#F0E7D5] hover:underline"
        >
          ← Усі новини та події
        </Link>
      </div>

      <div className="relative bg-[#F0E7D5] p-6 text-[#212842] shadow-[8px_10px_0_rgba(0,0,0,0.3)] sm:p-10">
        <div
          aria-hidden="true"
          className="absolute -top-3.5 left-1/2 z-10 h-7 w-28 -translate-x-1/2 -rotate-2 bg-[#d8c79e]/85"
        />

        <div className="flex flex-wrap items-center gap-3 text-xs font-bold">
          <span className="border-2 border-[#212842] px-3 py-1 uppercase tracking-wider">
            {sourceLabel}
          </span>

          {eventDateText && (
            <span className="bg-[#212842] px-3 py-1 text-[#F0E7D5]">
              Дата події: {eventDateText}
            </span>
          )}

          {publishedDateText && (
            <time dateTime={item.published_at} className="text-[#212842]/75">
              Опубліковано: {publishedDateText}
            </time>
          )}
        </div>

        <h1 className="mt-5 font-[family-name:var(--font-bona)] text-3xl font-bold leading-tight sm:text-5xl">
          {item.title}
        </h1>

        {item.image_url && (
          <div className="mt-7 aspect-[16/9] w-full overflow-hidden border-2 border-[#212842]">
            <NewsImage src={item.image_url} alt={item.title} source={item.source} />
          </div>
        )}

        <div className="mt-7 whitespace-pre-line text-base leading-relaxed text-[#212842]/90 sm:text-lg">
          {item.content}
        </div>

        <div className="mt-10 flex flex-wrap items-center justify-between gap-4 border-t border-dashed border-[#212842]/35 pt-6">
          <Link
            href="/news"
            className="border-2 border-[#212842] px-5 py-2.5 text-sm font-bold transition-colors hover:bg-[#212842] hover:text-[#F0E7D5]"
          >
            ← До списку новин
          </Link>

          {item.source_url && (
            <a
              href={item.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="bg-[#212842] px-5 py-2.5 text-sm font-bold text-[#F0E7D5] transition-transform hover:-rotate-1"
            >
              Перейти до першоджерела ({sourceLabel}) ↗
            </a>
          )}
        </div>
      </div>
    </article>
  );
}
