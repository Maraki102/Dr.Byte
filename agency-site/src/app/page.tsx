import { ArrowRight, ArrowUpRight, Check } from "lucide-react";
import { SectionHead } from "@/components/section-head";
import { agency, care, packages, projects, seo, services, steps } from "@/lib/content";
import { formatCHF } from "@/lib/format";

const vatNote = agency.vatRegistered ? "Preise exkl. MWST." : "Richtpreise in CHF. Nicht mehrwertsteuerpflichtig.";

export default function Home() {
  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "ProfessionalService",
    name: agency.name,
    url: agency.url,
    email: agency.email,
    description: seo.description,
    areaServed: { "@type": "Country", name: "Schweiz" },
    knowsLanguage: ["de-CH", "fr-CH", "it-CH", "en"],
    makesOffer: packages.map((p) => ({
      "@type": "Offer",
      name: p.name,
      priceCurrency: "CHF",
      price: p.price,
    })),
  };

  return (
    <main>
      {/* Hero */}
      <section className="mx-auto max-w-6xl px-5 pt-14 pb-16 sm:px-8 sm:pt-24 sm:pb-24">
        <p className="flex items-center gap-2 text-sm font-medium text-neutral-600">
          <span aria-hidden className="size-2 bg-swiss" />
          Web Design &amp; KI-Automatisierung für KMU
        </p>
        <h1 className="mt-6 max-w-5xl font-display text-[2.6rem] leading-[1.02] font-semibold tracking-[-0.035em] text-balance hyphens-auto sm:text-7xl lg:text-[5.5rem]">
          Websites und Automatisierungen, die im Alltag arbeiten.
        </h1>
        <div className="mt-10 grid gap-8 border-t border-black/10 pt-8 md:grid-cols-12">
          <p className="max-w-xl text-lg leading-relaxed text-pretty text-neutral-600 md:col-span-7">
            Wir gestalten schnelle, mobile Websites und automatisieren wiederkehrende Büroarbeit mit KI –
            für Schweizer KMU, in Deutsch, Französisch und Italienisch.
          </p>
          <div className="flex flex-col gap-3 sm:flex-row md:col-span-5 md:flex-col md:items-end">
            <a href="#kontakt" className="inline-flex min-h-12 items-center justify-center gap-2 bg-black px-6 font-medium text-white transition-colors hover:bg-swiss">
              Erstgespräch buchen <ArrowRight className="size-4" aria-hidden />
            </a>
            <a href="#preise" className="inline-flex min-h-12 items-center justify-center border border-black px-6 font-medium transition-colors hover:bg-black hover:text-white">
              Pakete ansehen
            </a>
          </div>
        </div>
      </section>

      {/* Leistungen */}
      <section aria-labelledby="leistungen" className="mx-auto max-w-6xl px-5 pb-20 sm:px-8 sm:pb-28">
        <SectionHead no="01 — Leistungen" id="leistungen" title="Zwei Dinge, richtig gemacht." />
        <div className="mt-10 grid gap-px bg-black/10 md:grid-cols-2">
          {services.map((s) => (
            <article key={s.no} className="bg-white p-0 py-8 md:p-10 md:first:pl-0">
              <p className="font-display text-sm font-semibold text-neutral-400">{s.no}</p>
              <h3 className="mt-3 font-display text-2xl font-semibold tracking-tight">{s.title}</h3>
              <p className="mt-2 text-pretty text-neutral-600">{s.lead}</p>
              <ul className="mt-6 space-y-3">
                {s.points.map((p) => (
                  <li key={p} className="flex gap-3 text-[15px]">
                    <Check className="mt-0.5 size-4 shrink-0 text-swiss" aria-hidden />
                    <span>{p}</span>
                  </li>
                ))}
              </ul>
            </article>
          ))}
        </div>
      </section>

      {/* Arbeiten */}
      <section aria-labelledby="arbeiten" className="mx-auto max-w-6xl px-5 pb-20 sm:px-8 sm:pb-28">
        <SectionHead no="02 — Arbeiten" id="arbeiten" title="Ausgewählte Projekte." />
        <ul className="mt-10 grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {projects.map((p, i) => (
            <li key={i}>
              <article className="group flex h-full flex-col border border-black/10">
                <div
                  aria-hidden
                  className={
                    p.placeholder
                      ? "aspect-[4/3] bg-[repeating-linear-gradient(135deg,#f5f5f5_0_12px,#fff_12px_24px)]"
                      : "aspect-[4/3] bg-neutral-100"
                  }
                />
                <div className="flex flex-1 flex-col p-5">
                  <p className="text-xs font-medium tracking-wide text-neutral-500 uppercase">{p.category}</p>
                  <h3 className="mt-2 font-display text-lg font-semibold">
                    {p.href ? (
                      <a href={p.href} className="inline-flex items-center gap-1 hover:text-swiss">
                        {p.title} <ArrowUpRight className="size-4" aria-hidden />
                      </a>
                    ) : (
                      p.title
                    )}
                  </h3>
                  {p.client && <p className="text-sm text-neutral-600">{p.client}</p>}
                  <p className="mt-2 text-sm text-pretty text-neutral-600">{p.summary}</p>
                </div>
              </article>
            </li>
          ))}
        </ul>
      </section>

      {/* Ablauf */}
      <section aria-labelledby="ablauf" className="mx-auto max-w-6xl px-5 pb-20 sm:px-8 sm:pb-28">
        <SectionHead no="03 — Ablauf" id="ablauf" title="In vier Schritten online." />
        <ol className="mt-10 grid gap-8 sm:grid-cols-2 lg:grid-cols-4">
          {steps.map((s) => (
            <li key={s.no} className="border-t border-black/10 pt-5">
              <p className="font-display text-5xl font-semibold tracking-tight text-neutral-200">{s.no}</p>
              <h3 className="mt-3 font-display text-lg font-semibold">{s.title}</h3>
              <p className="mt-1 text-sm text-pretty text-neutral-600">{s.text}</p>
            </li>
          ))}
        </ol>
      </section>

      {/* Preise */}
      <section aria-labelledby="preise" className="mx-auto max-w-6xl px-5 pb-20 sm:px-8 sm:pb-28">
        <SectionHead no="04 — Preise" id="preise" title="Klare Pakete in CHF." lead={vatNote} />
        <ul className="mt-10 grid gap-5 lg:grid-cols-3">
          {packages.map((p) => (
            <li key={p.name}>
              <article
                className={`flex h-full flex-col p-6 sm:p-8 ${"highlight" in p && p.highlight ? "bg-black text-white" : "border border-black/10"}`}
              >
                <h3 className="font-display text-xl font-semibold">{p.name}</h3>
                <p className={`mt-1 text-sm ${"highlight" in p && p.highlight ? "text-neutral-300" : "text-neutral-600"}`}>{p.for}</p>
                <p className="mt-6 font-display tracking-tight">
                  {p.prefix && <span className="mr-1.5 text-lg">{p.prefix}</span>}
                  <span className="text-4xl font-semibold">{formatCHF(p.price)}</span>
                  <span className={`ml-2 text-sm ${"highlight" in p && p.highlight ? "text-neutral-300" : "text-neutral-500"}`}>{p.unit}</span>
                </p>
                <ul className="mt-6 flex-1 space-y-2.5 text-[15px]">
                  {p.features.map((f) => (
                    <li key={f} className="flex gap-3">
                      <Check className="mt-0.5 size-4 shrink-0 text-swiss" aria-hidden />
                      {f}
                    </li>
                  ))}
                </ul>
                <a
                  href="#kontakt"
                  className={`mt-8 inline-flex min-h-12 items-center justify-center font-medium transition-colors ${
                    "highlight" in p && p.highlight ? "bg-white text-black hover:bg-swiss hover:text-white" : "border border-black hover:bg-black hover:text-white"
                  }`}
                >
                  Anfragen
                </a>
              </article>
            </li>
          ))}
        </ul>
        <div className="mt-5 flex flex-col gap-2 border border-black/10 p-6 sm:flex-row sm:items-center sm:justify-between sm:p-8">
          <div>
            <h3 className="font-display text-lg font-semibold">{care.name}</h3>
            <p className="text-sm text-neutral-600">{care.text}</p>
          </div>
          <p className="font-display text-2xl font-semibold whitespace-nowrap">
            {formatCHF(care.price)} <span className="text-sm font-normal text-neutral-500">{care.unit}</span>
          </p>
        </div>
      </section>

      {/* Kontakt */}
      <section aria-labelledby="kontakt" className="bg-neutral-950 text-white">
        <div className="mx-auto grid max-w-6xl gap-10 px-5 py-20 sm:px-8 sm:py-28 md:grid-cols-12">
          <div className="md:col-span-7">
            <p className="font-display text-sm font-semibold text-swiss">05 — Kontakt</p>
            <h2 id="kontakt" className="mt-4 font-display text-4xl font-semibold tracking-tight text-balance sm:text-5xl">
              Lassen Sie uns 30 Minuten sprechen.
            </h2>
            <p className="mt-4 max-w-lg text-pretty text-neutral-300">
              Kostenloses Erstgespräch per Video. Sie schildern Ihr Vorhaben, wir sagen ehrlich, was sinnvoll ist –
              und was nicht.
            </p>
          </div>
          <div className="flex flex-col justify-end gap-3 md:col-span-5">
            {agency.calUrl ? (
              <a
                href={agency.calUrl}
                target="_blank"
                rel="noopener"
                className="inline-flex min-h-12 items-center justify-center gap-2 bg-swiss px-6 font-medium text-white transition-colors hover:bg-white hover:text-black"
              >
                Termin wählen (Cal.com) <ArrowUpRight className="size-4" aria-hidden />
              </a>
            ) : (
              <p className="border border-dashed border-white/30 px-6 py-3 text-center text-sm text-neutral-400" data-placeholder="cal">
                [Cal.com-Link folgt – NEXT_PUBLIC_CAL_URL setzen]
              </p>
            )}
            <a
              href={`mailto:${agency.email}`}
              className="inline-flex min-h-12 items-center justify-center border border-white/40 px-6 font-medium transition-colors hover:bg-white hover:text-black"
            >
              {agency.email}
            </a>
          </div>
        </div>
      </section>

      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
    </main>
  );
}
