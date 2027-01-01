import Link from "next/link";
import { agency } from "@/lib/content";

export function SiteFooter() {
  return (
    <footer className="border-t border-black/10 pb-[env(safe-area-inset-bottom)]">
      <div className="mx-auto grid max-w-6xl gap-6 px-5 py-10 text-sm text-neutral-600 sm:grid-cols-2 sm:px-8">
        <div className="flex items-center gap-2.5">
          <span aria-hidden className="size-2.5 bg-swiss" />
          <span className="font-medium text-black">{agency.name}</span>
          <span>· {agency.city}</span>
        </div>
        <nav aria-label="Rechtliches" className="sm:justify-self-end">
          <ul className="flex gap-2">
            <li><Link href="/impressum" className="inline-flex min-h-11 items-center px-2 hover:text-black">Impressum</Link></li>
            <li><Link href="/datenschutz" className="inline-flex min-h-11 items-center px-2 hover:text-black">Datenschutz</Link></li>
          </ul>
        </nav>
      </div>
    </footer>
  );
}
