// Render a code animation (an HTML page exposing window.render(t)) to numbered JPEG frames with Chromium.
// Free and local. Then: ffmpeg -framerate <fps> -i <dir>/f%05d.jpg ...
//   node scripts/render_frames.cjs <page.html> <out_dir> <seconds> [fps=30] [width=1080] [height=1920]
const { chromium } = require("playwright");
const path = require("path");
const fs = require("fs");

(async () => {
  const [page_, outDir, secs, fps = "30", w = "1080", h = "1920"] = process.argv.slice(2);
  if (!page_ || !outDir || !secs) {
    console.error("usage: render_frames.cjs <page.html> <out_dir> <seconds> [fps] [width] [height]");
    process.exit(2);
  }
  fs.mkdirSync(outDir, { recursive: true });
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
    await page.goto("file://" + path.resolve(page_));
    await page.evaluate(() => document.fonts.ready);
    await page.waitForFunction(() => typeof window.render === "function" && window.__ready === true, null, { timeout: 20000 });
    const total = Math.round(+secs * +fps);
    for (let i = 0; i < total; i++) {
      await page.evaluate((t) => window.render(t), i / +fps);
      await page.screenshot({ path: path.join(outDir, `f${String(i).padStart(5, "0")}.jpg`), type: "jpeg", quality: 92 });
      if (i % 150 === 0) console.log(`frame ${i}/${total}`);
    }
  } finally {
    await browser.close();
  }
})().catch((e) => { console.error(e.message || e); process.exit(1); });
