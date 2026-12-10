import Link from 'next/link';
import AboutSection from './components/AboutSection';
import HeroSection from './components/HeroSection';
import NewsCard from './components/NewsCard';
import { getNews } from '@/lib/api';

export const dynamic = 'force-dynamic';

export default async function HomePage() {
  const news = await getNews();
  const latestNews = news.slice(0, 3);

  return (
    <>
      <HeroSection />

      <section
        id="events"
        aria-labelledby="latest-news-title"
        className="border-b border-dashed border-[#f0e7d5]/40"
      >
        <div className="mx-auto max-w-[1080px] px-5 py-16 sm:py-20">
          <div className="mb-10 flex flex-wrap items-end justify-between gap-4 border-b border-dashed border-[#f0e7d5]/35 pb-5">
            <div>
              <p className="mb-2 text-xs font-semibold uppercase tracking-[0.28em] text-[#F0E7D5]/75">
                Стрічка факультету
              </p>
              <h2
                id="latest-news-title"
                className="font-[family-name:var(--font-bona)] text-3xl font-bold sm:text-4xl"
              >
                Останні новини та події
              </h2>
            </div>

            <Link
              href="/news"
              className="border-2 border-[#F0E7D5] px-5 py-2.5 text-sm font-bold transition-transform hover:-rotate-1 hover:bg-[#F0E7D5] hover:text-[#212842]"
            >
              Усі новини →
            </Link>
          </div>

          {latestNews.length === 0 ? (
            <div className="border-2 border-dashed border-[#F0E7D5]/40 p-10 text-center">
              <p className="font-[family-name:var(--font-bona)] text-2xl font-bold">
                Новин поки немає
              </p>
              <p className="mt-2 text-sm text-[#F0E7D5]/75">
                Слідкуйте за оновленнями — незабаром тут зʼявляться анонси подій та новини ФПМІ.
              </p>
            </div>
          ) : (
            <div className="grid gap-8 sm:grid-cols-2 lg:grid-cols-3">
              {latestNews.map((item) => (
                <NewsCard key={item.id} item={item} />
              ))}
            </div>
          )}
        </div>
      </section>

      <AboutSection />
    </>
  );
}
