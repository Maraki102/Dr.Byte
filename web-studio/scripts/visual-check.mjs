#!/usr/bin/env node
// Visual QA before delivery: opens a site on iPhone + desktop with Playwright,
// saves full-page screenshots and fails on layout/SEO errors.
// Usage: node web-studio/scripts/visual-check.mjs <url> [outDir] [--lang de-CH]
import { createRequire } from "node:module";
import { execSync } from "node:child_process";
import { mkdirSync, writeFileSync, existsSync } from "node:fs";
import { join } from "node:path";

// Use the project's playwright if installed, else the global one.
function loadPlaywright() {
  const req = createRequire(join(process.cwd(), "noop.js"));
  try { return req("playwright"); } catch {}
  const globalRoot = execSync("npm root -g").toString().trim();
  return createRequire(join(globalRoot, "noop.js"))("playwright");
}
const { chromium, devices } = loadPlaywright();

const args = process.argv.slice(2);
const url = args.find((a) => /^https?:\/\//.test(a));
if (!url) {
  console.error("usage: visual-check.mjs <url> [outDir] [--lang de-CH]");
  process.exit(2);
}
const langIdx = args.indexOf("--lang");
const wantLang = langIdx >= 0 ? args[langIdx + 1] : null;
const outDir = args.find((a, i) => !a.startsWith("-") && a !== url && args[i - 1] !== "--lang") ?? "web-studio/qa";
mkdirSync(outDir, { recursive: true });

const exe = "/opt/pw-browsers/chromium";
const browser = await chromium.launch(existsSync(exe) ? { executablePath: exe } : {});

const profiles = [
  { name: "iphone-15", ctx: { ...devices["iPhone 15"] } },
  { name: "iphone-se", ctx: { ...devices["iPhone SE"] } },
  { name: "desktop-1440", ctx: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 } },
];

const report = { url, checkedAt: new Date().toISOString(), profiles: [], errors: [], warnings: [] };

for (const p of profiles) {
  const context = await browser.newContext(p.ctx);
  const page = await context.newPage();
  const consoleErrors = [];
  const badResponses = [];
  page.on("console", (m) => m.type() === "error" && consoleErrors.push(m.text()));
  page.on("pageerror", (e) => consoleErrors.push(String(e)));
  page.on("response", (r) => r.status() >= 400 && badResponses.push(`${r.status()} ${r.url()}`));

  const t0 = Date.now();
  await page.goto(url, { waitUntil: "networkidle" });
  const loadMs = Date.now() - t0;
  await page.waitForTimeout(400);

  const audit = await page.evaluate(() => {
    const vw = document.documentElement.clientWidth;
    const overflowX = document.documentElement.scrollWidth > vw + 1;
    const offenders = [];
    for (const el of document.querySelectorAll("body *")) {
      const r = el.getBoundingClientRect();
      const cs = getComputedStyle(el);
      if (cs.position === "fixed" || cs.visibility === "hidden" || r.width === 0) continue;
      if (r.right > vw + 1 || r.left < -1) offenders.push(`${el.tagName.toLowerCase()}.${[...el.classList].slice(0, 3).join(".")}`);
      if (offenders.length >= 8) break;
    }
    const smallTargets = [...document.querySelectorAll("a, button, [role=button], input, select")]
      .filter((el) => {
        const r = el.getBoundingClientRect();
        if (r.width <= 1 || r.height <= 1) return false; // visually hidden (sr-only)
        if (getComputedStyle(el).display === "inline" && el.closest("p, li")) return false; // inline text link (WCAG 2.5.8 exception)
        return r.height < 24 || r.width < 24;
      })
      .map((el) => (el.textContent || el.getAttribute("aria-label") || el.tagName).trim().slice(0, 40));
    const imgsNoAlt = [...document.images].filter((i) => !i.hasAttribute("alt")).map((i) => i.src);
    const brokenImgs = [...document.images].filter((i) => i.complete && i.naturalWidth === 0).map((i) => i.src);
    const meta = (n) => document.querySelector(`meta[name="${n}"], meta[property="${n}"]`)?.getAttribute("content") ?? null;
    return {
      vw, overflowX, offenders, smallTargets, imgsNoAlt, brokenImgs,
      title: document.title,
      lang: document.documentElement.lang,
      description: meta("description"),
      ogTitle: meta("og:title"),
      viewport: meta("viewport"),
      canonical: document.querySelector('link[rel="canonical"]')?.href ?? null,
      h1Count: document.querySelectorAll("h1").length,
      hasEszett: /ß/.test(document.body.innerText),
      placeholders: [...new Set(document.body.innerText.match(/\[[^\]\n]{2,60}\]/g) || [])].slice(0, 8),
    };
  });

  const shot = join(outDir, `${p.name}.png`);
  await page.screenshot({ path: shot, fullPage: true });
  report.profiles.push({ name: p.name, loadMs, screenshot: shot, ...audit, consoleErrors, badResponses });

  const tag = `[${p.name}]`;
  if (audit.overflowX) report.errors.push(`${tag} horizontal scroll (content wider than ${audit.vw}px): ${audit.offenders.join(", ")}`);
  if (audit.brokenImgs.length) report.errors.push(`${tag} broken images: ${audit.brokenImgs.join(", ")}`);
  if (consoleErrors.length) report.errors.push(`${tag} console errors: ${consoleErrors.slice(0, 5).join(" | ")}`);
  if (badResponses.length) report.errors.push(`${tag} failed requests: ${badResponses.slice(0, 5).join(" | ")}`);
  if (audit.imgsNoAlt.length) report.warnings.push(`${tag} images without alt: ${audit.imgsNoAlt.length}`);
  if (audit.smallTargets.length) report.warnings.push(`${tag} tap targets under 24px: ${audit.smallTargets.slice(0, 5).join(", ")}`);
  if (loadMs > 3000) report.warnings.push(`${tag} slow load: ${loadMs} ms`);
  await context.close();
}

const first = report.profiles[0];
if (!first.title) report.errors.push("missing <title>");
if (!first.description) report.errors.push("missing meta description");
if (!first.viewport) report.errors.push("missing viewport meta");
if (!first.ogTitle) report.warnings.push("missing og:title");
if (!first.canonical) report.warnings.push("missing canonical link");
if (first.placeholders.length) report.warnings.push(`placeholders still on the page: ${first.placeholders.join(", ")}`);
if (first.h1Count !== 1) report.warnings.push(`expected exactly one <h1>, found ${first.h1Count}`);
if (wantLang && first.lang !== wantLang) report.errors.push(`html lang is "${first.lang}", expected "${wantLang}"`);
if (wantLang === "de-CH" && first.hasEszett) report.errors.push('de-CH text contains "ß" (Swiss spelling uses "ss")');

await browser.close();
writeFileSync(join(outDir, "report.json"), JSON.stringify(report, null, 2));
console.log(`checked ${url} -> ${outDir}`);
for (const p of report.profiles) console.log(`  ${p.name}: ${p.loadMs} ms, screenshot ${p.screenshot}`);
for (const e of report.errors) console.log(`  ERROR ${e}`);
for (const w of report.warnings) console.log(`  warn  ${w}`);
console.log(report.errors.length ? "RESULT: FAIL" : "RESULT: PASS");
process.exit(report.errors.length ? 1 : 0);
