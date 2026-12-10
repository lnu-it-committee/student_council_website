'use client';

import { useEffect, useMemo, useState } from 'react';
import DocumentRow from '@/app/components/DocumentRow';
import {
  DOCUMENT_CATEGORIES,
  fetchDocumentsFromApi,
  type DocumentCategory,
  type DocumentItem,
} from '@/lib/documents';

type CategoryFilter = 'Усі' | DocumentCategory;

const FILTER_TABS: readonly CategoryFilter[] = ['Усі', ...DOCUMENT_CATEGORIES];

type DocumentsBrowserProps = {
  initialDocuments: DocumentItem[];
};

export default function DocumentsBrowser({ initialDocuments }: DocumentsBrowserProps) {
  const [documents, setDocuments] = useState<DocumentItem[]>(initialDocuments);
  const [activeCategory, setActiveCategory] = useState<CategoryFilter>('Усі');
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    let active = true;
    fetchDocumentsFromApi().then((apiDocs) => {
      if (active && apiDocs !== null) {
        setDocuments(apiDocs);
      }
    });
    return () => {
      active = false;
    };
  }, []);

  const categoryCounts = useMemo(() => {
    const counts: Record<CategoryFilter, number> = {
      Усі: documents.length,
      Положення: 0,
      Протоколи: 0,
      Звіти: 0,
      Кошториси: 0,
    };
    for (const doc of documents) {
      counts[doc.category] += 1;
    }
    return counts;
  }, [documents]);

  const filteredDocuments = useMemo(() => {
    const normalizedQuery = searchQuery.trim().toLowerCase();
    return documents.filter((doc) => {
      const matchesCategory = activeCategory === 'Усі' || doc.category === activeCategory;
      const matchesSearch =
        normalizedQuery.length === 0 || doc.title.toLowerCase().includes(normalizedQuery);
      return matchesCategory && matchesSearch;
    });
  }, [documents, activeCategory, searchQuery]);

  const hasActiveFilters = activeCategory !== 'Усі' || searchQuery.trim().length > 0;

  return (
    <div>
      <div className="mb-8 flex flex-col gap-5 border-b border-dashed border-[#f0e7d5]/35 pb-7">
        <div
          role="tablist"
          aria-label="Категорії документів"
          className="flex flex-wrap gap-2.5"
        >
          {FILTER_TABS.map((category) => {
            const isActive = activeCategory === category;
            return (
              <button
                key={category}
                type="button"
                role="tab"
                aria-selected={isActive}
                onClick={() => setActiveCategory(category)}
                className={`px-4 py-2 font-[family-name:var(--font-bona)] text-base font-bold transition-transform ${
                  isActive
                    ? '-rotate-1 bg-[#F0E7D5] text-[#212842]'
                    : 'border-2 border-[#F0E7D5] text-[#F0E7D5] hover:rotate-1'
                }`}
              >
                {category}{' '}
                <span className="ml-1 text-xs font-normal opacity-75">
                  ({categoryCounts[category]})
                </span>
              </button>
            );
          })}
        </div>

        <div className="relative max-w-md">
          <label htmlFor="documents-search" className="sr-only">
            Пошук за назвою документа
          </label>
          <input
            id="documents-search"
            type="search"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Пошук за назвою документа…"
            className="w-full border-2 border-[#F0E7D5] bg-[#fff8e8] px-4 py-2.5 text-sm font-medium text-[#212842] placeholder:text-[#212842]/55 focus:outline-none focus:ring-2 focus:ring-[#F0E7D5]/60"
          />
        </div>
      </div>

      {documents.length === 0 ? (
        <div className="border-2 border-dashed border-[#F0E7D5]/40 p-12 text-center">
          <p className="font-[family-name:var(--font-bona)] text-2xl font-bold">
            Документів поки немає
          </p>
          <p className="mt-2 text-sm text-[#F0E7D5]/75">
            Щойно адміністратори додадуть офіційні PDF-документи, вони зʼявляться в цьому розділі.
          </p>
        </div>
      ) : filteredDocuments.length === 0 ? (
        <div className="border-2 border-dashed border-[#F0E7D5]/40 p-10 text-center">
          <p className="font-[family-name:var(--font-bona)] text-2xl font-bold">
            За вашим запитом документів не знайдено
          </p>
          <p className="mt-2 text-sm text-[#F0E7D5]/75">
            Спробуйте змінити категорію або очистити пошуковий запит.
          </p>
          {hasActiveFilters && (
            <button
              type="button"
              onClick={() => {
                setActiveCategory('Усі');
                setSearchQuery('');
              }}
              className="mt-5 border-2 border-[#F0E7D5] px-5 py-2 text-sm font-bold text-[#F0E7D5] transition-colors hover:bg-[#F0E7D5] hover:text-[#212842]"
            >
              Скинути фільтри
            </button>
          )}
        </div>
      ) : (
        <ul className="space-y-4">
          {filteredDocuments.map((doc) => (
            <li key={doc.id}>
              <DocumentRow document={doc} />
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
