// All texts, prices and legal data of the agency site live here.
// [..] = placeholder Maria fills in before going live (visual-check warns about them).

export const agency = {
  name: "[Agenturname]",
  owner: "[Vorname Nachname]",
  street: "[Strasse Nr.]",
  city: "[PLZ Ort]",
  country: "Schweiz",
  email: "hallo@example.ch",
  phone: "",
  uid: "", // e.g. "CHE-123.456.789" (only if registered)
  vatRegistered: false,
  // Cal.com booking link, e.g. https://cal.com/<name>/erstgespraech
  calUrl: process.env.NEXT_PUBLIC_CAL_URL ?? "",
  url: process.env.NEXT_PUBLIC_SITE_URL ?? "http://localhost:3000",
  privacyUpdated: "15. Dezember 2026",
} as const;

export const seo = {
  title: "Web Design & KI-Automatisierung für KMU in der Schweiz",
  description:
    "Schnelle, mobile Websites und praktische KI-Automatisierungen für Schweizer KMU. Klare Pakete in CHF, persönliche Beratung, Datenschutz nach nDSG.",
};

export const services = [
  {
    no: "01",
    title: "Web Design",
    lead: "Websites, die auf dem iPhone genauso überzeugen wie am Desktop.",
    points: [
      "Mobile-first Design im klaren Schweizer Stil",
      "Schnelle Ladezeiten und saubere Technik (Next.js)",
      "SEO-Grundlagen: Titel, Beschreibungen, Sitemap, strukturierte Daten",
      "Mehrsprachig: Deutsch, Französisch, Italienisch, Englisch",
      "Datenschutzerklärung und Impressum nach Schweizer Recht",
    ],
  },
  {
    no: "02",
    title: "KI-Automatisierung",
    lead: "Wiederkehrende Büroarbeit an KI übergeben – nachvollziehbar und unter Ihrer Kontrolle.",
    points: [
      "Anfragen per E-Mail oder Formular automatisch vorsortieren",
      "Offerten- und Antwortentwürfe aus Ihren Vorlagen",
      "Website-Assistent, der häufige Fragen beantwortet",
      "Daten aus Formularen und PDFs in Ihre Tabellen übernehmen",
      "Datenschutz geklärt: Sie entscheiden, welche Daten wohin gehen",
    ],
  },
] as const;

// Real case studies only. Placeholder entries show as "Fallstudie folgt".
export const projects: {
  title: string;
  client: string;
  category: string;
  summary: string;
  href?: string;
  placeholder?: boolean;
}[] = [
  { title: "Fallstudie folgt", client: "", category: "Web Design", summary: "Hier erscheint bald ein abgeschlossenes Projekt.", placeholder: true },
  { title: "Fallstudie folgt", client: "", category: "KI-Automatisierung", summary: "Hier erscheint bald ein abgeschlossenes Projekt.", placeholder: true },
  { title: "Fallstudie folgt", client: "", category: "Web Design", summary: "Hier erscheint bald ein abgeschlossenes Projekt.", placeholder: true },
];

export const steps = [
  { no: "1", title: "Erstgespräch", text: "30 Minuten online, kostenlos. Wir klären Ziel, Umfang und Budget." },
  { no: "2", title: "Offerte", text: "Sie erhalten eine klare Offerte in CHF – ohne versteckte Kosten." },
  { no: "3", title: "Umsetzung", text: "Entwurf, zwei Korrekturrunden, Test auf iPhone und Desktop." },
  { no: "4", title: "Go-live", text: "Aufschaltung, kurze Einführung und auf Wunsch laufende Betreuung." },
] as const;

export const packages = [
  {
    name: "Start",
    price: 1900,
    prefix: "",
    unit: "einmalig",
    for: "Für Selbstständige und kleine Betriebe",
    features: ["One-Pager mit bis zu 5 Abschnitten", "Mobile-first und schnell", "Kontaktformular oder Terminlink", "SEO-Grundlagen", "Impressum und Datenschutzerklärung"],
  },
  {
    name: "Business",
    price: 4900,
    prefix: "",
    unit: "einmalig",
    for: "Für KMU mit mehreren Angeboten",
    features: ["Bis 6 Seiten", "Individuelles Design", "Zwei Sprachen", "SEO-Grundlagen und strukturierte Daten", "Einführung in die Inhaltspflege"],
    highlight: true,
  },
  {
    name: "KI-Automatisierung",
    price: 2400,
    prefix: "ab",
    unit: "pro Ablauf",
    for: "Für Teams mit wiederkehrender Büroarbeit",
    features: ["Analyse eines Arbeitsablaufs", "Umsetzung mit geprüften Tools", "Datenschutz-Check nach nDSG", "Schulung Ihres Teams", "30 Tage Feinschliff"],
  },
] as const;

export const care = { name: "Betreuung", price: 190, unit: "pro Monat", text: "Updates, kleine Anpassungen und Monitoring – monatlich kündbar." };
