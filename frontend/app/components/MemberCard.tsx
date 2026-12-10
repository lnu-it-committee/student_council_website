import MemberAvatar from './MemberAvatar';
import type { MemberItem } from '@/lib/members';

type MemberCardProps = {
  member: MemberItem;
};

export default function MemberCard({ member }: MemberCardProps) {
  return (
    <article className="relative flex h-full flex-col bg-[#F0E7D5] p-5 text-[#212842] shadow-[6px_8px_0_rgba(0,0,0,0.28)] transition-transform duration-200 hover:-translate-y-1">
      <div
        aria-hidden="true"
        className="absolute -top-3 left-1/2 z-10 h-6 w-20 -translate-x-1/2 -rotate-2 bg-[#d8c79e]/85"
      />

      <div className="flex items-start gap-4">
        <div className="h-20 w-20 shrink-0 overflow-hidden border-2 border-[#212842]">
          <MemberAvatar src={member.photo_url} name={member.name} />
        </div>

        <div className="min-w-0 flex-1">
          <div className="flex flex-wrap items-center gap-2 text-xs font-bold">
            {member.group && (
              <span className="bg-[#212842] px-2 py-0.5 uppercase tracking-wider text-[#F0E7D5]">
                {member.group}
              </span>
            )}
            {member.committee && (
              <span className="border border-[#212842] px-2 py-0.5">{member.committee}</span>
            )}
          </div>

          <h3 className="mt-2 break-words font-[family-name:var(--font-bona)] text-xl font-bold leading-snug">
            {member.name}
          </h3>
          <p className="mt-0.5 text-sm font-bold text-[#212842]/80">{member.role}</p>
        </div>
      </div>

      {member.bio && (
        <p className="mt-4 flex-1 border-t border-dashed border-[#212842]/35 pt-3 text-sm leading-relaxed text-[#212842]/90">
          {member.bio}
        </p>
      )}

      {member.telegram_url && (
        <div className="mt-4 pt-1">
          <a
            href={member.telegram_url}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1.5 border-2 border-[#212842] px-3 py-1.5 text-xs font-bold transition-colors hover:bg-[#212842] hover:text-[#F0E7D5]"
          >
            <span>Написати в Telegram</span>
            <span aria-hidden="true">↗</span>
          </a>
        </div>
      )}
    </article>
  );
}
