import Link from 'next/link';

export default function NotFound() {
  return (
    <section className="not-found" aria-labelledby="not-found-title">
      <div className="not-found-inner">
        <div className="not-found-art" aria-hidden="true">
          <span className="not-found-note">здається, тут порожньо</span>
          <span className="not-found-number">
            <span>4</span><span>0</span><span>4</span>
          </span>
          <span className="not-found-equation">∑ x = ?</span>
        </div>
        <div className="not-found-copy">
          <p className="not-found-kicker">сторінку не знайдено</p>
          <h1 id="not-found-title">
            Здається, ми <em>загубили</em> цю сторінку
          </h1>
          <p className="not-found-description">
            Можливо, посилання застаріло або в адресі закралася помилка. Повернімося туди,
            де все на своїх місцях.
          </p>
          <Link href="/" className="not-found-button">
            <span aria-hidden="true">←</span> На головну
          </Link>
        </div>
      </div>
    </section>
  );
}
