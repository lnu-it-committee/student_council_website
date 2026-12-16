'use client';

import { useEffect, useRef, useState } from 'react';
import type { NewsSource } from '@/lib/api';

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
export default function NewsImage({ src, alt, source, className = '' }: NewsImageProps) {
  const [failedSrc, setFailedSrc] = useState<string | null>(null);
  const imgRef = useRef<HTMLImageElement | null>(null);
  const showImage = Boolean(src) && failedSrc !== src;

  useEffect(() => {
    const img = imgRef.current;
    // Catch images that already failed during SSR before React attached onError.
    if (src && img && img.complete && img.naturalWidth === 0) {
      queueMicrotask(() => setFailedSrc(src));
    }
  }, [src]);

  if (showImage && src) {
    return (
      // eslint-disable-next-line @next/next/no-img-element
      <img
        ref={imgRef}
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
