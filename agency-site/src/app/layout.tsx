import type { Metadata, Viewport } from "next";
import { Inter, Inter_Tight } from "next/font/google";
import { SiteFooter } from "@/components/site-footer";
import { SiteHeader } from "@/components/site-header";
import { agency, seo } from "@/lib/content";
import "./globals.css";

// next/font self-hosts the fonts: no request to Google from the visitor's browser (nDSG).
const inter = Inter({ variable: "--font-sans", subsets: ["latin"], display: "swap" });
const interTight = Inter_Tight({ variable: "--font-display", subsets: ["latin"], display: "swap" });

export const metadata: Metadata = {
  metadataBase: new URL(agency.url),
  title: { default: `${seo.title} | ${agency.name}`, template: `%s | ${agency.name}` },
  description: seo.description,
  alternates: { canonical: "/" },
  openGraph: {
    type: "website",
    locale: "de_CH",
    url: "/",
    siteName: agency.name,
    title: seo.title,
    description: seo.description,
  },
  twitter: { card: "summary_large_image", title: seo.title, description: seo.description },
  robots: { index: true, follow: true },
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  viewportFit: "cover",
  themeColor: "#ffffff",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="de-CH" className={`${inter.variable} ${interTight.variable} h-full antialiased`}>
      <body className="flex min-h-dvh flex-col bg-white text-neutral-950">
        <a href="#inhalt" className="sr-only focus:not-sr-only focus:absolute focus:left-4 focus:top-4 focus:z-50 focus:bg-black focus:px-4 focus:py-3 focus:text-white">
          Zum Inhalt springen
        </a>
        <SiteHeader />
        <div id="inhalt" className="flex-1">{children}</div>
        <SiteFooter />
      </body>
    </html>
  );
}
