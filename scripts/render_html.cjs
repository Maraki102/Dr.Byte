// Render a local HTML file to a PNG with the pre-installed Chromium (Playwright). Free, no network.
//   node scripts/render_html.cjs <page.html> <out.png> [width] [height] [scale]
const { chromium } = require("playwright");

(async () => {
  const [page_, out, w = "1280", h = "720", scale = "1.5"] = process.argv.slice(2);
  if (!page_ || !out) {
    console.error("usage: render_html.cjs <page.html> <out.png> [width] [height] [scale]");
    process.exit(2);
  }
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({
      viewport: { width: Number(w), height: Number(h) },
      deviceScaleFactor: Number(scale),
    });
    await page.goto("file://" + require("path").resolve(page_));
    await page.evaluate(() => document.fonts.ready);
    await page.waitForFunction(() => window.__ready === true, null, { timeout: 15000 });
    await page.screenshot({ path: out, clip: { x: 0, y: 0, width: Number(w), height: Number(h) } });
  } finally {
    await browser.close();
  }
})().catch((err) => {
  console.error(err.message || err);
  process.exit(1);
});
