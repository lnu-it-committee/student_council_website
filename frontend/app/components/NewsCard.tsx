'use client';

import Link from 'next/link';
import { useState } from 'react';
import { formatNewsDate, SOURCE_LABELS, type NewsItem, type NewsSource } from '@/lib/api';

const SOURCE_GLYPHS: Record<NewsSource, string> = {
  manual: '∑',
  telegram: '✈',
  website: 'π',
};

type NewsImageProps = {
  src: string | null;
  alt: string;
  source: NewsSource;
  className?: string;
};

/**
 * Renders a news/event image with a fallback FPMI-styled placeholder
 * when no URL is provided or when an external image fails to load.
 */
export function NewsImage({ src, alt, source, className = '' }: NewsImageProps) {
  const [failedSrc, setFailedSrc] = useState<string | null>(null);
  const showImage = Boolean(src) && failedSrc !== src;

  if (showImage && src) {
    return (
      // eslint-disable-next-line @next/next/no-img-element
      <img
        src={src}
        alt={alt}
        loading="lazy"
        onError={() => setFailedSrc(src)}
        className={`h-full w-full object-cover ${className}`}
      />
    );
  }

  return (
    <div
      aria-hidden="true"
      className={`flex h-full w-full flex-col items-center justify-center bg-[#212842] text-[#F0E7D5] ${className}`}
    >
      <span className="font-[family-name:var(--font-bona)] text-5xl opacity-90">
        {SOURCE_GLYPHS[source]}
      </span>
      <span className="mt-1 text-xs uppercase tracking-[0.25em] opacity-60">ФПМІ · ЛНУ</span>
    </div>
  );
}

type NewsCardProps = {
  item: NewsItem;
};

export default function NewsCard({ item }: NewsCardProps) {
  const eventDateText = formatNewsDate(item.event_date, true);
  const publishedDateText = formatNewsDate(item.published_at);
  const sourceLabel = SOURCE_LABELS[item.source];

  return (
    <article className="group relative flex h-full flex-col bg-[#F0E7D5] text-[#212842] shadow-[6px_8px_0_rgba(0,0,0,0.28)] transition-transform duration-200 hover:-translate-y-1">
      <div
        aria-hidden="true"
        className="absolute -top-3 left-1/2 z-10 h-6 w-20 -translate-x-1/2 -rotate-2 bg-[#d8c79e]/85"
      />

      <div className="p-3 pb-0">
        <div className="relative aspect-[16/10] w-full overflow-hidden border-2 border-[#212842]">
          <NewsImage
            src={item.image_url}
            alt={item.title}
            source={item.source}
            className="transition-transform duration-300 group-hover:scale-[1.03]"
          />
          <span className="absolute left-2.5 top-2.5 border-2 border-[#212842] bg-[#F0E7D5] px-2.5 py-0.5 text-xs font-bold uppercase tracking-wider text-[#212842]">
            {sourceLabel}
          </span>
        </div>
      </div>

      <div className="flex flex-1 flex-col p-5 pt-4">
        <div className="mb-2 flex flex-wrap items-center gap-2 text-xs font-semibold">
          {eventDateText ? (
            <span className="border border-dashed border-[#212842] bg-[#212842] px-2 py-0.5 text-[#F0E7D5]">
              Подія: {eventDateText}
            </span>
          ) : (
            publishedDateText && <time dateTime={item.published_at}>{publishedDateText}</time>
          )}
          {eventDateText && publishedDateText && (
            <time dateTime={item.published_at} className="opacity-70">
              · {publishedDateText}
            </time>
          )}
        </div>

        <h3 className="font-[family-name:var(--font-bona)] text-xl font-bold leading-snug">
          <Link
            href={`/news/${item.id}`}
            className="after:absolute after:inset-0 focus-visible:outline-none"
          >
            {item.title}
          </Link>
        </h3>

        {item.content && (
          <p className="mt-2.5 line-clamp-3 flex-1 text-sm leading-relaxed text-[#212842]/85">
            {item.content}
          </p>
        )}

        <div className="mt-4 flex flex-wrap items-center justify-between gap-3 border-t border-dashed border-[#212842]/35 pt-3 text-sm font-bold">
          <span className="inline-flex items-center gap-1 group-hover:underline group-hover:decoration-wavy group-hover:underline-offset-4">
            Читати далі <span aria-hidden="true">→</span>
          </span>

          {item.source_url && (
            <a
              href={item.source_url}
              target="_blank"
              rel="noopener noreferrer"
              className="relative z-10 border border-[#212842] px-2.5 py-0.5 text-xs transition-colors hover:bg-[#212842] hover:text-[#F0E7D5]"
            >
              Оригінал ↗
            </a>
          )}
        </div>
      </div>
    </article>
  );
}
