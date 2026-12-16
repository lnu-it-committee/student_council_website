'use client';

import { useEffect, useRef, useState } from 'react';

function getInitials(name: string): string {
  const parts = name.trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) return 'ФП';
  if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
  return `${parts[0][0]}${parts[1][0]}`.toUpperCase();
}

type MemberAvatarProps = {
  src: string | null;
  name: string;
};

/**
 * Displays a member photo with a stylized initials avatar fallback.
 */
export default function MemberAvatar({ src, name }: MemberAvatarProps) {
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
        alt={name}
        loading="lazy"
        onError={() => setFailedSrc(src)}
        className="h-full w-full object-cover"
      />
    );
  }

  return (
    <div
      aria-hidden="true"
      className="flex h-full w-full flex-col items-center justify-center bg-[#212842] text-[#F0E7D5]"
    >
      <span className="font-[family-name:var(--font-bona)] text-4xl font-bold tracking-wider">
        {getInitials(name)}
      </span>
      <span className="mt-1 text-[11px] uppercase tracking-[0.22em] opacity-60">ФПМІ</span>
    </div>
  );
}
