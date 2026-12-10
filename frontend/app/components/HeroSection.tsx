import Image from 'next/image';
import Link from 'next/link';

const PATTERN_SVG = `<svg xmlns="http://www.w3.org/2000/svg" width="220" height="220"><g fill="#F0E7D5" fill-opacity="0.07" font-family="Georgia,serif" font-size="46"><text x="12" y="56">∑</text><text x="128" y="96">π</text><text x="38" y="168">∫</text><text x="150" y="196">√</text><text x="104" y="30">∞</text></g></svg>`;
const PATTERN = `url("data:image/svg+xml,${encodeURIComponent(PATTERN_SVG)}")`;

const TICKER =
  '∑ ДЕНЬ ПРИКЛАДНИКА ∫ КВЕСТИ π МІНІ-ФУТБОЛ √ БАРДІВСЬКІ ВЕЧОРИ ∞ НАУКОВІ КОНФЕРЕНЦІЇ ≈ '.repeat(
    4,
  );

type HeroSectionProps = {
  imageSrc?: string;
};

export default function HeroSection({ imageSrc }: HeroSectionProps) {
  return (
    <section className="hero" aria-labelledby="hero-title">
      <div
        className="hero-bg"
        aria-hidden="true"
        style={{ backgroundImage: PATTERN, backgroundSize: '220px 220px' }}
      />
      {imageSrc && (
        <>
          <Image
            src={imageSrc}
            alt=""
            fill
            priority
            sizes="100vw"
            style={{ objectFit: 'cover' }}
          />
          <div className="hero-ov" aria-hidden="true" />
        </>
      )}

      <div className="hero-in">
        <div className="hero-txt">
          <span className="sticker">ЛНУ ім. Івана Франка</span>
          <h1 id="hero-title">
            Студентська рада <em>ФПМІ</em>
          </h1>
          <p className="slogan">
            Ми організовуємо дозвілля, підтримуємо навчання й завжди поруч. Студентська рада
            факультету прикладної математики та інформатики — опора для кожного прикладника.
          </p>
          <div className="btns">
            <Link href="/structure" className="btn f">
              Структура
            </Link>
            <Link href="/documents" className="btn o">
              Документи
            </Link>
          </div>
        </div>

        <div className="collage" aria-hidden="true">
          <svg
            className="star"
            width="70"
            height="70"
            viewBox="0 0 70 70"
            fill="none"
            stroke="#F0E7D5"
            strokeWidth="3"
            strokeLinecap="round"
          >
            <path d="M35 6l7 20 21 1-17 13 6 21-17-12-17 12 6-21L7 27l21-1z" />
          </svg>
          <div className="pol p1">
            <div className="tape" />
            <i>∑</i>
            <span>день прикладника</span>
          </div>
          <div className="pol p2">
            <div className="tape r" />
            <i>{'</>'}</i>
            <span>квести й код</span>
          </div>
          <div className="pol p3">
            <div className="tape" />
            <i>π</i>
            <span>ауд. 268а</span>
          </div>
          <svg
            className="arrow"
            width="120"
            height="60"
            viewBox="0 0 120 60"
            fill="none"
            stroke="#F0E7D5"
            strokeWidth="3"
            strokeLinecap="round"
          >
            <path d="M4 50C40 56 80 40 108 12M108 12l-18 2M108 12l-2 18" />
          </svg>
        </div>
      </div>

      <div className="ticker" aria-hidden="true">
        <div>
          {TICKER}
          {TICKER}
        </div>
      </div>
    </section>
  );
}