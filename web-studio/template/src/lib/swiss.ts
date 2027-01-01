// Swiss typography helpers (de-CH): no "ß", guillemets «…», apostrophe thousands (1'234.50).
const nf = (o?: Intl.NumberFormatOptions) => new Intl.NumberFormat("de-CH", o);

export const formatNumber = (n: number) => nf().format(n);
export const formatCHF = (n: number) =>
  nf({ style: "currency", currency: "CHF" }).format(n);
export const formatDate = (d: Date) =>
  new Intl.DateTimeFormat("de-CH", { dateStyle: "long" }).format(d);

/** Swiss German spelling: "ß" -> "ss", German quotes -> guillemets. */
export function swissText(s: string): string {
  return s
    .replace(/ß/g, "ss")
    .replace(/[„“]([^“”"]*)[“”]/g, "«$1»")
    .replace(/"([^"]*)"/g, "«$1»");
}
