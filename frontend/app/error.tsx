'use client';

export default function Error({ retry }: { error: Error & { digest?: string }; retry: () => void }) {
  return (
    <section className="not-found" aria-labelledby="error-title" role="alert">
      <div className="not-found-inner">
        <div className="not-found-art" aria-hidden="true">
          <span className="not-found-note">тимчасовий збій</span>
          <span className="not-found-number">ой!</span>
          <span className="not-found-equation">∑ x = ?</span>
        </div>
        <div className="not-found-copy">
          <p className="not-found-kicker">щось пішло не так</p>
          <h1 id="error-title">Сторінка тимчасово недоступна</h1>
          <p className="not-found-description">
            Спробуймо ще раз. Якщо проблема не зникне, повернися трохи пізніше.
          </p>
          <button className="not-found-button" onClick={retry} type="button">
            Спробувати ще раз
          </button>
        </div>
      </div>
    </section>
  );
}
