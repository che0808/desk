/* Up/Down Desk logger — runs on GitHub Actions every 5 minutes.
   Records the app's calls and predictions for Polymarket US crypto up/down markets and scores them later.
   Output (in the data directory passed as argv[2]):
     open.json            items waiting to be scored
     days/YYYY-MM-DD.json items scored that day (ET)
     summary.json         running totals shown in the app's Results tab
   Public data only: Polymarket US public API, Coinbase public API. No keys, no trading. */
'use strict';
const fs = require('fs'), path = require('path');
const DIR = process.argv[2] || 'data';
const W = {}; new Function('window', fs.readFileSync(path.join(__dirname, 'params.js'), 'utf8'))(W); const P = W.DESK_PARAMS;
const COINS = ['btc', 'eth', 'sol', 'xrp'], KINDS = { '15m': 900, '1h': 3600 }, NAME = { btc: 'BTC', eth: 'ETH', sol: 'SOL', xrp: 'XRP' };
const GW = 'https://gateway.polymarket.us', CB = 'https://api.exchange.coinbase.com/products/', ET = 'America/New_York';
const FEE_COEF = 0.11, pmFee = p => FEE_COEF * p * (1 - p), BLEND = { '15m': 0.2, '1h': 0.05 }, STAKE = 10;
const HZ = [15, 60, 240, 1440];
const now = Date.now() / 1000;

/* ---------- helpers ---------- */
const sleep = ms => new Promise(r => setTimeout(r, ms));
const STATS = {}; let lastCall = 0;   /* pace requests: at most ~8 per second, well under Polymarket US's 20/s public limit */
async function j(u, o) {
  for (let k = 0; k < 4; k++) {
    const wait = lastCall + 125 - Date.now(); lastCall = Math.max(Date.now(), lastCall + 125); if (wait > 0) await sleep(wait);
    try { const r = await fetch(u, Object.assign({ headers: { 'User-Agent': 'updown-desk-logger' } }, o || {})); if (r.status === 404) return null; if (!r.ok) STATS[u.split('/')[2] + ' ' + r.status] = (STATS[u.split('/')[2] + ' ' + r.status] || 0) + 1;
      if (r.status === 429) { await sleep(2000 * (k + 1)); continue; } if (!r.ok) throw new Error(r.status); return await r.json(); } catch (e) { await sleep(800 * (k + 1)); }
  }
  return null;
}
const Phi = z => { const t = 1 / (1 + 0.2316419 * Math.abs(z)), d = 0.3989423 * Math.exp(-z * z / 2), p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274)))); return z > 0 ? 1 - p : p; };
const PhiInv = p => { let lo = -8, hi = 8; for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2; if (Phi(m) < p) lo = m; else hi = m; } return (lo + hi) / 2; };
const logit = p => { const q = Math.min(0.999, Math.max(0.001, p)); return Math.log(q / (1 - q)); };
const winStart = (sp, t = now) => Math.floor(t / sp) * sp;
const utcSlug = t => { const d = new Date(t * 1000), z = n => String(n).padStart(2, '0'); return `${d.getUTCFullYear()}-${z(d.getUTCMonth() + 1)}-${z(d.getUTCDate())}-${z(d.getUTCHours())}${z(d.getUTCMinutes())}z`; };
const etParts = t => { const f = new Intl.DateTimeFormat('en-US', { timeZone: ET, weekday: 'short', hour: 'numeric', hour12: false }); const o = {}; for (const p of f.formatToParts(new Date(t * 1000))) o[p.type] = p.value; return { wd: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].indexOf(o.weekday), h: (+o.hour) % 24 }; };
const etDay = t => new Date(t * 1000).toLocaleDateString('en-CA', { timeZone: ET });
const hc = {}; const season = (coin, t) => { const k = Math.floor(t / 3600); if (!(k in hc)) { const e = etParts(k * 3600); hc[k] = e.wd * 24 + e.h; } return P[coin].season[hc[k]]; };
/* ---------- phone alerts (ntfy.sh) ----------
   Set the repo secret NTFY_TOPIC to your private topic name; each new tested call is pushed to that topic.
   Already-sent calls are remembered in ALERT_STATE so a call alerts once. */
const ALERTS_ONLY = process.argv.includes('--alerts'), TOPIC = (process.env.NTFY_TOPIC || '').trim(), SENT_F = process.env.ALERT_STATE || 'alerts-sent.json';
const etTime = t => new Date(t * 1000).toLocaleTimeString('en-US', { timeZone: ET, hour: 'numeric', minute: '2-digit' });
async function ntfy(key, title, body, prio, tags) {
  if (!TOPIC) return;
  let sent = []; try { sent = JSON.parse(fs.readFileSync(SENT_F, 'utf8')); } catch (e) {}
  if (sent.includes(key)) return;
  try {
    const r = await fetch('https://ntfy.sh/' + encodeURIComponent(TOPIC), { method: 'POST', body, headers: { Title: title, Priority: prio || 'default', Tags: tags || '', Click: 'https://che0808.github.io/desk/' } });
    console.log(`alert ${key}: ${r.status}`); if (r.ok) fs.writeFileSync(SENT_F, JSON.stringify(sent.concat(key).slice(-500)));
  } catch (e) { console.log('alert failed', e.message); }
}
/* ---------- Kalshi vs Polymarket US arbitrage (same CF Benchmarks index, same 15-min windows) ---------- */
const KS = { btc: 'KXBTC15M', eth: 'KXETH15M', sol: 'KXSOL15M', xrp: 'KXXRP15M' }, feeK = p => 0.07 * p * (1 - p), FEE_API = 0.02085;
const PENDING_F = process.env.ARB_PENDING || 'arb-pending.json';
const kTicker = (coin, end) => { const f = new Intl.DateTimeFormat('en-US', { timeZone: ET, year: '2-digit', month: 'short', day: '2-digit', hour: '2-digit', minute: '2-digit', hour12: false }); const q = {}; for (const x of f.formatToParts(new Date(end * 1000))) q[x.type] = x.value; if (q.hour === '24') q.hour = '00'; return `${KS[coin]}-${q.year}${q.month.toUpperCase()}${q.day}${q.hour}${q.minute}-${q.minute}`; };
async function arbScan() {
  const out = [];
  for (const coin of COINS) {
    const st = winStart(900), end = st + 900, left = end - now; if (left < 90) continue;
    const [km, Mk] = await Promise.all([j(`https://api.elections.kalshi.com/trade-api/v2/markets/${kTicker(coin, end)}`), marketData(coin, '15m')]);
    const K = km && km.market; if (!K || !Mk || Mk.upAsk == null || Mk.dnAsk == null) continue;
    const kU = +K.yes_ask_dollars, kD = +K.no_ask_dollars, kSzU = +K.yes_ask_size_fp || 0, kSzD = +K.no_ask_size_fp || +K.yes_bid_size_fp || 0;
    if (!(kU > 0.01 && kU < 0.99)) continue;
    const pairs = [{ legs: `Kalshi UP ${Math.round(100 * kU)}c + Polymarket DOWN ${Math.round(100 * Mk.dnAsk)}c`, k: kU, pm: Mk.dnAsk, sz: Math.min(kSzU, Mk.dnSz || 0) },
                   { legs: `Kalshi DOWN ${Math.round(100 * kD)}c + Polymarket UP ${Math.round(100 * Mk.upAsk)}c`, k: kD, pm: Mk.upAsk, sz: Math.min(kSzD, Mk.upSz || 0) }];
    for (const x of pairs) { x.app = 1 - (x.k + feeK(x.k) + x.pm + pmFee(x.pm)); x.api = 1 - (x.k + feeK(x.k) + x.pm + FEE_API * x.pm * (1 - x.pm)); }
    const b = pairs.sort((a, c) => c.app - a.app)[0];
    out.push({ t: Math.round(now), coin, st, left: Math.round(left), legs: b.legs, k: b.k, pm: b.pm, sz: Math.round(b.sz), app: +b.app.toFixed(4), api: +b.api.toFixed(4), kT: +K.floor_strike || null, pT: Mk.tgt });
    if (b.app >= 0.02 && (!K.floor_strike || !Mk.tgt || Math.abs(K.floor_strike / Mk.tgt - 1) < 2e-4))
      await ntfy(`arb-${coin}-${st}`, `ARB ${NAME[coin]} 15m: +${(100 * b.app).toFixed(1)}c a pair locked`, `${b.legs}\nAfter fees: +${(100 * b.app).toFixed(1)}c per pair (app fees)${b.sz ? ` · about ${Math.round(b.sz)} available` : ''}\n${Math.floor(left / 60)} min left. Buy BOTH legs fast; prices move. Check both before buying.`, 'high', 'moneybag');
  }
  return out;
}
async function pushAlert(A) {
  if (!TOPIC) return;
  let sent = []; try { sent = JSON.parse(fs.readFileSync(SENT_F, 'utf8')); } catch (e) {}
  const key = `${A.id}-${A.st}`; if (sent.includes(key)) return;
  const C = A.call, title = `${NAME[A.coin]} ${A.kind} · BUY ${C.side.toUpperCase()} up to ${Math.round(100 * Math.min(0.99, C.price))}c`;
  const body = `${C.strat} · ${C.conf} confidence\nWindow closes ${etTime(A.end)} ET · ${Math.max(1, Math.round(A.left / 60))} min left\nCheck the Bankroll tab for your stake.`;
  try {
    const r = await fetch('https://ntfy.sh/' + encodeURIComponent(TOPIC), { method: 'POST', body, headers: { Title: title, Priority: C.conf === 'Medium' ? 'high' : 'default', Tags: C.side === 'Up' ? 'chart_with_upwards_trend' : 'chart_with_downwards_trend', Click: 'https://che0808.github.io/desk/' } });
    console.log(`alert ${key}: ${r.status}`); if (r.ok) fs.writeFileSync(SENT_F, JSON.stringify(sent.concat(key).slice(-300)));
  } catch (e) { console.log('alert failed', e.message); }
}
const readJ = (f, d) => { try { return JSON.parse(fs.readFileSync(path.join(DIR, f), 'utf8')); } catch (e) { return d; } };
const writeJ = (f, v) => { const p_ = path.join(DIR, f); fs.mkdirSync(path.dirname(p_), { recursive: true }); fs.writeFileSync(p_, JSON.stringify(v)); };

/* ---------- market data ---------- */
async function coinData(coin) {
  const P_ = NAME[coin] + '-USD';
  const [cs, c5, ix] = await Promise.all([j(`${CB}${P_}/candles?granularity=60`), j(`${CB}${P_}/candles?granularity=300`),
    j(`${GW}/v1/asset-prices/history?assets=crypto:${coin}&from=${Math.floor(now) - 240}&to=0&bucket=ASSET_PRICE_BUCKET_1S`)]);
  const D = { cs: (cs || []).sort((a, b) => a[0] - b[0]), c5: (c5 || []).sort((a, b) => a[0] - b[0]), hist: [] };
  for (const sr of (ix && ix.series) || []) for (const c of sr.candles || []) if (+c.tickCount > 0 && +c.close > 0) D.hist.push([+c.timestamp, +c.close]);
  D.px = D.hist.length ? D.hist[D.hist.length - 1][1] : (D.cs.length ? D.cs[D.cs.length - 1][4] : null);
  return D;
}
function forecastVar(coin, D, leftMin) {
  const r1 = []; for (let i = Math.max(1, D.cs.length - 30); i < D.cs.length; i++) r1.push(Math.log(D.cs[i][4] / D.cs[i - 1][4]));
  if (r1.length < 10) return null;
  const meanS = (a, b) => { let s = 0, n = 0; for (let t = a; t < b; t += 600) { s += season(coin, t); n++; } return s / (n || 1); };
  const ss = a => a.reduce((x, y) => x + y * y, 0);
  const d30 = ss(r1) / r1.length / meanS(now - 1800, now);
  const r5 = []; for (let i = 1; i < D.c5.length; i++) r5.push(Math.log(D.c5[i][4] / D.c5[i - 1][4]));
  const d240 = r5.length >= 48 ? ss(r5.slice(-48)) / 240 / meanS(now - 14400, now) : d30;
  const d1440 = r5.length >= 200 ? ss(r5.slice(-288)) / (Math.min(288, r5.length) * 5) / meanS(now - 86400, now) : d240;
  const H = [5, 15, 30, 60].reduce((b, h) => Math.abs(h - leftMin) < Math.abs(b - leftMin) ? h : b, 5), b = P[coin].har[String(H)];
  let fut = 0; for (let m = 0; m < Math.max(1, Math.round(leftMin)); m++) fut += season(coin, now + 60 * m);
  return Math.exp(b[0] + b[1] * Math.log(d30 + 1e-12) + b[2] * Math.log(d240 + 1e-12) + b[3] * Math.log(d1440 + 1e-12)) * b[4] * fut;
}
const pxAt = (D, t) => { let b = null; for (const p of D.hist) { if (p[0] <= t) b = p; else break; } return b ? b[1] : null; };
async function marketData(coin, kind) {
  const sp = KINDS[kind], st = winStart(sp), ev = await j(`${GW}/v1/events/slug/${coin}-updown-${kind}-${utcSlug(st)}`);
  const E = ev && (ev.event || ev), m = E && (E.markets || [])[0]; if (!m) return null;
  const [mk, bbo] = await Promise.all([j(`${GW}/v1/market/slug/${m.slug}`), j(`${GW}/v1/markets/${m.slug}/bbo`)]);
  const M = mk && (mk.market || mk), ptb = M && M.assetPriceTerms && M.assetPriceTerms.priceToBeat, md = (bbo && bbo.marketData) || {};
  const v = x => x && x.value != null ? +x.value : null, bid = v(md.bestBid), ask = v(md.bestAsk);
  return { slug: m.slug, st, sp, end: st + sp, tgt: ptb ? +ptb.value : null, upAsk: v(md.longQuote) ?? ask, dnAsk: v(md.shortQuote) ?? (bid != null ? 1 - bid : null), up: bid != null && ask != null ? (bid + ask) / 2 : v(md.currentPx), upSz: +md.askShares || 0, dnSz: +md.bidShares || 0 };
}

/* ---------- the same logic as the app ---------- */
function assess(coin, kind, D, Mk) {
  if (!Mk || !Mk.tgt || Mk.up == null || !D.px) return null;
  const left = Mk.end - now, fv = forecastVar(coin, D, left / 60), sd = Math.sqrt(fv || 1e-8), sd1 = Math.sqrt(forecastVar(coin, D, 1) || 1e-8), px = D.px;
  const mine = Phi(P[coin].scale[kind] * Math.log(px / Mk.tgt) / sd), best = 1 / (1 + Math.exp(-(BLEND[kind] * logit(mine) + (1 - BLEND[kind]) * logit(Mk.up))));
  const p1 = pxAt(D, now - 60), p3 = pxAt(D, now - 180), d1 = p1 ? px - p1 : 0, d3 = p3 ? px - p3 : 0, u = sd1 * px;
  const A = { coin, kind, id: `${coin}-${kind}`, left, px, mine, best, d1, d3, u, sd, ...Mk };
  /* tested setups */
  if (kind === '1h' && coin === 'btc') {
    const fav = A.upAsk >= 0.90 && A.upAsk <= 0.98 ? 'Up' : A.dnAsk >= 0.90 && A.dnAsk <= 0.98 ? 'Down' : null;
    if (fav && left >= 900 && left <= 1740) A.call = { side: fav, price: fav === 'Up' ? A.upAsk : A.dnAsk, strat: 'Near-certain side', conf: 'Medium' };
    const hi = D.cs.filter(x => x[0] >= now - 3600 && x[0] < now - 120).map(x => x[2]), h60 = hi.length >= 40 ? Math.max(...hi) : Infinity;
    if (!A.call && left > 2400 && px > h60 && A.dnAsk >= 0.10 && A.dnAsk <= 0.90) A.call = { side: 'Down', price: A.dnAsk + 0.01, strat: 'Breakout fade', conf: 'Medium' };
  }
  if (!A.call && coin === 'btc' && kind === '15m' && left > 90 && A.dnAsk >= 0.10 && A.dnAsk <= 0.90 && 0.021 - pmFee(A.dnAsk) > 0.005 && d1 <= -1.30 * u)
    A.call = { side: 'Down', price: Math.min(0.92, A.dnAsk + 0.02), strat: 'Momentum', conf: 'Low' };
  /* best weak setup (same rules as the app) */
  if (!A.call && left > 90 && left <= Mk.sp - 60) {
    const ask = s => s === 'Up' ? A.upAsk : A.dnAsk; let pick;
    if (Math.abs(d3) >= 0.8 * u * Math.sqrt(3)) pick = { strat: '3-minute pullback', side: d3 > 0 ? 'Down' : 'Up' };
    else if (px < Mk.tgt && d1 > 0.3 * u) pick = { strat: 'Recovery toward the target', side: 'Up' };
    else if (px > Mk.tgt && d1 < -0.3 * u) pick = { strat: 'Pullback toward the target', side: 'Down' };
    else pick = { strat: 'Side with the favourite', side: best >= 0.5 ? 'Up' : 'Down' };
    if ((ask(pick.side) ?? 1) < 0.25) pick = { strat: 'Side with the favourite', side: best >= 0.5 ? 'Up' : 'Down' };
    const a = ask(pick.side); if (a != null && a > 0.03 && a < 0.97) A.weak = { side: pick.side, price: Math.min(0.97, a + 0.01), strat: pick.strat, conf: 'Very low' };
  }
  return A;
}
function prediction(coin, D, H) {
  if (!D.px) return null;
  let sum = 0, s60 = 0; for (let m = 0; m < H; m++) { const s = season(coin, now + 60 * m); sum += s; if (m < 60) s60 += s; }
  const base = forecastVar(coin, D, Math.min(H, 60)); if (!base) return null;
  const sd = Math.sqrt(base / s60 * sum), q = z => D.px * Math.exp(z * sd);
  return { px: D.px, mid: D.px, lo50: q(-0.674), hi50: q(0.674), lo80: q(-1.282), hi80: q(1.282), pUp: 0.5, sd };
}

/* ---------- main ---------- */
(async () => {
  if (ALERTS_ONLY) {   /* quick check between full passes: tested calls only, nothing written to the data branch */
    const D = await coinData('btc');
    for (const kind of Object.keys(KINDS)) { const Mk = await marketData('btc', kind), A = Mk && assess('btc', kind, D, Mk); if (A && A.call) await pushAlert(A); }
    const obs = await arbScan(); let pend = []; try { pend = JSON.parse(fs.readFileSync(PENDING_F, 'utf8')); } catch (e) {}
    fs.writeFileSync(PENDING_F, JSON.stringify(pend.concat(obs).slice(-2000)));
    return console.log(`alerts: checked, arb best ${obs.map(o => o.coin + ' ' + (100 * o.app).toFixed(1) + 'c').join(', ')}`);
  }
  fs.mkdirSync(DIR, { recursive: true });
  const open = readJ('open.json', { calls: [], close: [], preds: [] });
  const S = readJ('summary.json', { since: Math.round(now), runs: 0, calls: {}, close: { n: 0, correct: 0, brier: 0, mbrier: 0, buckets: {} }, preds: {}, daily: {} });
  const has = (arr, key) => arr.some(x => x.key === key);
  const Ds = {}; for (const k of COINS) Ds[k] = await coinData(k);
  let added = 0;
  for (const coin of COINS) for (const kind of Object.keys(KINDS)) {
    const Mk = await marketData(coin, kind), A = assess(coin, kind, Ds[coin], Mk); if (!A) { console.log(`skip ${coin}-${kind}: ${!Mk ? 'no market' : !Mk.tgt ? 'no target' : Mk.up == null ? 'no price' : 'no index price'}`); continue; }
    const base = { id: A.id, slug: A.slug, st: A.st, end: A.end, t: Math.round(now) };
    if (A.call) await pushAlert(A);
    if (A.call && !has(open.calls, `${A.id}-${A.st}`)) { open.calls.push(Object.assign({ key: `${A.id}-${A.st}` }, base, A.call, { price: +A.call.price.toFixed(3) })); added++; }
    if (A.weak && !has(open.calls, `${A.id}-${A.st}-best`)) { open.calls.push(Object.assign({ key: `${A.id}-${A.st}-best`, best: true }, base, A.weak, { price: +A.weak.price.toFixed(3) })); added++; }
    const prog = 1 - A.left / A.sp;
    if (prog >= 0.25 && prog <= 0.75 && !has(open.close, `${A.id}-${A.st}`)) { open.close.push(Object.assign({ key: `${A.id}-${A.st}` }, base, { pUp: +A.best.toFixed(3), mkt: +A.up.toFixed(3), mine: +A.mine.toFixed(3), px: A.px, tgt: A.tgt })); added++; }
  }
  for (const coin of COINS) for (const H of HZ) {
    const slot = Math.floor(now / (60 * Math.min(H, 240))), key = `${coin}-${H}-${slot}`; if (has(open.preds, key)) continue;
    const pr = prediction(coin, Ds[coin], H); if (!pr) continue;
    open.preds.push(Object.assign({ key, k: coin, H, t: Math.round(now), at: Math.round(now + 60 * H) }, pr)); added++;
  }
  /* ---------- scoring ---------- */
  const byDay = {}; const toDay = (t, kind, rec) => { const d = etDay(t); (byDay[d] = byDay[d] || { calls: [], close: [], preds: [] })[kind].push(rec); };
  const daily = d => (S.daily[d] = S.daily[d] || { tested: 0, testedN: 0, weak: 0, weakN: 0, closeN: 0, closeOk: 0 });
  const settleMap = {};
  const settlement = async slug => { if (!(slug in settleMap)) { const r = await j(`${GW}/v1/markets/${slug}/settlement`); settleMap[slug] = r && r.settlement != null ? +r.settlement : null; } return settleMap[slug]; };
  for (const arr of ['calls', 'close']) {
    const keep = [];
    for (const x of open[arr]) {
      if (now < x.end + 90) { keep.push(x); continue; }
      const sv = await settlement(x.slug);
      if (sv == null || (sv > 0.02 && sv < 0.98)) { if (now < x.end + 86400) keep.push(x); continue; }
      const up = sv > 0.5, d = daily(etDay(x.end));
      if (arr === 'calls') {
        const win = (x.side === 'Up') === up, pnlC = (win ? 1 - x.price : -x.price) - pmFee(x.price), dollars = pnlC * STAKE / x.price;
        Object.assign(x, { res: win ? 'win' : 'loss', pnlC: +pnlC.toFixed(4) });
        for (const key of [`conf:${x.conf}`, `setup:${x.strat}`]) { const a = (S.calls[key] = S.calls[key] || { n: 0, w: 0, cents: 0, dollars: 0 }); a.n++; a.w += win ? 1 : 0; a.cents += pnlC; a.dollars += dollars; }
        if (x.best) { d.weak += dollars; d.weakN++; } else { d.tested += dollars; d.testedN++; }
      } else {
        const correct = (x.pUp >= 0.5) === up, b = (x.pUp - (up ? 1 : 0)) ** 2, mb = (x.mkt - (up ? 1 : 0)) ** 2, q = Math.max(x.pUp, 1 - x.pUp), bk = q >= 0.9 ? '90-100' : q >= 0.8 ? '80-90' : q >= 0.7 ? '70-80' : q >= 0.6 ? '60-70' : '50-60';
        Object.assign(x, { res: { up, correct } }); const C = S.close; C.n++; C.correct += correct ? 1 : 0; C.brier += b; C.mbrier += mb;
        const B = (C.buckets[bk] = C.buckets[bk] || { n: 0, pred: 0, hit: 0 }); B.n++; B.pred += q; B.hit += correct ? 1 : 0; d.closeN++; d.closeOk += correct ? 1 : 0;
      }
      toDay(x.end, arr, x);
    }
    open[arr] = keep;
  }
  { const keep = [];
    for (const x of open.preds) {
      if (now < x.at + 120) { keep.push(x); continue; }
      const r = await j(`${GW}/v1/asset-prices/history?assets=crypto:${x.k}&from=${x.at - 120}&to=${x.at + 60}&bucket=ASSET_PRICE_BUCKET_1M`);
      const cds = ((r && r.series && r.series[0] && r.series[0].candles) || []).filter(c => +c.timestamp <= x.at && +c.close > 0);
      if (!cds.length) { if (now < x.at + 86400) keep.push(x); continue; }
      const a = +cds[cds.length - 1].close, res = { actual: a, dir: (a >= x.px) === (x.pUp >= 0.5), in50: a >= x.lo50 && a <= x.hi50, in80: a >= x.lo80 && a <= x.hi80 };
      x.res = res; const Pq = (S.preds[x.H] = S.preds[x.H] || { n: 0, dir: 0, in50: 0, in80: 0 }); Pq.n++; Pq.dir += res.dir ? 1 : 0; Pq.in50 += res.in50 ? 1 : 0; Pq.in80 += res.in80 ? 1 : 0;
      toDay(x.at, 'preds', x);
    }
    open.preds = keep; }
  for (const [d, v] of Object.entries(byDay)) { const cur = readJ(`days/${d}.json`, { calls: [], close: [], preds: [] }); for (const k of ['calls', 'close', 'preds']) cur[k] = cur[k].concat(v[k]); writeJ(`days/${d}.json`, cur); }
  { /* arbitrage log */
    let obs = []; try { obs = JSON.parse(fs.readFileSync(PENDING_F, 'utf8')); } catch (e) {}
    obs = obs.concat(await arbScan()); try { fs.unlinkSync(PENDING_F); } catch (e) {}
    const AR = readJ('arb.json', { since: Math.round(now), checks: 0, days: {}, recent: [] });
    for (const o of obs) {
      AR.checks++; const d = etDay(o.t), D_ = (AR.days[d] = AR.days[d] || { checks: 0, best: -1, app: [], api: [], appC: 0, apiC: 0 }); D_.checks++; D_.best = Math.max(D_.best, o.app);
      const key = `${o.coin}-${o.st}`;
      if (o.app > 0 && !D_.app.includes(key)) { D_.app.push(key); D_.appC += o.app; }
      if (o.api > 0 && !D_.api.includes(key)) { D_.api.push(key); D_.apiC += o.api; }
      if (o.api > 0) AR.recent.push(o);
    }
    AR.recent = AR.recent.slice(-400); AR.last = Math.round(now); AR.lastObs = obs.slice(-4);
    const ks = Object.keys(AR.days).sort(); for (const k of ks.slice(0, -45)) delete AR.days[k];
    writeJ('arb.json', AR); console.log(`arb: ${obs.length} checks merged`);
  }
  S.runs++; S.last = Math.round(now); S.stake = STAKE; S.fee = FEE_COEF;
  writeJ('open.json', open); writeJ('summary.json', S);
  if (Object.keys(STATS).length) console.log('http errors:', JSON.stringify(STATS));
  console.log(`run ok: +${added} recorded, ${Object.values(byDay).reduce((s, v) => s + v.calls.length + v.close.length + v.preds.length, 0)} scored, open ${open.calls.length}/${open.close.length}/${open.preds.length}`);
})().catch(e => { console.error(e); process.exit(1); });
