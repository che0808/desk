/* Up/Down Desk — live read of Polymarket crypto up/down markets.
   Views: Scanner (all markets), Market (one market, chart + call), Results (paper-trades every call, settles them), Settings.
   Not financial advice. "Low" calls are untested math. */
(() => {
'use strict';
/* ---------------- config ---------------- */
const COINS = ['btc', 'eth', 'sol', 'xrp'];
const KINDS = { '15m': 900, '1h': 3600 };
const MARKETS = COINS.flatMap(c => Object.keys(KINDS).map(k => c + '-' + k));
const ET = 'America/New_York', FEE = 0.003;
const ls = { get: (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
             set: (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
const CFG = Object.assign({ bankroll: 100, lowPct: 2, medPct: 5, extraEdge: 0, sound: true, coins: COINS.slice() }, ls.get('desk_cfg', {}));
const saveCfg = () => ls.set('desk_cfg', CFG);
let VIEW = ls.get('desk_view', 'scan'), SEL = ls.get('desk_sel', 'btc-15m');
if (!MARKETS.includes(SEL)) SEL = 'btc-15m';

/* ---------------- helpers ---------------- */
const nowS = () => Date.now() / 1000;
const j = async (u, o) => { const r = await fetch(u, Object.assign({ cache: 'no-store' }, o || {})); if (!r.ok) throw new Error(r.status); return r.json(); };
const c = x => Math.round(x * 100);
const dp = v => v >= 1000 ? 0 : v >= 10 ? 2 : 4;
const money = (n, ref) => '$' + Math.abs(n).toLocaleString(undefined, { minimumFractionDigits: dp(ref ?? Math.abs(n)), maximumFractionDigits: dp(ref ?? Math.abs(n)) });
const sgn = (n, ref) => (n >= 0 ? '+' : '−') + money(n, ref);
const mm = s => { s = Math.max(0, Math.floor(s)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
const etTime = t => new Date(t * 1000).toLocaleTimeString('en-US', { timeZone: ET, hour: 'numeric', minute: '2-digit' });
const esc = s => String(s).replace(/[&<>"']/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
const Phi = z => { const t = 1 / (1 + 0.2316419 * Math.abs(z)), d = 0.3989423 * Math.exp(-z * z / 2), p = d * t * (0.3193815 + t * (-0.3565638 + t * (1.781478 + t * (-1.821256 + t * 1.330274)))); return z > 0 ? 1 - p : p; };
const PhiInv = p => { let lo = -8, hi = 8; for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2; if (Phi(m) < p) lo = m; else hi = m; } return (lo + hi) / 2; };
const split = id => { const [coin, kind] = id.split('-'); return { coin, kind, sp: KINDS[kind] }; };
const winStart = (sp, t = nowS()) => Math.floor(t / sp) * sp;
const NAME = { btc: 'BTC', eth: 'ETH', sol: 'SOL', xrp: 'XRP' }, KNAME = { '15m': '15-min', '1h': '1-hour' };

/* ---------------- state ---------------- */
const newCoin = () => ({ cb: null, cbAt: 0, cs: [], trades: [], flow: 0.5, fund: null, v1: null, samp: [], cl: { px: null, at: 0, hist: [] } });
const SC = Object.fromEntries(COINS.map(k => [k, newCoin()]));
const PM = {};      // `${id}-${st}` -> {slug, cid, up, at, age}
const TGT = {};     // `${id}-${st}` -> {v, exact, src, tried}

/* ---------------- Chainlink live feed (the price Polymarket settles on) ---------------- */
let ws = null;
function clStart() {
  try {
    ws = new WebSocket('wss://ws-live-data.polymarket.com');
    ws.onopen = () => ws.send(JSON.stringify({ action: 'subscribe', subscriptions: COINS.map(k => ({ topic: 'crypto_prices_chainlink', type: '*', filters: JSON.stringify({ symbol: k + '/usd' }) })) }));
    ws.onmessage = m => {
      let o; try { o = JSON.parse(m.data); } catch (e) { return; }
      const p = o && o.payload; if (!p) return;
      const sym = String(p.symbol || '').toLowerCase().split('/')[0]; const S = SC[sym]; if (!S) return; const L = S.cl;
      for (const q of (Array.isArray(p.data) ? p.data : [p])) {
        const v = +(q.value ?? q.price), t0 = +(q.timestamp ?? o.timestamp); if (!(v > 0 && t0 > 0)) continue;
        const t = t0 > 1e12 ? t0 / 1000 : t0; L.hist.push([t, v]); if (t >= L.at) { L.at = t; L.px = v; }
        for (const kind in KINDS) { const sp = KINDS[kind], st = winStart(sp, t); const k = `${sym}-${kind}-${st}`;
          if (t - st <= 2 && !(TGT[k] && TGT[k].exact)) { TGT[k] = { v, exact: true, src: 'live feed at start' }; ls.set('desk_tgt_' + k, TGT[k]); } }
      }
      if (L.hist.length > 4000) L.hist = L.hist.slice(-3000);
    };
    ws.onclose = () => setTimeout(clStart, 3000);
  } catch (e) {}
}
setInterval(() => { try { ws && ws.readyState === 1 && ws.send('PING'); } catch (e) {} }, 5000);
const clLive = coin => { const L = SC[coin].cl; return L.px && nowS() - L.at < 15; };
const price = coin => clLive(coin) ? SC[coin].cl.px : SC[coin].cb;

/* ---------------- fetchers ---------------- */
async function fetchCoinFast(coin) {
  const S = SC[coin], P = NAME[coin] + '-USD';
  try {
    const [tk, tr] = await Promise.all([j(`https://api.exchange.coinbase.com/products/${P}/ticker?_=${Date.now()}`), j(`https://api.exchange.coinbase.com/products/${P}/trades?limit=500&_=${Date.now()}`)]);
    S.cb = +tk.price; S.cbAt = nowS(); let b = 0, s = 0; const pts = [];
    for (const x of tr) { const q = +x.size; if (x.side === 'sell') b += q; else s += q; pts.push([Date.parse(x.time) / 1000, +x.price]); }
    S.flow = b / (b + s || 1); S.trades = pts.reverse();
  } catch (e) {}
}
async function fetchCoinSlow(coin) {
  const S = SC[coin], P = NAME[coin] + '-USD';
  try {
    const cs = await j(`https://api.exchange.coinbase.com/products/${P}/candles?granularity=60&_=${Date.now()}`); cs.sort((a, b) => a[0] - b[0]); S.cs = cs;
    const cl = cs.slice(-31).map(r => r[4]); let q = 0; for (let i = 1; i < cl.length; i++) q += Math.log(cl[i] / cl[i - 1]) ** 2; S.v1 = Math.sqrt(q / (cl.length - 1));
  } catch (e) {}
}
async function fetchFunding() {
  try { const h = await j('https://api.hyperliquid.xyz/info', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: '{"type":"metaAndAssetCtxs"}' });
    for (const coin of COINS) { const i = h[0].universe.findIndex(u => u.name === NAME[coin]); if (i >= 0) SC[coin].fund = +h[1][i].funding; } } catch (e) {}
}
async function fetchMarket(id) {
  const { coin, kind, sp } = split(id), now = nowS(), st = winStart(sp, now), key = `${id}-${st}`;
  let ev = PM[key];
  if (!ev) { const e = await j(`https://gamma-api.polymarket.com/events?slug=${coin}-updown-${kind}-${st}`); if (!e.length) return; ev = PM[key] = { cid: e[0].markets[0].conditionId, slug: e[0].slug }; }
  const r = await j(`https://data-api.polymarket.com/v2/trades?conditionId=${ev.cid}&limit=40&_=${Date.now()}`);
  const tr = (r.data || []).filter(x => now - x.timestamp < 120).slice(0, 7);
  if (tr.length) { const ups = tr.map(x => x.outcome === 'Up' ? +x.price : 1 - (+x.price)).sort((a, b) => a - b); ev.up = ups[Math.floor(ups.length / 2)]; ev.age = now - tr[0].timestamp; ev.at = now; }
  await resolveTarget(id, st);
}
const VARIANT = { '15m': ['fifteen', 'fifteenminute', '15m'], '1h': ['hourly', 'onehour', '1h'] };
async function resolveTarget(id, st) {
  const { coin, kind, sp } = split(id), key = `${id}-${st}`;
  if (TGT[key] && TGT[key].exact) return;
  const saved = ls.get('desk_tgt_' + key, null); if (saved && saved.exact) { TGT[key] = saved; return; }
  const T = TGT[key] || {}; if (T.tried && nowS() - T.tried < 10) return; TGT[key] = Object.assign(T, { tried: nowS() });
  for (const kk of ['5m', '15m']) {
    try { const e = await j(`https://gamma-api.polymarket.com/events?slug=${coin}-updown-${kk}-${st}`); const p = e.length && e[0].eventMetadata && e[0].eventMetadata.priceToBeat;
      if (p) { TGT[key] = { v: +p, exact: true, src: 'official' }; ls.set('desk_tgt_' + key, TGT[key]); return; } } catch (x) {}
  }
  const iso = t => new Date(t * 1000).toISOString();
  for (const v of VARIANT[kind]) {
    try { const o = await j(`https://polymarket.com/api/crypto/crypto-price?symbol=${NAME[coin]}&eventStartTime=${encodeURIComponent(iso(st))}&variant=${v}&endDate=${encodeURIComponent(iso(st + sp))}`);
      const p = o && (o.openPrice ?? (o.data && o.data.openPrice)); if (p) { TGT[key] = { v: +p, exact: true, src: 'official' }; ls.set('desk_tgt_' + key, TGT[key]); return; } } catch (x) {}
  }
}
function setManualTarget(id, v) { const { sp } = split(id), key = `${id}-${winStart(sp)}`; TGT[key] = { v, exact: true, src: 'you entered' }; ls.set('desk_tgt_' + key, TGT[key]); }

/* ---------------- price history helpers ---------------- */
function series(coin, t0) {
  const S = SC[coin], pts = [], now = nowS();
  for (const x of S.cs) if (x[0] + 60 >= t0 && x[0] + 60 <= now) pts.push([x[0] + 60, x[4]]);
  for (const a of [S.trades, S.cl.hist, S.samp]) for (const p of a) if (p[0] >= t0) pts.push(p);
  pts.sort((a, b) => a[0] - b[0]); return pts;
}
function pxAt(coin, t) { let best = null; for (const p of series(coin, t - 120)) { if (p[0] <= t) best = p; else break; } return best ? best[1] : null; }
function momentum(coin, px, v1) {
  const now = nowS(), p1 = pxAt(coin, now - 60), p3 = pxAt(coin, now - 180), u = v1 * px;
  const d1 = p1 ? px - p1 : 0, d3 = p3 ? px - p3 : 0;
  return { d1, d3, fast1: !!p1 && d1 <= -1.30 * u, fast3: !!p3 && d3 <= -2.31 * u, up1: !!p1 && d1 >= 1.30 * u, up3: !!p3 && d3 >= 2.31 * u };
}

/* ---------------- the call ---------------- */
function assess(id) {
  const { coin, kind, sp } = split(id), S = SC[coin], now = nowS(), st = winStart(sp, now), left = st + sp - now, px = price(coin);
  const ev = PM[`${id}-${st}`] || {}, up = ev.at && now - ev.at < 30 ? ev.up : null;
  const v1 = S.v1 || 0.0008, sd = v1 * Math.sqrt(Math.max(left, 15) / 60);
  let T = TGT[`${id}-${st}`]; if (!(T && T.exact)) T = (up != null && px && up > 0.03 && up < 0.97) ? { v: px / Math.exp(PhiInv(up) * sd), exact: false, src: 'implied by the market' } : null;
  const A = { id, coin, kind, sp, st, left, px, up, T, sd, usd1: v1 * (px || 0), slug: ev.slug };
  if (!px) return Object.assign(A, { act: 'SKIP', why: 'Loading prices…' });
  if (!T) return Object.assign(A, { act: 'SKIP', why: 'Waiting for trades in this window.' });
  A.fairUp = Phi(Math.log(px / T.v) / sd); A.dist = px - T.v;
  if (up == null) return Object.assign(A, { act: 'SKIP', why: 'No trades in the last 30 seconds, so no reliable price.' });
  const upAsk = Math.min(0.99, up + 0.01), dnAsk = Math.min(0.99, 1 - up + 0.01); A.upAsk = upAsk; A.dnAsk = dnAsk;
  A.mom = momentum(coin, px, v1);
  if (kind === '1h' && coin === 'btc') {
    const fav = upAsk >= 0.90 && upAsk <= 0.98 ? 'Up' : dnAsk >= 0.90 && dnAsk <= 0.98 ? 'Down' : null;
    if (fav && left >= 900 && left <= 1740) return Object.assign(A, { act: 'BUY', side: fav, pay: fav === 'Up' ? upAsk : dnAsk, hold: true, conf: 'Medium', strat: 'Near-certain side',
      why: 'Near-certain side with 15–29 min left. This pattern made money in 90 days of past data (+0.7–1.9¢ a contract).' });
    const hi = S.cs.filter(x => x[0] >= now - 3600 && x[0] < now - 120).map(x => x[2]), h60 = hi.length ? Math.max(...hi) : Infinity;
    if (left > 2400 && px > h60 && dnAsk >= 0.10 && dnAsk <= 0.90) return Object.assign(A, { act: 'BUY', side: 'Down', pay: dnAsk + 0.01, tp: dnAsk + 0.04, conf: 'Medium', strat: 'Breakout fade',
      why: `BTC broke above its 60-min high (${money(h60)}) early in the hour. This fade made +4.7¢ a contract in past data.` });
  }
  const minLeft = { '15m': 90, '1h': 240 }[kind];
  if (left < minLeft) return Object.assign(A, { act: 'SKIP', why: `Too late in this window. Next one starts ${etTime(st + sp)}.` });
  let why;
  if (T.exact) {
    const evUp = A.fairUp - upAsk - FEE * upAsk, evDn = (1 - A.fairUp) - dnAsk - FEE * dnAsk;
    const side = evUp >= evDn ? 'Up' : 'Down', ev1 = Math.max(evUp, evDn), pay = side === 'Up' ? upAsk : dnAsk, fair = side === 'Up' ? A.fairUp : 1 - A.fairUp;
    const z = Math.log(px / T.v) / sd, unc = clLive(coin) ? 0 : 0.3989 * Math.exp(-z * z / 2) * 0.00035 / sd;
    const need = 0.03 + CFG.extraEdge / 100 + unc;
    /* only 25–75¢: cheap long-shots lost money in 90 days of data (people overpay for them) */
    if (ev1 >= need && pay >= 0.25 && pay <= 0.75) {
      const against = (side === 'Up' && S.flow < 0.38) || (side === 'Down' && S.flow > 0.62);
      return Object.assign(A, { act: 'BUY', side, pay: Math.min(pay + 0.01, fair - need + 0.01), tp: Math.min(0.97, fair + 0.03), cut: side === 'Up' ? px - 1.5 * A.usd1 : px + 1.5 * A.usd1,
        ev: ev1, conf: 'Low', against, strat: 'Price gap', why: `My odds ${c(fair)}% vs price ${c(pay)}¢: about +${c(ev1)}¢ expected per contract.` });
    }
    why = ev1 >= need ? `My odds differ from the market, but at ${c(pay)}¢ it's a long-shot or near-lock, and those lost money in past data.` : `Price is fair (my odds Up ${c(A.fairUp)}% vs market ${c(up)}¢). No profit after fees.`;
  } else why = 'Need the exact target for a price call. Type it in, or wait and it locks in by itself.';
  const M = A.mom;
  if (coin === 'btc' && kind === '15m' && dnAsk >= 0.10 && dnAsk <= 0.90 && (M.fast1 || (M.fast3 && left > 600))) {
    const drop = M.fast1 ? `${sgn(M.d1)} in the last minute` : `${sgn(M.d3)} in the last 3 minutes`;
    return Object.assign(A, { act: 'BUY', side: 'Down', pay: Math.min(0.92, dnAsk + 0.02), hold: true, conf: 'Low', strat: 'Momentum',
      why: `BTC fell ${drop}. In 90 days of past data, buying Down after a drop like this and holding made about +2¢ a contract (won 62–77%). Selling early lost money, so hold.` });
  }
  if (coin === 'btc' && kind === '15m' && (M.up1 || M.up3)) why += ' BTC is rising fast, but buying Up on spikes lost money in past data.';
  return Object.assign(A, { act: 'SKIP', why });
}

/* ---------------- paper trading: every call is recorded and settled ---------------- */
let BOOK = ls.get('desk_book', []);
const saveBook = () => ls.set('desk_book', BOOK.slice(-2000));
function stake(A) { const pct = A.conf === 'Medium' ? CFG.medPct : CFG.lowPct; return Math.max(1, Math.round(CFG.bankroll * pct / 100)); }
function record(A) {
  const key = `${A.id}-${A.st}`; if (BOOK.some(b => b.key === key)) return false;
  BOOK.push({ key, id: A.id, slug: A.slug, st: A.st, end: A.st + A.sp, side: A.side, price: +Math.min(0.99, A.pay).toFixed(3), strat: A.strat, conf: A.conf, stake: stake(A), t: Math.round(nowS()), res: null });
  saveBook(); return true;
}
async function settle() {
  const now = nowS();
  for (const b of BOOK) {
    if (b.res || now < b.end + 60 || !b.slug) continue;
    try { const e = await j(`https://gamma-api.polymarket.com/events?slug=${b.slug}`); const m = e[0] && e[0].markets[0]; if (!m) continue;
      const pr = JSON.parse(m.outcomePrices), oc = JSON.parse(m.outcomes), upP = +pr[oc.indexOf('Up')];
      if (upP > 0.98 || upP < 0.02) { const upWon = upP > 0.5; b.res = (b.side === 'Up') === upWon ? 'win' : 'loss'; b.pnlC = (b.res === 'win' ? 1 - b.price : -b.price) - FEE * b.price; saveBook(); }
    } catch (e) {}
  }
}

/* ---------------- alerts ---------------- */
let audio = null;
function beep() { if (!CFG.sound || !audio) return; try { const o = audio.createOscillator(), g = audio.createGain(); o.frequency.value = 880; g.gain.value = 0.08; o.connect(g); g.connect(audio.destination); o.start(); o.stop(audio.currentTime + 0.18); } catch (e) {} }
function unlockAudio() { try { audio = audio || new (window.AudioContext || window.webkitAudioContext)(); audio.resume(); } catch (e) {} }
async function notify(A) {
  beep(); flash = { text: `${NAME[A.coin]} ${A.kind}: BUY ${A.side.toUpperCase()} ≤ ${c(A.pay)}¢`, until: nowS() + 12, id: A.id };
  try { if ('Notification' in window && Notification.permission === 'granted' && navigator.serviceWorker) { const r = await navigator.serviceWorker.ready; r.showNotification('Up/Down Desk', { body: flash.text, tag: A.id }); } } catch (e) {}
}
let flash = null, shown = null;

/* ---------------- rendering ---------------- */
const app = document.getElementById('app');
function chart(A, W = 340, H = 140) {
  const t0 = A.st, t1 = A.st + A.sp, pts = series(A.coin, t0); if (pts.length < 2) return '<div class="chart empty">Chart loads in a few seconds…</div>';
  const tv = A.T ? A.T.v : null; let lo = Math.min(...pts.map(p => p[1])), hi = Math.max(...pts.map(p => p[1]));
  if (tv) { lo = Math.min(lo, tv); hi = Math.max(hi, tv); } const m = (hi - lo) * 0.12 + hi * 0.00008; lo -= m; hi += m;
  const pad = 4, X = t => pad + (W - 2 * pad) * (t - t0) / (t1 - t0), Y = v => pad + (H - 2 * pad) * (1 - (v - lo) / (hi - lo));
  const step = Math.max(1, Math.floor(pts.length / 240)); let d = '';
  pts.forEach((p, i) => { if (i % step && i !== pts.length - 1) return; d += (d ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); });
  const last = pts[pts.length - 1], col = tv == null ? 'var(--ink)' : last[1] >= tv ? 'var(--up)' : 'var(--dn)';
  return `<svg class="chart" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
    ${tv ? `<line x1="${pad}" x2="${W - pad}" y1="${Y(tv)}" y2="${Y(tv)}" class="tgt"/><text x="${W - pad - 2}" y="${Y(tv) - 4}" class="lbl" text-anchor="end">target ${money(tv)}</text>` : ''}
    <line x1="${X(nowS())}" x2="${X(nowS())}" y1="${pad}" y2="${H - pad}" class="now"/>
    <path d="${d}" fill="none" stroke="${col}" stroke-width="2" stroke-linejoin="round" vector-effect="non-scaling-stroke"/>
    <circle cx="${X(last[0])}" cy="${Y(last[1])}" r="3.5" fill="${col}"/>
    <text x="${pad + 2}" y="${H - pad - 3}" class="lbl">${etTime(t0)}</text><text x="${W - pad - 2}" y="${H - pad - 3}" class="lbl" text-anchor="end">${etTime(t1)}</text></svg>`;
}
function spark(A) {
  const pts = series(A.coin, A.st); if (pts.length < 2) return '';
  const W = 120, H = 34, tv = A.T ? A.T.v : null; let lo = Math.min(...pts.map(p => p[1])), hi = Math.max(...pts.map(p => p[1])); if (tv) { lo = Math.min(lo, tv); hi = Math.max(hi, tv); }
  const m = (hi - lo) * 0.1 + hi * 0.00005; lo -= m; hi += m; const X = t => W * (t - A.st) / A.sp, Y = v => H * (1 - (v - lo) / (hi - lo));
  const step = Math.max(1, Math.floor(pts.length / 80)); let d = ''; pts.forEach((p, i) => { if (i % step && i !== pts.length - 1) return; d += (d ? 'L' : 'M') + X(p[0]).toFixed(1) + ' ' + Y(p[1]).toFixed(1); });
  const col = tv == null ? 'var(--mute)' : pts[pts.length - 1][1] >= tv ? 'var(--up)' : 'var(--dn)';
  return `<svg class="spark" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">${tv ? `<line x1="0" x2="${W}" y1="${Y(tv)}" y2="${Y(tv)}" class="tgt"/>` : ''}<path d="${d}" fill="none" stroke="${col}" stroke-width="1.6" vector-effect="non-scaling-stroke"/></svg>`;
}
function callBlock(A, big) {
  if (A.act !== 'BUY') return `<div class="call skip ${big ? 'big' : ''}">SKIP</div>${big ? `<p class="why">${esc(A.why)}</p>` : ''}`;
  const lines = [`Pay up to <b>${c(A.pay)}¢</b>`, A.hold ? 'Hold it to the end' : `Sell at <b>${c(A.tp)}¢</b>, or hold to the end`];
  if (A.cut) lines.push(`Get out if ${NAME[A.coin]} goes ${A.side === 'Up' ? 'below' : 'above'} <b>${money(A.cut)}</b>`);
  lines.push(`Stake: <b>$${stake(A)}</b> · confidence <b>${A.conf}</b>${A.ev ? ` · expected <b>+${c(A.ev)}¢</b>/contract` : ''}`);
  if (A.against) lines.push('<span class="warn">Traders are pushing the other way. Go smaller.</span>');
  return `<div class="call ${A.side === 'Up' ? 'up' : 'dn'} ${big ? 'big' : ''}">BUY ${A.side.toUpperCase()}</div>${big ? lines.map(l => `<div class="line">${l}</div>`).join('') + `<p class="why">${esc(A.strat)}: ${esc(A.why)}</p>` : `<div class="mini">≤ ${c(A.pay)}¢ · ${esc(A.strat)}</div>`}`;
}
function nav() {
  const tabs = [['scan', 'Scanner'], ['market', 'Market'], ['results', 'Results'], ['settings', 'Settings']];
  return `<nav>${tabs.map(([k, n]) => `<button data-view="${k}" class="${VIEW === k ? 'on' : ''}">${n}</button>`).join('')}</nav>`;
}
function viewScan() {
  const ids = MARKETS.filter(id => CFG.coins.includes(split(id).coin));
  const As = ids.map(assess); const buys = As.filter(a => a.act === 'BUY');
  return `<header><h1>Scanner</h1><p class="sub">${buys.length ? `<b class="hot">${buys.length} live call${buys.length > 1 ? 's' : ''}</b>` : 'No calls right now'} · ${As.length} markets · updates every second</p></header>
  <div class="grid">${As.map(A => `<button class="card ${A.act === 'BUY' ? 'hot' : ''}" data-open="${A.id}">
    <div class="row"><b>${NAME[A.coin]} ${A.kind}</b><span class="muted">${mm(A.left)} left</span></div>
    <div class="row"><span class="px">${A.px ? money(A.px) : '—'}</span>${A.T ? `<span class="${A.dist >= 0 ? 'upc' : 'dnc'}">${sgn(A.dist, A.px)}</span>` : ''}</div>
    ${spark(A)}
    <div class="row small"><span>Up ${A.up != null ? c(A.up) + '¢' : '—'}</span><span>odds ${A.fairUp != null ? c(A.fairUp) + '%' : '—'}</span></div>
    ${callBlock(A, false)}</button>`).join('')}</div>`;
}
function viewMarket() {
  const A = assess(SEL), S = SC[A.coin];
  const picker = `<div class="picker">${MARKETS.filter(id => CFG.coins.includes(split(id).coin)).map(id => `<button data-sel="${id}" class="${id === SEL ? 'on' : ''}">${NAME[split(id).coin]} ${split(id).kind}</button>`).join('')}</div>`;
  const M = A.mom;
  return `${picker}
  <div class="row"><span class="muted">${NAME[A.coin]} ${KNAME[A.kind]} · ${etTime(A.st)}–${etTime(A.st + A.sp)}</span><b>${mm(A.left)} left</b></div>
  <div class="row"><span class="bigpx">${A.px ? money(A.px) : '—'}</span>${A.T ? `<b class="${A.dist >= 0 ? 'upc' : 'dnc'}">${sgn(A.dist, A.px)} vs target</b>` : ''}</div>
  ${chart(A)}
  ${M ? `<div class="mom">Momentum <b class="${M.d1 < 0 ? 'dnc' : 'upc'}">${sgn(M.d1, A.px)}</b> 1 min · <b class="${M.d3 < 0 ? 'dnc' : 'upc'}">${sgn(M.d3, A.px)}</b> 3 min${M.fast1 || M.fast3 ? ' · <b class="dnc">falling hard</b>' : M.up1 || M.up3 ? ' · <b class="upc">rising hard</b>' : ''}</div>` : ''}
  ${callBlock(A, true)}
  <div class="tbox"><label for="tgt">${A.T && A.T.exact ? `Target ${money(A.T.v, A.px)} (${esc(A.T.src)}). Wrong? Type the one in your app:` : '<b class="warnc">Type the Target from your app</b> for a call right away:'}</label>
    <div class="row gap"><input id="tgt" type="text" inputmode="decimal" placeholder="Target, e.g. ${A.px ? (A.px * 0.999).toFixed(dp(A.px)) : ''}"><button id="tgtset" class="primary">Set</button></div></div>
  <details class="facts" ${ls.get('desk_facts', false) ? 'open' : ''}><summary>Details</summary><dl>
    <dt>Market</dt><dd>${A.up != null ? `Up ${c(A.up)}¢ · Down ${100 - c(A.up)}¢` : '—'}</dd>
    <dt>My odds</dt><dd>${A.fairUp != null ? `Up ${c(A.fairUp)}% · Down ${100 - c(A.fairUp)}%` : '—'}</dd>
    <dt>Target</dt><dd>${A.T ? `${money(A.T.v, A.px)} (${esc(A.T.src)})` : '—'}</dd>
    <dt>Price feed</dt><dd>${clLive(A.coin) ? 'Chainlink live (same as your app)' : 'Coinbase (live feed not connected)'}</dd>
    <dt>Order flow</dt><dd>${Math.round(S.flow * 100)}% buys</dd>
    <dt>Funding</dt><dd>${S.fund == null ? '—' : (S.fund * 100).toFixed(4) + '%'}</dd>
    <dt>1-min swing</dt><dd>≈ ${money(A.usd1 || 0, A.px)}</dd></dl>
    ${A.slug ? `<a class="ext" href="https://polymarket.com/event/${esc(A.slug)}" target="_blank" rel="noopener">Open on Polymarket ↗</a>` : ''}</details>`;
}
function viewResults() {
  const done = BOOK.filter(b => b.res), open = BOOK.filter(b => !b.res);
  const sum = arr => { const n = arr.length, w = arr.filter(b => b.res === 'win').length, cents = arr.reduce((s, b) => s + b.pnlC, 0), dollars = arr.reduce((s, b) => s + b.pnlC * b.stake / b.price, 0);
    return { n, w, wr: n ? w / n : 0, avg: n ? cents / n : 0, dollars }; };
  const all = sum(done), by = {}; for (const b of done) (by[b.strat] = by[b.strat] || []).push(b);
  const rows = Object.entries(by).map(([k, v]) => [k, sum(v)]);
  return `<header><h1>Results</h1><p class="sub">Every call is paper-traded at the price shown and settled from Polymarket's result. Real fills can be a little worse.</p></header>
  <div class="stats"><div><span>${all.n}</span>settled</div><div><span>${all.n ? Math.round(all.wr * 100) + '%' : '—'}</span>won</div><div><span class="${all.avg >= 0 ? 'upc' : 'dnc'}">${all.n ? (all.avg >= 0 ? '+' : '') + (all.avg * 100).toFixed(1) + '¢' : '—'}</span>per contract</div><div><span class="${all.dollars >= 0 ? 'upc' : 'dnc'}">${all.n ? (all.dollars >= 0 ? '+$' : '−$') + Math.abs(all.dollars).toFixed(2) : '—'}</span>at your stakes</div></div>
  ${rows.length ? `<div class="scroll"><table><tr><th>Strategy</th><th>Calls</th><th>Won</th><th>¢/contract</th><th>$</th></tr>${rows.map(([k, s]) => `<tr><td>${esc(k)}</td><td>${s.n}</td><td>${Math.round(s.wr * 100)}%</td><td class="${s.avg >= 0 ? 'upc' : 'dnc'}">${(s.avg >= 0 ? '+' : '') + (s.avg * 100).toFixed(1)}</td><td class="${s.dollars >= 0 ? 'upc' : 'dnc'}">${(s.dollars >= 0 ? '+' : '−') + Math.abs(s.dollars).toFixed(2)}</td></tr>`).join('')}</table></div>` : ''}
  <h2>Calls</h2>${BOOK.length ? `<div class="scroll"><table><tr><th>When</th><th>Market</th><th>Call</th><th>Paid</th><th>Result</th></tr>${BOOK.slice().reverse().slice(0, 100).map(b => `<tr><td>${new Date(b.t * 1000).toLocaleString('en-US', { timeZone: ET, month: 'numeric', day: 'numeric', hour: 'numeric', minute: '2-digit' })}</td><td>${NAME[split(b.id).coin]} ${split(b.id).kind}</td><td>${b.side} · ${esc(b.strat)}</td><td>${c(b.price)}¢</td><td>${b.res ? `<span class="${b.res === 'win' ? 'upc' : 'dnc'}">${b.res === 'win' ? 'Won' : 'Lost'} ${(b.pnlC >= 0 ? '+' : '') + (b.pnlC * 100).toFixed(0)}¢</span>` : nowS() < b.end ? 'Live' : 'Settling…'}</td></tr>`).join('')}</table></div>` : '<p class="muted">No calls yet. Keep the app open and it records every BUY it makes.</p>'}
  <div class="row gap wrap"><button id="exportcsv">Copy results (CSV)</button><button id="clearbook" class="danger">Clear results</button></div>`;
}
function viewSettings() {
  return `<header><h1>Settings</h1></header>
  <label class="set">Bankroll ($)<input id="s_bank" type="number" inputmode="decimal" value="${CFG.bankroll}"></label>
  <label class="set">Stake on "Low" calls (% of bankroll)<input id="s_low" type="number" inputmode="decimal" value="${CFG.lowPct}"></label>
  <label class="set">Stake on "Medium" calls (% of bankroll)<input id="s_med" type="number" inputmode="decimal" value="${CFG.medPct}"></label>
  <label class="set">Extra edge required (¢, on top of 3¢)<input id="s_edge" type="number" inputmode="decimal" value="${CFG.extraEdge}"></label>
  <fieldset class="set"><legend>Coins to scan</legend>${COINS.map(k => `<label class="chk"><input type="checkbox" data-coin="${k}" ${CFG.coins.includes(k) ? 'checked' : ''}> ${NAME[k]}</label>`).join('')}</fieldset>
  <label class="chk"><input id="s_sound" type="checkbox" ${CFG.sound ? 'checked' : ''}> Beep when a new call appears</label>
  <div class="row gap wrap"><button id="s_save" class="primary">Save</button><button id="s_notif">Turn on notifications</button></div>
  <p class="muted small">Notifications work when the app is on your Home Screen (Share → Add to Home Screen) and open or in the background.</p>
  <h2>What the calls mean</h2>
  <ul class="muted"><li><b>Price gap</b> (Low): my odds beat the price by 3¢+ after fees, only between 25¢ and 75¢. Untested math.</li><li><b>Momentum</b> (Low, BTC 15m): BTC fell hard, buy Down and hold. About +2¢ a contract in 90 days of past data.</li><li><b>Near-certain side</b> (Medium, BTC 1h): a side at 90–98¢ with 15–29 min left. Positive in past data.</li><li><b>Breakout fade</b> (Medium, BTC 1h): BTC breaks its 60-min high early in the hour, buy Down.</li></ul>
  <h2>Kalshi bot</h2><p class="muted">Kalshi can't be traded from a website: it only accepts requests from kalshi.com and needs your private API key, which must never go on a public site. The Kalshi bot runs separately on a computer.</p>
  <p class="muted small">Not financial advice. Bet only what you can lose.</p>`;
}
function render() {
  for (const coin of COINS) { const px = price(coin), S = SC[coin]; if (px && (!S.samp.length || nowS() - S.samp[S.samp.length - 1][0] >= 1)) { S.samp.push([nowS(), px]); if (S.samp.length > 4000) S.samp = S.samp.slice(-3000); } }
  for (const id of MARKETS) { if (!CFG.coins.includes(split(id).coin)) continue; const A = assess(id); if (A.act === 'BUY' && record(A)) notify(A); }
  const active = document.activeElement, keep = active && active.id && active.tagName === 'INPUT' ? { id: active.id, v: active.value, s: active.selectionStart } : null;
  if (VIEW === 'settings' && shown === 'settings') return; /* don't wipe unsaved settings */
  shown = VIEW;
  const body = VIEW === 'scan' ? viewScan() : VIEW === 'market' ? viewMarket() : VIEW === 'results' ? viewResults() : viewSettings();
  const fl = flash && nowS() < flash.until ? `<button class="flash" data-open="${flash.id}">${esc(flash.text)}</button>` : '';
  app.innerHTML = nav() + fl + `<main>${body}</main>`;
  if (keep) { const el = document.getElementById(keep.id); if (el) { el.value = keep.v; el.focus(); try { el.setSelectionRange(keep.s, keep.s); } catch (e) {} } }
  wire();
}
function wire() {
  app.querySelectorAll('[data-view]').forEach(b => b.onclick = () => { unlockAudio(); VIEW = b.dataset.view; ls.set('desk_view', VIEW); render(); });
  app.querySelectorAll('[data-open]').forEach(b => b.onclick = () => { unlockAudio(); SEL = b.dataset.open; VIEW = 'market'; ls.set('desk_sel', SEL); ls.set('desk_view', VIEW); render(); });
  app.querySelectorAll('[data-sel]').forEach(b => b.onclick = () => { SEL = b.dataset.sel; ls.set('desk_sel', SEL); render(); });
  const set = document.getElementById('tgtset'), inp = document.getElementById('tgt');
  if (set) { const go = () => { const v = parseFloat(String(inp.value).replace(/[$,\s]/g, '')); if (!(v > 0)) { inp.classList.add('bad'); return; } setManualTarget(SEL, v); inp.value = ''; inp.blur(); render(); };
    set.onclick = go; inp.onkeydown = e => { if (e.key === 'Enter') go(); }; }
  const det = app.querySelector('details.facts'); if (det) det.ontoggle = () => ls.set('desk_facts', det.open);
  const ex = document.getElementById('exportcsv'); if (ex) ex.onclick = () => { const csv = ['time,market,side,strategy,price,stake,result,pnl_cents'].concat(BOOK.map(b => [new Date(b.t * 1000).toISOString(), b.id, b.side, b.strat, b.price, b.stake, b.res || '', b.pnlC == null ? '' : (b.pnlC * 100).toFixed(1)].join(','))).join('\n');
    (navigator.clipboard ? navigator.clipboard.writeText(csv) : Promise.reject()).then(() => { ex.textContent = 'Copied ✓'; }, () => prompt('Copy:', csv)); };
  const cl = document.getElementById('clearbook'); if (cl) cl.onclick = () => { if (confirm('Clear all recorded calls?')) { BOOK = []; saveBook(); render(); } };
  const sv = document.getElementById('s_save'); if (sv) sv.onclick = () => { shown = null;
    const num = (id, d) => { const v = parseFloat(document.getElementById(id).value); return isFinite(v) && v >= 0 ? v : d; };
    CFG.bankroll = num('s_bank', CFG.bankroll); CFG.lowPct = num('s_low', CFG.lowPct); CFG.medPct = num('s_med', CFG.medPct); CFG.extraEdge = num('s_edge', CFG.extraEdge);
    CFG.sound = document.getElementById('s_sound').checked; CFG.coins = COINS.filter(k => app.querySelector(`[data-coin="${k}"]`).checked); if (!CFG.coins.length) CFG.coins = ['btc'];
    saveCfg(); unlockAudio(); beep(); sv.textContent = 'Saved ✓'; document.activeElement && document.activeElement.blur(); setTimeout(render, 600); };
  const nb = document.getElementById('s_notif'); if (nb) nb.onclick = async () => { unlockAudio();
    try { if (!('Notification' in window)) { nb.textContent = 'Add to Home Screen first'; return; } const p = await Notification.requestPermission(); nb.textContent = p === 'granted' ? 'Notifications on ✓' : 'Not allowed'; } catch (e) { nb.textContent = 'Not supported here'; } };
}

/* ---------------- loops ---------------- */
async function fastLoop() { const coins = CFG.coins; await Promise.all(coins.map(fetchCoinFast)); await Promise.all(MARKETS.filter(id => coins.includes(split(id).coin)).map(id => fetchMarket(id).catch(() => {}))); }
async function slowLoop() { await Promise.all(CFG.coins.map(fetchCoinSlow)); fetchFunding(); settle(); }
if ('serviceWorker' in navigator) navigator.serviceWorker.register('sw.js').catch(() => {});
clStart();
app.innerHTML = nav() + '<main><p class="muted">Loading live prices…</p></main>'; wire();
Promise.all([slowLoop(), fastLoop()]).then(render);
setInterval(render, 1000); setInterval(fastLoop, 5000); setInterval(slowLoop, 30000);
document.addEventListener('visibilitychange', () => { if (!document.hidden) { fastLoop().then(render); } });
})();
