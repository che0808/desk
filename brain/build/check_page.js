#!/usr/bin/env node
/* Looks at a page the way a picky user would: phone, tablet and desktop, then tries to break it.
 *   node brain/build/check_page.js <file.html|url> [--out DIR] [--click]
 * Writes a screenshot per size and prints what is wrong. Exit 1 if anything is a FAIL.
 * --click presses every button, one fresh page each; only allowed on local files and localhost. */
const { chromium } = require('playwright');
const path = require('path'), fs = require('fs');

const args = process.argv.slice(2), target = args.find((a, i) => !a.startsWith('--') && args[i - 1] !== '--out');
if (!target) { console.log('usage: check_page.js <file.html|url> [--out DIR] [--click]'); process.exit(2); }
const out = args.includes('--out') ? args[args.indexOf('--out') + 1] : 'page-check';
const url = /^https?:|^file:/.test(target) ? target : 'file://' + path.resolve(target);
const local = /^file:|^https?:\/\/(localhost|127\.0\.0\.1)([:/]|$)/.test(url);
const SIZES = { phone: [390, 844], tablet: [820, 1180], desktop: [1440, 900] };

function inspect(phone) {
  const bad = [], name = e => (e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + ' "' + (e.innerText || e.getAttribute('aria-label') || '').trim().slice(0, 30) + '"');
  const shown = e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return r.width > 1 && r.height > 1 && s.visibility !== 'hidden' && +s.opacity > 0.05; };
  const add = (level, what, els) => els.length && bad.push([level, `${what} (${els.length}): ` + els.slice(0, 4).map(name).join(', ')]);
  const all = [...document.querySelectorAll('body *')].filter(shown), W = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > W + 1) {
    const scrolls = e => { for (let p = e.parentElement; p; p = p.parentElement) if (/auto|scroll|hidden|clip/.test(getComputedStyle(p).overflowX)) return true; return false; };
    bad.push(['FAIL', 'page scrolls sideways: ' + all.filter(e => e.getBoundingClientRect().right > W + 1 && !scrolls(e)).slice(-3).map(name).join(', ')]);
  }
  // Contrast, only where the background is a plain color; pictures and gradients need eyes.
  const cv = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
  const rgb = c => { cv.clearRect(0, 0, 1, 1); cv.fillStyle = c; cv.fillRect(0, 0, 1, 1); const d = cv.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255]; };
  const over = (t, b) => [0, 1, 2].map(i => t[i] * t[3] + b[i] * (1 - t[3]));
  const lum = c => c.slice(0, 3).map(v => (v /= 255) <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4).reduce((s, v, i) => s + v * [.2126, .7152, .0722][i], 0);
  const back = e => { const layers = []; for (let p = e; p; p = p.parentElement) { const s = getComputedStyle(p); if (s.backgroundImage !== 'none') return null; const c = rgb(s.backgroundColor); if (c[3] > 0) layers.push(c); if (c[3] > .99) break; }
    return layers.reverse().reduce((b, l) => over(l, b), [255, 255, 255]); };
  const faint = [], tiny = [];
  for (const e of all) {
    if (![...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) || e.closest('[aria-hidden=true],[disabled]')) continue;
    const s = getComputedStyle(e), px = parseFloat(s.fontSize), b = back(e);
    if (px < 12) tiny.push(e);
    if (!b) continue;
    const l = [lum(over(rgb(s.color), b)), lum(b)].sort((x, y) => y - x), ratio = (l[0] + .05) / (l[1] + .05);
    if (ratio < (px >= 24 || (px >= 18.66 && +s.fontWeight >= 700) ? 3 : 4.5)) faint.push(e);
  }
  add('FAIL', 'text too faint to read', faint);
  add('WARN', 'text under 12px', tiny);
  add('WARN', 'text cut off', all.filter(e => e.scrollWidth > e.clientWidth + 2 && getComputedStyle(e).overflowX === 'hidden' && e.innerText && e.children.length === 0));
  const press = all.filter(e => e.matches('a[href],button,input:not([type=hidden]),select,textarea,[role=button]'));
  if (phone) add('FAIL', 'too small to tap (under 24px)', press.filter(e => { const rs = [e, e.closest('label')].filter(Boolean).map(x => x.getBoundingClientRect()); return !rs.some(r => r.width >= 24 && r.height >= 24) && !(e.matches('a') && getComputedStyle(e).display === 'inline'); }));
  add('FAIL', 'control with no name for screen readers', press.filter(e => e.matches('input,select,textarea')
    ? !(e.labels?.length || e.getAttribute('aria-label') || e.getAttribute('aria-labelledby') || /submit|button/.test(e.type)) : !(e.innerText?.trim() || e.getAttribute('aria-label') || e.title || e.querySelector('img[alt]:not([alt=""]),svg title'))));
  add('FAIL', 'picture without alt text', all.filter(e => e.matches('img:not([alt])')));
  add('FAIL', 'broken picture', all.filter(e => e.matches('img') && e.complete && !e.naturalWidth));
  if (!document.title) bad.push(['FAIL', 'no page title']);
  if (!document.documentElement.lang) bad.push(['WARN', 'no language set']);
  if (!document.querySelector('meta[name=viewport]')) bad.push(['FAIL', 'no viewport tag: phones will shrink it']);
  if (document.querySelectorAll('h1').length !== 1) bad.push(['WARN', `${document.querySelectorAll('h1').length} main headings, want 1`]);
  if (/lorem ipsum|\bTODO\b|undefined|\bNaN\b|\[object Object\]/i.test(document.body.innerText)) bad.push(['FAIL', 'placeholder or broken text on the page']);
  return bad;
}

(async () => {
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch(), seen = new Map(), note = (size, level, msg) => { const k = level + '|' + msg; seen.set(k, [...(seen.get(k) || []), size]); };
  const open = async (size, w, h, extra = {}) => {
    const page = await browser.newPage({ viewport: { width: w, height: h }, ...extra });
    page.on('console', m => m.type() === 'error' && note(size, 'FAIL', 'browser error: ' + m.text().slice(0, 160)));
    page.on('pageerror', e => note(size, 'FAIL', 'script crashed: ' + e.message.slice(0, 160)));
    page.on('requestfailed', r => note(size, 'FAIL', 'did not load: ' + r.url().slice(0, 120)));
    await page.addInitScript(() => { window.__shift = 0; new PerformanceObserver(l => l.getEntries().forEach(e => { if (!e.hadRecentInput) window.__shift += e.value; })).observe({ type: 'layout-shift', buffered: true }); });
    await page.goto(url, { waitUntil: 'load', timeout: 45000 });
    await page.waitForTimeout(700);
    return page;
  };
  for (const [size, [w, h]] of Object.entries(SIZES)) {
    let bytes = 0;
    const page = await open(size, w, h);
    // Scroll through once so anything that appears on scroll has appeared.
    await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += innerHeight * .7) { scrollTo(0, y); await new Promise(r => setTimeout(r, 120)); } scrollTo(0, 0); });
    await page.waitForTimeout(500);
    for (const [level, msg] of await page.evaluate(inspect, size === 'phone')) note(size, level, msg);
    const t = await page.evaluate(() => ({ shift: window.__shift, load: performance.getEntriesByType('navigation')[0]?.loadEventEnd || 0,
      bytes: performance.getEntriesByType('resource').reduce((s, r) => s + (r.transferSize || 0), 0) + (performance.getEntriesByType('navigation')[0]?.transferSize || 0) }));
    bytes = t.bytes;
    if (t.shift > .1) note(size, 'WARN', `page jumps around while loading (${t.shift.toFixed(2)}, want under 0.1)`);
    if (t.load > 2500) note(size, 'WARN', `slow to load (${Math.round(t.load)} ms)`);
    if (bytes > 1.5e6) note(size, 'WARN', `heavy page (${(bytes / 1e6).toFixed(1)} MB)`);
    await page.screenshot({ path: path.join(out, size + '.png'), fullPage: true });
    if (size === 'desktop') {
      await page.keyboard.press('Tab');
      if (!await page.evaluate(() => { const e = document.activeElement; if (e === document.body) return true; const s = getComputedStyle(e); return s.outlineStyle !== 'none' || s.boxShadow !== 'none'; })) note(size, 'FAIL', 'keyboard users cannot see where they are');
    }
    await page.close();
  }
  if (args.includes('--click')) {
    if (!local) note('click', 'WARN', 'skipped: only presses buttons on local pages');
    else {
      const first = await open('click', 390, 844), n = await first.locator('button:visible').count();
      await first.close();
      for (let i = 0; i < Math.min(n, 60); i++) {
        const page = await open('click', 390, 844);
        await page.locator('button:visible').nth(i).click({ timeout: 3000 }).catch(e => note('click', 'FAIL', `button ${i + 1} cannot be pressed`));
        await page.waitForTimeout(150);
        for (const [level, msg] of (await page.evaluate(inspect, true)).filter(([l]) => l === 'FAIL')) note('click', level, msg);
        await page.close();
      }
      console.log(`pressed ${Math.min(n, 60)} of ${n} buttons`);
    }
  }
  await browser.close();
  const rows = [...seen].map(([k, sizes]) => [...k.split('|', 1), k.slice(k.indexOf('|') + 1), [...new Set(sizes)].join(', ')]).sort();
  for (const [level, msg, sizes] of rows) console.log(`${level}  ${msg}  [${sizes}]`);
  const fails = rows.filter(r => r[0] === 'FAIL').length;
  console.log(`${fails} to fix, ${rows.length - fails} to look at. Now LOOK at ${out}/phone.png, tablet.png, desktop.png: this cannot judge taste.`);
  process.exit(fails ? 1 : 0);
})().catch(e => { console.error('check failed to run: ' + e.message); process.exit(2); });
