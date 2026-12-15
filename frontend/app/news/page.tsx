import type { Metadata } from 'next';
import Link from 'next/link';
import NewsCard from '@/app/components/NewsCard';
import { getNews } from '@/lib/api';

export const dynamic = 'force-dynamic';

export const metadata: Metadata = {
  title: 'Новини та події',
  description:
    'Усі новини, оголошення та майбутні події факультету прикладної математики та інформатики ЛНУ.',
};

export default async function NewsPage() {
  const allNews = await getNews();
  const sourceCounts = { telegram: 0, website: 0 };
  const news = allNews.filter((item) => {
    if (item.source === 'manual') return true;
    if (sourceCounts[item.source] >= 5) return false;
    sourceCounts[item.source] += 1;
    return true;
  });

  return (
    <section
      aria-labelledby="news-page-title"
      className="mx-auto max-w-[1080px] px-5 py-12 sm:py-16"
    >
      <div className="mb-10 border-b border-dashed border-[#f0e7d5]/35 pb-6">
        <Link
          href="/"
          className="inline-flex items-center gap-1.5 text-sm font-semibold text-[#F0E7D5]/80 hover:text-[#F0E7D5] hover:underline"
        >
          ← На головну
        </Link>
        <h1
          id="news-page-title"
          className="mt-4 font-[family-name:var(--font-bona)] text-4xl font-bold sm:text-5xl"
        >
          Новини та події
        </h1>
        <p className="mt-3 max-w-2xl text-base text-[#F0E7D5]/85">
          Актуальні події Студентської ради, дописи з Telegram-каналу та оголошення з офіційного
          сайту ФПМІ в одній стрічці.
        </p>
        <div className="mt-6 flex flex-wrap gap-3">
          <a
            href="https://ami.lnu.edu.ua/news"
            target="_blank"
            rel="noopener noreferrer"
            className="border-2 border-[#F0E7D5] px-5 py-2.5 text-sm font-bold transition-colors hover:bg-[#F0E7D5] hover:text-[#212842]"
          >
            Усі новини на сайті ФПМІ ↗
          </a>
          <a
            href="https://t.me/ami_lnu"
            target="_blank"
            rel="noopener noreferrer"
            className="border-2 border-[#F0E7D5] px-5 py-2.5 text-sm font-bold transition-colors hover:bg-[#F0E7D5] hover:text-[#212842]"
          >
            Усі новини в Telegram ↗
          </a>
        </div>
      </div>

      {news.length === 0 ? (
        <div className="border-2 border-dashed border-[#F0E7D5]/40 p-12 text-center">
          <p className="font-[family-name:var(--font-bona)] text-2xl font-bold">
            Новин поки немає
          </p>
          <p className="mt-2 text-sm text-[#F0E7D5]/75">
            Щойно зʼявляться нові публікації або події, вони одразу відобразяться тут.
          </p>
        </div>
      ) : (
        <div className="grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
          {news.map((item) => (
            <NewsCard key={item.id} item={item} />
          ))}
        </div>
      )}
    </section>
  );
}
