import type { Metadata } from 'next';

const siteTitle = 'Студентська рада ФПМІ';
const siteDescription =
  'Студентська рада факультету прикладної математики та інформатики ЛНУ імені Івана Франка.';
const siteUrl = process.env.NEXT_PUBLIC_SITE_URL;

export const siteMetadata: Metadata = {
  ...(siteUrl ? { metadataBase: new URL(siteUrl) } : {}),
  title: {
    default: siteTitle,
    template: `%s · ${siteTitle}`,
  },
  description: siteDescription,
  openGraph: {
    type: 'website',
    locale: 'uk_UA',
    siteName: siteTitle,
    title: siteTitle,
    description: siteDescription,
    images: [
      {
        url: '/og-image.png',
        width: 1200,
        height: 630,
        alt: siteTitle,
      },
    ],
  },
  twitter: {
    card: 'summary_large_image',
    title: siteTitle,
    description: siteDescription,
    images: ['/og-image.png'],
  },
};
