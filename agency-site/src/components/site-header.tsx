import Link from "next/link";
import { agency } from "@/lib/content";

const nav = [
  { href: "/#leistungen", label: "Leistungen" },
  { href: "/#arbeiten", label: "Arbeiten" },
  { href: "/#preise", label: "Preise" },
  { href: "/#kontakt", label: "Kontakt" },
];

export function SiteHeader() {
  return (
    <header className="sticky top-0 z-40 border-b border-black/10 bg-white/90 pt-[env(safe-area-inset-top)] backdrop-blur supports-[backdrop-filter]:bg-white/75">
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-5 sm:px-8">
        <Link href="/" className="flex min-h-11 items-center gap-2.5 font-display text-[15px] font-semibold tracking-tight">
          <span aria-hidden className="size-3 bg-swiss" />
          {agency.name}
        </Link>
        <nav aria-label="Hauptnavigation" className="hidden md:block">
          <ul className="flex items-center gap-1 text-sm">
            {nav.map((n) => (
              <li key={n.href}>
                <Link href={n.href} className="inline-flex min-h-11 items-center px-3 text-neutral-600 transition-colors hover:text-black">
                  {n.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
        <Link href="/#kontakt" className="inline-flex min-h-11 items-center bg-black px-4 text-sm font-medium text-white transition-colors hover:bg-swiss">
          Erstgespräch
        </Link>
      </div>
    </header>
  );
}
