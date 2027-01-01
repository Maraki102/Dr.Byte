export function SectionHead({ no, id, title, lead }: { no: string; id: string; title: string; lead?: string }) {
  return (
    <div className="grid gap-4 border-t border-black pt-6 md:grid-cols-12">
      <p className="font-display text-sm font-semibold text-swiss md:col-span-3">{no}</p>
      <div className="md:col-span-9">
        <h2 id={id} className="font-display text-3xl font-semibold tracking-tight text-balance sm:text-4xl">
          {title}
        </h2>
        {lead && <p className="mt-3 max-w-2xl text-pretty text-neutral-600">{lead}</p>}
      </div>
    </div>
  );
}
