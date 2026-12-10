import Link from 'next/link';
import type { CommitteeInfo, MemberItem } from '@/lib/members';

type CommitteeCardProps = {
  committee: CommitteeInfo;
  head?: MemberItem;
};

export default function CommitteeCard({ committee, head }: CommitteeCardProps) {
  return (
    <article className="flex h-full flex-col border-2 border-[#F0E7D5] bg-[#212842] p-6 text-[#F0E7D5] shadow-[6px_8px_0_rgba(0,0,0,0.28)] transition-transform duration-200 hover:-translate-y-1">
      <div className="flex items-center justify-between gap-3">
        <span
          aria-hidden="true"
          className="inline-grid h-11 w-11 place-items-center border-2 border-[#F0E7D5] bg-[#F0E7D5] font-[family-name:var(--font-bona)] text-lg font-bold text-[#212842]"
        >
          {committee.glyph}
        </span>
        <span className="border border-dashed border-[#F0E7D5]/60 px-2.5 py-0.5 text-xs font-semibold uppercase tracking-widest text-[#F0E7D5]/80">
          Комітет
        </span>
      </div>

      <h3 className="mt-4 font-[family-name:var(--font-bona)] text-2xl font-bold leading-snug">
        {committee.name}
      </h3>

      <p className="mt-2.5 flex-1 text-sm leading-relaxed text-[#F0E7D5]/85">
        {committee.description}
      </p>

      <div className="mt-5 border-t border-dashed border-[#F0E7D5]/35 pt-4">
        <p className="text-xs font-semibold uppercase tracking-wider text-[#F0E7D5]/65">
          Голова комітету
        </p>
        <p className="mt-1 font-bold">
          {head ? (
            <>
              {head.name}
              {head.group && (
                <span className="ml-2 text-xs font-normal opacity-75">({head.group})</span>
              )}
            </>
          ) : (
            committee.defaultHead
          )}
        </p>

        <Link
          href={head?.telegram_url ?? '/contacts'}
          target={head?.telegram_url ? '_blank' : undefined}
          rel={head?.telegram_url ? 'noopener noreferrer' : undefined}
          className="mt-4 inline-block border-2 border-[#F0E7D5] bg-[#F0E7D5] px-4 py-2 text-sm font-bold text-[#212842] transition-transform hover:-rotate-1"
        >
          Долучитися →
        </Link>
      </div>
    </article>
  );
}
