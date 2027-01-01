export function LegalPage({ title, updated, children }: { title: string; updated?: string; children: React.ReactNode }) {
  return (
    <main className="mx-auto max-w-3xl px-5 pt-14 pb-24 sm:px-8 sm:pt-20">
      <h1 className="font-display text-4xl font-semibold tracking-tight hyphens-auto sm:text-5xl">{title}</h1>
      {updated && <p className="mt-3 text-sm text-neutral-500">Stand: {updated}</p>}
      <div className="mt-10 space-y-4 text-[15px] leading-relaxed text-pretty text-neutral-800 hyphens-auto [&_a]:underline [&_a]:underline-offset-2 [&_h2]:mt-10 [&_h2]:border-t [&_h2]:border-black [&_h2]:pt-4 [&_h2]:font-display [&_h2]:text-xl [&_h2]:font-semibold [&_h2]:text-black [&_ul]:list-disc [&_ul]:space-y-1.5 [&_ul]:pl-5">
        {children}
      </div>
    </main>
  );
}
