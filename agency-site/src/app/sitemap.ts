import type { MetadataRoute } from "next";
import { agency } from "@/lib/content";

export default function sitemap(): MetadataRoute.Sitemap {
  return ["", "/datenschutz", "/impressum"].map((p) => ({
    url: `${agency.url}${p}`,
    changeFrequency: p ? "yearly" : "monthly",
    priority: p ? 0.3 : 1,
  }));
}
