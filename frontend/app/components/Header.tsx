'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { useEffect, type MouseEvent } from 'react';

const NAV_LINKS = [
  { href: '/', label: 'Головна' },
  { href: '/#about', label: 'Про нас' },
  { href: '/structure', label: 'Структура' },
  { href: '/#events', label: 'Події' },
  { href: '/#store', label: 'Амістор' },
  { href: '/#faq', label: 'Питання' },
] as const;

function closeMenu() {
  const toggle = document.getElementById('nav-toggle') as HTMLInputElement | null;
  if (toggle) toggle.checked = false;
}

function getScrollBehavior(): ScrollBehavior {
  return window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth';
}

export default function Header() {
  const pathname = usePathname();

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => e.key === 'Escape' && closeMenu();
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, []);

  function handleNavClick(e: MouseEvent<HTMLAnchorElement>, href: string) {
    closeMenu();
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

  const navItems = NAV_LINKS.map(({ href, label }) => (
    <li key={href}>
      <Link
        href={href}
        aria-current={!href.includes('#') && pathname === href ? 'page' : undefined}
        onClick={(e) => handleNavClick(e, href)}
      >
        {label}
      </Link>
    </li>
  ));

  return (
    <header className="hdr">
      <input type="checkbox" id="nav-toggle" className="nav-toggle" aria-label="Відкрити меню" />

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

        <label htmlFor="nav-toggle" className="burger" aria-hidden="true">
          <span />
          <span />
          <span />
        </label>
      </div>

      <nav id="mobile-menu" className="mnav" aria-label="Мобільна навігація">
        <ul>{navItems}</ul>
      </nav>
    </header>
  );
}