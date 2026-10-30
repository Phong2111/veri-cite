// Final capture of the two paper figures from the REAL system (VITE_USE_MOCK=false).
//  fig_dashboard.png : report/dashboard view (integrity gauge + defect distribution + citation table)
//  fig_drawer.png    : Semantic Evidence Drawer opened on the context-mismatch citation ([4])
const { chromium } = require('playwright-core');
const path = require('path');
const fs = require('fs');

const BASE = 'http://localhost:5173';
const PDF = process.argv[2] || 'D:/veri-cite/scratch/paper_eval_out/pdfs/synthetic_essay_01.pdf';
const ROW = parseInt(process.argv[3] || '4', 10); // 1-based table row to open in the drawer
const OUT = 'D:/veri-cite/scratch/shots/final';
fs.mkdirSync(OUT, { recursive: true });

(async () => {
  const browser = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true });
  const ctx = await browser.newContext({ viewport: { width: 1600, height: 1000 }, deviceScaleFactor: 2 });
  const page = await ctx.newPage();

  await page.goto(`${BASE}/register`);
  await page.fill('#register-name', 'Vo Thanh Phong');
  await page.fill('#register-email', `paper${Date.now()}@example.edu`);
  await page.fill('#register-password', 'Passw0rd!2026');
  await page.click('#register-submit-btn');
  await page.waitForURL('**/dashboard', { timeout: 20000 });
  await page.waitForLoadState('networkidle');

  await page.setInputFiles('input[type=file]', PDF);
  await page.waitForTimeout(800);
  await page.click('#analyze-essay-btn');
  await page.waitForURL('**/reports/**', { timeout: 300000 });
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(2500);
  console.log('report url', page.url());

  await page.screenshot({ path: path.join(OUT, 'fig_dashboard.png') });
  fs.writeFileSync(path.join(OUT, 'report_url.txt'), page.url());

  // open the drawer for the requested citation row
  const rows = page.locator('table tbody tr');
  console.log('rows', await rows.count());
  await rows.nth(ROW - 1).click();
  await page.waitForTimeout(2500);
  await page.screenshot({ path: path.join(OUT, 'fig_drawer.png') });
  await page.screenshot({ path: path.join(OUT, 'drawer_fullpage.png'), fullPage: true });
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
