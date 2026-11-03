// Drives the real VeriCite UI (Vite dev server + FastAPI backend) with system Chrome and
// captures high-resolution screenshots for the paper (fig_dashboard.png / fig_drawer.png).
const { chromium } = require('playwright-core');
const path = require('path');
const fs = require('fs');

const BASE = 'http://localhost:5173';
const PDF = process.argv[2] || 'D:/veri-cite/scratch/paper_eval_out/pdfs/synthetic_essay_01.pdf';
const OUT = 'D:/veri-cite/scratch/shots/out';
fs.mkdirSync(OUT, { recursive: true });

(async () => {
  const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
  const ctx = await browser.newContext({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 2 });
  const page = await ctx.newPage();
  page.on('console', m => { if (m.type() === 'error') console.log('console.error:', m.text().slice(0, 200)); });

  await page.goto(`${BASE}/register`);
  await page.fill('#register-name', 'Paper Screenshot User');
  await page.fill('#register-email', `paper${Date.now()}@example.edu`);
  await page.fill('#register-password', 'Passw0rd!2026');
  await page.click('#register-submit-btn');
  await page.waitForURL('**/dashboard', { timeout: 20000 });
  await page.waitForTimeout(1500);
  await page.screenshot({ path: path.join(OUT, '01_dashboard_empty.png') });

  await page.setInputFiles('input[type=file]', PDF);
  await page.waitForTimeout(800);
  await page.screenshot({ path: path.join(OUT, '02_after_select.png') });
  await page.click('#analyze-essay-btn');
  await page.waitForURL('**/reports/**', { timeout: 180000 });
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(3000);
  await page.screenshot({ path: path.join(OUT, '03_report.png'), fullPage: true });
  console.log('report url', page.url());
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
