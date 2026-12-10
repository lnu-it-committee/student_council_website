import { formatDocumentDate, type DocumentItem } from '@/lib/documents';

type DocumentRowProps = {
  document: DocumentItem;
};

export default function DocumentRow({ document }: DocumentRowProps) {
  const publishedDateText = formatDocumentDate(document.published_at);

  return (
    <article className="flex flex-col justify-between gap-4 border-2 border-[#212842] bg-[#F0E7D5] p-5 text-[#212842] shadow-[5px_6px_0_rgba(0,0,0,0.28)] transition-transform duration-150 hover:-translate-y-0.5 sm:flex-row sm:items-center sm:gap-6">
      <div className="min-w-0 flex-1">
        <div className="mb-2 flex flex-wrap items-center gap-2.5 text-xs font-bold">
          <span
            aria-hidden="true"
            className="bg-[#212842] px-2 py-0.5 uppercase tracking-wider text-[#F0E7D5]"
          >
            PDF
          </span>
          <span className="border border-[#212842] px-2.5 py-0.5 uppercase tracking-wider">
            {document.category}
          </span>
          {publishedDateText && (
            <time dateTime={document.published_at} className="font-semibold text-[#212842]/75">
              Опубліковано: {publishedDateText}
            </time>
          )}
        </div>

        <h2 className="break-words font-[family-name:var(--font-bona)] text-xl font-bold leading-snug sm:text-2xl">
          {document.title}
        </h2>
      </div>

      <a
        href={document.file_url}
        target="_blank"
        rel="noopener noreferrer"
        className="inline-flex shrink-0 items-center justify-center gap-2 border-2 border-[#212842] bg-[#212842] px-4 py-2.5 text-sm font-bold text-[#F0E7D5] transition-transform hover:-rotate-1 hover:bg-[#F0E7D5] hover:text-[#212842]"
      >
        <span>Завантажити / Переглянути PDF</span>
        <span aria-hidden="true">↗</span>
      </a>
    </article>
  );
}
