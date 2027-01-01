import { ArrowRight, Gauge, Search, Smartphone } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { site } from "@/lib/site";
import { formatCHF } from "@/lib/swiss";

const features = [
  { icon: Smartphone, title: "Mobile-first", text: "Gebaut fürs iPhone, skaliert sauber bis zum Desktop." },
  { icon: Gauge, title: "Schnell", text: "Statisch vorgerendert, optimierte Schriften, kein Ballast." },
  { icon: Search, title: "SEO-bereit", text: "Meta-Tags, Open Graph, Sitemap und robots.txt inklusive." },
];

export default function Home() {
  const jsonLd = {
    "@context": "https://schema.org",
    "@type": "Organization",
    name: site.name,
    url: site.url,
  };

  return (
    <main className="flex-1 pt-[env(safe-area-inset-top)] pb-[env(safe-area-inset-bottom)]">
      <section className="mx-auto max-w-5xl px-5 pt-16 pb-12 sm:px-8 sm:pt-24 lg:pt-32">
        <Badge variant="secondary">Vorlage · de-CH</Badge>
        <h1 className="mt-5 text-balance text-4xl font-semibold tracking-tight hyphens-auto sm:text-5xl lg:text-6xl">
          Websites, die auf jedem Bildschirm überzeugen.
        </h1>
        <p className="mt-5 max-w-2xl text-pretty text-lg text-muted-foreground">
          {site.description} Ab {formatCHF(1490)} – «klar, schnell und schön».
        </p>
        <div className="mt-8 flex flex-col gap-3 sm:flex-row">
          <Button size="lg" className="h-12 w-full sm:w-auto">
            Projekt starten <ArrowRight aria-hidden />
          </Button>
          <Button size="lg" variant="outline" className="h-12 w-full sm:w-auto">
            Beispiele ansehen
          </Button>
        </div>
      </section>

      <section aria-labelledby="leistungen" className="mx-auto max-w-5xl px-5 pb-20 sm:px-8">
        <h2 id="leistungen" className="sr-only">Leistungen</h2>
        <div className="grid gap-4 sm:grid-cols-3">
          {features.map(({ icon: Icon, title, text }) => (
            <Card key={title}>
              <CardHeader>
                <Icon className="size-6 text-primary" aria-hidden />
                <CardTitle className="mt-2">{title}</CardTitle>
                <CardDescription>{text}</CardDescription>
              </CardHeader>
              <CardContent />
            </Card>
          ))}
        </div>
      </section>

      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
    </main>
  );
}
