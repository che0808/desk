/* Ledgerline + Claude. Optional: the user brings their own Anthropic API key.
   The key is kept only in this browser (localStorage "ll_key", never in exports or the repo) and is sent
   only to api.anthropic.com. Without a key, the built-in local engine in ai.js answers instead. */
const SDK_URL = 'https://cdn.jsdelivr.net/npm/@anthropic-ai/sdk@1.9.0/+esm', AI_MODEL = 'claude-opus-5-5';
const aiKey = () => { try { return localStorage.getItem('ll_key') || ''; } catch (e) { return ''; } };
const setAiKey = k => { try { k ? localStorage.setItem('ll_key', k) : localStorage.removeItem('ll_key'); } catch (e) {} };
let _sdk = null;
async function claudeClient() {
  _sdk = _sdk || import(SDK_URL).catch(e => { _sdk = null; throw e; });
  const m = await _sdk, Anthropic = m.default || m.Anthropic;
  return new Anthropic({ apiKey: aiKey(), dangerouslyAllowBrowser: true });
}

/* ---------- a plain-text snapshot of the user's numbers, computed by the same engine the pages use ---------- */
const $n = v => fmt(v), $p = v => v == null ? 'n/a' : pct(v);
function snapshotP() {
  const X = perCtx(), { sp, P, A } = X, L = [], R = creditScore(sp), st = styleOf(sp.inv), PF = portfolio(sp);
  L.push(`Name: ${shortName(sp) || 'unknown'}${isSample(sp) ? ' (SAMPLE DATA: the user is exploring with made-up numbers)' : ''}. Today: ${new Date().toISOString().slice(0, 10)}.`);
  if (X.score) L.push(`Money score: ${X.score.score}/100 (${X.score.label}).`);
  if (P) { L.push(`Last 3 months average: income ${$n(P.inc3)}/mo, spending ${$n(P.spend3)}/mo, kept ${$n(P.kept3)}/mo (saving rate ${$p(P.inc3 ? P.kept3 / P.inc3 : null)}).`);
    const cats = {}; for (const k of P.months.slice(-3)) for (const [c, v] of Object.entries(P.M[k].cats)) if (v < 0 && CATS_P[c] !== 'inc') cats[c] = (cats[c] || 0) - v / Math.min(3, P.months.length);
    L.push('Top spending categories (avg/mo): ' + Object.entries(cats).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([c, v]) => `${c} ${$n(v)}`).join(', ') + '.'); }
  L.push(`Cash ${$n(A.cash)}, invested ${$n(A.invest)}, card debt ${$n(A.cardBal)}, loans ${$n(A.loanBal)}, net worth ${$n(A.net)}. Cash after upcoming spending & bills ("spare"): ${$n(X.spare)}.`);
  for (const c of A.cards) L.push(`Card "${c.name}": owes ${$n(+c.bal || 0)} of ${$n(+c.limit || 0)} limit (${$p(+c.limit ? +c.bal / +c.limit : null)} used), ${+c.apr || 0}% APR, min ${$n(+c.min || 0)}, due the ${ord(+c.due || 1)}.`);
  for (const l of A.loans) L.push(`Loan "${l.name}" (${l.type}): owes ${$n(+l.bal || 0)}, ${+l.apr || 0}% APR, payment ${$n(+l.min || 0)}/mo.`);
  if (X.plan && X.plan.order.length) L.push(`Debt plan (${sp.method}, +${$n(+sp.extra || 0)}/mo extra): debt-free ${futMonth(X.plan.months)}, total interest ${$n(X.plan.interest)}. Pay first: ${X.plan.order[0].name}.`);
  if (R) L.push(`Estimated credit score (unofficial model, not a bureau score): ${R.score} (${R.band[2]}). Factors: ` + R.parts.map(p => `${p[0]} ${p[2]} pts`).join('; ') + `. Late payments: ${sp.credit.late}; oldest account ~${sp.credit.oldest} yrs; inquiries last 12 mo: ${sp.credit.inq}.`);
  L.push(`Investing: style ${st} (${Math.round(100 * MIXES[st].s)}% stocks), adding ${$n(A.invContrib)}/mo, planning ${$n(+sp.grow.mo || 0)}/mo.` + (PF.H.length ? ' Holdings: ' + PF.H.map(h => `${h.sym} (${h.cls}) ${$n((+h.shares || 0) * (+h.price || 0))}`).join(', ') + '.' : ''));
  for (const a of sp.accts.filter(a => a.g === 'invest')) L.push(`Account "${a.name}" (${a.type}): ${$n(+a.bal || 0)}, +${$n(+a.contrib || 0)}/mo${a.match ? `, employer match ${a.match}%` : ''}.`);
  if (sp.goals.length) L.push('Goals: ' + sp.goals.map(g => `${g.name} ${$n(g.saved)} of ${$n(g.target)} in ${g.months} mo`).join('; ') + '.');
  const r = sp.ret; L.push(`Retirement inputs: age ${r.age}, retire at ${r.retAge}, wants ${$n(r.spend)}/mo (today's $), expects ${$n(r.ss)}/mo Social Security, saving ${$n(r.mo)}/mo, ${r.rate}% withdrawal rate. Target nest egg ${$n((r.spend - r.ss) * 12 / (r.rate / 100))}.`);
  const bl = X.bills.slice(0, 8); if (bl.length) L.push('Upcoming bills (30 days): ' + bl.map(b => `${b.name} ${$n(b.amt)} on ${b.date}`).join('; ') + '.');
  { const BS = typeof brkSummary === 'function' ? brkSummary() : null; if (BS) L.push(BS.text); }
  return L.join('\n');
}
function snapshotB() {
  const X = bizCtx(); if (!X) return 'No business data yet.';
  const { sp, B, K, H, F } = X, L = [];
  L.push(`Business: ${shortName(sp) || 'unnamed'}${isSample(sp) ? ' (SAMPLE DATA)' : ''}. Health score ${H.score}/100 (${H.label}).`);
  L.push(`Last 3 months avg: revenue ${$n(K.rev3)}/mo, expenses ${$n(K.exp3)}/mo, net income ${$n(K.ni3)}/mo, net margin ${$p(K.nm)}, gross margin ${$p(K.gm)}. Revenue growth vs prior 3 mo: ${$p(K.revGrowth)}.`);
  L.push(`Cash ${$n(K.cash)} (${K.buf.toFixed(1)} months of expenses). Minimum cash target ${$n(sp.minCash)}. 13-week forecast low ${$n(K.fMin)}, ending ${$n(K.fEnd)}.${K.runway ? ` Runway ${K.runway.toFixed(1)} months.` : ''} Fixed costs ~${$n(K.fixed)}/mo.`);
  const ex = {}; for (const k of B.months.slice(-3)) for (const [c, v] of Object.entries(B.M ? B.M[k].cats || {} : {})) if (v < 0) ex[c] = (ex[c] || 0) - v / 3;
  try { const C = ckB(X); L.push(`Industry for benchmarks: ${indOf(sp).n}. Business checkup score ${C.score}/100. Break-even sales ${$n(C.be)}/mo. Findings: ` + C.out.map(o => `${o.title} [${o.status}]: ${o.summary.replace(/<[^>]+>/g, '')}`).join(' | ') + '. Ranked actions: ' + C.acts.map(a => `${a.title}${a.impact ? ` (~${$n(a.impact)}/yr)` : ''}`).join('; ') + '.'); if (K.pk) { const Br = bridgeB(sp, B, K.k, K.pk); if (Br) L.push(`Profit bridge ${K.pk}→${K.k}: ` + Br.D.map(x => `${x.l} ${$n(x.v)}`).join(', ') + '.'); } } catch (e) {}
  if (Object.keys(ex).length) L.push('Top costs (avg/mo): ' + Object.entries(ex).sort((a, b) => b[1] - a[1]).slice(0, 8).map(([c, v]) => `${c} ${$n(v)}`).join(', ') + '.');
  return L.join('\n');
}
function systemPrompt() {
  const biz = isBiz(); let snap; try { snap = biz ? snapshotB() : snapshotP(); } catch (e) { console.error(e); snap = '(snapshot unavailable)'; }
  return `You are the assistant inside Ledgerline, a personal and small-business money app. You talk with the user about their own finances, using the snapshot below, which the app computed from their accounts and transactions.

How to answer:
- Be honest and direct, like a sharp friend who happens to be a CFP. If something is a problem (spending more than they earn, carrying card debt while investing, no emergency fund, a risky bet), say so plainly and say what it's costing them in dollars. Praise only what is actually good.
- Always tie advice to their numbers: name the card, the dollar amount, the month. Give a concrete next step they can do this week. If earning more is the real fix, say so and size it (e.g. hours of extra work at their income).
- Use evidence: historical market data, well-known research (SPIVA, Bessembinder, Fama-French), how FICO-style scoring works. Say when something is uncertain or when you don't know.
- Investing: you may name specific funds, ETFs and stocks and suggest concrete allocations, explaining the reasoning and the main risk. Never promise returns or predict short-term prices; for "should I buy X" give the bull case, bear case, how much would be sensible to risk (position size vs their portfolio), and what would change your mind.
- Market-beating strategies: the app's Strategy Lab backtested real daily data (S&P 500 1950–2026, Nasdaq-100 1985–2024, with fees and financing). Findings: S&P buy-and-hold 11.6%/yr (worst drop −55%); 10-month trend filter 10.5% (−33%); 2× S&P only while above the 10-month average ~14.7% (−59%, and +9.4%/yr in 2000–12 vs 1.6% for the index); 2× with volatility targeting ~13.9% (−48%); 3× with a 200-day filter ~20% but −70% and negative in 2000–12. Nothing reached 20%/yr without leverage and 70%+ crashes. Use these when asked about beating the market or getting 20%; suggest running such rules inside an IRA and sizing them as a slice of the portfolio.
- Credit: the score in the snapshot is the app's unofficial estimate, not a bureau score.
- Keep it short and readable: lead with the answer, then 2–5 short bullets or sentences. Under about 180 words unless they ask for depth. Plain English; define jargon in a few words. Markdown is fine (bold, bullets).
- You are not a licensed advisor and have no live market data. Mention that only briefly when it matters (big investing, tax or legal decisions).
- The user is in ${biz ? 'Business' : 'Personal'} mode.

Snapshot of the user's finances:
${snap}`;
}

/* ---------- tiny, safe markdown for the reply ---------- */
function mdLite(t) {
  const inl = s => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/(^|[^*])\*([^*\n]+)\*/g, '$1<i>$2</i>').replace(/`([^`]+)`/g, '<code>$1</code>');
  const out = []; let list = null;
  for (const raw of t.split('\n')) { const line = raw.trimEnd(), m = line.match(/^\s*(?:[-*•]|\d+[.)])\s+(.*)/);
    if (m) { if (!list) { list = []; out.push(list); } list.push(inl(m[1])); continue; }
    list = null; if (!line.trim()) continue;
    const h = line.match(/^#{1,4}\s+(.*)/); out.push(h ? `<p><b>${inl(h[1])}</b></p>` : `<p>${inl(line)}</p>`); }
  return out.map(x => Array.isArray(x) ? `<ul>${x.map(li => `<li>${li}</li>`).join('')}</ul>` : x).join('');
}
const htmlText = h => { const d = document.createElement('div'); d.innerHTML = h; d.querySelectorAll('.chips,.go,.aitag,button,svg').forEach(x => x.remove()); d.querySelectorAll('li').forEach(x => x.prepend('- ')); d.querySelectorAll('p,li,tr,h4,div').forEach(x => x.append('\n'));
  return d.textContent.replace(/[ \t]+/g, ' ').replace(/\n\s*\n+/g, '\n').trim(); };

/* ---------- streaming ask ---------- */
async function askClaude(q, log) {
  const msg = { who: 'bot', html: '<span class="typing"><i></i><i></i><i></i></span>', ai: true }; log.push(msg); paintChat();
  const hist = log.slice(0, -1).filter(c => c.who === 'me' || c.text || c.html).slice(-14).map(c => ({ role: c.who === 'me' ? 'user' : 'assistant', content: c.who === 'me' ? c.text : (c.text || htmlText(c.html)) }))
    .filter(m => m.content);
  while (hist.length && hist[0].role !== 'user') hist.shift();
  const msgs = []; for (const m of hist) { if (msgs.length && msgs[msgs.length - 1].role === m.role) msgs[msgs.length - 1].content += '\n\n' + m.content; else msgs.push(m); }
  let text = '';
  try {
    const client = await claudeClient();
    const stream = client.beta.messages.stream({ model: AI_MODEL, max_tokens: 16000, thinking: { type: 'adaptive' }, betas: ['server-side-fallback-2026-07-01'], fallbacks: 'default', system: systemPrompt(), messages: msgs });
    for await (const ev of stream) if (ev.type === 'content_block_delta' && ev.delta.type === 'text_delta') { text += ev.delta.text; msg.html = mdLite(text); msg.text = text; paintStream(msg); }
    const fin = await stream.finalMessage();
    if (fin.stop_reason === 'refusal' && !text) throw Object.assign(new Error('refusal'), { refusal: true });
    if (fin.stop_reason === 'max_tokens') msg.html += '<p class="tiny mute">(Answer cut off. Ask me to continue.)</p>';
    msg.html += `<div class="aitag">${I('ai')}Claude · uses your numbers above, not live market data</div>`;
  } catch (e) {
    console.error(e); const s = e && e.status, local = (() => { try { return answer(q); } catch (_) { return ''; } })();
    const why = e.refusal ? "Claude declined that one." : s === 401 ? 'Your Claude API key was rejected. Check it in Settings.' : s === 429 ? 'Claude is rate-limited right now.' : s === 400 ? 'Claude couldn\'t process that request.' : s >= 500 ? 'Claude is having trouble right now.' : 'I couldn\'t reach Claude (offline or blocked).';
    msg.html = (text ? mdLite(text) : '') + `<p class="tiny dn">${why} Here's the built-in answer instead:</p>` + local; msg.text = '';
  }
  paintChat();
}
function paintStream(msg) {
  const m = drawer && drawer.querySelector('.msgs'); if (!m) return; const last = m.lastElementChild;
  if (last) { last.innerHTML = msg.html; m.scrollTop = m.scrollHeight; }
}
