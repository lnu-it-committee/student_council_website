'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useEffect, useRef, useState, type MouseEvent } from 'react';

const NAV_LINKS = [
  { href: '/', label: 'Головна' },
  { href: '/#about', label: 'Про нас' },
  { href: '/structure', label: 'Структура' },
  { href: '/news', label: 'Новини' },
  { href: '/documents', label: 'Документи' },
  { href: '/contacts', label: 'Контакти' },
] as const;

function getScrollBehavior(): ScrollBehavior {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth';
}

export default function Header() {
  const pathname = usePathname();
  const [menuOpen, setMenuOpen] = useState(false);
  const burgerRef = useRef<HTMLButtonElement | null>(null);
  const mobileMenuRef = useRef<HTMLElement | null>(null);

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key !== 'Escape' || !menuOpen) return;
      const focusInsideMenu = mobileMenuRef.current?.contains(document.activeElement);
      setMenuOpen(false);
      if (focusInsideMenu) {
        burgerRef.current?.focus();
      }
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [menuOpen]);

  function handleNavClick(e: MouseEvent<HTMLAnchorElement>, href: string) {
    setMenuOpen(false);
    if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;

    const hashIndex = href.indexOf('#');
    const targetPath = hashIndex === -1 ? href : href.slice(0, hashIndex) || '/';
    const targetHash = hashIndex === -1 ? '' : href.slice(hashIndex + 1);

    if (pathname !== targetPath) return;

    // Scroll smoothly within the current page instead of triggering a dynamic route re-fetch.
    e.preventDefault();
    const behavior = getScrollBehavior();

    if (targetHash) {
      const target = document.getElementById(targetHash);
      if (target) {
        target.scrollIntoView({ behavior, block: 'start' });
        if (window.location.hash !== `#${targetHash}`) {
          window.history.pushState(null, '', `${targetPath}${window.location.search}#${targetHash}`);
        }
      }
      return;
    }

    window.scrollTo({ top: 0, behavior });
    if (window.location.hash) {
      window.history.pushState(null, '', `${targetPath}${window.location.search}`);
    }
  }

  const navItems = NAV_LINKS.map(({ href, label }) => {
    const isCurrent =
      !href.includes('#') &&
      (pathname === href || (href !== '/' && pathname.startsWith(`${href}/`)));

    return (
      <li key={href}>
        <Link
          href={href}
          aria-current={isCurrent ? 'page' : undefined}
          onClick={(e) => handleNavClick(e, href)}
        >
          {label}
        </Link>
      </li>
    );
  });

  return (
    <header className={`hdr${menuOpen ? ' menu-open' : ''}`}>
      <div className="hdr-bar">
        <Link
          href="/"
          className="logo"
          aria-label="Студрада ФПМІ — на головну"
          onClick={(e) => handleNavClick(e, '/')}
        >
          ∑ Студрада ФПМІ
        </Link>

        <nav className="nav-d" aria-label="Основна навігація">
          <ul>{navItems}</ul>
        </nav>

        <button
          ref={burgerRef}
          type="button"
          className="burger"
          aria-expanded={menuOpen}
          aria-controls="mobile-menu"
          aria-label={menuOpen ? 'Закрити меню' : 'Відкрити меню'}
          onClick={() => setMenuOpen((prev) => !prev)}
        >
          <span aria-hidden="true" />
          <span aria-hidden="true" />
          <span aria-hidden="true" />
        </button>
      </div>

      <nav ref={mobileMenuRef} id="mobile-menu" className="mnav" aria-label="Мобільна навігація">
        <ul>{navItems}</ul>
      </nav>
    </header>
  );
}