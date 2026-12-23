import type { Metadata } from 'next';
import Link from 'next/link';
import CommitteeCard from '@/app/components/CommitteeCard';
import MemberCard from '@/app/components/MemberCard';
import { COMMITTEES, getMembers, type MemberItem } from '@/lib/members';

export const dynamic = 'force-dynamic';

export const metadata: Metadata = {
  title: 'Структура та комітети',
  description:
    'Склад президії, голова, заступники, секретар та комітети Студентської ради факультету прикладної математики та інформатики ЛНУ.',
};

function findCommitteeHead(members: MemberItem[], committeeName: string): MemberItem | undefined {
  const normalized = committeeName.toLowerCase();
  const inCommittee = members.filter((m) => m.committee?.toLowerCase() === normalized);
  return (
    inCommittee.find((m) => m.role.toLowerCase().includes('голова')) ?? inCommittee[0]
  );
}

export default async function StructurePage() {
  const members = await getMembers();

  const presidiumMembers = members.filter(
    (m) => !m.committee || m.committee.toLowerCase() === 'президія',
  );
  const committeeMembers = members.filter(
    (m) => Boolean(m.committee) && m.committee?.toLowerCase() !== 'президія',
  );

  return (
    <div className="mx-auto max-w-[1080px] px-5 py-12 sm:py-16">
      <header className="mb-12 border-b border-dashed border-[#f0e7d5]/35 pb-7">
        <Link
          href="/"
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#F0E7D5]/80 hover:text-[#F0E7D5] hover:underline"
        >
          ← На головну
        </Link>
        <p className="mt-5 text-xs font-semibold uppercase tracking-[0.28em] text-[#F0E7D5]/75">
          Хто ми та чим займаємось
        </p>
        <h1 className="mt-2 font-[family-name:var(--font-bona)] text-4xl font-bold sm:text-5xl">
          Структура та комітети
        </h1>
        <p className="mt-3 max-w-2xl text-base text-[#F0E7D5]/85">
          Познайомтеся з командою Студентської ради ФПМІ та напрямами роботи наших комітетів.
          Оберіть комітет до душі та долучайтеся до студентського самоврядування!
        </p>
      </header>

      <section aria-labelledby="presidium-title" className="mb-16">
        <div className="mb-8">
          <p className="text-xs font-semibold uppercase tracking-[0.25em] text-[#F0E7D5]/70">
            Керівний склад
          </p>
          <h2
            id="presidium-title"
            className="mt-1 font-[family-name:var(--font-bona)] text-3xl font-bold sm:text-4xl"
          >
            Президія студради
          </h2>
        </div>

        {presidiumMembers.length === 0 ? (
          <div className="border-2 border-dashed border-[#F0E7D5]/40 p-10 text-center">
            <p className="font-[family-name:var(--font-bona)] text-2xl font-bold">
              Інформація про склад президії оновлюється
            </p>
          </div>
        ) : (
          <div className="grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
            {presidiumMembers.map((member) => (
              <MemberCard key={member.id} member={member} />
            ))}
          </div>
        )}
      </section>

      <section
        aria-labelledby="committees-title"
        className="border-t border-dashed border-[#f0e7d5]/35 pt-14"
      >
        <div className="mb-8">
          <p className="text-xs font-semibold uppercase tracking-[0.25em] text-[#F0E7D5]/70">
            Напрями діяльності
          </p>
          <h2
            id="committees-title"
            className="mt-1 font-[family-name:var(--font-bona)] text-3xl font-bold sm:text-4xl"
          >
            Комітети
          </h2>
        </div>

        <div className="grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          {COMMITTEES.map((committee) => (
            <CommitteeCard
              key={committee.name}
              committee={committee}
              head={findCommitteeHead(committeeMembers, committee.name)}
            />
          ))}
        </div>

        {committeeMembers.length > 0 && (
          <div className="mt-14">
            <h3 className="mb-6 font-[family-name:var(--font-bona)] text-2xl font-bold sm:text-3xl">
              Представники комітетів
            </h3>
            <div className="grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
              {committeeMembers.map((member) => (
                <MemberCard key={member.id} member={member} />
              ))}
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
