export default function Loading() {
  return (
    <section className="page-loading" aria-label="Завантаження сторінки" aria-live="polite">
      <div className="page-loading-card" role="status">
        <span className="tape" aria-hidden="true" />
        <span className="page-loading-symbol" aria-hidden="true">∑</span>
        <p>Завантажуємо сторінку…</p>
        <span className="page-loading-dots" aria-hidden="true">•••</span>
      </div>
    </section>
  );
}
