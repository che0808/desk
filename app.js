/* Up/Down Desk — live read of Polymarket crypto up/down markets.
   Odds engine: time-of-day volatility + HAR forecast + calibration, learned from 2 years of 1-minute data (params.js).
   Calls only come from setups that made money in strict tests. Not financial advice. */
(() => {
'use strict';
/* ---------------- config ---------------- */
const P = window.DESK_PARAMS || {};
const COINS = ['btc', 'eth', 'sol', 'xrp'];
const KINDS = { '15m': 900, '1h': 3600 };
const MARKETS = COINS.flatMap(c => Object.keys(KINDS).map(k => c + '-' + k));
const ET = 'America/New_York';
const BLEND = { '15m': 0.2, '1h': 0.05 };   // weight on my odds vs market (fitted on Polymarket data)
const ls = { get: (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
             set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
const CFG = Object.assign({ bankroll: 100, lowPct: 2, medPct: 5, sound: true, coins: COINS.slice(), feeCoef: 0.11 }, ls.get('desk_cfg', {}));
const pmFee = p => CFG.feeCoef * p * (1 - p);   /* Polymarket US taker fee per contract */
const saveCfg = () => ls.set('desk_cfg', CFG);
let VIEW = ls.get('desk_view', 'scan'), SEL = ls.get('desk_sel', 'btc-15m'), KCOIN = ls.get('desk_kcoin', 'btc');
if (!MARKETS.includes(SEL)) SEL = 'btc-15m';
if (!['scan', 'market', 'plan', 'predict', 'signals', 'arb', 'learn', 'results', 'settings', 'bank'].includes(VIEW)) VIEW = 'scan';
let SIGSTATS = null; fetch('signals.json', { cache: 'no-store' }).then(r => r.json()).then(d => { SIGSTATS = d; }).catch(() => {});
let PCOIN = ls.get('desk_pcoin', 'btc'), PH = ls.get('desk_ph', 60);
const ASK = Object.assign({ min: 60, level: '' }, ls.get('desk_ask', {}));
const PLAN = Object.assign({ sel: 'btc-15m', mode: 'suggested', side: 'Up', entry: '', tp: '', sl: '', stake: '' }, ls.get('desk_plan', {}));
const ARB = Object.assign({ coin: 'btc', ku: '', kd: '', pu: '', pd: '', budget: 100 }, ls.get('desk_arb', {}));

/* ---------------- helpers ---------------- */
const nowS = () => Date.now() / 1000;
const j = async (u, o) => { const r = await fetch(u, Object.assign({ cache: 'no-store' }, o || {})); if (!r.ok) throw new Error(r.status); return r.json(); };
const c = x => Math.round(x * 100);
const dp = v => v >= 10000 ? 0 : v >= 10 ? 2 : 4;
const money = (n, ref) => '$' + Math.abs(n).toLocaleString(undefined, { minimumFractionDigits: dp(ref ?? Math.abs(n)), maximumFractionDigits: dp(ref ?? Math.abs(n)) });
const sgn = (n, ref) => (n >= 0 ? '+' : '−') + money(n, ref);
const mm = s => { s = Math.max(0, Math.floor(s)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
const etTime = t => new Date(t * 1000).toLocaleTimeString('en-US', { timeZone: ET, hour: 'numeric', minute: '2-digit' });
const esc = s => String(s).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
const Phi = z => { const t = 1 / (1 + 0.2316419 * Math.abs(z)), d = 0.3989423 * Math.exp(-z * z / 2), p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274)))); return z > 0 ? 1 - p : p; };
const PhiInv = p => { let lo = -8, hi = 8; for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2; if (Phi(m) < p) lo = m; else hi = m; } return (lo + hi) / 2; };
const logit = p => { const q = Math.min(0.999, Math.max(0.001, p)); return Math.log(q / (1 - q)); };
const split = id => { const [coin, kind] = id.split('-'); return { coin, kind, sp: KINDS[kind] }; };
const winStart = (sp, t = nowS()) => Math.floor(t / sp) * sp;
const NAME = { btc: 'BTC', eth: 'ETH', sol: 'SOL', xrp: 'XRP' }, FULL = { btc: 'Bitcoin', eth: 'Ethereum', sol: 'Solana', xrp: 'XRP' }, KNAME = { '15m': '15-min', '1h': '1-hour' };
const etParts = t => { const f = new Intl.DateTimeFormat('en-US', { timeZone: ET, weekday: 'short', hour: 'numeric', hour12: false }); const o = {}; for (const p of f.formatToParts(new Date(t * 1000))) o[p.type] = p.value; return { wd: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].indexOf(o.weekday), h: (+o.hour) % 24 }; };
const howCache = {}; const howOf = t => { const k = Math.floor(t / 3600); if (!(k in howCache)) { const e = etParts(k * 3600); howCache[k] = e.wd * 24 + e.h; } return howCache[k]; };
const season = (coin, t) => { const s = P[coin] && P[coin].season; return s ? s[howOf(t)] : 1; };

/* ---------------- state ---------------- */
const newCoin = () => ({ cb: null, cs: [], c5: [], trades: [], flow: 0.5, fund: null, samp: [], cl: { px: null, at: 0, hist: [] } });
const SC = Object.fromEntries(COINS.map(k => [k, newCoin()]));
const PM = {}, TGT = {};

/* ---------------- Polymarket US: live BRTI index (what the markets settle on), exact targets, order book ---------------- */
const GW = 'https://gateway.polymarket.us';
const utcSlug = t => { const d = new Date(t * 1000), z = n => String(n).padStart(2, '0'); return `${d.getUTCFullYear()}-${z(d.getUTCMonth() + 1)}-${z(d.getUTCDate())}-${z(d.getUTCHours())}${z(d.getUTCMinutes())}z`; };
async function fetchIndex() {   /* CF Benchmarks BRTI-style reference index, 1-second candles, all coins in one call */
  try {
    const now = Math.floor(nowS()), first = !SC[CFG.coins[0]].cl.hist.length;
    const q = CFG.coins.map(k => `assets=crypto:${k}`).join('&');
    const r = await j(`${GW}/v1/asset-prices/history?${q}&from=${now - (first ? 900 : 20)}&to=0&bucket=ASSET_PRICE_BUCKET_1S&_=${Date.now()}`);
    for (const sr of r.series || []) {
      const S = SC[sr.asset && sr.asset.symbol]; if (!S) continue; const L = S.cl, lastT = L.hist.length ? L.hist[L.hist.length - 1][0] : 0;
      for (const cd of sr.candles || []) { const t = +cd.timestamp, v = +cd.close; if (!(v > 0) || t <= lastT || !(+cd.tickCount > 0)) continue; L.hist.push([t, v]); if (t >= L.at) { L.at = t; L.px = v; } }
      if (L.hist.length > 4000) L.hist = L.hist.slice(-3000);
    }
  } catch (e) {}
}
const clLive = coin => { const L = SC[coin].cl; return !!L.px && nowS() - L.at < 15; };
const price = coin => clLive(coin) ? SC[coin].cl.px : SC[coin].cb;

/* ---------------- fetchers ---------------- */
const CB = 'https://api.exchange.coinbase.com/products/';
async function fetchCoinFast(coin) {
  const S = SC[coin], P_ = NAME[coin] + '-USD';
  try {
    const [tk, tr] = await Promise.all([j(`${CB}${P_}/ticker?_=${Date.now()}`), j(`${CB}${P_}/trades?limit=500&_=${Date.now()}`)]);
    S.cb = +tk.price; let b = 0, s = 0; const pts = [];
    for (const x of tr) { const q = +x.size; if (x.side === 'sell') b += q; else s += q; pts.push([Date.parse(x.time) / 1000, +x.price]); }
    S.flow = b / (b + s || 1); S.trades = pts.reverse();
  } catch (e) {}
}
async function fetchCoinSlow(coin) {
  const S = SC[coin], P_ = NAME[coin] + '-USD';
  try { const [a, b] = await Promise.all([j(`${CB}${P_}/candles?granularity=60&_=${Date.now()}`), j(`${CB}${P_}/candles?granularity=300&_=${Date.now()}`)]);
    a.sort((x, y) => x[0] - y[0]); b.sort((x, y) => x[0] - y[0]); S.cs = a; S.c5 = b; } catch (e) {}
}
async function fetchFunding() {
  try { const h = await j('https://api.hyperliquid.xyz/info', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{"type":"metaAndAssetCtxs"}' });
    for (const coin of COINS) { const i = h[0].universe.findIndex(u => u.name === NAME[coin]); if (i >= 0) SC[coin].fund = +h[1][i].funding; } } catch (e) {}
}
async function fetchMarket(id) {
  const { coin, kind, sp } = split(id), now = nowS(), st = winStart(sp, now), key = `${id}-${st}`;
  let ev = PM[key];
  if (!ev || !ev.slug) {
    const evSlug = `${coin}-updown-${kind}-${utcSlug(st)}`;
    const e = await j(`${GW}/v1/events/slug/${evSlug}`); const E = e.event || e, m = (E.markets || [])[0]; if (!m) return;
    ev = PM[key] = { slug: m.slug, event: evSlug };
    try { const mk = await j(`${GW}/v1/market/slug/${m.slug}`); const M = mk.market || mk, ptb = M.assetPriceTerms && M.assetPriceTerms.priceToBeat;
      if (ptb && +ptb.value > 0) { TGT[key] = { v: +ptb.value, exact: true, src: 'official' }; ls.set('desk_tgt_' + key, TGT[key]); } } catch (x) {}
  }
  const r = await j(`${GW}/v1/markets/${ev.slug}/bbo?_=${Date.now()}`), md = r.marketData || {};
  const num = x => x && x.value != null ? +x.value : null, bid = num(md.bestBid), ask = num(md.bestAsk);
  ev.upAsk = num(md.longQuote) ?? ask; ev.dnAsk = num(md.shortQuote) ?? (bid != null ? 1 - bid : null);
  ev.upDepth = +md.askShares || 0; ev.dnDepth = +md.bidShares || 0;
  ev.up = bid != null && ask != null ? (bid + ask) / 2 : (num(md.currentPx) ?? ev.upAsk); ev.at = now; ev.buyAt = now; ev.upBuy = ev.upAsk; ev.dnBuy = ev.dnAsk;
  if (!(TGT[key] && TGT[key].exact)) { const saved = ls.get('desk_tgt_' + key, null); if (saved && saved.exact) TGT[key] = saved; }
}
function setManualTarget(id, v) { const { sp } = split(id), key = `${id}-${winStart(sp)}`; TGT[key] = { v, exact: true, src: 'you entered' }; ls.set('desk_tgt_' + key, TGT[key]); }

/* ---------------- volatility forecast (learned) ---------------- */
function forecastVar(coin, leftMin, now = nowS()) {
  const S = SC[coin], prm = P[coin];
  const r1 = []; for (let i = Math.max(1, S.cs.length - 30); i < S.cs.length; i++) r1.push(Math.log(S.cs[i][4] / S.cs[i - 1][4]));
  if (r1.length < 10 || !prm) return null;
  const meanS = (from, to) => { let s = 0, n = 0; for (let t = from; t < to; t += 600) { s += season(coin, t); n++; } return s / (n || 1); };
  const ss = arr => arr.reduce((a, x) => a + x * x, 0);
  const d30 = ss(r1) / r1.length / meanS(now - 1800, now);
  const r5 = []; for (let i = 1; i < S.c5.length; i++) r5.push(Math.log(S.c5[i][4] / S.c5[i - 1][4]));
  const d240 = r5.length >= 48 ? ss(r5.slice(-48)) / 240 / meanS(now - 14400, now) : d30;
  const d1440 = r5.length >= 200 ? ss(r5.slice(-288)) / (Math.min(288, r5.length) * 5) / meanS(now - 86400, now) : d240;
  const H = [5, 15, 30, 60].reduce((b, h) => Math.abs(h - leftMin) < Math.abs(b - leftMin) ? h : b, 5), b = prm.har[String(H)];
  let fut = 0; for (let m = 0; m < Math.max(1, Math.round(leftMin)); m++) fut += season(coin, now + 60 * m);
  return Math.exp(b[0] + b[1] * Math.log(d30 + 1e-12) + b[2] * Math.log(d240 + 1e-12) + b[3] * Math.log(d1440 + 1e-12)) * b[4] * fut;
}

/* ---------------- price history ---------------- */
function series(coin, t0) {
  const S = SC[coin], pts = [], now = nowS(), H = S.cl.hist;
  if (H.length && H[0][0] <= t0 + 5 && clLive(coin)) { for (const p of H) if (p[0] >= t0) pts.push(p); return pts; }   /* index only: no mixing sources */
  for (const x of S.cs) if (x[0] + 60 >= t0 && x[0] + 60 <= now) pts.push([x[0] + 60, x[4]]);
  for (const a of [S.trades, S.cl.hist, S.samp]) for (const p of a) if (p[0] >= t0) pts.push(p);
  pts.sort((a, b) => a[0] - b[0]); return pts;
}
function pxAt(coin, t) { let best = null; for (const p of series(coin, t - 120)) { if (p[0] <= t) best = p; else break; } return best ? best[1] : null; }
function momentum(coin, px, sd1) {
  const now = nowS(), p1 = pxAt(coin, now - 60), p3 = pxAt(coin, now - 180), u = sd1 * px;
  const d1 = p1 ? px - p1 : 0, d3 = p3 ? px - p3 : 0;
  return { d1, d3, fast1: !!p1 && d1 <= -1.30 * u, fast3: !!p3 && d3 <= -2.31 * u, up1: !!p1 && d1 >= 1.30 * u, up3: !!p3 && d3 >= 2.31 * u };
}

/* ---------------- assessment ---------------- */
var assess = function (id) {
  const { coin, kind, sp } = split(id), S = SC[coin], now = nowS(), st = winStart(sp, now), left = st + sp - now, px = price(coin);
  const ev = PM[`${id}-${st}`] || {}, up = ev.at && now - ev.at < 30 ? ev.up : null;
  const fv = forecastVar(coin, left / 60) || 1e-6 * left / 60, sd = Math.sqrt(fv), sd1 = Math.sqrt(forecastVar(coin, 1) || 1e-6);
  let T = TGT[`${id}-${st}`]; if (!(T && T.exact)) T = (up != null && px && up > 0.03 && up < 0.97) ? { v: px / Math.exp(PhiInv(up) * sd), exact: false, src: 'implied by the market' } : null;
  const A = { id, coin, kind, sp, st, left, px, up, T, sd, sd1, slug: ev.slug };
  if (px) A.range = [px * Math.exp(-sd), px * Math.exp(sd)];
  if (!px) return Object.assign(A, { act: 'WAIT', why: 'Loading prices…' });
  if (!T) return Object.assign(A, { act: 'WAIT', why: 'Waiting for trades in this window.' });
  const scale = (P[coin] && P[coin].scale[kind]) || 1;
  A.dist = px - T.v; A.mine = Phi(scale * Math.log(px / T.v) / sd);
  if (left < 60) {   /* Polymarket settles on the AVERAGE of the last 60 s: part of it is already locked in */
    const seen = series(coin, st + sp - 60).filter(p => p[0] <= now).map(p => p[1]);
    if (seen.length) { const k = 60 - left, known = seen.reduce((a, b) => a + b, 0) / seen.length, mean = (known * k + px * left) / 60;
      const perSec = fv / Math.max(left, 1), v = perSec * Math.pow(left, 3) / 3 / 3600; A.lockAvg = known; A.lockSecs = Math.round(k); A.settleEst = mean;
      A.mine = Phi(Math.log(mean / T.v) / Math.sqrt(Math.max(v, 1e-12))); }
  }
  if (up != null) A.best = T.exact ? 1 / (1 + Math.exp(-(BLEND[kind] * logit(A.mine) + (1 - BLEND[kind]) * logit(up)))) : up;
  if (up == null) return Object.assign(A, { act: 'WAIT', why: 'No trades in the last 30 seconds.' });
  const upAsk = ev.upAsk ?? Math.min(0.99, up + 0.01), dnAsk = ev.dnAsk ?? Math.min(0.99, 1 - up + 0.01); A.upAsk = upAsk; A.dnAsk = dnAsk; A.upDepth = ev.upDepth; A.dnDepth = ev.dnDepth;
  A.mom = momentum(coin, px, sd1);
  /* tested setups only */
  if (kind === '1h' && coin === 'btc') {
    const fav = upAsk >= 0.90 && upAsk <= 0.98 ? 'Up' : dnAsk >= 0.90 && dnAsk <= 0.98 ? 'Down' : null;
    if (fav && left >= 900 && left <= 1740) return Object.assign(A, { act: 'BUY', side: fav, pay: fav === 'Up' ? upAsk : dnAsk, hold: true, conf: 'Medium', strat: 'Near-certain side',
      why: 'A side at 90–98¢ with 15–29 minutes left. Made +0.7–1.9¢ a contract on Polymarket hourly and +0.47¢ on Kalshi in past data.' });
    const hi = S.cs.filter(x => x[0] >= now - 3600 && x[0] < now - 120).map(x => x[2]), h60 = hi.length >= 40 ? Math.max(...hi) : Infinity;
    if (left > 2400 && px > h60 && dnAsk >= 0.10 && dnAsk <= 0.90) return Object.assign(A, { act: 'BUY', side: 'Down', pay: dnAsk + 0.01, tp: dnAsk + 0.04, conf: 'Medium', strat: 'Breakout fade',
      why: `BTC broke above its 60-minute high (${money(h60)}) early in the hour. This fade made +4.7¢ a contract before fees in past data (about +${c(0.047 - pmFee(dnAsk))}¢ after your fee); still being confirmed.` });
  }
  if (left < { '15m': 90, '1h': 240 }[kind]) return Object.assign(A, { act: 'WAIT', why: `Too late in this window. Next one starts ${etTime(st + sp)}.` });
  const M = A.mom;
  if (coin === 'btc' && kind === '15m' && dnAsk >= 0.10 && dnAsk <= 0.90 && 0.021 - pmFee(dnAsk) > 0.005 && (M.fast1 || (M.fast3 && left > 600))) {
    const drop = M.fast1 ? `${sgn(M.d1)} in the last minute` : `${sgn(M.d3)} in the last 3 minutes`;
    return Object.assign(A, { act: 'BUY', side: 'Down', pay: Math.min(0.92, dnAsk + 0.02), hold: true, conf: 'Low', strat: 'Momentum',
      why: `BTC fell ${drop}. Buying Down after drops like this and holding made about +2¢ a contract over 90 days before fees (positive in both halves); after your fee about +${c(0.021 - pmFee(dnAsk))}¢. Selling early lost money, so hold.` });
  }
  let why = 'No tested setup is live. The market price is fair: in strict tests, betting against it lost money.';
  if (coin === 'btc' && kind === '15m' && (M.up1 || M.up3)) why = 'BTC is rising fast, but buying Up on spikes lost money in past data.';
  return Object.assign(A, { act: 'WAIT', why });
}

/* demo mode (#demo): shows example signals so the look can be previewed; nothing is recorded */
const DEMO = location.hash === '#demo';
if (DEMO) { const real = assess; assess = id => { const A = real(id); if (!A.px) return A;
  if (id === 'btc-1h') return Object.assign(A, { act: 'BUY', side: 'Up', pay: 0.94, hold: true, conf: 'Medium', strat: 'Near-certain side', why: 'Demo signal.' });
  if (id === 'eth-15m') return Object.assign(A, { act: 'BUY', side: 'Down', pay: 0.46, tp: 0.55, conf: 'Low', strat: 'Momentum', why: 'Demo signal.' });
  return A; }; }
/* ---------------- cloud log (recorded 24/7 by the GitHub logger, data branch) ---------------- */
const RAW = 'https://raw.githubusercontent.com/che0808/desk/data/';
let CLOUD = null, CLOUD_AT = 0;
let ARBLOG = null, ARBLOG_AT = 0;
async function fetchArbLog() { if (nowS() - ARBLOG_AT < 240) return; ARBLOG_AT = nowS();
  try { const r = await fetch(RAW + 'arb.json?_=' + Math.floor(nowS() / 300), { cache: 'no-store' }); if (r.ok) ARBLOG = await r.json(); } catch (e) {} }
function arbLogHTML() {
  if (!ARBLOG) return `<section class="panel"><h2>24/7 arb log</h2><p class="muted small">The recorder checks Kalshi vs Polymarket US on all 4 coins every minute. Results appear here after its first run with this feature.</p></section>`;
  const days = Object.entries(ARBLOG.days || {}).sort((a, b) => b[0] < a[0] ? -1 : 1).slice(0, 10);
  const rows = days.map(([d, v]) => `<tr><td>${d.slice(5)}</td><td>${v.checks}</td><td class="${v.app.length ? 'upc' : ''}">${v.app.length}${v.app.length ? ` · ${(100 * v.appC / v.app.length).toFixed(1)}¢` : ''}</td><td class="${v.api.length ? 'upc' : ''}">${v.api.length}${v.api.length ? ` · ${(100 * v.apiC / v.api.length).toFixed(1)}¢` : ''}</td><td>${v.best >= 0 ? '+' : '−'}${Math.abs(100 * v.best).toFixed(1)}¢</td></tr>`).join('');
  const rec = (ARBLOG.recent || []).slice(-12).reverse().map(o => `<tr><td>${new Date(o.t * 1000).toLocaleString('en-US', { timeZone: ET, month: 'numeric', day: 'numeric', hour: 'numeric', minute: '2-digit' })}</td><td>${NAME[o.coin]}</td><td class="small">${esc(o.legs)}</td><td class="${o.app > 0 ? 'upc' : 'muted'}">${o.app > 0 ? '+' : '−'}${Math.abs(100 * o.app).toFixed(1)}¢</td><td class="upc">+${(100 * o.api).toFixed(1)}¢</td><td>${o.sz || '—'}</td></tr>`).join('');
  const last = (ARBLOG.lastObs || []).map(o => `${NAME[o.coin]} ${o.app >= 0 ? '+' : '−'}${Math.abs(100 * o.app).toFixed(1)}¢`).join(' · ');
  return `<section class="panel"><h2>24/7 arb log <span class="muted small">every minute · BTC ETH SOL XRP</span></h2>
    <div class="scroll"><table><tr><th>Day</th><th>Checks</th><th>Windows with arb · app fees</th><th>· API fees</th><th>Best gap</th></tr>${rows || '<tr><td colspan="5" class="muted">No days yet</td></tr>'}</table></div>
    ${last ? `<p class="muted small">Latest check (best pair, after app fees): ${last}</p>` : ''}
    ${rec ? `<h2 style="margin-top:14px">Recent opportunities</h2><div class="scroll"><table><tr><th>When</th><th>Coin</th><th>Buy both</th><th>App fees</th><th>API fees</th><th>Size</th></tr>${rec}</table></div>` : ''}
    <p class="muted small">Each row is a window where buying both sides cost under $1 after fees, so one side had to pay $1 whichever way the coin moved. "Size" is how many pairs were on offer at that price. With phone alerts set up (Settings), you get a buzz when an app-fee arb of 2¢+ appears.</p></section>`;
}
async function fetchCloud() {
  if (nowS() - CLOUD_AT < 240) return; CLOUD_AT = nowS();
  try { const r = await fetch(RAW + 'summary.json?_=' + Math.floor(nowS() / 300), { cache: 'no-store' }); if (!r.ok) throw 0; CLOUD = await r.json(); } catch (e) { CLOUD = CLOUD || { missing: true }; }
}
/* ---------------- paper trading ---------------- */
let BOOK = ls.get('desk_book', []);
const saveBook = () => ls.set('desk_book', BOOK.slice(-2000));
/* ---------------- bankroll system: size by edge (fractional Kelly) + guardrails ---------------- */
/* tested edge per contract BEFORE fees, from the 2-year tests; live results take over as they come in */
const PRIOR = { 'Near-certain side': 0.015, 'Breakout fade': 0.03, 'Momentum': 0.021 };
const SZ = () => Object.assign({ kf: 0.25, maxPct: 5, dayStop: 10, dd: 25, cool: 3 }, CFG.sz || {});
let BANK = ls.get('desk_bank', null); if (!BANK) BANK = { base: CFG.bankroll, t: Math.round(Date.now() / 1000), log: [] };
const saveBank = () => { ls.set('desk_bank', BANK); CFG.bankroll = Math.max(0, +balance().toFixed(2)); saveCfg(); };
const etDay = t => new Date(t * 1000).toLocaleDateString('en-CA', { timeZone: 'America/New_York' });
function balance() { return BANK.base + BANK.log.reduce((a, x) => a + x.amt, 0); }
function bankStats() {
  const today = etDay(Date.now() / 1000), bal = balance(); let run = BANK.base, peak = BANK.base;
  for (const x of BANK.log) { run += x.amt; peak = Math.max(peak, run); }
  const day = BANK.log.filter(x => etDay(x.t) === today).reduce((a, x) => a + x.amt, 0);
  let streak = 0; for (let i = BANK.log.length - 1; i >= 0 && BANK.log[i].amt < 0; i--) streak++;
  const lastLoss = streak ? BANK.log[BANK.log.length - 1].t : 0;
  return { bal, peak, day, dayStart: bal - day, streak, lastLoss, ddPct: peak > 0 ? 100 * (peak - bal) / peak : 0 };
}
function guard() {
  const S = SZ(), B = bankStats(), now = Date.now() / 1000;
  if (B.bal <= 0) return { mult: 0, lvl: 'stop', why: 'Bankroll is empty. Set a new balance to start again.' };
  if (B.day <= -S.dayStop / 100 * B.dayStart) return { mult: 0, lvl: 'stop', why: `Daily loss limit hit (−${S.dayStop}% of today's start). Done for today; it resets at midnight ET.` };
  if (B.streak >= S.cool && now - B.lastLoss < 1800) return { mult: 0, lvl: 'stop', why: `${B.streak} losses in a row. 30-minute cool-off until ${new Date((B.lastLoss + 1800) * 1000).toLocaleTimeString('en-US', { timeZone: 'America/New_York', hour: 'numeric', minute: '2-digit' })} ET.` };
  if (B.ddPct >= S.dd) return { mult: 0.5, lvl: 'half', why: `Down ${B.ddPct.toFixed(0)}% from your peak: stakes are halved until you recover.` };
  return { mult: 1, lvl: 'ok', why: 'All clear. Normal sizing.' };
}
function edgeInfo(strat, price) {
  const fee = pmFee(price), tested = strat in PRIOR, prior = (PRIOR[strat] || 0) - fee;
  let n = 0, net = 0; const cl = CLOUD && CLOUD.calls && CLOUD.calls['setup:' + strat];
  if (cl && cl.n) { n = cl.n; net = cl.cents / cl.n; }
  else { const L = BOOK.filter(b => b.strat === strat && b.res && b.pnlC != null); if (L.length) { n = L.length; net = L.reduce((a, b) => a + b.pnlC, 0) / n; } }
  const w = n / (n + 100), e = (1 - w) * prior + w * net, C = price + fee;
  return { tested, prior, n, net, w, e, fee, C, kelly: e > 0 && C < 1 ? e / (1 - C) : 0 };
}
function sizeFor(strat, price) {
  const S = SZ(), E = edgeInfo(strat, price || 0.5), G = guard(), bal = Math.max(0, balance());
  const pct = Math.min(E.kelly * S.kf, S.maxPct / 100) * G.mult; let usd = bal * pct;
  usd = usd >= 1 ? Math.round(usd) : usd > 0 ? 1 : 0;
  const why = G.mult === 0 ? 'stop' : !E.tested && E.n < 30 ? 'untested' : E.e <= 0 ? 'noedge' : '';
  return { usd, pct, E, G, why };
}
const stake = A => Math.max(1, sizeFor(A.strat || '', A.pay || 0.5).usd);   /* paper-tracking stake (min $1) */
const stakeTxt = (strat, pay) => { const z = sizeFor(strat, pay); return z.usd ? `$${z.usd}` + (z.G.mult < 1 ? ' (halved)' : '') : z.why === 'stop' ? '$0 · paused' : z.why === 'untested' ? '$0 · untested' : '$0 · no edge'; };
function record(A) {
  const key = `${A.id}-${A.st}`; if (BOOK.some(b => b.key === key)) return false;
  BOOK.push({ key, id: A.id, slug: A.slug, st: A.st, end: A.st + A.sp, side: A.side, price: +Math.min(0.99, A.pay).toFixed(3), strat: A.strat, conf: A.conf, stake: stake(A), t: Math.round(nowS()), res: null });
  saveBook(); return true;
}
function recordBest(A, B) {
  const key = `${A.id}-${A.st}-best`; if (BOOK.some(b => b.key === key)) return;
  BOOK.push({ key, id: A.id, slug: A.slug, st: A.st, end: A.st + A.sp, side: B.side, price: +Math.min(0.99, B.pay).toFixed(3), strat: B.name, conf: 'Very low', best: true, stake: 1, t: Math.round(nowS()), res: null });
  saveBook();
}
let CLOSEP = ls.get('desk_closep', []);
function recordClose(A) {
  const key = `${A.id}-${A.st}`; if (CLOSEP.some(x => x.key === key)) return;
  const pr = predictionFor(A.coin, Math.max(1, Math.round(A.left / 60)));
  CLOSEP.push({ key, id: A.id, slug: A.slug, st: A.st, end: A.st + A.sp, t: Math.round(nowS()), pUp: +(A.best ?? A.up).toFixed(3), mkt: +A.up.toFixed(3), mine: A.mine != null ? +A.mine.toFixed(3) : null, px: A.px, tgt: A.T.v, mid: pr ? pr.mid : A.px, lo80: pr ? pr.lo80 : null, hi80: pr ? pr.hi80 : null, res: null });
  if (CLOSEP.length > 4000) CLOSEP = CLOSEP.slice(-3500); ls.set('desk_closep', CLOSEP);
}
async function settle() {
  const now = nowS();
  for (const b of BOOK) {
    if (b.res || now < b.end + 60 || !b.slug) continue;
    try { const r = await j(`${GW}/v1/markets/${b.slug}/settlement`); if (r.settlement == null) continue; const upP = +r.settlement;
      if (upP > 0.98 || upP < 0.02) { b.res = (b.side === 'Up') === (upP > 0.5) ? 'win' : 'loss'; b.pnlC = (b.res === 'win' ? 1 - b.price : -b.price) - pmFee(b.price); saveBook(); }
    } catch (e) {}
  }
  for (const x of CLOSEP) {
    if (x.res || now < x.end + 60 || !x.slug) continue;
    try { const r = await j(`${GW}/v1/markets/${x.slug}/settlement`); if (r.settlement == null) continue; const upP = +r.settlement;
      if (upP > 0.98 || upP < 0.02) { const up = upP > 0.5; x.res = { up, correct: (x.pUp >= 0.5) === up, brier: (x.pUp - (up ? 1 : 0)) ** 2, mktBrier: (x.mkt - (up ? 1 : 0)) ** 2 }; ls.set('desk_closep', CLOSEP); }
    } catch (e) {}
  }
}

/* ---------------- alerts ---------------- */
let audio = null, flash = null, shown = null;
function unlockAudio() { try { audio = audio || new (window.AudioContext || window.webkitAudioContext)(); audio.resume(); } catch (e) {} }
function beep() { if (!CFG.sound || !audio) return; try { [0, 0.16].forEach(dt => { const o = audio.createOscillator(), g = audio.createGain(); o.frequency.value = 880; g.gain.value = 0.07; o.connect(g); g.connect(audio.destination); o.start(audio.currentTime + dt); o.stop(audio.currentTime + dt + 0.12); }); } catch (e) {} }
async function notify(A) {
  beep(); try { navigator.vibrate && navigator.vibrate([60, 40, 60]); } catch (e) {}
  flash = { text: `${NAME[A.coin]} ${A.kind} · BUY ${A.side.toUpperCase()} ≤ ${c(A.pay)}¢`, sub: `${A.strat} · ${A.conf} confidence`, tier: (TIER[A.conf] || TIER.Low).cls, side: A.side, until: nowS() + 15, id: A.id };
  try { if ('Notification' in window && Notification.permission === 'granted' && navigator.serviceWorker) { const r = await navigator.serviceWorker.ready; r.showNotification('Up/Down Desk', { body: flash.text, tag: A.id, icon: 'icon.png' }); } } catch (e) {}
}

/* ---------------- drawing ---------------- */
const TIER = {
  Medium: { cls: 't-hi', name: 'Medium', bars: 2, note: 'Tested setup that made money in past data' },
  Low: { cls: 't-lo', name: 'Low', bars: 1, note: 'Small edge; fees take a big share' },
  'Very low': { cls: 't-vl', name: 'Very low', bars: 1, note: 'Untested here or too small to trust' },
  Avoid: { cls: 't-av', name: 'Avoid', bars: 0, note: 'Lost money in past data' }
};
const meter = conf => { const T = TIER[conf]; const n = T ? T.bars : 0; return `<span class="meter ${T ? T.cls : ''}" aria-label="${T ? T.name : 'No'} confidence">${[1, 2, 3].map(i => `<i class="${i <= n ? 'on' : ''}"></i>`).join('')}</span>`; };
const tierBadge = conf => { const T = TIER[conf]; return T ? `<span class="tier ${T.cls}">${meter(conf)}${T.name}</span>` : ''; };
function ring(left, sp, size = 38) {
  const f = Math.max(0, Math.min(1, left / sp)), r = 15.5, C = 2 * Math.PI * r;
  return `<span class="ringw" style="width:${size}px;height:${size}px"><svg viewBox="0 0 36 36"><circle cx="18" cy="18" r="${r}" class="rb"/><circle cx="18" cy="18" r="${r}" class="rf ${left < sp * 0.12 ? 'late' : ''}" stroke-dasharray="${(C * f).toFixed(2)} ${C.toFixed(2)}" transform="rotate(-90 18 18)"/></svg></span>`;
}
const PREV = {};
function tick(coin) { const px = price(coin); if (!px) return ''; const P_ = PREV[coin]; if (!P_ || P_.v !== px) { PREV[coin] = { v: px, dir: P_ ? (px > P_.v ? 'tk-up' : 'tk-dn') : '', at: nowS() }; } return nowS() - PREV[coin].at < 0.95 ? PREV[coin].dir : ''; }
function change1h(coin) { const S = SC[coin], px = price(coin); if (!px || S.cs.length < 61) return null; const old = S.cs[S.cs.length - 61][4]; return (px / old - 1) * 100; }
const LOGO = '<svg viewBox="0 0 32 32" class="logo"><defs><linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7c9cff"/><stop offset="1" stop-color="#22d3ee"/></linearGradient></defs><rect width="32" height="32" rx="9" fill="url(#lg)"/><path d="M7 20l5-5 4 3 9-9" fill="none" stroke="#07090d" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="25" cy="9" r="2.4" fill="#07090d"/></svg>';
const app = document.getElementById('app');
function chart(A, W = 360, H = 170) {
  const t0 = A.st, t1 = A.st + A.sp, pts = series(A.coin, t0); if (pts.length < 2) return '<div class="chart empty">Chart loads in a few seconds…</div>';
  const tv = A.T ? A.T.v : null; let lo = Math.min(...pts.map(p => p[1])), hi = Math.max(...pts.map(p => p[1]));
  if (tv) { lo = Math.min(lo, tv); hi = Math.max(hi, tv); } if (A.range && A.left > 30) { lo = Math.min(lo, A.range[0]); hi = Math.max(hi, A.range[1]); }
  const m = (hi - lo) * 0.08 + hi * 0.00005; lo -= m; hi += m;
  const X = t => W * (t - t0) / (t1 - t0), Y = v => 6 + (H - 22) * (1 - (v - lo) / (hi - lo));
  const step = Math.max(1, Math.floor(pts.length / 260)); let d = '';
  pts.forEach((p, i) => { if (i % step && i !== pts.length - 1) return; d += (d ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); });
  const last = pts[pts.length - 1], above = tv == null || last[1] >= tv, col = tv == null ? '#cbd5e1' : above ? '#34d399' : '#fb7185';
  const xN = X(Math.min(nowS(), t1)), area = d + `L${X(last[0]).toFixed(1)} ${H - 16}L${X(pts[0][0]).toFixed(1)} ${H - 16}Z`;
  const cone = A.range && A.left > 30 ? `<path d="M${X(last[0]).toFixed(1)} ${Y(last[1]).toFixed(1)}L${W} ${Y(A.range[1]).toFixed(1)}L${W} ${Y(A.range[0]).toFixed(1)}Z" class="cone"/>` : '';
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
    <defs><linearGradient id="g${A.id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${col}" stop-opacity=".28"/><stop offset="1" stop-color="${col}" stop-opacity="0"/></linearGradient></defs>
    ${cone}<path d="${area}" fill="url(#g${A.id})"/>
    ${tv ? `<line x1="0" x2="${W}" y1="${Y(tv)}" y2="${Y(tv)}" class="tgt"/>` : ''}
    <line x1="${xN}" x2="${xN}" y1="0" y2="${H - 16}" class="now"/>
    <path d="${d}" fill="none" stroke="${col}" stroke-width="2.2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>
    <circle cx="${X(last[0])}" cy="${Y(last[1])}" r="4" fill="${col}"/>
  </svg><div class="axis"><span>${etTime(t0)}</span>${tv ? `<span class="tl">┄ target ${money(tv)}</span>` : ''}<span>${etTime(t1)}</span></div>`;
}
function spark(A) {
  const pts = series(A.coin, A.st); if (pts.length < 2) return '<div class="spark"></div>';
  const W = 120, H = 36, tv = A.T ? A.T.v : null; let lo = Math.min(...pts.map(p => p[1])), hi = Math.max(...pts.map(p => p[1])); if (tv) { lo = Math.min(lo, tv); hi = Math.max(hi, tv); }
  const m = (hi - lo) * 0.1 + hi * 0.00004; lo -= m; hi += m; const X = t => W * (t - A.st) / A.sp, Y = v => H * (1 - (v - lo) / (hi - lo));
  const step = Math.max(1, Math.floor(pts.length / 90)); let d = ''; pts.forEach((p, i) => { if (i % step && i !== pts.length - 1) return; d += (d ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); });
  const col = tv == null ? '#94a3b8' : pts[pts.length - 1][1] >= tv ? '#34d399' : '#fb7185';
  return `<svg class="spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">${tv ? `<line x1="0" x2="${W}" y1="${Y(tv)}" y2="${Y(tv)}" class="tgt"/>` : ''}<path d="${d}" fill="none" stroke="${col}" stroke-width="1.8" vector-effect="non-scaling-stroke"/></svg>`;
}
function oddsBar(A) {
  if (A.up == null) return '';
  const u = c(A.best ?? A.up);
  return `<div class="odds"><div class="obar"><span class="ou" style="width:${u}%"></span></div>
    <div class="row small"><span class="upc">Up ${u}%</span><span class="muted">best estimate</span><span class="dnc">Down ${100 - u}%</span></div>
    <div class="small muted center">market ${c(A.up)}¢${A.T && A.T.exact ? ` · my model ${c(A.mine)}%` : ''}</div></div>`;
}
function callBlock(A, big) {
  if (A.act !== 'BUY') return big ? `<div class="signal none"><div class="sig-head"><span class="sig-word">No trade</span>${meter(null)}</div><p class="why">${esc(A.why)}</p></div>` : `<div class="cardfoot none"><span>No trade</span>${meter(null)}</div>`;
  const T = TIER[A.conf] || TIER.Low, sd = A.side === 'Up' ? 'up' : 'dn';
  if (!big) return `<div class="cardfoot ${T.cls}"><span class="sig ${sd}">BUY ${A.side.toUpperCase()}<small> ≤ ${c(A.pay)}¢</small></span>${meter(A.conf)}</div>`;
  const lines = [['Pay up to', `${c(A.pay)}¢`], ['Exit', A.hold ? 'Hold to the end' : `Sell at ${c(A.tp)}¢ or hold`], ['Stake', stakeTxt(A.strat, A.pay)], ['Setup', A.strat]];
  return `<div class="signal ${T.cls}"><div class="sig-head"><span class="sig-word ${sd}">BUY ${A.side.toUpperCase()}</span>${tierBadge(A.conf)}</div>
    <div class="kv">${lines.map(([k, v]) => `<div><span>${k}</span><b>${esc(v)}</b></div>`).join('')}</div>
    <p class="why"><b>${esc(T.name)} confidence:</b> ${esc(T.note)}. ${esc(A.why)}</p></div>`;
}
const ICONS = {
  scan: '<path d="M4 5h7v6H4zM13 5h7v6h-7zM4 13h7v6H4zM13 13h7v6h-7z"/>',
  market: '<path d="M3 17l5-6 4 4 8-9M3 21h18"/>',
  learn: '<path d="M4 6l8-3 8 3-8 3zM7 8v5c0 1.5 2.2 3 5 3s5-1.5 5-3V8M20 6v6"/>',
  arb: '<path d="M4 8h13l-3-3M20 16H7l3 3"/>',
  predict: '<path d="M3 18c4-1 6-6 9-6s4 3 9-1"/><path d="M14 6h6v6" opacity=".55"/>',
  signals: '<path d="M3 12h3l3-7 4 14 3-7h5"/>',
  plan: '<path d="M4 19V5M4 19h16"/><path d="M7 15l4-4 3 2 5-6"/><path d="M15 7h4v4" opacity=".6"/>',
  bank: '<rect x="3" y="6" width="18" height="13" rx="3"/><path d="M3 10h18M16 14.5h2"/>',
  results: '<path d="M5 20V10M12 20V4M19 20v-7"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>'
};
function nav() {
  const tabs = [['scan', 'Scanner'], ['market', 'Market'], ['plan', 'Plan'], ['predict', 'Predict'], ['signals', 'Signals'], ['arb', 'Arb'], ['bank', 'Bankroll'], ['results', 'Results']];
  return `<nav class="tabbar">${tabs.map(([k, n]) => `<button data-view="${k}" class="${VIEW === k ? 'on' : ''}" aria-label="${n}"><svg viewBox="0 0 24 24">${ICONS[k]}</svg><span>${n}</span></button>`).join('')}</nav>`;
}
function head(title, sub, ticker) {
  const live = COINS.some(clLive), clock = new Date().toLocaleTimeString('en-US', { timeZone: ET, hour: 'numeric', minute: '2-digit', second: '2-digit' });
  const tk = ticker ? `<div class="ticker">${CFG.coins.map(k => { const px = price(k), ch = change1h(k); return `<button class="tk ${tick(k)}" data-tick="${k}"><b>${NAME[k]}</b><span class="mono">${px ? money(px) : '—'}</span>${ch != null ? `<em class="${ch >= 0 ? 'upc' : 'dnc'}">${ch >= 0 ? '▲' : '▼'} ${Math.abs(ch).toFixed(2)}%</em>` : ''}</button>`; }).join('')}</div>` : '';
  return `<div class="brand"><span class="bl">${LOGO}<b>Up/Down <span>Desk</span></b></span><span class="br"><span class="mono clockt">${clock} ET</span><button class="gear ${VIEW === 'settings' ? 'on' : ''}" data-view="settings" aria-label="Settings"><svg viewBox="0 0 24 24">${ICONS.settings}</svg></button><span class="live ${live ? 'on' : ''}" title="${live ? 'BRTI index live (what Polymarket US settles on)' : 'Using Coinbase prices'}"><i></i>${live ? 'LIVE' : 'DELAYED'}</span></span></div>${tk}
  <header class="top"><div><h1>${title}</h1>${sub ? `<p class="sub">${sub}</p>` : ''}</div></header>`;
}


/* ---------------- playbook: every strategy, live, even when there's no trade ---------------- */
const kalshiMax = R => { let lo = 0, hi = 0.99; for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (m + 0.07 * m * (1 - m) <= R) lo = m; else hi = m; } return lo; };
function playbook(A) {
  const out = [], S = SC[A.coin], px = A.px, u = (A.sd1 || 0.0006) * (px || 0), M = A.mom || {}, btc = A.coin === 'btc', now = nowS();
  if (!px || A.up == null) return out;
  const pct = x => Math.max(0, Math.min(1, x));
  /* 1. Kalshi arb */
  { const okK = A.coin === 'btc' || A.coin === 'eth';
    const kUp = A.dnAsk != null ? kalshiMax(0.98 - A.dnAsk - pmFee(A.dnAsk)) : null, kDn = A.upAsk != null ? kalshiMax(0.98 - A.upAsk - pmFee(A.upAsk)) : null;
    if (A.kind === '1h') out.push({ name: 'Kalshi arbitrage', conf: 'Very low', status: 'off', cond: "Kalshi's hourly crypto market is a ladder of price levels, not Up/Down, so a clean two-sided pair needs a Kalshi level at exactly this target. Rarely possible.", act: 'Use the 15-minute market for arbitrage.', ev: 'Tested on 15-minute markets only.', prog: null });
    else out.push({ name: 'Kalshi arbitrage', conf: A.coin === 'btc' ? 'Medium' : okK ? 'Low' : 'Very low', status: A.left > 90 ? 'watch' : 'off',
      cond: kUp != null ? `Look on Kalshi for <b>Up ≤ ${c(kUp)}¢</b> or <b>Down ≤ ${c(kDn)}¢</b>. Against Polymarket US now (Up ${c(A.upAsk)}¢ / Down ${c(A.dnAsk)}¢) that locks in 2¢+ a pair after fees.` : 'Waiting for Polymarket US prices.',
      act: 'Buy that Kalshi side, then the opposite side on Polymarket US, same number of contracts. Hold both.',
      ev: A.coin === 'btc' && A.kind === '15m' ? 'Same winner on both 100% of 5,601 windows; ~3–5 profitable gaps a day at app fees.' : 'Same mechanism, but only BTC 15-min was tested. Check the market exists on Kalshi.', prog: null }); }
  /* 2. Near-certain side */
  { const lead = Math.max(A.upAsk || 0, A.dnAsk || 0), side = (A.upAsk || 0) >= (A.dnAsk || 0) ? 'Up' : 'Down', inWin = A.left >= 900 && A.left <= 1740;
    const conf = btc && A.kind === '1h' ? 'Medium' : 'Very low';
    const st = A.kind !== '1h' ? 'off' : inWin && lead >= 0.90 && lead <= 0.98 ? 'live' : A.left > 1740 || inWin ? 'watch' : 'off';
    out.push({ name: 'Near-certain side', conf, status: st,
      cond: A.kind !== '1h' ? 'Only tested on hourly markets (window 29→15 min before the close).' : A.left > 1740 ? `Window opens in <b>${mm(A.left - 1740)}</b>. Then look for a side at 90–98¢ (${side} is ${c(lead)}¢ now).` : inWin ? `In the window now. ${side} at <b>${c(lead)}¢</b>; needs 90–98¢.` : 'Window has passed for this hour.',
      act: `Buy the side at 90–98¢ and hold to the close. Don't pay 99¢.`, ev: conf === 'Medium' ? 'Won ~97%; +0.5–1.9¢ a contract in past data (fees are tiny near 95¢).' : 'Untested on this coin; small edge if any.', prog: A.kind === '1h' ? pct((lead - 0.5) / 0.4) : null }); }
  /* 3. Breakout fade */
  { const hi = S.cs.filter(x => x[0] >= now - 3600 && x[0] < now - 120).map(x => x[2]), h60 = hi.length >= 40 ? Math.max(...hi) : null, early = A.left > 2400;
    const conf = btc && A.kind === '1h' ? (0.047 - pmFee(A.dnAsk || 0.5) > 0.01 ? 'Medium' : 'Low') : 'Very low';
    out.push({ name: 'Breakout fade', conf, status: A.kind !== '1h' ? 'off' : early && h60 && px > h60 ? 'live' : early ? 'watch' : 'off',
      cond: A.kind !== '1h' ? 'Only tested on hourly markets (first 20 minutes).' : !h60 ? 'Building the 60-minute high…' : early ? `Triggers if ${NAME[A.coin]} breaks above <b>${money(h60, px)}</b> (60-min high), <b>${money(Math.max(0, h60 - px), px)}</b> away, in the next ${mm(A.left - 2400)}.` : 'Only runs in the first 20 minutes of the hour.',
      act: 'Buy Down, sell 3¢ higher; hold if not hit.', ev: `+4.7¢ before fees on the old hourly market (~+${c(Math.max(0, 0.047 - pmFee(A.dnAsk || 0.5)))}¢ after your fee); not yet confirmed on Polymarket US.`, prog: h60 ? pct(1 - Math.max(0, h60 - px) / Math.max(4 * u, 1e-9)) : null }); }
  /* 4. Momentum down */
  { const need = 1.30 * u, drop = Math.max(0, -(M.d1 || 0)), net = 0.021 - pmFee(A.dnAsk || 0.5);
    const conf = btc && A.kind === '15m' ? (net > 0.005 ? 'Low' : 'Very low') : 'Very low';
    out.push({ name: 'Momentum (after a hard drop)', conf, status: A.kind === '15m' && A.left > 90 ? (M.fast1 ? 'live' : 'watch') : 'off',
      cond: A.kind !== '15m' ? 'Tested on 15-minute markets only.' : `Triggers if ${NAME[A.coin]} falls <b>${money(need, px)}</b> in one minute (now ${sgn(M.d1 || 0, px)}).`,
      act: 'Buy Down and hold to the close (selling early lost money).', ev: `+2¢ before fees in 90 days of BTC data; after your fee ≈ ${net >= 0 ? '+' : '−'}${Math.abs(100 * net).toFixed(1)}¢.${net <= 0.005 ? ' Only worth it at API fees.' : ''}`, prog: A.kind === '15m' ? pct(drop / Math.max(need, 1e-9)) : null }); }
  /* 5. Lean (not a trade) */
  { const b = A.best ?? A.up, side = b >= 0.5 ? 'Up' : 'Down', edge = Math.abs(b - 0.5);
    out.push({ name: 'Market lean', conf: 'Very low', status: 'info',
      cond: `Best estimate <b>${side} ${c(Math.max(b, 1 - b))}%</b> (market ${c(A.up)}¢${A.mine != null && A.T && A.T.exact ? `, my model ${c(A.mine)}%` : ''}). ${edge < 0.06 ? 'Basically a coin flip.' : 'The price already reflects this.'}`,
      act: `Not a trade on its own: you'd pay ${(100 * pmFee(side === 'Up' ? A.upAsk || 0.5 : A.dnAsk || 0.5)).toFixed(1)}¢ in fees for odds the price already includes.`, ev: 'Betting against the market price lost 0.6–5.6¢ a contract in strict tests.', prog: null }); }
  /* 6. Final minute */
  if (A.left < 90) out.push({ name: 'Final minute', conf: 'Avoid', status: 'avoid', cond: `Settles on the 60-second average${A.lockSecs ? `; ${A.lockSecs}s already locked at ${money(A.lockAvg, px)}` : ''}.`, act: 'Avoid new entries: last-minute bets lost 4–10¢ even acting in 2 seconds.', ev: 'Tested on 25,000+ five-minute markets.', prog: null });
  /* 7. Traps */
  if (M.up1 || M.up3) out.push({ name: 'Chasing a spike', conf: 'Avoid', status: 'avoid', cond: `${NAME[A.coin]} is rising fast (${sgn(M.d3 || 0, px)} in 3 min).`, act: "Don't buy Up on the spike.", ev: 'Buying Up after spikes lost 1.2–2.9¢ a contract.', prog: null });
  if ((A.upAsk != null && A.upAsk < 0.25) || (A.dnAsk != null && A.dnAsk < 0.25)) out.push({ name: 'Cheap long-shot', conf: 'Avoid', status: 'avoid', cond: `${(A.upAsk || 1) < 0.25 ? 'Up' : 'Down'} costs under 25¢.`, act: "Don't buy it for the big payout.", ev: 'Long-shots lost about 36% of money staked on Kalshi hourly (fair sample).', prog: null });
  const order = { live: 0, watch: 1, info: 2, avoid: 3, off: 4 }; out.sort((a, b) => order[a.status] - order[b.status]);
  return out;
}
function playbookHTML(A) {
  const items = playbook(A); if (!items.length) return '';
  const lab = { live: 'LIVE', watch: 'WATCHING', info: 'READ', avoid: 'AVOID', off: 'NOT NOW' };
  return `<section class="panel"><h2>Playbook <span class="muted small">every strategy for this market, live</span></h2><div class="pb">${items.map(x => { const T = TIER[x.conf] || TIER['Very low'];
    return `<div class="pbi ${T.cls} st-${x.status}"><div class="row"><b>${esc(x.name)}</b><span class="pbs st-${x.status}"><i></i>${lab[x.status]}</span></div>
      <div class="pbt">${x.conf === 'Avoid' ? '<span class="tier t-av">Avoid</span>' : tierBadge(x.conf)}</div>
      <div class="pbc">${x.cond}</div>${x.prog != null ? `<div class="pbar"><span style="width:${Math.round(100 * x.prog)}%"></span></div>` : ''}
      <div class="pba"><b>If it triggers:</b> ${esc(x.act)}</div><div class="pbe">${esc(x.ev)}</div></div>`; }).join('')}</div></section>`;
}

/* ---------------- predictions: committed, recorded and scored ---------------- */
const pstr = p => { const q = Math.max(p, 1 - p); return q >= 0.85 ? { cls: 't-hi', name: 'Strong', bars: 3 } : q >= 0.62 ? { cls: 't-lo', name: 'Leaning', bars: 2 } : { cls: 't-vl', name: 'Toss-up', bars: 1 }; };
const pbadge = p => { const T = pstr(p); return `<span class="tier ${T.cls}"><span class="meter ${T.cls}">${[1, 2, 3].map(i => `<i class="${i <= T.bars ? 'on' : ''}"></i>`).join('')}</span>${T.name}</span>`; };
let PRED = ls.get('desk_pred', []);
const HZ = [[15, '15 min'], [60, '1 hour'], [240, '4 hours'], [1440, '24 hours']];
function predictionFor(k, H, now = nowS()) {
  const px = price(k); if (!px || !P[k]) return null;
  let sum = 0; for (let m = 0; m < H; m++) sum += season(k, now + 60 * m);
  const base = forecastVar(k, Math.min(H, 60)); if (!base) return null;
  let s60 = 0; for (let m = 0; m < Math.min(H, 60); m++) s60 += season(k, now + 60 * m);
  const sd = Math.sqrt(base / Math.max(s60, 1e-9) * sum);
  let mu = 0; const hid = `${k}-1h`, hst = winStart(3600, now), hev = PM[`${hid}-${hst}`];
  if (hev && hev.up != null) { const hA = assess(hid); if (hA.T && hA.T.exact && hA.best != null && hA.left > 120) { const sdH = Math.sqrt(forecastVar(k, hA.left / 60) || 1e-8); const tilt = Math.log(hA.T.v / px) + PhiInv(Math.min(0.97, Math.max(0.03, hA.best))) * sdH; mu = tilt * Math.min(1, H / (hA.left / 60)); } }
  const pUp = Phi(mu / sd), q = z => px * Math.exp(mu + z * sd);
  const edge = Math.abs(pUp - 0.5), conf = edge >= 0.08 ? 'Low' : 'Very low';
  return { k, H, t: Math.round(now), at: Math.round(now + 60 * H), px, mid: q(0), lo50: q(-0.674), hi50: q(0.674), lo80: q(-1.282), hi80: q(1.282), pUp, conf, sd };
}
function logPredictions() {
  const now = nowS();
  for (const k of CFG.coins) for (const [H] of HZ) {
    const slot = Math.floor(now / (60 * Math.min(H, 240))), key = `${k}-${H}-${slot}`;
    if (PRED.some(p => p.key === key)) continue;
    const p = predictionFor(k, H, now); if (!p) continue;
    PRED.push(Object.assign(p, { key, res: null })); if (PRED.length > 3000) PRED = PRED.slice(-2500); ls.set('desk_pred', PRED);
  }
}
function scorePredictions() {
  const now = nowS(); let changed = false;
  for (const p of PRED) {
    if (p.res || now < p.at + 120) continue;
    const S = SC[p.k], arr = p.H <= 240 ? S.cs : S.c5, step = p.H <= 240 ? 60 : 300; let best = null;
    for (const x of arr) { const t = x[0] + step; if (t <= p.at && (!best || t > best[0])) best = [t, x[4]]; }
    if (!best || p.at - best[0] > 2 * step) { if (now > p.at + 86400) { p.res = { miss: true }; changed = true; } continue; }
    const a = best[1]; p.res = { actual: a, dir: (a >= p.px) === (p.pUp >= 0.5), in50: a >= p.lo50 && a <= p.hi50, in80: a >= p.lo80 && a <= p.hi80 };
    if (p.level) p.res.lvl = (a >= p.level) === (p.pAbove >= 0.5); changed = true;
  }
  if (changed) ls.set('desk_pred', PRED);
}



/* ---------------- best setup right now: always something, honestly rated ---------------- */
function bestSetup(A) {
  if (!A.px || A.up == null || !A.T || A.left < 60) return null;
  if (A.act === 'BUY') return { name: A.strat, side: A.side, conf: A.conf, pay: A.pay, tp: A.tp || null, sl: null, hold: !!A.hold, why: A.why, ev: null, tested: true };
  const u = (A.sd1 || 0.0006) * A.px, M = A.mom || {}, ask = s_ => s_ === 'Up' ? A.upAsk : A.dnAsk, b = A.best ?? A.up;
  let pick = null;
  if (Math.abs(M.d3 || 0) >= 0.8 * u * Math.sqrt(3)) { const side = M.d3 > 0 ? 'Down' : 'Up';
    pick = { name: '3-minute pullback', side, edge: 0.01, why: `${NAME[A.coin]} moved ${sgn(M.d3, A.px)} in 3 minutes. Inside a window, sharp 3-minute moves tended to give a little back on all 4 coins over 2 years, so this leans ${side}. The effect is small (about 1¢).` }; }
  else if (A.px < A.T.v && (M.d1 || 0) > 0.3 * u) pick = { name: 'Recovery toward the target', side: 'Up', edge: 0, why: `Below the target by ${money(A.T.v - A.px, A.px)} but rising (${sgn(M.d1, A.px)} in 1 min). If it reclaims ${money(A.T.v, A.px)}, Up becomes the favourite. Untested; the market prices this quickly.` };
  else if (A.px > A.T.v && (M.d1 || 0) < -0.3 * u) pick = { name: 'Pullback toward the target', side: 'Down', edge: 0, why: `Above the target by ${money(A.px - A.T.v, A.px)} but falling (${sgn(M.d1, A.px)} in 1 min). If it drops through ${money(A.T.v, A.px)}, Down becomes the favourite. Untested; the market prices this quickly.` };
  else { const side = b >= 0.5 ? 'Up' : 'Down'; pick = { name: 'Side with the favourite', side, edge: 0, why: `Nothing is moving sharply. The market favours ${side} (${c(Math.max(b, 1 - b))}%). Siding with it is a fair bet before fees, nothing more.` }; }
  if ((ask(pick.side) ?? 1) < 0.25) { const side = b >= 0.5 ? 'Up' : 'Down'; pick = { name: 'Side with the favourite', side, edge: 0, why: `The ${pick.name.toLowerCase()} would mean buying ${pick.side} under 25¢, and cheap long-shots lost money in testing. Siding with the favourite (${side}, ${c(Math.max(b, 1 - b))}%) is a fair bet before fees, nothing more.` }; }
  const a = ask(pick.side); if (a == null || a <= 0.03 || a >= 0.97) return null;
  const pay = Math.min(0.97, a + 0.01), tp = Math.min(0.95, pay + 0.10), sl = Math.max(0.05, pay - 0.12), ev = pick.edge - pmFee(pay);
  return Object.assign(pick, { conf: 'Very low', pay, tp: tp > pay + 0.03 ? tp : null, sl: sl < pay - 0.03 ? sl : null, ev, tested: false });
}
function bestSetupHTML(A, compact) {
  const B = bestSetup(A); if (!B) return '';
  const T = TIER[B.conf] || TIER['Very low'], sd = B.side === 'Up' ? 'up' : 'dn';
  const evTxt = B.ev == null ? '' : B.ev >= 0 ? `Expected ≈ +${(100 * B.ev).toFixed(1)}¢ a contract after your fee.` : `Expected ≈ −${(100 * Math.abs(B.ev)).toFixed(1)}¢ a contract after your fee: practice size only.`;
  if (compact) return `<div class="bestmini ${T.cls}"><span class="muted small">Best available setup</span><div class="row"><b><span class="${sd === 'up' ? 'upc' : 'dnc'}">${B.side.toUpperCase()}</span> · ${esc(B.name)}</b>${tierBadge(B.conf)}</div><div class="small muted">${evTxt} <a class="ext" data-plan-open="${A.id}">See the plan →</a></div></div>`;
  return `<section class="panel best ${T.cls}"><div class="row"><span class="muted small">BEST SETUP RIGHT NOW</span>${tierBadge(B.conf)}</div>
    <div class="row base" style="margin:6px 0 10px"><span class="sig-word ${sd}" style="font-size:28px">BUY ${B.side.toUpperCase()}</span><span class="small muted">${esc(B.name)}</span></div>
    <div class="kv"><div><span>Pay up to</span><b>${c(B.pay)}¢</b></div><div><span>Take profit</span><b>${B.tp ? c(B.tp) + '¢' : B.hold ? 'Hold to close' : '—'}</b></div><div><span>Stop</span><b>${B.sl ? c(B.sl) + '¢' : 'none'}</b></div><div><span>Stake</span><b>${stakeTxt(B.name, B.pay)}</b></div></div>
    <p class="why">${esc(B.why)} ${evTxt}</p></section>`;
}

/* ---------------- plan: entry / exit levels on the chart ---------------- */
function planChart(A, lines, zones) {
  const W = 360, H = 230, t0 = A.st, t1 = A.st + A.sp, pts = series(A.coin, t0); if (pts.length < 2) return '<div class="chart empty">Chart loads in a few seconds…</div>';
  const tv = A.T ? A.T.v : null; let lo = Math.min(...pts.map(p => p[1])), hi = Math.max(...pts.map(p => p[1]));
  for (const v of [tv, ...lines.map(l => l.v)]) if (v) { lo = Math.min(lo, v); hi = Math.max(hi, v); }
  const m = (hi - lo) * 0.08 + hi * 0.00005; lo -= m; hi += m;
  const X = t => W * (t - t0) / (t1 - t0), Y = v => 6 + (H - 22) * (1 - (v - lo) / (hi - lo));
  const step = Math.max(1, Math.floor(pts.length / 260)); let d = '';
  pts.forEach((p, i) => { if (i % step && i !== pts.length - 1) return; d += (d ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); });
  const last = pts[pts.length - 1], col = tv == null ? '#cbd5e1' : last[1] >= tv ? '#34d399' : '#fb7185', xN = X(Math.min(nowS(), t1));
  return `<svg class="chart plan" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
    ${zones.map(z => `<rect x="${X(z.a).toFixed(1)}" y="0" width="${Math.max(0, X(z.b) - X(z.a)).toFixed(1)}" height="${H - 16}" class="zone ${z.cls}"/><text x="${(X(z.a) + 4).toFixed(1)}" y="${H - 22}" class="zl ${z.cls}">${esc(z.label)}</text>`).join('')}
    ${tv ? `<line x1="0" x2="${W}" y1="${Y(tv)}" y2="${Y(tv)}" class="tgt"/>` : ''}
    ${(() => { /* spread labels so they never overlap: sort by height, keep 12px apart, alternate sides when crowded */
      const L = lines.map(l => ({ l, y: Y(l.v) - 4 })).sort((a, b) => a.y - b.y); for (let i = 1; i < L.length; i++) if (L[i].y - L[i - 1].y < 12) L[i].y = L[i - 1].y + 12;
      for (let i = L.length - 1; i >= 0; i--) { if (L[i].y > H - 22) L[i].y = H - 22; if (i < L.length - 1 && L[i + 1].y - L[i].y < 12) L[i].y = L[i + 1].y - 12; }
      return L.map(({ l, y }) => `<line x1="0" x2="${W}" y1="${Y(l.v).toFixed(1)}" y2="${Y(l.v).toFixed(1)}" class="pl ${l.cls}"/><text x="${W - 4}" y="${Math.max(10, y).toFixed(1)}" text-anchor="end" class="plt ${l.cls}">${esc(l.label)} ${money(l.v, A.px)}</text>`).join(''); })()}
    <line x1="${xN}" x2="${xN}" y1="0" y2="${H - 16}" class="now"/>
    <path d="${d}" fill="none" stroke="${col}" stroke-width="2.2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>
    <circle cx="${X(last[0])}" cy="${Y(last[1])}" r="4" fill="${col}"/>
  </svg><div class="axis"><span>${etTime(t0)}</span>${tv ? `<span class="tl">┄ target ${money(tv)}</span>` : ''}<span>close ${etTime(t1)}</span></div>`;
}
function viewPlan() {
  if (!MARKETS.includes(PLAN.sel)) PLAN.sel = 'btc-15m';
  const A = assess(PLAN.sel), now = nowS(), px = A.px;
  const picker = `<div class="seg">${MARKETS.filter(id => CFG.coins.includes(split(id).coin)).map(id => `<button data-plsel="${id}" class="${id === PLAN.sel ? 'on' : ''}">${NAME[split(id).coin]}<em>${split(id).kind}</em></button>`).join('')}</div>
    <div class="seg two"><button data-plmode="suggested" class="${PLAN.mode === 'suggested' ? 'on' : ''}">Suggested setups</button><button data-plmode="custom" class="${PLAN.mode === 'custom' ? 'on' : ''}">Build your own</button></div>`;
  const top = head(`<i class="dot big ${A.coin}"></i>${FULL[A.coin]} <span class="muted">${KNAME[A.kind]}</span>`, `Trade plan · ${etTime(A.st)}–${etTime(A.st + A.sp)} ET · <span class="mono">${mm(A.left)}</span> left`) + picker;
  if (!px || !A.T || A.up == null) return top + '<div class="chart empty">Waiting for prices and the target…</div>';
  const scale = (P[A.coin] && P[A.coin].scale[A.kind]) || 1, sdNow = A.sd;
  const lvlFor = (pUp, sd = sdNow) => A.T.v * Math.exp(PhiInv(Math.min(0.995, Math.max(0.005, pUp))) * sd / scale);   /* BTC level where Up would be worth pUp */
  const u = (A.sd1 || 0.0006) * px, lines = [], zones = [], cards = [];
  if (PLAN.mode === 'suggested') {
    /* context levels drawn for every market */
    const win = series(A.coin, A.st).filter(q => q[0] <= now).map(q => q[1]), near = v => v && Math.abs(Math.log(v / px)) < 2.2 * sdNow;
    const wHi = win.length > 5 ? Math.max(...win) : null, wLo = win.length > 5 ? Math.min(...win) : null;
    const h60s = SC[A.coin].cs.filter(x => x[0] >= now - 3600 && x[0] < now - 60), H60 = h60s.length > 30 ? Math.max(...h60s.map(x => x[2])) : null, L60 = h60s.length > 30 ? Math.min(...h60s.map(x => x[3])) : null;
    if (near(wHi) && wHi - px > 0.15 * u) lines.push({ v: wHi, cls: 'lvl', label: 'window high' });
    if (near(wLo) && px - wLo > 0.15 * u) lines.push({ v: wLo, cls: 'lvl', label: 'window low' });
    if (near(H60) && (!wHi || Math.abs(H60 - wHi) > 0.3 * u)) lines.push({ v: H60, cls: 'lvl', label: '60-min high' });
    if (near(L60) && (!wLo || Math.abs(L60 - wLo) > 0.3 * u)) lines.push({ v: L60, cls: 'lvl', label: '60-min low' });
    if (A.range && A.left > 60) { lines.push({ v: A.range[1], cls: 'rng', label: 'likely close ≤' }, { v: A.range[0], cls: 'rng', label: 'likely close ≥' }); }
    const up75 = lvlFor(0.75), dn75 = lvlFor(0.25);
    if (A.kind === '15m') { if (near(up75)) lines.push({ v: up75, cls: 'tp', label: 'Up ≈ 75¢ at' }); if (near(dn75)) lines.push({ v: dn75, cls: 'sl', label: 'Down ≈ 75¢ at' }); }
    const BS = bestSetup(A); if (BS) { const toU = q => BS.side === 'Up' ? q : 1 - q; if (BS.tp) lines.push({ v: lvlFor(toU(BS.tp)), cls: 'tp', label: 'Best setup TP ≈' }); if (BS.sl) lines.push({ v: lvlFor(toU(BS.sl)), cls: 'sl', label: 'Best setup stop ≈' }); }
    const below = px < A.T.v;
    cards.push({ name: below ? 'Reclaim the target' : 'Lose the target', conf: 'Very low', entry: below ? `If ${NAME[A.coin]} climbs back above the target <b>${money(A.T.v, px)}</b> (${money(A.T.v - px, px)} away), Up becomes the favourite and its price jumps past 50¢.` : `If ${NAME[A.coin]} falls back below the target <b>${money(A.T.v, px)}</b> (${money(px - A.T.v, px)} away), Down becomes the favourite and its price jumps past 50¢.`, exit: 'Hold to the close, or sell if it crosses back.', stop: 'Cut if it crosses back through the target.', why: 'Untested as a trade: the market reprices the instant the target is crossed, so there is no proven edge. Useful for knowing where the odds flip.' });
    if (wHi && wLo && A.left > 120) cards.push({ name: 'Range edges', conf: 'Very low', entry: `This window has traded <b>${money(wLo, px)} – ${money(wHi, px)}</b>. A bounce off the low or a rejection at the high are classic chart plays.`, exit: 'Hold to the close.', stop: 'Cut on a clean break of the edge.', why: 'Tested: round-number and range "magnets" were no better than random (44.2% vs 43.2%), and spike follow-through was a coin flip. Treat as context, not a signal.' });
    if (A.kind === '15m') {
      const lv = px - 1.30 * u, net = 0.021 - pmFee(A.dnAsk || 0.5);
      lines.push({ v: lv, cls: 'entry', label: 'Momentum entry ≤' });
      cards.push({ name: 'Momentum Down', conf: A.coin === 'btc' && net > 0.005 ? 'Low' : 'Very low', entry: `If ${NAME[A.coin]} drops to <b>${money(lv, px)}</b> or lower within a minute (−${money(1.30 * u, px)}), buy <b>Down</b> at up to ${c(Math.min(0.92, (A.dnAsk || 0.5) + 0.02))}¢.`, exit: 'Hold to the close. Selling early lost money in testing.', stop: 'No stop: the edge only showed up when held.', why: `+2¢ before fees in 90 days of BTC data; ≈ ${net >= 0 ? '+' : '−'}${Math.abs(100 * net).toFixed(1)}¢ after your fee.` });
      const kUp = A.dnAsk != null ? kalshiMax(0.98 - A.dnAsk - pmFee(A.dnAsk)) : null, kDn = A.upAsk != null ? kalshiMax(0.98 - A.upAsk - pmFee(A.upAsk)) : null;
      if (kUp != null) cards.push({ name: 'Kalshi arbitrage', conf: A.coin === 'btc' ? 'Medium' : 'Low', entry: `Kalshi <b>Up ≤ ${c(kUp)}¢</b> → buy it plus Polymarket US <b>Down</b> at ${c(A.dnAsk)}¢. Or Kalshi <b>Down ≤ ${c(kDn)}¢</b> → buy it plus Polymarket US <b>Up</b> at ${c(A.upAsk)}¢.`, exit: 'Hold both to the close; one pays $1.', stop: 'None needed: the outcome is locked.', why: 'Same winner on both 100% of 5,601 windows.' });
    } else {
      const zA = A.st + A.sp - 1740, zB = A.st + A.sp - 900, sdW = Math.sqrt(forecastVar(A.coin, 22) || 1e-8);
      zones.push({ a: zA, b: zB, cls: 'zn', label: 'near-certain window' });
      if (A.coin === 'btc') zones.push({ a: A.st, b: A.st + 1200, cls: 'zf', label: 'fade window' });
      const up90 = lvlFor(0.90, sdW), dn90 = lvlFor(0.10, sdW);
      lines.push({ v: up90, cls: 'tp', label: 'Up ≈ 90¢ at' }, { v: dn90, cls: 'sl', label: 'Down ≈ 90¢ at' });
      cards.push({ name: 'Near-certain side', conf: A.coin === 'btc' ? 'Medium' : 'Very low', entry: `Between <b>${etTime(zA)}</b> and <b>${etTime(zB)}</b>, if a side costs 90–98¢: roughly ${NAME[A.coin]} above <b>${money(up90, px)}</b> (Up) or below <b>${money(dn90, px)}</b> (Down).`, exit: 'Hold to the close. Never pay 99¢.', stop: "No stop: it's a high-probability hold.", why: A.coin === 'btc' ? 'Won ~97%; +0.5–1.9¢ a contract in past data.' : 'Tested on BTC only.' });
      const hi = SC[A.coin].cs.filter(x => x[0] >= now - 3600 && x[0] < now - 120).map(x => x[2]), h60 = hi.length >= 40 ? Math.max(...hi) : null;
      if (h60 && A.coin === 'btc') { const open_ = now < A.st + 1200; if (open_) lines.push({ v: h60, cls: 'entry', label: 'Fade entry above' }); cards.push({ name: 'Breakout fade', conf: 0.047 - pmFee(A.dnAsk || 0.5) > 0.01 ? 'Medium' : 'Low', entry: open_ ? `If BTC breaks above <b>${money(h60, px)}</b> before <b>${etTime(A.st + 1200)}</b>, buy <b>Down</b> at up to ${c((A.dnAsk || 0.5) + 0.01)}¢.` : `This hour's window (${etTime(A.st)}–${etTime(A.st + 1200)}) has passed. Next chance: <b>${etTime(A.st + 3600)}–${etTime(A.st + 4800)}</b>, if BTC breaks its 60-minute high.`, exit: 'Sell 3¢ higher than you paid; if not hit, hold to the close.', stop: 'None in testing.', why: '+4.7¢ before fees on the old hourly market; still being confirmed.' }); }
    }
  } else {
    const side = PLAN.side === 'Down' ? 'Down' : 'Up', ask = side === 'Up' ? A.upAsk : A.dnAsk, num = (v, d) => { const x = parseFloat(String(v).replace(/[^0-9.]/g, '')); return isFinite(x) && x > 0 ? (x > 1 ? x / 100 : x) : d; };
    const e = Math.min(0.97, num(PLAN.entry, ask || 0.5)), tp = Math.min(0.99, num(PLAN.tp, Math.min(0.97, e + 0.10))), sl = Math.max(0.01, num(PLAN.sl, Math.max(0.03, e - 0.15))), stake_ = num(PLAN.stake, 0) * 1 || stake({ conf: 'Low' }) ;
    const stakeD = parseFloat(PLAN.stake) > 0 ? parseFloat(PLAN.stake) : stake_, n = Math.floor(stakeD / (e + pmFee(e))) || 0;
    const toUp = q => side === 'Up' ? q : 1 - q, L = q => lvlFor(toUp(q));
    const lE = L(e), lTP = L(tp), lSL = L(sl);
    lines.push({ v: lE, cls: 'entry', label: 'Entry' }, { v: lTP, cls: 'tp', label: 'Take profit' }, { v: lSL, cls: 'sl', label: 'Stop' });
    const lx = Math.log(px), pTP = Math.max(0, Math.min(1, (lx - Math.log(lSL)) / (Math.log(lTP) - Math.log(lSL))));
    const fair = side === 'Up' ? (A.best ?? A.up) : 1 - (A.best ?? A.up), winTP = n * (tp - e) - n * (pmFee(e) + pmFee(tp)), lossSL = n * (e - sl) + n * (pmFee(e) + pmFee(sl));
    const evHold = n * (fair - e - pmFee(e)), be = (e + pmFee(e));
    const inputs = `<section class="panel"><h2>Your plan</h2><div class="seg two"><button data-plside="Up" class="${side === 'Up' ? 'on' : ''}">Buy Up</button><button data-plside="Down" class="${side === 'Down' ? 'on' : ''}">Buy Down</button></div>
      <div class="two-col"><label class="set">Entry price (¢)<input id="pl_entry" data-pl="entry" type="text" inputmode="decimal" placeholder="${c(ask || 0.5)} (now)" value="${esc(PLAN.entry)}"></label><label class="set">Stake ($)<input id="pl_stake" data-pl="stake" type="text" inputmode="decimal" placeholder="${stake({ conf: 'Low' })}" value="${esc(PLAN.stake)}"></label>
      <label class="set">Take profit (¢)<input id="pl_tp" data-pl="tp" type="text" inputmode="decimal" placeholder="${c(Math.min(0.97, e + 0.10))}" value="${esc(PLAN.tp)}"></label><label class="set">Stop (¢)<input id="pl_sl" data-pl="sl" type="text" inputmode="decimal" placeholder="${c(Math.max(0.03, e - 0.15))}" value="${esc(PLAN.sl)}"></label></div></section>`;
    cards.push({ custom: true, html: inputs + `<section class="panel"><h2>The plan, in numbers</h2><div class="kv">
      <div><span>Buy</span><b>${n} × ${side} at ${c(e)}¢</b></div><div><span>Entry ≈ ${NAME[A.coin]} at</span><b class="mono">${money(lE, px)}</b></div>
      <div><span>Take profit ${c(tp)}¢ ≈ ${NAME[A.coin]} at</span><b class="mono upc">${money(lTP, px)}</b></div><div><span>Stop ${c(sl)}¢ ≈ ${NAME[A.coin]} at</span><b class="mono dnc">${money(lSL, px)}</b></div>
      <div><span>Profit at take profit</span><b class="upc">+$${winTP.toFixed(2)}</b></div><div><span>Loss at stop</span><b class="dnc">−$${lossSL.toFixed(2)}</b></div>
      <div><span>Chance take profit hits first</span><b>${Math.round(100 * pTP)}%</b></div><div><span>If held to the close</span><b>wins ${Math.round(100 * fair)}% · pays $${n.toFixed(0)}</b></div>
      <div><span>Win rate needed to break even</span><b>${Math.round(100 * be)}%</b></div><div><span>Expected value (hold)</span><b class="${evHold >= 0 ? 'upc' : 'dnc'}">${evHold >= 0 ? '+' : '−'}$${Math.abs(evHold).toFixed(2)}</b></div></div>
      <p class="why">Levels are where ${NAME[A.coin]} would need to be <b>right now</b> for the contract to be worth that price; they drift toward the target as the close nears. ${Math.abs(fair - e) < 0.03 ? 'At this price you are paying about fair value, so expect to roughly break even before fees.' : fair > e ? 'The best estimate says this side is slightly underpriced, but in testing these small gaps did not pay.' : 'The best estimate says this side is overpriced at that entry.'}</p></section>` });
  }
  const T_ = x => x.conf === 'Avoid' ? '<span class="tier t-av">Avoid</span>' : tierBadge(x.conf);
  const cardsHTML = cards.map(x => x.custom ? x.html : `<section class="panel plancard ${(TIER[x.conf] || TIER['Very low']).cls}"><div class="row"><h2 style="margin:0">${esc(x.name)}</h2>${T_(x)}</div>
    <div class="steps"><div><i>1</i><span><b>Entry.</b> ${x.entry}</span></div><div><i>2</i><span><b>Exit.</b> ${x.exit}</span></div><div><i>3</i><span><b>Risk.</b> ${x.stop}</span></div></div><p class="why">${esc(x.why)}</p></section>`).join('');
  return top + (PLAN.mode === 'suggested' ? bestSetupHTML(A, false) : '') + `<section class="panel">${planChart(A, lines, zones)}
    <div class="legend pl">${(() => { const has = c_ => lines.some(l => l.cls === c_); const L = PLAN.mode === 'custom' ? '<span><i class="sw2 entry"></i>entry</span><span><i class="sw2 tp"></i>take profit</span><span><i class="sw2 sl"></i>stop</span>' :
      (has('entry') ? '<span><i class="sw2 entry"></i>entry trigger</span>' : '') + (has('tp') ? '<span><i class="sw2 tp"></i>Up becomes favourite</span>' : '') + (has('sl') ? '<span><i class="sw2 sl"></i>Down becomes favourite</span>' : '') + (has('lvl') ? '<span><i class="sw2 lvl"></i>key level</span>' : '') + (has('rng') ? '<span><i class="sw2 rng"></i>likely close range</span>' : '') + (zones.length ? '<span><i class="sw2 zone"></i>entry window</span>' : '');
      return L + '<span><i class="sw mid"></i>target</span>'; })()}</div></section>` + cardsHTML +
    (PLAN.mode === 'suggested' ? '<p class="muted small center">Switch to <b>Build your own</b> to plan any trade with your own entry, take profit and stop.</p>' : '');
}


/* ---------------- signals board: live indicators + what they were worth in 2 years of data ---------------- */
function liveIndicators() {
  const S = SC.btc, cs = S.cs, n = cs.length; if (n < 250) return null;
  const c = cs.map(x => x[4]), h = cs.map(x => x[2]), l = cs.map(x => x[3]), v = cs.map(x => x[5]), px = price('btc') || c[n - 1];
  const lr = []; for (let i = 1; i < n; i++) lr.push(Math.log(c[i] / c[i - 1]));
  const sd = a => { const m = a.reduce((x, y) => x + y, 0) / a.length; return Math.sqrt(a.reduce((x, y) => x + (y - m) ** 2, 0) / a.length); };
  const vol = sd(lr), last = c[n - 1], mean = (a, L) => a.slice(-L).reduce((x, y) => x + y, 0) / Math.min(L, a.length);
  const ema = (a, L) => { const k = 2 / (L + 1); let e = a[0]; const out = []; for (const x of a) { e = x * k + e * (1 - k); out.push(e); } return out; };
  const rsi = L => { const g = ema(lr.map(x => Math.max(0, x)), L), d = ema(lr.map(x => Math.max(0, -x)), L); return 100 - 100 / (1 + g[g.length - 1] / (d[d.length - 1] + 1e-12)); };
  const ret = L => Math.log(last / c[n - 1 - L]) / (vol * Math.sqrt(L));
  const stoch = L => { const hh = Math.max(...h.slice(-L)), ll = Math.min(...l.slice(-L)); return (last - ll) / (hh - ll + 1e-12); };
  const tp = cs.map(x => (x[2] + x[3] + x[4]) / 3), tp20 = tp.slice(-20), tpm = mean(tp20, 20);
  const e12 = ema(c, 12), e26 = ema(c, 26), mac = e12.map((x, i) => x - e26[i]), sig = ema(mac, 9);
  const vr = sd(lr.slice(-15)) / (sd(lr.slice(-240)) + 1e-12);
  let streak = 0; for (let i = lr.length - 1; i >= 0; i--) { const sgn_ = Math.sign(lr[i]); if (!sgn_) break; if (!streak || Math.sign(streak) === sgn_) streak += sgn_; else break; }
  const out = {
    Bret5: ret(5), Bret15: ret(15), Bret60: ret(60), Bret240: ret(240),
    Brsi15: rsi(15), Brsi60: rsi(60), Brsi240: rsi(240),
    Bsma20: (last / mean(c, 20) - 1) / vol, Bsma60: (last / mean(c, 60) - 1) / vol, Bsma240: (last / mean(c, 240) - 1) / vol,
    Bema20: (last / ema(c, 20)[n - 1] - 1) / vol, Bema60: (last / ema(c, 60)[n - 1] - 1) / vol,
    Bbb20: (last - mean(c, 20)) / (sd(c.slice(-20)) + 1e-12), Bbb60: (last - mean(c, 60)) / (sd(c.slice(-60)) + 1e-12),
    Bstoch15: stoch(15), Bstoch60: stoch(60), Bstoch240: stoch(240),
    Bcci20: (tp[n - 1] - tpm) / (0.015 * sd(tp20) + 1e-12), Bmacd12_26_9: (mac[n - 1] - sig[n - 1]) / last / vol,
    Bemax15_60: ema(c, 15)[n - 1] / ema(c, 60)[n - 1] - 1, Bemax60_240: ema(c, 60)[n - 1] / ema(c, 240)[n - 1] - 1,
    Bvr15_240: vr, Bvolz60: (mean(v, 60) - mean(v, n)) / (sd(v) + 1e-12), Bstreak: streak,
    Bbrkup60: last >= Math.max(...h.slice(-60)) ? 1 : 0, Bbrkdn60: last <= Math.min(...l.slice(-60)) ? 1 : 0
  };
  for (const [k, cc] of [['Eret15', 'eth'], ['Sret15', 'sol']]) { const T = SC[cc].cs; if (T.length > 250) { const cc_ = T.map(x => x[4]), lr2 = []; for (let i = 1; i < cc_.length; i++) lr2.push(Math.log(cc_[i] / cc_[i - 1])); out[k] = Math.log(cc_[cc_.length - 1] / cc_[cc_.length - 16]) / (sd(lr2) * Math.sqrt(15)); } }
  return out;
}
const READ = k => k.includes('rsi') ? ['oversold: traders expect a bounce', 'overbought: traders expect a pullback'] : k.includes('ret') || k.includes('rel') ? ['sharp drop', 'sharp rise'] : k.includes('stoch') ? ['near the bottom of its range', 'near the top of its range'] :
  k.includes('bb') ? ['below the lower Bollinger band', 'above the upper Bollinger band'] : k.includes('sma') || k.includes('ema') ? ['well below its average', 'well above its average'] : k.includes('macd') || k.includes('emax') ? ['bearish momentum', 'bullish momentum'] :
  k.includes('cci') ? ['oversold (CCI)', 'overbought (CCI)'] : k.includes('vr') ? ['unusually calm', 'volatility spiking'] : k.includes('volz') ? ['very light volume', 'heavy volume'] : k.includes('streak') ? ['long losing streak', 'long winning streak'] : ['low', 'high'];
function viewSignals() {
  const H = '15m';
  if (!SIGSTATS) return head('Signals', 'Loading indicator history…');
  const L = liveIndicators(); if (!L) return head('Signals', 'Loading BTC candles…') + '<div class="chart empty">Building indicators from live candles…</div>';
  const rows = [];
  for (const [k, st] of Object.entries(SIGSTATS)) {
    if (!(k in L) || !st[H]) continue; const v = L[k]; let zone, rec;
    if (st.flag) { zone = v >= 1 ? 'high' : 'mid'; rec = v >= 1 ? st[H].on : null; }
    else { zone = v <= st.p10 ? 'low' : v >= st.p90 ? 'high' : 'mid'; rec = st[H][zone]; }
    rows.push({ k, st, v, zone, rec });
  }
  const ext = rows.filter(r => r.zone !== 'mid' && r.rec);
  /* consensus: average of what happened next after each extreme reading */
  const cons = ext.length ? ext.reduce((a, r) => a + r.rec.y2, 0) / ext.length : 0.5;
  const A = assess('btc-15m'), mkt = A.up != null ? A.best ?? A.up : null;
  const fmt = (k, v) => k.includes('rsi') ? v.toFixed(0) : k.includes('stoch') ? Math.round(100 * v) + '%' : k.includes('brk') ? (v >= 1 ? 'yes' : 'no') : k.includes('streak') ? (v > 0 ? '+' : '') + v : v.toFixed(2);
  const card = r => { const rd = READ(r.k), up = r.rec ? r.rec.y2 : null, cls = up == null ? '' : up >= 0.53 ? 'upc' : up <= 0.47 ? 'dnc' : 'muted';
    const state = r.st.flag ? (r.zone === 'high' ? 'triggered' : 'not triggered') : r.zone === 'mid' ? 'normal' : r.zone === 'low' ? rd[0] : rd[1];
    return `<div class="sgi ${r.zone !== 'mid' ? 'ext' : ''}"><div class="row"><b>${esc(r.st.label)}</b><span class="mono">${fmt(r.k, r.v)}</span></div>
      <div class="row small"><span class="${r.zone === 'mid' ? 'muted' : 'hot'}">${esc(state)}</span>${up != null ? `<span class="${cls}">next 15 min: Up ${Math.round(100 * up)}%</span>` : '<span class="muted">no edge in normal range</span>'}</div>
      ${r.rec && r.zone !== 'mid' ? `<div class="sgbar"><span style="width:${Math.round(100 * up)}%"></span></div><div class="tiny muted">${r.rec.n2.toLocaleString()} cases in year 2 · year 1: ${Math.round(100 * r.rec.y1)}%</div>` : ''}</div>`; };
  rows.sort((a, b) => (b.zone !== 'mid') - (a.zone !== 'mid'));
  return head('Signals', `${rows.length} live BTC indicators · ${ext.length} at extremes right now`) +
  `<section class="panel"><div class="row"><b>Signal consensus · next 15 min</b>${ext.length ? '' : '<span class="muted small">no extremes</span>'}</div>
    <div class="obar" style="margin-top:10px"><span style="width:${Math.round(100 * cons)}%"></span></div>
    <div class="row small" style="margin-top:6px"><b class="upc">Indicators: Up ${Math.round(100 * cons)}%</b>${mkt != null ? `<span class="muted">Polymarket US: Up ${c(mkt)}%</span>` : ''}</div>
    <p class="why">The consensus averages what BTC actually did after readings like these over 2 years. <b>Tested at real Polymarket US prices (Oct–Nov):</b> the market already prices these patterns in. When RSI(60) was extreme, the reversal side cost 44¢ and won 44%, so after fees it lost ≈2¢ a contract. Use this to understand the market, not as a buy signal.</p></section>
  <div class="sgrid">${rows.map(card).join('')}</div>
  <section class="panel"><h2>How this was built</h2><p class="small muted">3,190 indicators across BTC, ETH, SOL and XRP (30 lookback lengths each) plus futures and time features were tested on 2 years of minute data: every one alone at 6 thresholds and millions of 2- and 3-indicator combinations, found on year 1 and checked on year 2. The ones shown here are the classics traders watch. Values are computed live from Coinbase candles, so they can differ slightly from the exchange data used in testing.</p>
    <button data-view="learn">Read everything the data says → Learn</button></section>`;
}


/* ---------------- bankroll view ---------------- */
const SIMSET = { near: ['Near-certain side', 0.94, 'Near-certain side @ 94¢'], mom: ['Momentum', 0.80, 'Momentum @ 80¢'], fade: ['Breakout fade', 0.50, 'Breakout fade @ 50¢'], hyp: ['__hyp', 0.50, 'Made-up 3¢ edge @ 50¢'], fav: ['Side with the favourite', 0.60, 'Favourite, no edge @ 60¢'] };
let SIM = ls.get('desk_sim', { set: 'near', truth: 'est', bets: 300 }), SIMR = null;
function runSim() {
  const [strat, price, label] = SIMSET[SIM.set] || SIMSET.near, fee = pmFee(price), C = price + fee;
  const believed = strat === '__hyp' ? 0.03 - fee : (PRIOR[strat] || 0) - fee;
  const p = SIM.truth === 'none' ? price : price + believed + fee;   /* real win chance */
  const kel = believed > 0 ? believed / (1 - C) : 0, S = SZ(), N = SIM.bets, P = 2000, start = 100;
  const schemes = [
    ['Flat $2 a bet', (b, st) => Math.min(b, 2)],
    ['Quarter Kelly (this app)', b => b * Math.min(kel * 0.25, S.maxPct / 100)],
    ['Half Kelly', b => b * kel * 0.5],
    ['Full Kelly', b => b * kel],
    ['Double Kelly (overbetting)', b => b * Math.min(1, kel * 2)],
    ['Chase losses (martingale)', (b, st) => Math.min(b, (st.m + 2) * C / (1 - C))]
  ];
  const res = schemes.map(([name, fn]) => {
    const ends = new Float64Array(P), mid = new Float64Array(N + 1); let half = 0, ruin = 0; const paths = [];
    for (let k = 0; k < P; k++) {
      let b = start, lowest = start; const st = { m: 0 }; const path = k < 400 ? [b] : null;
      for (let i = 0; i < N; i++) {
        const w = b < 1 ? 0 : fn(b, st); if (w >= 1) { if (Math.random() < p) { b += w * (1 - C) / C; st.m = 0; } else { b -= w; st.m += w; } }
        lowest = Math.min(lowest, b); if (path && (i % 5 === 4 || i === N - 1)) path.push(b);
      }
      ends[k] = b; if (lowest <= start / 2) half++; if (b < 5) ruin++; if (path) paths.push(path);
    }
    const srt = Array.from(ends).sort((a, b) => a - b), q = f => srt[Math.floor(f * (P - 1))];
    const L = paths[0].length, med = []; for (let j = 0; j < L; j++) { const col = paths.map(x => x[j]).sort((a, b) => a - b); med.push(col[Math.floor(col.length / 2)]); }
    return { name, med: q(0.5), p10: q(0.1), p90: q(0.9), up: srt.filter(x => x > start).length / P, half: half / P, ruin: ruin / P, curve: med };
  });
  SIMR = { label, p, price, fee, believed, kel, truth: SIM.truth, N, res };
}
function viewBank() {
  const S = SZ(), B = bankStats(), G = guard(), money_ = x => (x < 0 ? '−$' : '$') + Math.abs(x).toFixed(2);
  const pill = { ok: ['upc', 'Normal sizing'], half: ['hot', 'Stakes halved'], stop: ['dnc', 'Stopped'] }[G.lvl];
  /* live sizing for every tested setup, at today's typical price, plus whatever is live now */
  const live = MARKETS.filter(id => CFG.coins.includes(split(id).coin)).map(assess);
  const rows = [['Near-certain side', 0.94], ['Breakout fade', 0.50], ['Momentum', 0.80]].map(([st, pr]) => { const A = live.find(a => a.act === 'BUY' && a.strat === st); return [st, A ? A.pay : pr, !!A]; });
  const bestNow = live.map(a => bestSetup(a)).filter(x => x && !x.tested)[0]; if (bestNow) rows.push([bestNow.name, bestNow.pay, true]);
  const sizeRows = rows.map(([st, pr, isLive]) => { const z = sizeFor(st, pr), E = z.E;
    return `<tr><td>${esc(st)}${isLive ? ' <span class="hot small">live</span>' : ''}</td><td>${c(pr)}¢</td><td class="${E.e > 0 ? 'upc' : 'dnc'}">${E.e >= 0 ? '+' : '−'}${Math.abs(100 * E.e).toFixed(1)}¢</td><td class="small muted">${E.n ? `${E.n} live (${Math.round(100 * E.w)}%)` : E.tested ? '2-yr test' : 'none'}</td><td>${(100 * E.kelly).toFixed(1)}%</td><td><b>${stakeTxt(st, pr)}</b></td></tr>`; }).join('');
  const logRows = BANK.log.slice().reverse().slice(0, 12).map(x => `<tr><td>${new Date(x.t * 1000).toLocaleString('en-US', { timeZone: 'America/New_York', month: 'numeric', day: 'numeric', hour: 'numeric', minute: '2-digit' })}</td><td class="${x.amt >= 0 ? 'upc' : 'dnc'}">${x.amt >= 0 ? '+' : '−'}$${Math.abs(x.amt).toFixed(2)}</td><td class="small muted">${esc(x.note || '')}</td></tr>`).join('');
  const kfo = [[0.125, 'Eighth Kelly (safest)'], [0.25, 'Quarter Kelly (recommended)'], [0.5, 'Half Kelly (aggressive)']];
  let sim = '';
  if (SIMR) { const R = SIMR, W = 340, H = 150, all = R.res.flatMap(r => r.curve), hi = Math.max(110, ...all), lo = 0, colors = ['#94a3b8', '#34d399', '#7c9cff', '#fbbf24', '#fb923c', '#fb7185'];
    const y = v => H - 8 - (H - 16) * (Math.min(v, hi) - lo) / (hi - lo), L = R.res[0].curve.length, x = j => 4 + (W - 8) * j / (L - 1);
    const lines = R.res.map((r, i) => `<polyline fill="none" stroke="${colors[i]}" stroke-width="${i === 1 ? 3 : 1.6}" points="${r.curve.map((v, j) => `${x(j).toFixed(1)},${y(v).toFixed(1)}`).join(' ')}"/>`).join('');
    sim = `<svg viewBox="0 0 ${W} ${H}" class="simchart"><line x1="4" x2="${W - 4}" y1="${y(100)}" y2="${y(100)}" stroke="rgba(255,255,255,.25)" stroke-dasharray="4 4"/><text x="${W - 6}" y="${y(100) - 4}" text-anchor="end" fill="#94a3b8" font-size="10">start $100</text>${lines}</svg>
    <div class="scroll"><table><tr><th>System</th><th>Typical end</th><th>Bad luck (10%)</th><th>Ended up</th><th>Ever −50%</th><th>Wiped out</th></tr>
    ${R.res.map((r, i) => `<tr><td><i class="sw" style="background:${colors[i]}"></i>${esc(r.name)}</td><td class="${r.med >= 100 ? 'upc' : 'dnc'}">$${r.med.toFixed(0)}</td><td>$${r.p10.toFixed(0)}</td><td>${Math.round(100 * r.up)}%</td><td>${Math.round(100 * r.half)}%</td><td class="${r.ruin > 0.05 ? 'dnc' : ''}">${Math.round(100 * r.ruin)}%</td></tr>`).join('')}</table></div>
    <p class="muted small">${R.N} bets, 2,000 simulated runs each, starting with $100. Real win chance used: ${(100 * R.p).toFixed(1)}% at ${c(R.price)}¢ + ${(100 * R.fee).toFixed(1)}¢ fee. ${R.truth === 'none' ? '<b>No-edge world:</b> the market is right, so every system loses the fee; the question is only how fast and how violently.' : `Edge after fees: ${(100 * R.believed).toFixed(1)}¢ a contract.`}</p>`; }
  return head('Bankroll', 'Size every bet by its edge · stop before tilt') + `
  <section class="panel bankhero"><div class="row"><div><div class="muted small">Bankroll</div><div class="bigbal mono">${money_(B.bal)}</div></div><span class="pillx ${pill[0]}">${pill[1]}</span></div>
    <div class="kv" style="margin-top:10px"><div><span>Today</span><b class="${B.day >= 0 ? 'upc' : 'dnc'}">${B.day >= 0 ? '+' : '−'}$${Math.abs(B.day).toFixed(2)}</b></div><div><span>Daily stop at</span><b>−$${(S.dayStop / 100 * B.dayStart).toFixed(2)}</b></div><div><span>From peak</span><b class="${B.ddPct > 0 ? 'dnc' : ''}">${B.ddPct > 0 ? '−' + B.ddPct.toFixed(1) + '%' : 'at peak'}</b></div><div><span>Loss streak</span><b>${B.streak}</b></div></div>
    <p class="why">${esc(G.why)}</p>
    <div class="row gap wrap logrow"><input id="bk_amt" type="text" inputmode="decimal" placeholder="$ amount of a real bet result"><button id="bk_win" class="primary">I won</button><button id="bk_loss" class="danger">I lost</button></div>
    <p class="muted small">Log each real result (profit if you won, what you paid if you lost). The limits and stakes below update instantly.</p></section>
  <section class="panel"><h2>What to stake right now</h2><div class="scroll"><table><tr><th>Setup</th><th>Price</th><th>Edge / contract</th><th>Based on</th><th>Full Kelly</th><th>Your stake</th></tr>${sizeRows}</table></div>
    <p class="muted small">Edge is after your ${CFG.feeCoef} fee tier. It starts from the 2-year test and shifts toward the 24/7 recorder's real results as they pile up (100 results = half weight). Untested "best setups" get <b>$0</b>: no system can size a bet with no edge.</p></section>
  <section class="panel"><h2>The system</h2><ol class="rules">
    <li><b>Size by edge, not by feeling.</b> Stake = bankroll × Kelly × <select id="sz_kf">${kfo.map(([v, n]) => `<option value="${v}" ${S.kf === v ? 'selected' : ''}>${n}</option>`).join('')}</select> Kelly is the bet size that grows money fastest when the edge is real; a fraction of it protects you when the edge is smaller than measured, which it usually is.</li>
    <li><b>Never more than <input id="sz_max" class="inl" type="text" inputmode="decimal" value="${S.maxPct}">% on one bet</b>, however good it looks.</li>
    <li><b>Daily stop: −<input id="sz_day" class="inl" type="text" inputmode="decimal" value="${S.dayStop}">%.</b> Hit it and the app shows $0 until midnight ET.</li>
    <li><b>Down <input id="sz_dd" class="inl" type="text" inputmode="decimal" value="${S.dd}">% from your peak: stakes halve</b> until you recover. Kelly sizes on what you have now, so losses shrink bets automatically; this adds a second brake.</li>
    <li><b><input id="sz_cool" class="inl" type="text" inputmode="numeric" value="${S.cool}"> losses in a row: 30-minute cool-off.</b> Not math, psychology: this is when people chase.</li>
    <li><b>Never chase losses.</b> Betting bigger to win back what you lost (martingale) wins small most days, then one streak wipes you out. Run it in the simulator below.</li>
    <li><b>No edge, no stake.</b> "Very low" setups are for watching and learning. If you play them anyway, $1.</li></ol>
    <button id="sz_save" class="primary">Save rules</button></section>
  <section class="panel"><h2>Simulator <span class="muted small">which system survives?</span></h2>
    <div class="seg simseg">${Object.entries(SIMSET).map(([k, v]) => `<button data-simset="${k}" class="${SIM.set === k ? 'on' : ''}">${esc(v[2])}</button>`).join('')}</div>
    <div class="seg two"><button data-simtruth="est" class="${SIM.truth === 'est' ? 'on' : ''}">If the edge is real</button><button data-simtruth="none" class="${SIM.truth === 'none' ? 'on' : ''}">If there's no edge</button></div>
    ${sim || '<p class="muted">Running…</p>'}
    <p class="muted small"><b>What it shows:</b> sizing decides how fast a real edge grows and how badly a fake one hurts. It cannot turn a losing bet into a winning one. With a real edge, quarter Kelly grows steadily with small drawdowns; full and double Kelly swing wildly; martingale is fine until one losing streak takes everything.</p></section>
  <section class="panel"><h2>Bet log <span class="muted small">${BANK.log.length} entries</span></h2>${logRows ? `<div class="scroll"><table><tr><th>When</th><th>Result</th><th></th></tr>${logRows}</table></div>` : '<p class="muted">No real bets logged yet.</p>'}
    <div class="row gap wrap"><input id="bk_set" type="text" inputmode="decimal" placeholder="Set balance $ (starts fresh)"><button id="bk_setb">Set balance</button><button id="bk_undo">Undo last</button></div></section>`;
}

/* ---------------- views ---------------- */
/* ---------------- prediction: forecast cone + potential paths ---------------- */
function rng(seed) { let x = seed % 2147483647; if (x <= 0) x += 2147483646; return () => (x = x * 16807 % 2147483647) / 2147483647; }
function gauss(r) { let u = 0, v = 0; while (u === 0) u = r(); v = r(); return Math.sqrt(-2 * Math.log(u)) * Math.cos(2 * Math.PI * v); }
function viewPredict() {
  const k = PCOIN, px = price(k), now = nowS(), S = SC[k], H = PH;
  const seg = `<div class="seg four">${COINS.map(x => `<button data-pcoin="${x}" class="${x === k ? 'on' : ''}"><i class="dot ${x}"></i>${NAME[x]}</button>`).join('')}</div>
    <div class="seg four">${[[15, '15 min'], [60, '1 hour'], [240, '4 hours'], [1440, '24 hours']].map(([m, n]) => `<button data-ph="${m}" class="${m === H ? 'on' : ''}">${n}</button>`).join('')}</div>`;
  if (!px || !P[k]) return head('Predict', 'Where each coin is likely to go') + seg + '<div class="chart empty">Loading prices…</div>';
  /* cumulative variance per future minute from the learned forecast (time-of-day aware) */
  const steps = H <= 60 ? H : H <= 240 ? H / 5 : H / 15, dt = H / steps;
  const base = forecastVar(k, Math.min(H, 60)) / Math.max(1, [...Array(Math.min(H, 60)).keys()].reduce((a, m) => a + season(k, now + 60 * m), 0)) || 1e-7;
  const vStep = []; for (let i = 0; i < steps; i++) { let v = 0; for (let m = 0; m < dt; m++) v += season(k, now + 60 * (i * dt + m)); vStep.push(base * v); }
  const cumV = []; vStep.reduce((a, v, i) => (cumV[i] = a + v), 0);
  /* crowd tilt: Polymarket's hourly market sets the centre at its close */
  let tilt = 0, tiltNote = '';
  const hid = `${k}-1h`, hst = winStart(3600, now), hev = PM[`${hid}-${hst}`], hA = hev && hev.up != null ? assess(hid) : null;
  if (hA && hA.T && hA.T.exact && hA.best != null && hA.left > 120) { const sdH = Math.sqrt(forecastVar(k, hA.left / 60) || 1e-8); const zc = PhiInv(Math.min(0.97, Math.max(0.03, hA.best))) * sdH; tilt = Math.log(hA.T.v / px) + zc; tiltNote = `Polymarket's crowd: <b class="${hA.best >= 0.5 ? 'upc' : 'dnc'}">${c(hA.best)}% Up</b> by ${etTime(hst + 3600)} (target ${money(hA.T.v, px)}).`; }
  const tEnd = hA ? hA.left / 60 : 0, mu = m => tilt * Math.min(1, m / Math.max(tEnd, 1e-9)) * (tEnd > 0 ? 1 : 0);
  /* history */
  const histLen = Math.max(H * 0.6, 15) * 60; let hist = [];
  if (H <= 60) hist = series(k, now - histLen); else for (const x of (H <= 240 ? S.cs : S.c5)) if (x[0] >= now - histLen) hist.push([x[0] + (H <= 240 ? 60 : 300), x[4]]);
  hist = hist.filter(p => p[0] <= now); hist.push([now, px]);
  /* simulated paths, stable for a minute */
  const r = rng(Math.floor(now / 60) * 97 + k.charCodeAt(0)), NP = 6, paths = [];
  for (let n = 0; n < NP; n++) { let lp = 0; const pts = [[now, px]]; for (let i = 0; i < steps; i++) { lp += Math.sqrt(vStep[i]) * gauss(r) * 1.08; pts.push([now + 60 * dt * (i + 1), px * Math.exp(lp + mu(dt * (i + 1)))]); } paths.push(pts); }
  const Z = [[1.96, 'b95'], [1.282, 'b80'], [0.674, 'b50']];
  const band = (z, sgn_) => [[now, px], ...cumV.map((v, i) => [now + 60 * dt * (i + 1), px * Math.exp(mu(dt * (i + 1)) + sgn_ * z * Math.sqrt(v))])];
  const allY = [...hist.map(p => p[1]), ...band(1.96, 1).map(p => p[1]), ...band(1.96, -1).map(p => p[1]), ...paths.flat().map(p => p[1])];
  let lo = Math.min(...allY), hi = Math.max(...allY); const pad = (hi - lo) * 0.06; lo -= pad; hi += pad;
  const W = 360, Hh = 220, t0 = hist[0][0], t1 = now + 60 * H, X = t => W * (t - t0) / (t1 - t0), Y = v => 8 + (Hh - 30) * (1 - (v - lo) / (hi - lo));
  const line = pts => pts.map((p, i) => (i ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1)).join('');
  const area = z => { const u = band(z, 1), d = band(z, -1).reverse(); return line(u) + d.map(p => 'L' + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1)).join('') + 'Z'; };
  const centre = [[now, px], ...cumV.map((v, i) => [now + 60 * dt * (i + 1), px * Math.exp(mu(dt * (i + 1)))])];
  const vEnd = cumV[cumV.length - 1], q = z => px * Math.exp(mu(H) + z * Math.sqrt(vEnd)), endC = px * Math.exp(mu(H));
  const yt = [lo + (hi - lo) * 0.1, (lo + hi) / 2, hi - (hi - lo) * 0.1];
  const svg = `<svg class="chart pred" viewBox="0 0 ${W} ${Hh}" preserveAspectRatio="none">
    ${Z.map(([z, cl]) => `<path d="${area(z)}" class="${cl}"/>`).join('')}
    ${paths.map(p => `<path d="${line(p)}" class="simp" vector-effect="non-scaling-stroke"/>`).join('')}
    <path d="${line(centre)}" class="mid" vector-effect="non-scaling-stroke"/>
    <path d="${line(hist)}" class="histp" vector-effect="non-scaling-stroke"/>
    <line x1="${X(now)}" x2="${X(now)}" y1="0" y2="${Hh - 22}" class="now"/>
    <circle cx="${X(now)}" cy="${Y(px)}" r="4.5" class="nowdot"/>
    ${yt.map(v => `<text x="${W - 4}" y="${Y(v) - 3}" class="yl" text-anchor="end">${money(v, px)}</text>`).join('')}
  </svg><div class="axis"><span>${etTime(t0)}</span><span class="tl">now ${etTime(now)}</span><span>${etTime(t1)}</span></div>`;
  const rows = [15, 60, 240, 1440].map(m => { const v = forecastVar(k, Math.min(m, 60)) / Math.max(1, [...Array(Math.min(m, 60)).keys()].reduce((a, x) => a + season(k, now + 60 * x), 0)) * [...Array(m).keys()].reduce((a, x) => a + season(k, now + 60 * x), 0); const sd = Math.sqrt(v);
    const touch = d => Math.min(1, 2 * (1 - Phi(Math.log(1 + d) / sd)));
    return `<tr><td>${m < 60 ? m + ' min' : m / 60 + ' h'}</td><td class="mono">±${money(px * (Math.exp(0.674 * sd) - 1), px)}</td><td class="mono">±${money(px * (Math.exp(1.282 * sd) - 1), px)}</td><td>${Math.round(100 * touch(0.01))}%</td><td>${Math.round(100 * touch(0.02))}%</td></tr>`; }).join('');
  const preds = HZ.map(([m, n]) => { const pr = predictionFor(k, m, now); if (!pr) return ''; const up = pr.pUp >= 0.5, T = pstr(pr.pUp);
    return `<button class="pcard ${T.cls} ${m === H ? 'on' : ''}" data-ph="${m}"><div class="row"><span class="muted small">In ${n} · ${etTime(pr.at)}</span><span class="small ${T.cls}c">${T.name}</span></div>
      <div class="mono pv">${money(pr.mid, px)}</div><div class="row small"><b class="${up ? 'upc' : 'dnc'}">${up ? '▲ Up' : '▼ Down'} ${c(Math.max(pr.pUp, 1 - pr.pUp))}%</b><span class="muted mono">±${money(pr.hi50 - pr.mid, px)}</span></div></button>`; }).join('');
  const done = PRED.filter(p => p.res && !p.res.miss && p.k === k && !p.custom), recs = HZ.map(([m, n]) => { const a = done.filter(p => p.H === m); if (!a.length) return `<tr><td>${n}</td><td colspan="4" class="muted">no results yet</td></tr>`;
    const r_ = f => Math.round(100 * a.filter(f).length / a.length) + '%'; return `<tr><td>${n}</td><td>${a.length}</td><td>${r_(p => p.res.dir)}</td><td>${r_(p => p.res.in50)}</td><td>${r_(p => p.res.in80)}</td></tr>`; }).join('');
  const open = PRED.filter(p => !p.res && p.k === k && !p.custom).length;
  /* custom question */
  const MINS = [5, 10, 15, 30, 45, 60, 90, 120, 180, 240, 360, 480, 720, 1440], lab = m => m < 60 ? m + ' min' : (m / 60) + (m === 60 ? ' hour' : ' hours');
  const am = MINS.includes(+ASK.min) ? +ASK.min : 60, ap = predictionFor(k, am, now), lvl = parseFloat(String(ASK.level).replace(/[$,\s]/g, ''));
  let ans = '';
  if (ap) { const mu = Math.log(ap.mid / px), d = lvl > 0 ? Math.log(lvl / px) : null, pAbove = d != null ? 1 - Phi((d - mu) / ap.sd) : null, pTouch = d != null ? Math.min(1, 2 * (1 - Phi(Math.abs(d) / ap.sd))) : null;
    ans = `<div class="ans"><div class="row base"><span class="muted small">${NAME[k]} at ${etTime(ap.at)}</span>${pbadge(ap.pUp)}</div><div class="mono pv2">${money(ap.mid, px)}</div>
      <div class="small">Half the time between <span class="mono">${money(ap.lo50, px)} – ${money(ap.hi50, px)}</span> · 8 in 10 between <span class="mono">${money(ap.lo80, px)} – ${money(ap.hi80, px)}</span></div>
      ${pAbove != null ? `<div class="kv" style="margin-top:10px"><div><span>Above ${money(lvl, px)} at ${etTime(ap.at)}</span><b class="${pAbove >= 0.5 ? 'upc' : 'dnc'}">${Math.round(100 * pAbove)}%</b></div><div><span>Below it</span><b>${100 - Math.round(100 * pAbove)}%</b></div><div><span>Touches ${money(lvl, px)} before then</span><b>${Math.round(100 * pTouch)}%</b></div><div><span>Distance now</span><b class="mono">${sgn(lvl - px, px)} (${(100 * (lvl / px - 1)).toFixed(2)}%)</b></div></div>` : '<p class="muted small">Add a price to get the chance of being above it, below it, or touching it.</p>'}
      <div class="row gap wrap" style="margin-top:10px"><button id="asksave" class="primary">Save this prediction</button><span class="muted small">It's scored automatically at ${etTime(ap.at)}.</span></div></div>`;
    window.__askP = Object.assign({}, ap, { pAbove, level: lvl > 0 ? lvl : null }); }
  const mine = PRED.filter(p => p.custom && p.k === k).slice(-8).reverse();
  const askPanel = `<section class="panel"><h2>Ask your own prediction</h2><div class="two-col"><label class="set">When<select id="ask_min">${MINS.map(m => `<option value="${m}" ${m === am ? 'selected' : ''}>In ${lab(m)} (${etTime(now + 60 * m)})</option>`).join('')}</select></label>
    <label class="set">Price level (optional)<input id="ask_lvl" type="text" inputmode="decimal" placeholder="e.g. ${money(Math.round(px * 1.005), px).replace('$', '')}" value="${esc(ASK.level)}"></label></div>${ans}
    ${mine.length ? `<h2 style="margin-top:16px">Your saved predictions</h2><div class="scroll"><table><tr><th>For</th><th>Predicted</th><th>Level</th><th>Result</th></tr>${mine.map(p => `<tr><td>${etTime(p.at)}</td><td class="mono">${money(p.mid, p.px)}</td><td>${p.level ? `${p.pAbove >= 0.5 ? 'above' : 'below'} ${money(p.level, p.px)} (${Math.round(100 * Math.max(p.pAbove, 1 - p.pAbove))}%)` : '—'}</td><td>${p.res ? (p.res.miss ? '—' : `<span class="mono">${money(p.res.actual, p.px)}</span> ${p.level ? (p.res.lvl ? '<b class="upc">✓</b>' : '<b class="dnc">✗</b>') : (p.res.in80 ? '<b class="upc">in range</b>' : '<b class="dnc">outside</b>')}`) : nowS() < p.at ? 'waiting' : 'scoring…'}</td></tr>`).join('')}</table></div>` : ''}</section>`;
  return head('Predict', `${FULL[k]} · committed predictions, scored automatically`) + seg + `<div class="preds">${preds}</div>` + askPanel + `
  <section class="panel"><h2>Track record <span class="muted small">${open} waiting to be scored</span></h2><div class="scroll"><table><tr><th>Horizon</th><th>Scored</th><th>Direction</th><th>In 50%</th><th>In 80%</th></tr>${recs}</table></div>
    <p class="muted small">A well-calibrated forecast lands in its 50% range about half the time and its 80% range about 8 in 10. Direction near 50% is expected: that part is a coin flip. Predictions are logged while the app is open.</p></section>` +
  `<section class="panel"><div class="row base"><span class="bigpx mono ${tick(k)}">${money(px)}</span><span class="small muted">BRTI index</span></div>
    ${svg}
    <div class="legend pl"><span><i class="sw b50"></i>50% range</span><span><i class="sw b80"></i>80%</span><span><i class="sw b95"></i>95%</span><span><i class="sw simp"></i>possible paths</span><span><i class="sw mid"></i>centre</span></div></section>
  <section class="panel"><div class="kv">
    <div><span>Most likely at ${etTime(t1)}</span><b class="mono">${money(endC, px)}</b></div>
    <div><span>Half the time between</span><b class="mono">${money(q(-0.674), px)} – ${money(q(0.674), px)}</b></div>
    <div><span>8 in 10 times between</span><b class="mono">${money(q(-1.282), px)} – ${money(q(1.282), px)}</b></div>
    <div><span>Chance it ends higher</span><b>${Math.round(100 * Phi(mu(H) / Math.sqrt(vEnd)))}%</b></div></div>
    ${tiltNote ? `<p class="small">${tiltNote}</p>` : ''}
    <p class="why">How to read this: the shaded cone is the accurate part. It comes from the volatility forecast learned on two years of data, aware of time of day and weekends, and checked on a year it had never seen. The centre line is nearly flat on purpose: direction minute to minute was a coin flip in every test, so the honest forecast is "about here, give or take the cone". Paths are random examples of how it could move, not predictions.</p></section>
  <section class="panel"><h2>Expected ranges</h2><div class="scroll"><table><tr><th>In</th><th>Half the time</th><th>8 in 10</th><th>Hits ±1%</th><th>±2%</th></tr>${rows}</table></div>
    <p class="muted small">"Half the time" and "8 in 10": how far from today's price it ends up. "Hits": the chance it trades at least that far away, either way, at some point before then.</p></section>`;
}

function scanCard(A) {
  const T = A.act === 'BUY' ? (TIER[A.conf] || TIER.Low) : null, u = A.up != null ? c(A.best ?? A.up) : null;
  return `<button class="card ${T ? 'sigc ' + T.cls : ''}" data-open="${A.id}">
    <div class="row"><span class="tag"><i class="dot ${A.coin}"></i>${NAME[A.coin]}<em>${A.kind}</em></span><span class="rt mono">${mm(A.left)}${ring(A.left, A.sp, 22)}</span></div>
    <div class="row base"><span class="px mono ${tick(A.coin)}">${A.px ? money(A.px) : '—'}</span>${A.T ? `<span class="mono small ${A.dist >= 0 ? 'upc' : 'dnc'}">${sgn(A.dist, A.px)}</span>` : ''}</div>
    ${spark(A)}
    <div class="minibar"><span style="width:${u ?? 50}%"></span></div>
    <div class="row small probs"><span class="upc">Up ${u != null ? u + '%' : '—'}</span><span class="dnc">${u != null ? 'Down ' + (100 - u) + '%' : ''}</span></div>
    ${callBlock(A, false)}</button>`;
}
function viewScan() {
  const ids = MARKETS.filter(id => CFG.coins.includes(split(id).coin)), As = ids.map(assess), buys = As.filter(a => a.act === 'BUY');
  const order = { Medium: 0, Low: 1 }; buys.sort((a, b) => (order[a.conf] ?? 2) - (order[b.conf] ?? 2));
  const hero = buys.length ? `<section class="hero">${buys.map(A => { const T = TIER[A.conf] || TIER.Low; return `<button class="herocard ${T.cls}" data-open="${A.id}">
      <div class="row"><span class="tag"><i class="dot ${A.coin}"></i>${NAME[A.coin]}<em>${KNAME[A.kind]}</em></span>${tierBadge(A.conf)}</div>
      <div class="row base"><span class="sig-word ${A.side === 'Up' ? 'up' : 'dn'}">BUY ${A.side.toUpperCase()}</span><span class="rt mono">${mm(A.left)}${ring(A.left, A.sp, 30)}</span></div>
      <div class="row small"><span>Pay up to <b class="mono">${c(A.pay)}¢</b> · ${A.hold ? 'hold to the end' : `sell at ${c(A.tp)}¢`} · stake <b>${stakeTxt(A.strat, A.pay)}</b></span></div>
      <div class="small muted">${esc(A.strat)}</div></button>`; }).join('')}</section>` : '';
  const legend = `<div class="legend"><span><span class="tier t-hi">${meter('Medium')}Medium</span> tested setup</span><span><span class="tier t-lo">${meter('Low')}Low</span> small edge</span><span><span class="tier">${meter(null)}None</span> no trade</span></div>`;
  return head('Scanner', buys.length ? `<b class="hot">${buys.length} live signal${buys.length > 1 ? 's' : ''}</b> · ${As.length} markets` : `Watching ${As.length} markets · no tested setup live`, true) + hero + legend +
  `<div class="grid">${As.map(scanCard).join('')}</div>`;
}
function viewMarket() {
  const A = assess(SEL), S = SC[A.coin], M = A.mom;
  const picker = `<div class="seg">${MARKETS.filter(id => CFG.coins.includes(split(id).coin)).map(id => `<button data-sel="${id}" class="${id === SEL ? 'on' : ''}">${NAME[split(id).coin]}<em>${split(id).kind}</em></button>`).join('')}</div>`;
  return head(`<i class="dot big ${A.coin}"></i>${FULL[A.coin]} <span class="muted">${KNAME[A.kind]}</span>`, `${etTime(A.st)}–${etTime(A.st + A.sp)} ET · settles on the BRTI average of the last 60 s`) + picker +
  `<section class="panel">
    <div class="row base"><span class="bigpx mono ${tick(A.coin)}">${A.px ? money(A.px) : '—'}</span><span class="clock mono">${ring(A.left, A.sp, 40)}<span>${mm(A.left)}<small> left</small></span></span></div>
    <div class="row small">${A.T ? `<span class="${A.dist >= 0 ? 'upc' : 'dnc'} mono">${sgn(A.dist, A.px)} vs target</span>` : '<span class="muted">target pending</span>'}</div>
    ${A.range ? `<div class="small muted">Likely close <span class="mono">${money(A.range[0], A.px)} – ${money(A.range[1], A.px)}</span></div>` : ''}
    ${chart(A)}
    ${A.lockSecs ? `<div class="lock">Final minute: settles on the <b>average of the last 60 s</b>. ${A.lockSecs}s locked in at ${money(A.lockAvg, A.px)} · estimated settle ${money(A.settleEst, A.px)}</div>` : ''}
    ${oddsBar(A)}
    ${M ? `<div class="chips"><span class="chip ${M.d1 < 0 ? 'd' : 'u'}">1m ${sgn(M.d1, A.px)}</span><span class="chip ${M.d3 < 0 ? 'd' : 'u'}">3m ${sgn(M.d3, A.px)}</span>${M.fast1 || M.fast3 ? '<span class="chip d">falling hard</span>' : M.up1 || M.up3 ? '<span class="chip u">rising hard</span>' : ''}<span class="chip">flow ${Math.round(S.flow * 100)}% buys</span></div>` : ''}
  </section>
  <section class="panel callp ${A.act === 'BUY' ? (TIER[A.conf] || TIER.Low).cls : ''}">${callBlock(A, true)}${A.act !== 'BUY' ? bestSetupHTML(A, true) : ''}</section>
  ${(() => { const pr = predictionFor(A.coin, Math.max(1, Math.round(A.left / 60))); if (!pr) return ''; const b = A.best ?? A.up ?? 0.5, conf = Math.abs(b - 0.5) >= 0.08 ? 'Low' : 'Very low';
    return `<section class="panel predmini ${pstr(b).cls}"><div class="row"><b>Prediction for the close · ${etTime(A.st + A.sp)}</b>${pbadge(b)}</div><div class="row base" style="margin-top:6px"><span class="mono big2">${money(pr.mid, A.px)}</span><b class="${b >= 0.5 ? 'upc' : 'dnc'}">${b >= 0.5 ? '▲ Up' : '▼ Down'} ${c(Math.max(b, 1 - b))}%</b></div><div class="small muted">Half the time it closes between <span class="mono">${money(pr.lo50, A.px)} – ${money(pr.hi50, A.px)}</span>; 8 in 10 between <span class="mono">${money(pr.lo80, A.px)} – ${money(pr.hi80, A.px)}</span>.</div></section>`; })()}
  ${playbookHTML(A)}
  <button class="primary wide" data-plan-open="${A.id}">Open the full trade plan for this market →</button>
  <section class="panel tbox"><label for="tgt">${A.T && A.T.exact ? `Target <b class="mono">${money(A.T.v, A.px)}</b> · ${esc(A.T.src)}` : '<b class="hot">Type the Target from your app</b> for exact odds'}</label>
    <div class="row gap"><input id="tgt" type="text" inputmode="decimal" placeholder="${A.px ? (A.px * 0.999).toFixed(dp(A.px)) : 'Target'}"><button id="tgtset" class="primary">Set</button></div></section>
  <details class="panel facts" ${ls.get('desk_facts', false) ? 'open' : ''}><summary>Details</summary><dl>
    <dt>Market</dt><dd>${A.up != null ? `Up ${c(A.up)}¢ · Down ${100 - c(A.up)}¢` : '—'}</dd>
    <dt>My model</dt><dd>${A.mine != null && A.T && A.T.exact ? `Up ${c(A.mine)}%` : '—'}</dd>
    <dt>Best estimate</dt><dd>${A.best != null ? `Up ${c(A.best)}% (${Math.round(BLEND[A.kind] * 100)}% model, ${100 - Math.round(BLEND[A.kind] * 100)}% market)` : '—'}</dd>
    <dt>Expected move</dt><dd>±${A.px ? money(A.px * A.sd, A.px) : '—'} by the close (1 in 3 chance of more)</dd>
    <dt>Price feed</dt><dd>${clLive(A.coin) ? 'BRTI index, live (what Polymarket US settles on)' : 'Coinbase (index not loading)'}</dd>
    <dt>Order book</dt><dd>${A.upDepth || A.dnDepth ? `Up ask ${A.upAsk != null ? c(A.upAsk) + '¢' : '—'} (${Math.round(A.upDepth || 0).toLocaleString()} shares) · Down ask ${A.dnAsk != null ? c(A.dnAsk) + '¢' : '—'} (${Math.round(A.dnDepth || 0).toLocaleString()})` : '—'}</dd>
    <dt>Your fee</dt><dd>${(100 * pmFee(0.5)).toFixed(2)}¢ per contract at 50¢ (coefficient ${CFG.feeCoef})</dd>
    <dt>Funding</dt><dd>${S.fund == null ? '—' : (S.fund * 100).toFixed(4) + '%'}</dd></dl>
</details>`;
}
const feeK = p => 0.07 * p * (1 - p);
let ARBJS = null;
fetch('arb-bookmarklet.js', { cache: 'no-store' }).then(r => r.text()).then(t => { ARBJS = 'javascript:' + encodeURIComponent(t.replace(/\/\*[\s\S]*?\*\//g, '').split('\n').map(l => l.trim()).join('\n')); }).catch(() => {});
function viewArb() {
  const coin = ARB.coin, id = coin + '-15m', st = winStart(900), left = st + 900 - nowS(), ev = PM[`${id}-${st}`] || {};
  const live = ev.buyAt && nowS() - ev.buyAt < 20;
  const num = v => { const x = parseFloat(String(v).replace(/[^0-9.]/g, '')); return isFinite(x) ? (x > 1 ? x / 100 : x) : null; };
  const ku = num(ARB.ku), kd = num(ARB.kd), pu = num(ARB.pu) ?? (live ? ev.upBuy : null), pd = num(ARB.pd) ?? (live ? ev.dnBuy : null);
  const combos = [];
  if (ku != null && pd != null) combos.push({ name: `Kalshi <b class="upc">UP</b> at ${c(ku)}¢ + Polymarket <b class="dnc">DOWN</b> at ${c(pd)}¢`, cost: ku + feeK(ku) + pd + pmFee(pd), k: ku, p: pd });
  if (kd != null && pu != null) combos.push({ name: `Kalshi <b class="dnc">DOWN</b> at ${c(kd)}¢ + Polymarket <b class="upc">UP</b> at ${c(pu)}¢`, cost: kd + feeK(kd) + pu + pmFee(pu), k: kd, p: pu });
  combos.sort((a, b) => a.cost - b.cost);
  const best = combos[0], budget = Math.max(1, +ARB.budget || 100);
  let verdict = '<div class="call wait big">Enter the Kalshi prices</div><p class="why">Type the two Kalshi prices from your Kalshi app (Yes = Up, No = Down) for the same window.</p>';
  if (best) { const prof = 1 - best.cost, pairs = Math.floor(budget / best.cost);
    verdict = prof >= 0.02 ? `<div class="call up big">ARB: +${(100 * prof).toFixed(1)}¢</div><div class="kv"><div><span>Do this</span><b>${best.name}</b></div><div><span>Cost per pair (with fees)</span><b>${(100 * best.cost).toFixed(1)}¢</b></div><div><span>With $${budget}</span><b>${pairs} of each · profit ≈ $${(pairs * prof).toFixed(2)}</b></div><div><span>Return</span><b>${(100 * prof / best.cost).toFixed(1)}% in ≤ 15 min</b></div></div><p class="why">Buy the <b>same number of contracts</b> on both. One side pays $1 at the close whatever BTC does. Buy the Kalshi side first (its quote is firm), then Polymarket within seconds.</p>`
      : prof > 0 ? `<div class="call wait big">Too thin: +${(100 * prof).toFixed(1)}¢</div><p class="why">Under 2¢ a pair leaves little room if a price moves while you buy the second side. Wait for a bigger gap.</p>`
      : `<div class="call wait big">No arb: costs ${(100 * best.cost).toFixed(1)}¢</div><p class="why">The pair costs more than the $1 it pays. Real gaps opened about 3–5 times a day at app fees; check again in a minute.</p>`; }
  const inp = (key, label, ph) => `<label class="set">${label}<input id="arb_${key}" data-arb="${key}" type="text" inputmode="decimal" placeholder="${ph}" value="${esc(ARB[key])}"></label>`;
  return head('Arb', `Kalshi vs Polymarket · ${NAME[coin]} 15-min · ${etTime(st)}–${etTime(st + 900)} · <span class="mono">${mm(left)}</span> left`) + arbLogHTML() +
  `<div class="seg two">${['btc', 'eth'].map(x => `<button data-arbcoin="${x}" class="${x === coin ? 'on' : ''}">${NAME[x]}${x === 'eth' ? '<em>untested</em>' : ''}</button>`).join('')}</div>
  <section class="panel"><h2>Polymarket US now <span class="muted small">(live order book)</span></h2>
    <div class="stats"><div><span class="mono upc">${live && ev.upBuy != null ? c(ev.upBuy) + '¢' : '—'}</span>Up · ${Math.round(ev.upDepth || 0).toLocaleString()} for sale</div><div><span class="mono dnc">${live && ev.dnBuy != null ? c(ev.dnBuy) + '¢' : '—'}</span>Down · ${Math.round(ev.dnDepth || 0).toLocaleString()} for sale</div></div>
    <p class="muted small">Prices to buy right now. Fees use your tier from Settings: ${(100 * pmFee(0.5)).toFixed(2)}¢ a contract at 50¢ (Kalshi ${(100 * feeK(0.5)).toFixed(2)}¢).</p></section>
  <section class="panel"><h2>Your prices</h2><div class="two-col">${inp('ku', 'Kalshi Yes / Up (¢)', 'e.g. 52')}${inp('kd', 'Kalshi No / Down (¢)', 'e.g. 49')}${inp('pu', 'Polymarket Up (¢, optional)', live && ev.upBuy ? c(ev.upBuy) : '')}${inp('pd', 'Polymarket Down (¢, optional)', live && ev.dnBuy ? c(ev.dnBuy) : '')}</div>
    ${inp('budget', 'Budget ($)', '100')}<button id="arbclear">Clear prices</button></section>
  <section class="panel">${verdict}</section>
  <section class="panel"><h2>Automatic on kalshi.com</h2><p class="small">Kalshi only shares live prices with kalshi.com, so the automatic checker is a bookmark you tap on kalshi.com. It reads both platforms every 3 seconds and tells you when there's an arb.</p>
    <ol class="facts small"><li>Tap <b>Copy arb bookmark</b>.</li><li>In Safari, bookmark any page, then Bookmarks → Edit → tap it, name it <b>Arb</b> and paste the copied text as its address.</li><li>Open kalshi.com, tap the book icon → <b>Arb</b>. Tap it again to close.</li></ol>
    <div class="row gap wrap"><button id="arbbm" class="primary">Copy arb bookmark</button>${ARBJS ? `<a class="ext" href="${esc(ARBJS)}" onclick="return false">or drag this to your bookmarks bar (desktop)</a>` : ''}</div></section>
  <section class="panel"><h2>The evidence (Polymarket US, Oct–Nov 2026)</h2><ul class="facts">
    <li><b>Same winner every time:</b> both settle on CF Benchmarks' BRTI averaged over the final 60 seconds. Over 5,601 BTC 15-minute windows, Kalshi and Polymarket US agreed <b>100%</b>. One side of a pair always pays $1.</li>
    <li><b>Prices are usually close:</b> typically within 0.9¢ of each other, so gaps are rarer than on polymarket.com.</li>
    <li><b>At app fees (0.11):</b> pair under 99¢ about <b>5 a day, +4.5¢</b> each; under 98¢ about <b>3 a day, +6.3¢</b>; under 96¢ about 1.6 a day, +10.5¢. No losing windows.</li>
    <li><b>At API-bot fees (≈0.021):</b> under 99¢ about <b>12 a day, +3.3¢</b>; under 98¢ about 6 a day, +5.2¢.</li>
    <li>Prices were 1-minute snapshots, so real gaps may close faster than shown; buy Kalshi first, then Polymarket US within seconds, same number of contracts.</li></ul></section>`;
}
const FACTS = {
  btc: { ac: '−0.003 to −0.010', vcorr: '0.95', lead: 'BTC moves with ETH (0.79), SOL (0.74) and XRP (0.63) in the same minute; no coin leads another by a minute.' },
  eth: { ac: '−0.013 to +0.008', vcorr: '0.94', lead: 'ETH moves with BTC in the same minute (0.79); BTC does not lead it by a minute.' },
  sol: { ac: '−0.025 to −0.003', vcorr: '0.92', lead: 'SOL moves with BTC in the same minute (0.74); BTC does not lead it by a minute.' },
  xrp: { ac: '−0.018 to +0.011', vcorr: '0.85', lead: 'XRP moves with BTC in the same minute (0.63); BTC leads it very slightly (0.02), too little to trade.' }
};
function viewLearn() {
  const k = KCOIN, prm = P[k], f = FACTS[k]; if (!prm) return head('Knowledge') + '<p class="muted">Model parameters did not load.</p>';
  const now = nowS(), e = etParts(now), cur = Math.sqrt(season(k, now)), hod = prm.hod.map(Math.sqrt), mx = Math.max(...hod);
  const px = price(k), v15 = forecastVar(k, 15), v60 = forecastVar(k, 60);
  const order = hod.map((v, h) => [v, h]).sort((a, b) => b[0] - a[0]), busiest = order.slice(0, 3).map(x => x[1]), calm = order.slice(-3).map(x => x[1]);
  const hl = h => `${(h % 12) || 12}${h < 12 ? 'am' : 'pm'}`;
  const seg = `<div class="seg four">${COINS.map(x => `<button data-kcoin="${x}" class="${x === k ? 'on' : ''}">${NAME[x]}</button>`).join('')}</div>`;
  const bars = hod.map((v, h) => `<div class="hb ${h === e.h ? 'now' : ''}" title="${hl(h)}: ${v.toFixed(2)}x"><span style="height:${Math.round(100 * v / mx)}%"></span><em>${h % 6 === 0 ? hl(h) : ''}</em></div>`).join('');
  return head('Knowledge', `What 2 years of minute-by-minute data says about ${FULL[k]}`) + seg +
  `<section class="panel"><h2>Right now</h2>
    <div class="stats"><div><span class="mono">${cur.toFixed(2)}×</span>normal volatility for this hour</div>
    <div><span class="mono">${px && v15 ? '±' + money(px * Math.sqrt(v15), px) : '—'}</span>typical move, next 15 min</div>
    <div><span class="mono">${px && v60 ? '±' + money(px * Math.sqrt(v60), px) : '—'}</span>typical move, next hour</div>
    <div><span class="mono">${e.wd >= 5 ? 'Weekend' : 'Weekday'}</span>${e.wd >= 5 ? `weekends move ${Math.round(100 * (1 - Math.sqrt(prm.weekend / prm.weekday)))}% less` : `weekdays move ${Math.round(100 * (Math.sqrt(prm.weekday / prm.weekend) - 1))}% more than weekends`}</div></div>
    <p class="muted small">"Typical move": about 2 in 3 closes land inside it. Forecast learned on one year and checked on a year it had never seen.</p></section>
  <section class="panel"><h2>When ${NAME[k]} moves</h2><p class="muted small">Volatility by hour, New York time. Today's hour is highlighted.</p><div class="hours">${bars}</div>
    <p class="small">Busiest: <b>${busiest.map(hl).join(', ')}</b> (US market open, data releases). Calmest: <b>${calm.map(hl).join(', ')}</b>. The pattern repeated from one year to the next (correlation ${f.vcorr}).</p></section>
  <section class="panel"><h2>What the evidence says</h2><ol class="facts">
    <li><b>Direction is a coin flip minute to minute.</b> The link between one move and the next is ${f.ac} from 1 to 60 minutes ahead, effectively zero. Charts alone can't call the next move.</li>
    <li><b>The size of moves is very predictable.</b> Time of day, weekday vs weekend and recent activity forecast how far ${NAME[k]} will move. The learned forecast cut errors by 18–46%.</li>
    <li><b>Small pullbacks inside a window.</b> After a 3-minute move inside a 15-minute or 1-hour window, price gives a little back, the same on all four coins. Too small to trade on its own.</li>
    <li><b>Big spikes don't reliably continue or reverse.</b> After moves 4–6× normal, follow-through flipped between the two years (continued only 39–48% of the time).</li>
    <li><b>Round numbers aren't magnets.</b> BTC reached a round $1,000 level within 15 minutes 44.2% of the time, vs 43.2% for a random level.</li>
    <li><b>Hour-of-day and weekday direction is noise.</b> Hourly drifts matched across the two years only 54% of the time.</li>
    <li><b>Coins move together.</b> ${f.lead}</li>
    <li><b>Polymarket's price is the best single forecast.</b> It beat my model on its own; the best mix is ${Math.round(BLEND['15m'] * 100)}% model / ${100 - Math.round(BLEND['15m'] * 100)}% market on 15-minute markets and ${Math.round(BLEND['1h'] * 100)}% / ${100 - Math.round(BLEND['1h'] * 100)}% on hourly ones.</li>
    <li><b>Betting against the market lost money.</b> Buying when my odds beat the price by 3–12¢ lost 0.6–5.6¢ a contract on 15-minute markets after the 20-second delay and real fills. Bigger gaps lost more.</li>
    <li><b>Settlement is a 60-second average.</b> Polymarket US and Kalshi both settle on CF Benchmarks' BRTI averaged over the last 60 seconds (this app shows that index live). On polymarket.com (Chainlink) the same rule holds, and the market already prices it: last-minute bets lost 4–10¢ even acting in 2 seconds.</li>
    <li><b>Fees matter more than most edges.</b> Polymarket US charges 0.11 × price × (1 − price) per contract on the app (2.75¢ at 50¢); Kalshi 0.07 (1.75¢). Small directional edges of 1–2¢ disappear after that.</li>
    <li><b>Polymarket whales don't know more.</b> Trades are small (median $5). Following or fading big or one-sided flow lost 1–3.5¢ a contract.</li>
    <li><b>Futures data adds almost nothing.</b> Open interest, long/short ratios, taker volume, funding and basis together called the next 15 minutes right 52% of the time. (A 75% result turned out to be a timestamp error in Binance's files, caught and fixed.)</li>
    <li><b>Kalshi and Polymarket US disagree on price, never on outcome.</b> Same index, same winner in 100% of 5,601 windows. A few times a day their prices drift far enough apart that buying opposite sides profits after fees. See the Arb tab.</li>
    <li><b>Millions of indicator combinations, checked.</b> 3,190 indicators (RSI, MACD, Bollinger, averages, breakouts, volume, taker flow, volatility, candles, other coins, futures, time) and 2.7 million combinations per horizon. Extreme readings really do partly reverse over the next 15–60 minutes (e.g. RSI(60) in its bottom 10% → up 57% next 15 min, both years), but at real Polymarket US prices the top 300 combinations all lost money after app fees (average −3.6¢, best −0.1¢): the market already prices the reversal. All 3,190 in one model: right 52.2% of the time on 15-min direction.</li>
    <li><b>What has made money</b> (BTC, small edges): the near-certain side on hourly markets (+0.5–1.9¢), buying Down after a hard drop on 15-minute markets (+2¢), and the early breakout fade on hourly markets (+4.7¢, still confirming).</li></ol></section>`;
}
function viewResults() {
  const done = BOOK.filter(b => b.res);
  const sum = arr => { const n = arr.length, w = arr.filter(b => b.res === 'win').length, cents = arr.reduce((s, b) => s + b.pnlC, 0), dollars = arr.reduce((s, b) => s + b.pnlC * b.stake / b.price, 0); return { n, wr: n ? w / n : 0, avg: n ? cents / n : 0, dollars }; };
  const pm = (x, f = 1) => (x >= 0 ? '+' : '−') + Math.abs(x * f).toFixed(f === 100 ? 1 : 2);
  const tested = done.filter(b => !b.best), weak = done.filter(b => b.best), T_ = sum(tested), W_ = sum(weak);
  const cp = CLOSEP.filter(x => x.res), cpN = cp.length, cpAcc = cpN ? cp.filter(x => x.res.correct).length / cpN : 0, brier = cpN ? cp.reduce((s, x) => s + x.res.brier, 0) / cpN : 0, mBrier = cpN ? cp.reduce((s, x) => s + x.res.mktBrier, 0) / cpN : 0;
  const hp = PRED.filter(p => p.res && !p.res.miss), hpIn80 = hp.length ? hp.filter(p => p.res.in80).length / hp.length : 0;
  const curveOf = arr => { const pts = arr.slice().sort((a, b) => a.end - b.end); if (pts.length < 2) return '<div class="chart empty">The equity curve appears after two settled calls.</div>';
    let acc = 0; const ys = [0, ...pts.map(b => (acc += b.pnlC * b.stake / b.price))], W = 360, H = 150, lo = Math.min(0, ...ys), hi = Math.max(0, ...ys), sp_ = hi - lo || 1;
    const X = i => 6 + (W - 12) * i / (ys.length - 1), Y = v => 8 + (H - 16) * (1 - (v - lo) / sp_), d = ys.map((v, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(v).toFixed(1)).join(''), col = acc >= 0 ? '#34d399' : '#fb7185';
    return `<svg class="chart" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none"><defs><linearGradient id="eq" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${col}" stop-opacity=".3"/><stop offset="1" stop-color="${col}" stop-opacity="0"/></linearGradient></defs><line x1="0" x2="${W}" y1="${Y(0)}" y2="${Y(0)}" class="tgt"/><path d="${d}L${X(ys.length - 1)} ${Y(lo)}L${X(0)} ${Y(lo)}Z" fill="url(#eq)"/><path d="${d}" fill="none" stroke="${col}" stroke-width="2.2" vector-effect="non-scaling-stroke"/></svg>`; };
  const card = (title, big, sub, cls = '') => `<div><span class="mono ${cls}">${big}</span><b class="small">${title}</b><br>${sub}</div>`;
  const tierRows = ['Medium', 'Low', 'Very low'].map(t => { const a = done.filter(b => (b.conf || 'Low') === t), s_ = sum(a); return a.length ? `<tr><td>${tierBadge(t)}</td><td>${s_.n}</td><td>${Math.round(100 * s_.wr)}%</td><td class="${s_.avg >= 0 ? 'upc' : 'dnc'}">${pm(s_.avg, 100)}¢</td><td class="${s_.dollars >= 0 ? 'upc' : 'dnc'}">${pm(s_.dollars)}</td></tr>` : `<tr><td>${tierBadge(t)}</td><td colspan="4" class="muted">no settled calls yet</td></tr>`; }).join('');
  const by = {}; for (const b of done) (by[b.strat] = by[b.strat] || []).push(b);
  const setupRows = Object.entries(by).map(([k, v]) => { const s_ = sum(v); return `<tr><td>${esc(k)}</td><td>${s_.n}</td><td>${Math.round(100 * s_.wr)}%</td><td class="${s_.avg >= 0 ? 'upc' : 'dnc'}">${pm(s_.avg, 100)}¢</td><td class="${s_.dollars >= 0 ? 'upc' : 'dnc'}">${pm(s_.dollars)}</td></tr>`; }).join('');
  const buckets = [[0.5, 0.6], [0.6, 0.7], [0.7, 0.8], [0.8, 0.9], [0.9, 1.01]].map(([lo, hi]) => { const a = cp.filter(x => { const q = Math.max(x.pUp, 1 - x.pUp); return q >= lo && q < hi; }); if (!a.length) return ''; const pred = a.reduce((s, x) => s + Math.max(x.pUp, 1 - x.pUp), 0) / a.length, hit = a.filter(x => x.res.correct).length / a.length;
    return `<tr><td>${Math.round(100 * lo)}–${Math.min(100, Math.round(100 * hi))}%</td><td>${a.length}</td><td>${Math.round(100 * pred)}%</td><td class="${Math.abs(hit - pred) < 0.08 ? 'upc' : ''}">${Math.round(100 * hit)}%</td></tr>`; }).join('');
  const hzRows = HZ.map(([m, n]) => { const a = hp.filter(p => p.H === m && !p.custom); if (!a.length) return `<tr><td>${n}</td><td colspan="4" class="muted">no results yet</td></tr>`; const r_ = f => Math.round(100 * a.filter(f).length / a.length) + '%'; return `<tr><td>${n}</td><td>${a.length}</td><td>${r_(p => p.res.dir)}</td><td>${r_(p => p.res.in50)}</td><td>${r_(p => p.res.in80)}</td></tr>`; }).join('');
  const cust = hp.filter(p => p.custom), custLvl = cust.filter(p => p.level), custAcc = custLvl.length ? custLvl.filter(p => p.res.lvl).length / custLvl.length : null;
  const recent = BOOK.slice().reverse().slice(0, 120).map(b => `<tr><td>${new Date(b.t * 1000).toLocaleString('en-US', { timeZone: ET, month: 'numeric', day: 'numeric', hour: 'numeric', minute: '2-digit' })}</td><td>${NAME[split(b.id).coin]} ${split(b.id).kind}</td><td>${b.side} · ${esc(b.strat)}</td><td>${tierBadge(b.conf || 'Low')}</td><td>${c(b.price)}¢</td><td>${b.res ? `<span class="${b.res === 'win' ? 'upc' : 'dnc'}">${b.res === 'win' ? 'Won' : 'Lost'} ${pm(b.pnlC, 100)}¢</span>` : nowS() < b.end ? 'Live' : 'Settling…'}</td></tr>`).join('');
  const cloud = (() => {
    if (!CLOUD) return '<section class="panel"><h2>Cloud log</h2><p class="muted small">Loading…</p></section>';
    if (CLOUD.missing) return '<section class="panel"><h2>Cloud log <span class="muted small">24/7 on GitHub</span></h2><p class="muted small">The GitHub logger hasn\'t published its first results yet. It runs every 5 minutes; check back shortly.</p></section>';
    const C = CLOUD, cs = k => C.calls[k] || { n: 0, w: 0, cents: 0, dollars: 0 }, row = (lab, a) => a.n ? `<tr><td>${lab}</td><td>${a.n}</td><td>${Math.round(100 * a.w / a.n)}%</td><td class="${a.cents >= 0 ? 'upc' : 'dnc'}">${pm(a.cents / a.n, 100)}¢</td><td class="${a.dollars >= 0 ? 'upc' : 'dnc'}">${pm(a.dollars)}</td></tr>` : `<tr><td>${lab}</td><td colspan="4" class="muted">none settled yet</td></tr>`;
    const setups = Object.keys(C.calls).filter(k => k.startsWith('setup:')).map(k => row(esc(k.slice(6)), cs(k))).join('');
    const cl = C.close, days = Object.entries(C.daily || {}).sort();
    let acc = 0, accW = 0; const eq = days.map(([d, v]) => [d, (acc += v.tested), (accW += v.weak)]);
    const eqSvg = eq.length > 1 ? (() => { const W = 360, H = 120, ys = eq.flatMap(e => [e[1], e[2], 0]), lo = Math.min(...ys), hi = Math.max(...ys), sp_ = hi - lo || 1, X = i => 6 + (W - 12) * i / (eq.length - 1), Y = v => 6 + (H - 12) * (1 - (v - lo) / sp_);
      const path = k => eq.map((e, i) => (i ? 'L' : 'M') + X(i).toFixed(1) + ' ' + Y(e[k]).toFixed(1)).join('');
      return `<svg class="chart" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none"><line x1="0" x2="${W}" y1="${Y(0)}" y2="${Y(0)}" class="tgt"/><path d="${path(1)}" fill="none" stroke="#22d3ee" stroke-width="2" vector-effect="non-scaling-stroke"/><path d="${path(2)}" fill="none" stroke="#a78bfa" stroke-width="2" vector-effect="non-scaling-stroke" stroke-dasharray="4 3"/></svg><div class="legend pl"><span><i class="sw2 tp" style="border-color:#22d3ee"></i>tested calls</span><span><i class="sw2 rng"></i>very-low ideas</span></div>`; })() : '';
    const bk = ['50-60', '60-70', '70-80', '80-90', '90-100'].map(b => { const B = cl.buckets[b]; return B ? `<tr><td>${b}%</td><td>${B.n}</td><td>${Math.round(100 * B.pred / B.n)}%</td><td>${Math.round(100 * B.hit / B.n)}%</td></tr>` : ''; }).join('');
    const pr = HZ.map(([m, n]) => { const q = C.preds[m]; return q && q.n ? `<tr><td>${n}</td><td>${q.n}</td><td>${Math.round(100 * q.dir / q.n)}%</td><td>${Math.round(100 * q.in50 / q.n)}%</td><td>${Math.round(100 * q.in80 / q.n)}%</td></tr>` : `<tr><td>${n}</td><td colspan="4" class="muted">none scored yet</td></tr>`; }).join('');
    const ago = C.last ? Math.round((nowS() - C.last) / 60) : null;
    return `<section class="panel cloud"><div class="row"><h2 style="margin:0">Cloud log <span class="muted small">24/7 on GitHub</span></h2><span class="live ${ago != null && ago < 20 ? 'on' : ''}"><i></i>${ago == null ? '—' : ago < 2 ? 'JUST NOW' : ago + ' MIN AGO'}</span></div>
      <p class="muted small">Recorded every 5 minutes since ${new Date(C.since * 1000).toLocaleDateString('en-US', { timeZone: ET, month: 'short', day: 'numeric' })}, even with your phone off. $${C.stake} paper stake per call, fee ${C.fee}.</p>
      <div class="scroll"><table><tr><th>Calls</th><th>Settled</th><th>Won</th><th>Per contract</th><th>$</th></tr>${row(tierBadge('Medium'), cs('conf:Medium'))}${row(tierBadge('Low'), cs('conf:Low'))}${row(tierBadge('Very low'), cs('conf:Very low'))}${setups}</table></div>
      ${eqSvg}
      <h2 style="margin-top:14px">Close predictions</h2><div class="kv"><div><span>Scored</span><b>${cl.n}</b></div><div><span>Called the winner</span><b>${cl.n ? Math.round(100 * cl.correct / cl.n) + '%' : '—'}</b></div><div><span>Brier (mine / market)</span><b>${cl.n ? (cl.brier / cl.n).toFixed(3) + ' / ' + (cl.mbrier / cl.n).toFixed(3) : '—'}</b></div><div><span>Coin flip</span><b>0.250</b></div></div>
      ${bk ? `<div class="scroll" style="margin-top:8px"><table><tr><th>Confidence</th><th>Calls</th><th>Predicted</th><th>Right</th></tr>${bk}</table></div>` : ''}
      <h2 style="margin-top:14px">Price predictions</h2><div class="scroll"><table><tr><th>Horizon</th><th>Scored</th><th>Direction</th><th>In 50%</th><th>In 80%</th></tr>${pr}</table></div></section>`;
  })();
  return head('Track record', 'Every call and prediction, recorded and scored against Polymarket US results') + cloud + '<h2 class="sectit">On this device</h2>' +
  `<div class="stats tr4">
    ${card('Tested calls', T_.n ? pm(T_.avg, 100) + '¢' : '—', `${T_.n} settled · ${T_.n ? Math.round(100 * T_.wr) + '% won' : 'none yet'}`, T_.avg >= 0 ? 'upc' : 'dnc')}
    ${card('Very-low ideas', W_.n ? pm(W_.avg, 100) + '¢' : '—', `${W_.n} settled · ${W_.n ? Math.round(100 * W_.wr) + '% won' : 'none yet'}`, W_.avg >= 0 ? 'upc' : 'dnc')}
    ${card('Close predictions', cpN ? Math.round(100 * cpAcc) + '%' : '—', `${cpN} scored · right side`)}
    ${card('Price ranges', hp.length ? Math.round(100 * hpIn80) + '%' : '—', `${hp.length} scored · inside 80% range (aim: 80%)`)}
  </div>
  <section class="panel"><h2>Equity curve <span class="muted small">tested calls, at your stakes</span></h2>${curveOf(tested)}${weak.length > 1 ? `<h2 style="margin-top:14px">Very-low ideas <span class="muted small">same stakes, for comparison</span></h2>${curveOf(weak)}` : ''}</section>
  <section class="panel"><h2>Trade calls by confidence</h2><div class="scroll"><table><tr><th>Confidence</th><th>Calls</th><th>Won</th><th>Per contract</th><th>$</th></tr>${tierRows}</table></div>
    <p class="muted small">If the labels mean anything, Medium should beat Low, and Low should beat Very low. "Per contract" is after your fee.</p></section>
  ${setupRows ? `<section class="panel"><h2>By setup</h2><div class="scroll"><table><tr><th>Setup</th><th>Calls</th><th>Won</th><th>Per contract</th><th>$</th></tr>${setupRows}</table></div></section>` : ''}
  <section class="panel"><h2>Close predictions <span class="muted small">made halfway through each window</span></h2>
    <div class="kv"><div><span>Scored</span><b>${cpN}</b></div><div><span>Called the winner</span><b>${cpN ? Math.round(100 * cpAcc) + '%' : '—'}</b></div><div><span>Score (Brier, lower is better)</span><b>${cpN ? brier.toFixed(3) : '—'}</b></div><div><span>Market alone / coin flip</span><b>${cpN ? mBrier.toFixed(3) : '—'} / 0.250</b></div></div>
    ${buckets ? `<div class="scroll" style="margin-top:10px"><table><tr><th>Confidence</th><th>Calls</th><th>Predicted</th><th>Actually right</th></tr>${buckets}</table></div>` : ''}
    <p class="muted small">Well calibrated means "70%" calls are right about 70% of the time. Beating 0.250 means better than a coin flip; matching the market's score is the realistic goal.</p></section>
  <section class="panel"><h2>Price predictions <span class="muted small">all coins</span></h2><div class="scroll"><table><tr><th>Horizon</th><th>Scored</th><th>Direction</th><th>In 50%</th><th>In 80%</th></tr>${hzRows}</table></div>
    <p class="muted small">Your own questions: ${cust.length} scored${custAcc != null ? ` · above/below calls right ${Math.round(100 * custAcc)}%` : ''}.</p></section>
  <section class="panel"><h2>All calls</h2>${BOOK.length ? `<div class="scroll"><table><tr><th>When</th><th>Market</th><th>Call</th><th>Confidence</th><th>Paid</th><th>Result</th></tr>${recent}</table></div>` : '<p class="muted">No calls yet. Keep the app open and it records every call and prediction.</p>'}</section>
  <section class="panel"><h2>Backup</h2><p class="muted small">Everything is saved on this device. Export a backup now and then so a cleared browser or a new phone doesn't lose your history.</p>
    <div class="row gap wrap"><button id="bk_export" class="primary">Export backup</button><button id="bk_import">Import backup</button><button id="exportcsv">Copy calls as CSV</button><button id="clearbook" class="danger">Clear all</button></div>
    <textarea id="bk_text" placeholder="Paste a backup here, then tap Import backup" rows="3"></textarea></section>`;
}
function viewSettings() {
  return head('Settings') + `<section class="panel">
  <p class="small muted">Bankroll and bet sizing live in the <button class="linkb" data-view="bank">Bankroll tab</button>.</p>
  <label class="set">Your Polymarket US fee tier<select id="s_fee">${[[0.11, 'App · under $10k/mo (0.11)'], [0.10, 'App · $10k–50k (0.10)'], [0.09, 'App · $50k–250k (0.09)'], [0.0695, 'App · $250k+ or new account (0.0695)'], [0.02085, 'API bot with rebate (≈0.021)']].map(([v, n]) => `<option value="${v}" ${Math.abs(CFG.feeCoef - v) < 1e-6 ? 'selected' : ''}>${n}</option>`).join('')}</select></label>
  <fieldset class="set"><legend>Coins to scan</legend>${COINS.map(k => `<label class="chk"><input type="checkbox" data-coin="${k}" ${CFG.coins.includes(k) ? 'checked' : ''}> ${NAME[k]}</label>`).join('')}</fieldset>
  <label class="chk"><input id="s_sound" type="checkbox" ${CFG.sound ? 'checked' : ''}> Beep when a new trade call appears</label>
  <div class="row gap wrap"><button id="s_save" class="primary">Save</button><button id="s_notif">Turn on notifications</button></div>
  <p class="muted small">Notifications work after Share → Add to Home Screen, while the app is open or in the background.</p></section>
  <section class="panel"><h2>Phone alerts, even with the app closed</h2>
  <p class="small">The 24/7 recorder checks every minute and pushes each new tested call (BTC Near-certain side, Breakout fade, Momentum) and every Kalshi–Polymarket arb of 2¢+ to your phone through the free <b>ntfy</b> app.</p>
  <ol class="rules small"><li>Install <b>ntfy</b> from the App Store, tap <b>+</b>, and subscribe to your private topic name (long and random, like a password).</li>
  <li>On GitHub: the <b>desk</b> repo → Settings → Secrets and variables → Actions → <b>New repository secret</b>. Name <span class="mono">NTFY_TOPIC</span>, value = your topic.</li>
  <li>Type the topic below and tap <b>Send test</b> to check your phone buzzes.</li></ol>
  <div class="row gap wrap"><input id="nt_topic" type="text" autocapitalize="off" autocomplete="off" spellcheck="false" placeholder="your topic name" value="${esc(CFG.ntfy || '')}" style="flex:1;min-width:160px"><button id="nt_test">Send test</button></div>
  <p class="muted small">The topic stays on this device and in your GitHub secret only. Anyone who knows it can read or send alerts, so keep it random. Momentum calls can last under a minute, so a phone alert may arrive after the price has moved: always check the live price first.</p></section>
  <section class="panel"><h2>The setups</h2><ul class="facts">
  <li><b>Near-certain side</b> (BTC 1h, Medium): a side at 90–98¢ with 15–29 min left. Hold.</li>
  <li><b>Breakout fade</b> (BTC 1h, Medium): BTC above its 60-min high in the first 20 minutes. Buy Down, sell +3¢.</li>
  <li><b>Momentum</b> (BTC 15m, Low): BTC fell hard in 1–3 minutes. Buy Down, hold.</li></ul>
  <p class="muted small">Everything else shows odds and ranges only, because betting against the market price lost money in strict tests.</p></section>
  <section class="panel"><h2>Kalshi bot</h2><p class="muted">Kalshi can't be traded from a website: it only accepts kalshi.com and needs your private API key, which must never be on a public site. A Kalshi bot runs on a computer and can post its results here.</p></section>
  <p class="muted small center">Not financial advice. Bet only what you can afford to lose.</p>`;
}
function render() {
  for (const coin of COINS) { const px = price(coin), S = SC[coin]; if (px && (!S.samp.length || nowS() - S.samp[S.samp.length - 1][0] >= 1)) { S.samp.push([nowS(), px]); if (S.samp.length > 4000) S.samp = S.samp.slice(-3000); } }
  for (const id of MARKETS) { if (!CFG.coins.includes(split(id).coin)) continue; const A = assess(id); if (A.act === 'BUY' && !DEMO && record(A)) notify(A);
    if (!DEMO && A.T && A.T.exact && A.up != null && A.px) {
      if (A.act !== 'BUY' && A.left <= A.sp - 60 && A.left > 90) { const B = bestSetup(A); if (B && !B.tested) recordBest(A, B); }
      if (A.left <= A.sp / 2 && A.left > 30) recordClose(A);
    } }
  if (DEMO && !flash) { const A = assess('btc-1h'); if (A.act === 'BUY') flash = { text: 'BTC 1h · BUY UP ≤ 94¢', sub: 'Near-certain side · Medium confidence (demo)', tier: 't-hi', side: 'Up', until: nowS() + 30, id: 'btc-1h' }; }
  try { logPredictions(); } catch (e) {}
  if (VIEW === 'settings' && shown === 'settings') return;
  if (VIEW === 'bank' && !SIMR) runSim();
  if (VIEW === 'bank' && shown === 'bank' && document.activeElement && /INPUT|SELECT/.test(document.activeElement.tagName)) return;
  const active = document.activeElement, keep = active && active.tagName === 'INPUT' && active.id ? { id: active.id, v: active.value, s: active.selectionStart } : null;
  shown = VIEW;
  const body = { scan: viewScan, market: viewMarket, plan: viewPlan, predict: viewPredict, signals: viewSignals, arb: viewArb, learn: viewLearn, results: viewResults, settings: viewSettings, bank: viewBank }[VIEW]();
  const fl = flash && nowS() < flash.until ? `<button class="toast ${flash.tier}" data-open="${flash.id}"><span class="ti ${flash.side === 'Up' ? 'up' : 'dn'}">${flash.side === 'Up' ? '▲' : '▼'}</span><span><b>${esc(flash.text)}</b><small>${esc(flash.sub)}</small></span><em>View</em></button>` : '';
  const y = window.scrollY; app.innerHTML = `<main>${fl}${body}</main>` + nav(); window.scrollTo(0, y);
  if (keep) { const el = document.getElementById(keep.id); if (el) { el.value = keep.v; el.focus(); try { el.setSelectionRange(keep.s, keep.s); } catch (e) {} } }
  wire();
}
function go(v) { unlockAudio(); VIEW = v; ls.set('desk_view', v); shown = null; window.scrollTo(0, 0); render(); }
function wire() {
  app.querySelectorAll('[data-view]').forEach(b => b.onclick = () => go(b.dataset.view));
  app.querySelectorAll('[data-open]').forEach(b => b.onclick = () => { SEL = b.dataset.open; ls.set('desk_sel', SEL); go('market'); });
  app.querySelectorAll('[data-tick]').forEach(b => b.onclick = () => { SEL = b.dataset.tick + '-15m'; ls.set('desk_sel', SEL); go('market'); });
  app.querySelectorAll('[data-sel]').forEach(b => b.onclick = () => { SEL = b.dataset.sel; ls.set('desk_sel', SEL); render(); });
  app.querySelectorAll('[data-arb]').forEach(el => el.oninput = () => { ARB[el.dataset.arb] = el.value; ls.set('desk_arb', ARB); });
  app.querySelectorAll('[data-arb]').forEach(el => el.onchange = () => { ARB[el.dataset.arb] = el.value; ls.set('desk_arb', ARB); render(); });
  app.querySelectorAll('[data-arbcoin]').forEach(b => b.onclick = () => { ARB.coin = b.dataset.arbcoin; ARB.ku = ARB.kd = ARB.pu = ARB.pd = ''; ls.set('desk_arb', ARB); render(); });
  const abm = document.getElementById('arbbm'); if (abm) abm.onclick = () => { if (!ARBJS) { abm.textContent = 'Still loading, try again'; return; }
    (navigator.clipboard ? navigator.clipboard.writeText(ARBJS) : Promise.reject()).then(() => { abm.textContent = 'Copied ✓ now paste it as a bookmark address'; }, () => prompt('Copy this and paste it as a bookmark address:', ARBJS)); };
  const ac = document.getElementById('arbclear'); if (ac) ac.onclick = () => { ARB.ku = ARB.kd = ARB.pu = ARB.pd = ''; ls.set('desk_arb', ARB); render(); };
  app.querySelectorAll('[data-pcoin]').forEach(b => b.onclick = () => { PCOIN = b.dataset.pcoin; ls.set('desk_pcoin', PCOIN); render(); });
  app.querySelectorAll('[data-ph]').forEach(b => b.onclick = () => { PH = +b.dataset.ph; ls.set('desk_ph', PH); render(); });
  const am_ = document.getElementById('ask_min'); if (am_) am_.onchange = () => { ASK.min = +am_.value; ls.set('desk_ask', ASK); am_.blur(); render(); };
  const al_ = document.getElementById('ask_lvl'); if (al_) { al_.oninput = () => { ASK.level = al_.value; ls.set('desk_ask', ASK); }; al_.onchange = () => { ASK.level = al_.value; ls.set('desk_ask', ASK); render(); }; }
  const as_ = document.getElementById('asksave'); if (as_) as_.onclick = () => { const q = window.__askP; if (!q) return; PRED.push(Object.assign({}, q, { key: 'custom-' + Date.now(), custom: true, res: null })); ls.set('desk_pred', PRED); as_.textContent = 'Saved ✓'; setTimeout(render, 600); };
  app.querySelectorAll('[data-plan-open]').forEach(b => b.onclick = () => { PLAN.sel = b.dataset.planOpen; ls.set('desk_plan', PLAN); go('plan'); });
  app.querySelectorAll('[data-plsel]').forEach(b => b.onclick = () => { PLAN.sel = b.dataset.plsel; PLAN.entry = PLAN.tp = PLAN.sl = ''; ls.set('desk_plan', PLAN); render(); });
  app.querySelectorAll('[data-plmode]').forEach(b => b.onclick = () => { PLAN.mode = b.dataset.plmode; ls.set('desk_plan', PLAN); render(); });
  app.querySelectorAll('[data-plside]').forEach(b => b.onclick = () => { PLAN.side = b.dataset.plside; PLAN.entry = PLAN.tp = PLAN.sl = ''; ls.set('desk_plan', PLAN); render(); });
  app.querySelectorAll('[data-pl]').forEach(el => { el.oninput = () => { PLAN[el.dataset.pl] = el.value; ls.set('desk_plan', PLAN); }; el.onchange = () => { PLAN[el.dataset.pl] = el.value; ls.set('desk_plan', PLAN); render(); }; });
  app.querySelectorAll('[data-kcoin]').forEach(b => b.onclick = () => { KCOIN = b.dataset.kcoin; ls.set('desk_kcoin', KCOIN); render(); });
  const set = document.getElementById('tgtset'), inp = document.getElementById('tgt');
  if (set) { const goT = () => { const v = parseFloat(String(inp.value).replace(/[$,\s]/g, '')); if (!(v > 0)) { inp.classList.add('bad'); return; } setManualTarget(SEL, v); inp.value = ''; inp.blur(); render(); };
    set.onclick = goT; inp.onkeydown = e => { if (e.key === 'Enter') goT(); }; }
  const det = app.querySelector('details.facts'); if (det) det.ontoggle = () => ls.set('desk_facts', det.open);
  const ex = document.getElementById('exportcsv'); if (ex) ex.onclick = () => { const csv = ['time,market,side,setup,confidence,price,stake,result,pnl_cents'].concat(BOOK.map(b => [new Date(b.t * 1000).toISOString(), b.id, b.side, b.strat, b.conf || '', b.price, b.stake, b.res || '', b.pnlC == null ? '' : (b.pnlC * 100).toFixed(1)].join(','))).join('\n');
    (navigator.clipboard ? navigator.clipboard.writeText(csv) : Promise.reject()).then(() => { ex.textContent = 'Copied ✓'; }, () => prompt('Copy:', csv)); };
  const cl = document.getElementById('clearbook'); if (cl) cl.onclick = () => { if (confirm('Clear ALL recorded calls and predictions? Export a backup first if you want to keep them.')) { BOOK = []; saveBook(); CLOSEP = []; ls.set('desk_closep', CLOSEP); PRED = []; ls.set('desk_pred', PRED); render(); } };
  const be = document.getElementById('bk_export'); if (be) be.onclick = () => { const data = JSON.stringify({ app: 'updown-desk', v: 1, at: new Date().toISOString(), book: BOOK, closep: CLOSEP, pred: PRED });
    try { const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([data], { type: 'application/json' })); a.download = `desk-backup-${new Date().toISOString().slice(0, 10)}.json`; document.body.appendChild(a); a.click(); a.remove(); be.textContent = 'Saved ✓'; }
    catch (e) { (navigator.clipboard ? navigator.clipboard.writeText(data) : Promise.reject()).then(() => { be.textContent = 'Copied ✓'; }, () => prompt('Copy your backup:', data)); } };
  const bi = document.getElementById('bk_import'); if (bi) bi.onclick = () => { const t = document.getElementById('bk_text').value.trim(); if (!t) { bi.textContent = 'Paste a backup first'; return; }
    try { const d = JSON.parse(t); const merge = (cur, add) => { const k = new Set(cur.map(x => x.key)); return cur.concat((add || []).filter(x => !k.has(x.key))); };
      BOOK = merge(BOOK, d.book); saveBook(); CLOSEP = merge(CLOSEP, d.closep); ls.set('desk_closep', CLOSEP); PRED = merge(PRED, d.pred); ls.set('desk_pred', PRED); bi.textContent = 'Imported ✓'; setTimeout(render, 500); } catch (e) { bi.textContent = 'That backup could not be read'; } };
  const bnum = id => { const el = document.getElementById(id); const v = el ? parseFloat(String(el.value).replace(/[$,\s]/g, '')) : NaN; return isFinite(v) ? v : NaN; };
  const addLog = sign => () => { const v = bnum('bk_amt'); if (!(v > 0)) { const el = document.getElementById('bk_amt'); el && el.classList.add('bad'); return; } BANK.log.push({ t: Math.round(Date.now() / 1000), amt: sign * v, note: sign > 0 ? 'win' : 'loss' }); saveBank(); shown = null; render(); };
  const bw = document.getElementById('bk_win'); if (bw) bw.onclick = addLog(1);
  const bl = document.getElementById('bk_loss'); if (bl) bl.onclick = addLog(-1);
  const bs = document.getElementById('bk_setb'); if (bs) bs.onclick = () => { const v = bnum('bk_set'); if (!(v >= 0)) return; if (BANK.log.length && !confirm('Start fresh from $' + v + '? Your bet log is cleared (export a backup first if you want it).')) return; BANK = { base: v, t: Math.round(Date.now() / 1000), log: [] }; saveBank(); SIMR = null; shown = null; render(); };
  const bu = document.getElementById('bk_undo'); if (bu) bu.onclick = () => { if (BANK.log.length) { BANK.log.pop(); saveBank(); shown = null; render(); } };
  const zs = document.getElementById('sz_save'); if (zs) zs.onclick = () => { const cur = SZ(), pick = (id, d, lo, hi) => { const v = bnum(id); return v >= lo && v <= hi ? v : d; };
    CFG.sz = { kf: +document.getElementById('sz_kf').value || 0.25, maxPct: pick('sz_max', cur.maxPct, 0.5, 25), dayStop: pick('sz_day', cur.dayStop, 1, 100), dd: pick('sz_dd', cur.dd, 5, 90), cool: Math.round(pick('sz_cool', cur.cool, 1, 20)) };
    saveCfg(); SIMR = null; zs.textContent = 'Saved ✓'; document.activeElement && document.activeElement.blur(); setTimeout(() => { shown = null; render(); }, 500); };
  app.querySelectorAll('[data-simset]').forEach(b => b.onclick = () => { SIM.set = b.dataset.simset; ls.set('desk_sim', SIM); SIMR = null; render(); });
  app.querySelectorAll('[data-simtruth]').forEach(b => b.onclick = () => { SIM.truth = b.dataset.simtruth; ls.set('desk_sim', SIM); SIMR = null; render(); });
  const sv = document.getElementById('s_save'); if (sv) sv.onclick = () => {
    const num = (id, d) => { const v = parseFloat(document.getElementById(id).value); return isFinite(v) && v >= 0 ? v : d; };
    CFG.feeCoef = +document.getElementById('s_fee').value || 0.11;
    CFG.sound = document.getElementById('s_sound').checked; CFG.coins = COINS.filter(k => app.querySelector(`[data-coin="${k}"]`).checked); if (!CFG.coins.length) CFG.coins = ['btc'];
    saveCfg(); unlockAudio(); beep(); sv.textContent = 'Saved ✓'; shown = null; setTimeout(render, 700); };
  const nt = document.getElementById('nt_test'); if (nt) nt.onclick = async () => { const tp = document.getElementById('nt_topic').value.trim(); if (!/^[A-Za-z0-9_-]{8,64}$/.test(tp)) { nt.textContent = 'Use 8–64 letters, numbers, - or _'; return; }
    CFG.ntfy = tp; saveCfg(); nt.textContent = 'Sending…';
    try { const r = await fetch('https://ntfy.sh/' + tp, { method: 'POST', body: 'Test from Up/Down Desk. Real alerts look like: BTC 1h · BUY UP up to 94c', headers: { Title: 'Up/Down Desk alerts are working', Tags: 'white_check_mark' } }); nt.textContent = r.ok ? 'Sent ✓ check your phone' : 'ntfy said ' + r.status; } catch (e) { nt.textContent = 'Could not reach ntfy'; } };
  const nb = document.getElementById('s_notif'); if (nb) nb.onclick = async () => { unlockAudio();
    try { if (!('Notification' in window)) { nb.textContent = 'Add to Home Screen first'; return; } const p = await Notification.requestPermission(); nb.textContent = p === 'granted' ? 'Notifications on ✓' : 'Not allowed'; } catch (e) { nb.textContent = 'Not supported here'; } };
}

/* ---------------- loops ---------------- */
setInterval(fetchIndex, 2000);
async function fastLoop() { await Promise.all(CFG.coins.map(fetchCoinFast)); await Promise.all(MARKETS.filter(id => CFG.coins.includes(split(id).coin)).map(id => fetchMarket(id).catch(() => {}))); }
async function slowLoop() { await Promise.all(CFG.coins.map(fetchCoinSlow)); fetchFunding(); settle(); fetchCloud(); fetchArbLog(); try { scorePredictions(); } catch (e) {} }
if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
fetchIndex();
app.innerHTML = `<main>${head('Up/Down Desk', 'Connecting to live prices…')}<div class="grid">${MARKETS.map(() => '<div class="card skel"></div>').join('')}</div></main>` + nav(); wire();
Promise.all([slowLoop(), fastLoop()]).then(render);
setInterval(render, 1000); setInterval(fastLoop, 5000); setInterval(slowLoop, 30000);
document.addEventListener('visibilitychange', () => { if (!document.hidden) fastLoop().then(render); });
})();
