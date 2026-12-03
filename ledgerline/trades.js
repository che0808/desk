/* Ledgerline · Your trades: a private review of real brokerage activity.
   Data comes from a Ledgerline snapshot file (JSON) or a Robinhood account-statement CSV and is stored only in this browser. */

/* ---------- classify ---------- */
const FUND_US = /^(VOO|VTI|SPY|IVV|ITOT|SCHB|SCHX|SPLG|QQQ|QQQM|VUG|VTV|SCHD|VYM|DIA|IWM|VB|VO|VV|RSP|SPYG|MGK|SCHG|VT|FXAIX|FSKAX|SWTSX|SWPPX)$/;
const FUND_INTL = /^(VXUS|VEA|VWO|IXUS|IEFA|IEMG|SCHF|SCHE|EFA|EEM|SPDW|FTIHX)$/;
const FUND_BOND = /^(BND|AGG|BNDX|SGOV|BIL|SHV|TLT|IEF|VGSH|VGIT|SCHZ|SCHO|USFR|TFLO)$/;
const CRYPTO = /^(BTC|ETH|SOL|DOGE|XRP|ADA|AVAX|LTC|BCH|LINK|DOT|UNI|SHIB|PEPE|QNT|STRK|XLM|ETC|AAVE|COMP|MATIC|POL|XTZ|ARB|OP|SUI|BONK|WIF|TRUMP|HBAR|ONDO|PENGU|USDC)$/;
const KIND_LBL = { fund: 'Index funds', stock: 'Single stocks', crypto: 'Crypto', option: 'Options', event: 'Event contracts' };
const KIND_COL = { fund: '#6d5dfc', stock: '#f59e0b', crypto: '#ec4899', option: '#3b82f6', event: '#e0457b' };
function kindOf(sym, hint) {
  if (hint && KIND_LBL[hint]) return hint;
  const s = String(sym || '').toUpperCase();
  if (FUND_US.test(s) || FUND_INTL.test(s) || FUND_BOND.test(s)) return 'fund';
  if (CRYPTO.test(s)) return 'crypto';
  return 'stock';
}
const holdCls = (sym, kind) => { const s = String(sym || '').toUpperCase(); return kind === 'crypto' || CRYPTO.test(s) ? 'Crypto' : FUND_INTL.test(s) ? 'International stocks (index fund)' : FUND_BOND.test(s) ? 'Bonds' : FUND_US.test(s) ? 'US stocks (index fund)' : kind === 'option' ? 'Other' : 'Single stock'; };

/* ---------- import: Ledgerline snapshot ---------- */
function importSnapshot(o) {
  if (!o || o.ledgerline !== 'brokerage-snapshot') throw new Error("That isn't a Ledgerline snapshot file.");
  const sp = S.p; if (isSample(sp)) { S.p = blankP(); CHAT.p.length = 0; }
  const p = S.p, acct = (o.accounts || [])[0] || {};
  const trades = (o.trades || []).map(t => ({ t: t.t, sym: t.sym || '', name: t.name || '', kind: kindOf(t.sym, t.kind), side: t.side || 'sell', qty: +t.qty || 0, price: +t.price || 0, pnl: t.pnl == null ? null : +t.pnl }));
  p.brk = Object.assign({}, p.brk || {}, { src: o.source || 'Brokerage', asOf: o.asOf || new Date().toISOString(), mask: acct.mask || '', exact: true, trades, cash: +acct.cash || 0, notes: o.notes || [], lim: (p.brk && p.brk.lim) || { bet: null, day: null } });
  p.inv.hold = p.inv.hold.filter(h => h.src !== 'brk').concat((o.positions || []).filter(x => +x.qty > 0).map(x => ({ id: uid(), src: 'brk', sym: x.sym, name: x.name || x.sym, cls: holdCls(x.sym, x.kind), shares: +x.qty, cost: x.cost != null ? +x.cost / +x.qty : null, price: x.value != null ? +x.value / +x.qty : null })));
  if (acct.cash > 0) p.inv.hold.push({ id: uid(), src: 'brk', sym: 'CASH', name: `${o.source || 'Brokerage'} cash`, cls: 'Cash / money market', shares: +acct.cash, cost: 1, price: 1 });
  (o.accounts || []).forEach(a => { let A = p.accts.find(x => x.brkMask && x.brkMask === a.mask);
    if (!A) { A = { id: uid(), type: 'Brokerage', g: ACCT_TYPES['Brokerage'], name: `${o.source || 'Brokerage'} ••${a.mask || ''}`, contrib: 0, brkMask: a.mask }; p.accts.push(A); }
    A.bal = Math.round((+a.total || 0) * 100) / 100; });
  return trades.length;
}

/* ---------- import: Robinhood account-statement CSV (FIFO realized gains) ---------- */
const isBrokerCSV = text => { const head = String(text).slice(0, 800).toLowerCase(); return /trans code/.test(head) && /instrument/.test(head); };
function readBrokerCSV(text) {
  const rows = parseCSV(text), hi = rows.findIndex(r => r.some(c => /trans code/i.test(c))); if (hi < 0) throw new Error('No "Trans Code" column found.');
  const H = rows[hi].map(h => h.trim().toLowerCase()), col = n => H.indexOf(n);
  const iD = col('activity date'), iI = col('instrument'), iDe = col('description'), iC = col('trans code'), iQ = col('quantity'), iA = col('amount');
  const recs = rows.slice(hi + 1).map(r => ({ date: parseDate(r[iD]), sym: (r[iI] || '').trim(), desc: (r[iDe] || '').trim(), code: (r[iC] || '').trim().toUpperCase(), qty: Math.abs(parseFloat(String(r[iQ] || '').replace(/[^0-9.]/g, ''))) || 0, amt: money(r[iA]) || 0 }))
    .filter(r => r.date).reverse(); /* statements list newest first */
  const lots = {}, trades = []; let unmatched = 0, divs = 0;
  for (const r of recs) {
    if (r.code === 'CDIV' || r.code === 'MDIV') { divs += r.amt; continue; }
    const opt = /^(BTO|STO|BTC|STC|OEXP|OASGN|OEXCS)$/.test(r.code) || /\b(call|put)\b.*\$/i.test(r.desc);
    const buy = /^(BUY|BTO|BTC)$/.test(r.code), sell = /^(SELL|STO|STC)$/.test(r.code), expire = /^(OEXP|OASGN|OEXCS)$/.test(r.code);
    if ((!buy && !sell && !expire) || !r.qty) continue;
    const key = opt ? r.desc : r.sym, L = lots[key] = lots[key] || [], dir = buy ? 1 : sell ? -1 : 0, cpu = r.qty ? r.amt / r.qty : 0;
    let left = r.qty, pnl = 0, closed = 0, costIn = 0;
    /* close against opposite-direction lots first (expirations close whatever is open) */
    while (left > 1e-9 && L.length && (expire || Math.sign(L[0].q) === -dir)) {
      const lot = L[0], m = Math.min(left, Math.abs(lot.q));
      pnl += m * (expire ? 0 : cpu) + m * lot.cpu; costIn += m * Math.abs(lot.cpu); closed += m; left -= m;
      lot.q -= Math.sign(lot.q) * m; if (Math.abs(lot.q) < 1e-9) L.shift();
    }
    if (closed > 0) trades.push({ t: r.date + 'T12:00:00', sym: opt ? r.sym : r.sym, name: opt ? r.desc : '', kind: opt ? 'option' : kindOf(r.sym), side: buy ? 'buy' : sell ? 'sell' : 'expired', qty: closed, price: expire ? 0 : Math.abs(cpu) / (opt ? 100 : 1), pnl: Math.round(pnl * 100) / 100, cost: costIn });
    if (left > 1e-9 && !expire) { if (sell && !opt) unmatched++; else L.push({ q: dir * left, cpu }); }
  }
  return { trades, unmatched, divs };
}
function importBrokerCSV(text) {
  const R = readBrokerCSV(text); if (isSample(S.p)) { S.p = blankP(); CHAT.p.length = 0; }
  const p = S.p, old = (p.brk && p.brk.trades) || [], seen = new Set(old.map(t => t.t + t.sym + t.qty + t.pnl));
  const add = R.trades.filter(t => !seen.has(t.t + t.sym + t.qty + t.pnl));
  p.brk = Object.assign({ src: 'Robinhood', mask: '', cash: 0, lim: { bet: null, day: null } }, p.brk || {}, { asOf: new Date().toISOString(), exact: false, trades: old.concat(add), unmatched: R.unmatched, divs: R.divs });
  return add.length;
}

/* ---------- analysis ---------- */
const localDay = iso => { const d = new Date(iso); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`; };
const costOf = t => t.cost != null ? t.cost : Math.max(0, t.qty * t.price * (t.kind === 'option' ? 100 : 1) - (t.pnl || 0));
function grp(ts) {
  const w = ts.filter(t => t.pnl > 0), l = ts.filter(t => t.pnl < 0), gw = sum(w.map(t => t.pnl)), gl = -sum(l.map(t => t.pnl)), cap = sum(ts.map(costOf));
  return { n: ts.length, w: w.length, l: l.length, net: gw - gl, gw, gl, cap, wr: w.length + l.length ? w.length / (w.length + l.length) : null, aw: w.length ? gw / w.length : 0, al: l.length ? gl / l.length : 0, pf: gl ? gw / gl : null,
    best: w.slice().sort((a, b) => b.pnl - a.pnl)[0], worst: l.slice().sort((a, b) => a.pnl - b.pnl)[0] };
}
function brkStats(B) {
  const T = (B.trades || []).filter(t => t.pnl != null).slice().sort((a, b) => a.t < b.t ? -1 : 1), all = grp(T), by = {};
  for (const k of Object.keys(KIND_LBL)) { const ts = T.filter(t => t.kind === k); if (ts.length) by[k] = grp(ts); }
  let ev = null;
  if (by.event) { const E = T.filter(t => t.kind === 'event'), q = sum(E.map(t => t.qty)), c = sum(E.map(costOf)); ev = Object.assign({}, by.event, { contracts: q, avgPx: q ? c / q : null, biggest: E.slice().sort((a, b) => costOf(b) - costOf(a))[0] }); }
  return { T, all, by, ev, flags: habitFlags(B, T, by) };
}
const tLabel = (iso, exact) => { const d = new Date(iso); return exact ? d.toLocaleString('en-US', { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' }) : d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' }); };
const tName = t => t.kind === 'event' ? 'Event contract' : t.kind === 'option' ? (t.name || t.sym + ' option') : t.sym || '—';
function habitFlags(B, T, by) {
  const F = [], ms = t => +new Date(t.t), spec = t => t.kind === 'event' || t.kind === 'option', lim = B.lim || {};
  /* 1. selling everything in one sitting */
  const sells = T.filter(t => !spec(t));
  let best = null;
  for (let i = 0; i < sells.length; i++) { let j = i; while (j + 1 < sells.length && (B.exact ? ms(sells[j + 1]) - ms(sells[i]) <= 3600e3 : localDay(sells[j + 1].t) === localDay(sells[i].t))) j++; const c = j - i + 1; if (c >= 4 && (!best || c > best.c)) best = { c, a: sells[i], b: sells[j] }; }
  if (best) { const mins = Math.max(1, Math.round((ms(best.b) - ms(best.a)) / 60e3)); F.push(['w', `You sold ${best.c} positions ${B.exact ? `in ${mins} minutes` : 'in one day'}`, `On ${tLabel(best.a.t, false)}. Selling a whole portfolio at once is usually an emotional decision, not a planned one. If it was to raise cash for something specific, fine. If it was to chase a quick win, that's the pattern to watch.`]); }
  /* 2. sold the core, then bet */
  const fundSell = T.find(t => t.kind === 'fund' && T.some(u => spec(u) && ms(u) >= ms(t) && ms(u) - ms(t) <= 86400e3));
  if (fundSell) { const after = T.filter(u => spec(u) && ms(u) >= ms(fundSell) && ms(u) - ms(fundSell) <= 86400e3), net = sum(after.map(u => u.pnl)); F.push(['r', 'You sold your index fund, then made short-term bets', `${fundSell.sym} was sold on ${tLabel(fundSell.t, false)} and ${after.length} bet${after.length > 1 ? 's' : ''} followed within a day (net <b class="${net >= 0 ? 'up' : 'dn'}">${fmt2(net)}</b>). The index fund is the one part with a long-run edge: about 10% a year historically. Keep it untouchable and bet only with a separate "fun money" amount.`]); }
  /* 3. bigger bet right after a loss */
  const S2 = T.filter(spec); let rv = null;
  for (let i = 1; i < S2.length; i++) { const a = S2[i - 1], b = S2[i], r = costOf(b) / Math.max(1, costOf(a)); if (a.pnl < 0 && (!B.exact || ms(b) - ms(a) <= 3 * 3600e3) && r >= 3 && costOf(b) >= 100 && (!rv || r > rv.r)) rv = { a, b, r }; }
  if (rv) F.push(['r', 'Bet size jumped right after a loss', `After losing ${fmt2(-rv.a.pnl)}${B.exact ? ` at ${tLabel(rv.a.t, true).split(', ').pop()}` : ''}, the next bet put about <b>${fmt(costOf(rv.b))}</b> in, ${rv.r >= 10 ? 'over ' + Math.floor(rv.r) : Math.round(rv.r)}× bigger. It ${rv.b.pnl < 0 ? `lost <b class="dn">${fmt2(-rv.b.pnl)}</b>` : `won ${fmt2(rv.b.pnl)}, which makes the habit more dangerous, not less`}. Trying to win a loss back fast is the most common way small losses become big ones. A fixed bet size stops it.`]);
  /* 4. one trade decided everything */
  const all = grp(T);
  if (all.worst && all.n >= 3 && -all.worst.pnl >= 0.5 * all.gl && all.gl > 0) F.push(['w', 'One trade decided your whole result', `Your biggest loss (${tName(all.worst)}, <b class="dn">${fmt2(all.worst.pnl)}</b>) was ${pct(-all.worst.pnl / all.gl)} of everything you lost. When one position can do that, the size was too big for the account. A common rule: never risk more than 1–2% of your money on one idea, or 5% for a high-conviction one.`]);
  /* 5. what worked vs what didn't */
  if (by.fund && by.fund.net > 0 && ((by.event && by.event.net < 0) || (by.option && by.option.net < 0) || (by.crypto && by.crypto.net < 0)))
    F.push(['g', 'Your boring holdings were the ones making money', `Index funds: <b class="up">${fmt2(by.fund.net)}</b>. ${['event', 'option', 'crypto'].filter(k => by[k] && by[k].net < 0).map(k => `${KIND_LBL[k]}: <b class="dn">${fmt2(by[k].net)}</b>`).join('. ')}. That matches the evidence: the broad market pays you to wait; short-term bets mostly transfer money to whoever is on the other side.`]);
  /* 6. your own limits */
  if (lim.bet) { const over = T.filter(t => costOf(t) > lim.bet); F.push([over.length ? 'r' : 'g', over.length ? `${over.length} trade${over.length > 1 ? 's' : ''} broke your ${fmt(lim.bet)} per-trade limit` : `Every trade stayed under your ${fmt(lim.bet)} limit`, over.length ? `Net on those: <b class="${sum(over.map(t => t.pnl)) >= 0 ? 'up' : 'dn'}">${fmt2(sum(over.map(t => t.pnl)))}</b>. Largest: ${fmt(Math.max(...over.map(costOf)))} on ${tName(over.sort((a, b) => costOf(b) - costOf(a))[0])}.` : 'That is exactly how a limit should work.']); }
  if (lim.day) { const days = {}; T.forEach(t => { const d = localDay(t.t); days[d] = (days[d] || 0) + t.pnl; }); const bad = Object.entries(days).filter(([, v]) => v < -lim.day); F.push([bad.length ? 'r' : 'g', bad.length ? `${bad.length} day${bad.length > 1 ? 's' : ''} lost more than your ${fmt(lim.day)} daily limit` : `No day lost more than your ${fmt(lim.day)} limit`, bad.length ? bad.map(([d, v]) => `${dLabel(d)}: <b class="dn">${fmt2(v)}</b>`).join(' · ') + '. A daily stop means: hit it, close the app, come back tomorrow.' : 'Good. Stopping for the day after a set loss is how professionals keep one bad day from becoming a bad month.']); }
  if (!F.some(f => f[0] !== 'g') && T.length) F.push(['g', 'No red flags in this history', 'No fire sales, no size jumps after losses, and no single trade dominating. Keep sizes steady and keep a record like this one.']);
  return F;
}

/* ---------- sample (fictional) ---------- */
function sampleBrk() {
  const d = (n, h, m) => { const x = new Date(); x.setDate(x.getDate() - n); x.setHours(h, m, 0, 0); return x.toISOString(); };
  return { src: 'Sample broker', asOf: new Date().toISOString(), mask: '0000', exact: true, sample: true, cash: 0, lim: { bet: null, day: null }, trades: [
    { t: d(62, 10, 5), sym: 'AAPL', kind: 'stock', qty: 2, price: 228.4, pnl: 41.8 }, { t: d(55, 14, 30), sym: 'PLTR', kind: 'stock', qty: 3, price: 118.2, pnl: -63.15 },
    { t: d(40, 11, 2), sym: 'VOO', kind: 'fund', qty: 0.4, price: 610, pnl: 31.4 }, { t: d(40, 11, 40), sym: '', kind: 'event', qty: 60, price: 1, pnl: 21.6 },
    { t: d(40, 12, 10), sym: '', kind: 'event', qty: 80, price: 0, pnl: -48 }, { t: d(40, 12, 25), sym: '', kind: 'event', qty: 240, price: 0, pnl: -151.2 },
    { t: d(21, 9, 50), sym: 'BTC', kind: 'crypto', qty: 0.002, price: 101500, pnl: -17.9 }, { t: d(9, 15, 12), sym: 'SPY', name: 'SPY call (sample)', kind: 'option', qty: 1, price: 0.85, pnl: -84 },
    { t: d(4, 10, 20), sym: 'MSFT', kind: 'stock', qty: 1, price: 512.3, pnl: 26.1 }] };
}

/* ---------- view ---------- */
function cumChart(T) {
  if (T.length < 2) return '';
  const W = 640, H = 150, P = 8; let c = 0; const pts = [0].concat(T.map(t => (c += t.pnl)));
  const lo = Math.min(0, ...pts), hi = Math.max(0, ...pts), y = v => P + (H - 2 * P) * (hi === lo ? .5 : (hi - v) / (hi - lo)), x = i => P + (W - 2 * P) * i / (pts.length - 1);
  const line = pts.map((v, i) => `${x(i).toFixed(1)},${y(v).toFixed(1)}`).join(' '), end = pts[pts.length - 1];
  return `<svg class="cum" viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img" aria-label="Running total of realized gains and losses, ending at ${fmt2(end)}">
    <line x1="${P}" x2="${W - P}" y1="${y(0)}" y2="${y(0)}" stroke="var(--line)" stroke-dasharray="4 4"/>
    <polyline points="${line}" fill="none" stroke="${end >= 0 ? 'var(--acc)' : 'var(--neg)'}" stroke-width="2.5" vector-effect="non-scaling-stroke" stroke-linejoin="round"/>
    ${pts.slice(1).map((v, i) => `<circle cx="${x(i + 1)}" cy="${y(v)}" r="3.2" fill="${T[i].pnl >= 0 ? 'var(--acc)' : 'var(--neg)'}"><title>${esc(tName(T[i]))}: ${fmt2(T[i].pnl)}</title></circle>`).join('')}</svg>`;
}
const pn = (v, dp = 2) => `<b class="num ${v > 0 ? 'up' : v < 0 ? 'dn' : ''}">${v > 0 ? '+' : ''}${fmt(v, { dp })}</b>`;
function viewTrades(X) {
  const sp = S.p, real = sp.brk && sp.brk.trades && sp.brk.trades.length, B = real ? sp.brk : isSample(sp) ? sampleBrk() : null;
  const picker = (label, cls = 'btn p') => `<label class="${cls}">${I('up')}${label}<input type="file" class="file" accept=".json,.csv,application/json,text/csv" hidden></label>`;
  if (!B) return `<div class="card mt empty"><div class="ic">${I('lock')}</div><h2>See your real trading, privately</h2>
    <p>Load your brokerage history and Ledgerline grades it: every closed trade, your win rate, event contracts, how sizing helped or hurt, and the habits worth fixing. It is stored only on this device.</p>
    <div class="row" style="justify-content:center;gap:10px;flex-wrap:wrap">${picker('Load a file')}</div>
    <ol class="steps" style="text-align:left;max-width:560px;margin:18px auto 0"><li><b>Ledgerline snapshot (.json):</b> the most complete option, with positions, crypto and event contracts. Ask your Claude assistant to pull a read-only snapshot of your brokerage and save it as a file.</li><li><b>Robinhood statement (.csv):</b> in Robinhood go to Account → Reports and statements → Reports, create an account activity report and download it. Gains are worked out first-in, first-out from your buys and sells.</li></ol></div>`;
  const st = brkStats(B), A = st.all, tf = (sp.brk && sp.brk.tf) || 'all', iv = sp.inv;
  const head = `<div class="card mt"><div class="row" style="justify-content:space-between;gap:12px;flex-wrap:wrap"><div><span class="pill ${B.sample ? 'w' : 'ai'}">${I(B.sample ? 'ai' : 'lock')} ${B.sample ? 'Sample trades for a fictional person' : 'Your real data · only on this device'}</span>
      <h2 style="margin:10px 0 2px">${esc(B.src)}${B.mask ? ` ••${esc(B.mask)}` : ''}</h2><div class="tiny sub">${B.sample ? 'Load your own file to see yours.' : `Updated ${tLabel(B.asOf, true)} · ${B.trades.length} closed trades`}${B.unmatched ? ` · ${B.unmatched} sells had buys before this statement, so their gains aren't counted` : ''}</div></div>
      <div class="row" style="gap:8px">${picker(B.sample ? 'Load my file' : 'Update', B.sample ? 'btn p' : 'btn')}${real ? '<button class="btn ghost" data-brk="clear" style="color:var(--mute)">Remove</button>' : ''}</div></div>
    <div class="grid g3 mt">${[['Realized result', pn(A.net), `across ${A.n} closed trades`], ['Win rate', `<b class="num">${pct(A.wr)}</b>`, `${A.w} won · ${A.l} lost`], ['Avg win vs avg loss', `<b class="num"><span class="up">${fmt2(A.aw)}</span> / <span class="dn">${fmt2(A.al)}</span></b>`, A.pf != null ? `profit factor ${A.pf.toFixed(2)} (over 1 makes money)` : 'no losses yet'],
      ['Biggest win', A.best ? pn(A.best.pnl) : '<b class="num">—</b>', A.best ? esc(tName(A.best)) : ''], ['Biggest loss', A.worst ? pn(A.worst.pnl) : '<b class="num">—</b>', A.worst ? esc(tName(A.worst)) : ''], ['Money put in', `<b class="num">${fmt(A.cap)}</b>`, `return on it ${A.cap ? (A.net >= 0 ? '+' : '') + pct(A.net / A.cap, 1) : '—'}`]]
      .map(([l, v, s]) => `<div class="mini"><div class="tiny sub">${l}</div>${v}<div class="tiny mute">${s}</div></div>`).join('')}</div>
    <h4 class="lbl2 mt" style="margin-bottom:6px">Running total, trade by trade</h4>${cumChart(st.T)}</div>`;
  const types = `<div class="card mt"><div class="hd"><h2>${I('pie')} By type</h2></div><div class="tscroll"><table class="trt"><thead><tr><th>Type</th><th class="num hm">Trades</th><th class="num">Win rate</th><th class="num hm">Put in</th><th class="num">Result</th></tr></thead><tbody>
    ${Object.entries(st.by).map(([k, g]) => `<tr><td><i class="kd" style="background:${KIND_COL[k]}"></i>${KIND_LBL[k]}</td><td class="num hm">${g.n}</td><td class="num">${pct(g.wr)}</td><td class="num hm">${fmt(g.cap)}</td><td class="num">${pn(g.net)}</td></tr>`).join('')}</tbody></table></div>
    <p class="tiny mute" style="margin:10px 0 0">"Put in" is the cost of the positions that were closed. Win rate ignores break-even trades.</p></div>`;
  let evc = '';
  if (st.ev) { const E = st.ev, need = E.avgPx, edge = E.wr != null && need != null ? E.wr - need : null;
    evc = `<div class="card mt"><div class="hd"><h2>${I('bolt')} Event contracts</h2><span class="pill ${E.net >= 0 ? 'g' : 'r'}">${E.net >= 0 ? 'Up' : 'Down'} ${fmt2(Math.abs(E.net))}</span></div>
      <div class="grid g3">${[['Bets', `<b class="num">${E.n}</b>`, `${E.w} won · ${E.l} lost`], ['Average price paid', `<b class="num">${need != null ? Math.round(need * 100) + '¢' : '—'}</b>`, 'per $1 contract'], ['Win rate needed to break even', `<b class="num">${need != null ? pct(need) : '—'}</b>`, `you won ${pct(E.wr)}`]].map(([l, v, s]) => `<div class="mini"><div class="tiny sub">${l}</div>${v}<div class="tiny mute">${s}</div></div>`).join('')}</div>
      <div class="verdict ${edge != null && edge >= 0 ? 'g' : 'r'}"><div><p class="small" style="margin:0"><b>How the math works:</b> a contract pays $1 if you're right and $0 if you're wrong. Paying ${need != null ? Math.round(need * 100) + '¢' : 'X¢'} means you risk ${need != null ? Math.round(need * 100) + '¢' : 'X¢'} to make ${need != null ? Math.round((1 - need) * 100) + '¢' : 'the rest'}, so you have to be right more than ${need != null ? pct(need) : 'that share'} of the time just to break even, before fees. ${edge == null ? '' : edge >= 0 ? `You were right ${pct(E.wr)} of the time, above that line. With only ${E.n} bets that can easily be luck; you'd need 100+ bets at the same price to know.` : `You were right ${pct(E.wr)} of the time, ${pct(-edge)} short of that line.`} ${E.biggest ? `Your largest bet put about <b>${fmt(costOf(E.biggest))}</b> in and ${E.biggest.pnl >= 0 ? 'won' : 'lost'} ${fmt2(Math.abs(E.biggest.pnl))}.` : ''}</p>
      <p class="small" style="margin:8px 0 0">These are zero-sum: every dollar won is a dollar someone else lost, minus fees. Unlike stocks, there's no company growth paying you to wait, so an edge has to come from knowing something the price doesn't. Treat it as entertainment money with a fixed bet size.</p></div></div></div>`; }
  const lim = (sp.brk && sp.brk.lim) || {};
  const coach = `<div class="card mt plan"><div class="hd"><h2>${I('ai')} Habits coach</h2><span class="pill ai">${st.flags.filter(f => f[0] !== 'g').length} to fix</span></div>
    <div class="cflags">${st.flags.map(([c, t, d]) => `<div class="verdict ${c}" style="margin-top:10px"><div><b>${t}</b><p class="small" style="margin:4px 0 0">${d}</p></div></div>`).join('')}</div>
    <h4 class="lbl2 mt">Your limits${B.sample ? ' (try them)' : ''}</h4><p class="tiny sub" style="margin:0 0 10px">Set them once and every trade above gets checked against them. Leave blank for none.</p>
    <div class="form" style="max-width:520px"><label class="field">Most I'll put in one trade ($)<input type="number" inputmode="decimal" min="0" step="any" data-blim="bet" value="${lim.bet == null ? '' : lim.bet}" placeholder="e.g. 50"></label><label class="field">Most I'll lose in one day ($)<input type="number" inputmode="decimal" min="0" step="any" data-blim="day" value="${lim.day == null ? '' : lim.day}" placeholder="e.g. 100"></label></div></div>`;
  const P = portfolio(sp), prof = profileOf(iv.quiz), tgt = (prof ? PROFILES[prof.name] : PROFILES.Growth).t;
  const mix = `<div class="card mt"><div class="hd"><h2>${I('grow')} Holdings & mix</h2><span class="tiny sub">target: ${prof ? prof.name : 'Growth (take the quiz in My plan to set yours)'}</span></div>
    ${P.total > 0 ? `<div class="ckrows">${BUCKETS.filter(b => P.by[b[0]] || tgt[b[0]]).map(b => `<div><span><i class="kd" style="background:${b[2]}"></i>${b[1]}</span><b class="num">${pct(P.share(b[0]))}</b><em>target ${tgt[b[0]]}% · ${fmt(P.by[b[0]] || 0, { dp: P.total < 10 ? 2 : 0 })}</em></div>`).join('')}</div>
      <p class="small" style="margin:12px 0 0">${P.total < 500 ? `You have <b>${fmt(P.total, { dp: P.total < 10 ? 2 : 0 })}</b> invested, so the mix barely matters yet. What matters now is adding money on a schedule. A simple start: an emergency fund first, then a fixed amount every payday into one broad fund (for example a total-market or S&P 500 index fund, plus an international one if you like), and never sell it to fund bets.` : `Biggest gap: ${(() => { const g = BUCKETS.map(b => [b[1], (tgt[b[0]] || 0) / 100 - P.share(b[0])]).sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))[0]; return `${g[0]} is ${pct(Math.abs(g[1]))} ${g[1] > 0 ? 'under' : 'over'} target. Put new money toward what's under target instead of selling, which avoids taxes.`; })()}`}</p>`
      : `<p class="small">No holdings right now. ${B.sample ? '' : 'Everything was sold.'} When you start again, automatic monthly buys of a broad index fund are the evidence-based core.</p>`}
    <button class="go" data-go="invest" data-itab="overview">See my full plan →</button></div>`;
  const rows = st.T.slice().reverse().filter(t => tf === 'all' || t.kind === tf);
  const list = `<div class="card mt"><div class="hd"><h2>${I('list')} Every closed trade</h2></div>${seg('data-btf', tf, [['all', 'All']].concat(Object.keys(st.by).map(k => [k, KIND_LBL[k]])))}
    <div class="tscroll mt"><table class="trt"><thead><tr><th>When</th><th>What</th><th class="num hm">Size</th><th class="num hm">Put in</th><th class="num">Result</th></tr></thead><tbody>
    ${rows.map(t => `<tr><td class="tiny">${tLabel(t.t, B.exact)}</td><td><i class="kd" style="background:${KIND_COL[t.kind]}"></i>${esc(tName(t))}</td><td class="num tiny hm">${t.kind === 'event' ? `${(+t.qty).toLocaleString()} @ ${Math.round(100 * costOf(t) / t.qty)}¢ → ${t.price >= 1 ? '$1' : '$0'}` : `${+(+t.qty).toPrecision(4)} @ ${fmt(t.price, { dp: 2 })}`}</td><td class="num hm">${fmt(costOf(t), { dp: costOf(t) < 10 ? 2 : 0 })}</td><td class="num">${pn(t.pnl)}</td></tr>`).join('')}</tbody></table></div>
    ${B.notes && B.notes.length ? `<ul class="ckfind">${B.notes.map(n => `<li>${esc(n)}</li>`).join('')}</ul>` : ''}</div>`;
  return head + coach + evc + types + mix + list + `<p class="disc">Realized gains only (closed positions). Figures are informational, not a tax document. Education, not investment advice. <button class="srcl" data-act="sources">Sources &amp; assumptions</button></p>`;
}
function wireTrades() {
  const A = (sel, fn) => app.querySelectorAll(sel).forEach(fn), ensure = () => (S.p.brk = S.p.brk || { trades: [], lim: {} });
  A('[data-btf]', b => b.onclick = () => { ensure().tf = b.dataset.btf; save(); render(); });
  A('[data-brk="clear"]', b => b.onclick = () => { if (!confirm('Remove your brokerage history and imported holdings from this device?')) return; const p = S.p; p.inv.hold = p.inv.hold.filter(h => h.src !== 'brk'); p.accts = p.accts.filter(a => !a.brkMask); delete p.brk; save(); render(); toast('Removed'); });
  A('[data-blim]', i => i.onchange = () => { const L = (ensure().lim = S.p.brk.lim || {}); L[i.dataset.blim] = i.value === '' ? null : Math.max(0, +i.value); save(); render(); });
}
/* plain-text summary for the assistant / Claude */
function brkSummary() {
  const B = S.p.brk; if (!B || !B.trades || !B.trades.length) return null;
  const st = brkStats(B), A = st.all;
  return { st, text: `Brokerage history (${B.src}${B.mask ? ' ••' + B.mask : ''}, ${A.n} closed trades): realized ${fmt2(A.net)}, win rate ${pct(A.wr)}, avg win ${fmt2(A.aw)} vs avg loss ${fmt2(A.al)}. By type: ${Object.entries(st.by).map(([k, g]) => `${KIND_LBL[k]} ${g.n} trades ${fmt2(g.net)}`).join('; ')}.${st.ev ? ` Event contracts: avg price ${Math.round(st.ev.avgPx * 100)}¢ so break-even win rate ${pct(st.ev.avgPx)}, actual ${pct(st.ev.wr)}.` : ''} Habit flags: ${st.flags.filter(f => f[0] !== 'g').map(f => f[1]).join('; ') || 'none'}.` };
}
