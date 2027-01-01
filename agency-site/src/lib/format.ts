const chf = new Intl.NumberFormat("de-CH", { style: "currency", currency: "CHF", maximumFractionDigits: 0 });
/** 4900 -> "CHF 4’900" (Swiss formatting) */
export const formatCHF = (n: number) => chf.format(n);
