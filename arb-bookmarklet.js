(()=>{
/* Arb checker: run on kalshi.com. Reads live Kalshi and Polymarket US BTC 15-min prices every 3 s. */
const ID='desk-arb';const o=document.getElementById(ID);if(o){o.remove();clearInterval(window.__deskArb);return;}
const ET='America/New_York',feeK=p=>0.07*p*(1-p);let coef=0.11;try{coef=+localStorage.getItem('desk_arb_fee')||0.11;}catch(e){}const feeP=p=>coef*p*(1-p);
const j=async u=>{const r=await fetch(u,{cache:'no-store'});if(!r.ok)throw new Error(r.status);return r.json();};
const c=x=>Math.round(x*100);
const parts=t=>{const f=new Intl.DateTimeFormat('en-US',{timeZone:ET,year:'2-digit',month:'short',day:'2-digit',hour:'2-digit',minute:'2-digit',hour12:false});const q={};for(const p of f.formatToParts(new Date(t*1000)))q[p.type]=p.value;if(q.hour==='24')q.hour='00';return q;};
const d=document.createElement('div');d.id=ID;
d.style.cssText='position:fixed;top:max(10px,env(safe-area-inset-top));right:10px;z-index:2147483647;width:340px;max-width:calc(100vw - 20px);background:#0f1317;color:#eef2f7;font:14px/1.45 -apple-system,system-ui,sans-serif;border:1px solid #2b333c;border-radius:16px;box-shadow:0 12px 36px rgba(0,0,0,.5);padding:14px;text-align:left';
document.body.appendChild(d);
let budget=100;try{budget=+localStorage.getItem('desk_arb_budget')||100;}catch(e){}
async function run(){
  const now=Math.floor(Date.now()/1000),st=now-now%900,en=st+900,left=en-now,p=parts(en);
  const tk=`KXBTC15M-${p.year}${p.month.toUpperCase()}${p.day}${p.hour}${p.minute}-${p.minute}`;
  let K=null,Pm=null,err='';
  try{const m=(await j(`https://api.elections.kalshi.com/trade-api/v2/markets/${tk}`)).market;K={up:+m.yes_ask_dollars,dn:+m.no_ask_dollars,upSz:+m.yes_ask_size_fp||0,dnSz:+m.yes_bid_size_fp||0};}catch(e){err+='Kalshi prices need this to run on kalshi.com. ';}
  try{const d_=new Date(st*1000),z=n=>String(n).padStart(2,'0'),us=`${d_.getUTCFullYear()}-${z(d_.getUTCMonth()+1)}-${z(d_.getUTCDate())}-${z(d_.getUTCHours())}${z(d_.getUTCMinutes())}z`;
    const e=await j(`https://gateway.polymarket.us/v1/events/slug/btc-updown-15m-${us}`);const E=e.event||e,slug=E.markets[0].slug;
    const md=(await j(`https://gateway.polymarket.us/v1/markets/${slug}/bbo?_=${Date.now()}`)).marketData||{};const v=x=>x&&x.value!=null?+x.value:null;
    Pm={up:v(md.longQuote)??v(md.bestAsk),dn:v(md.shortQuote)??(v(md.bestBid)!=null?1-v(md.bestBid):null),upSz:+md.askShares||0,dnSz:+md.bidShares||0};}catch(e){err+='Polymarket US unavailable. ';}
  let h=`<div style="display:flex;justify-content:space-between;align-items:center"><b style="font-size:15px">Arb · BTC 15-min</b><span style="color:#8b98a9;font:600 13px ui-monospace,monospace">${Math.floor(left/60)}:${String(left%60).padStart(2,'0')} left</span><button id="arbx" style="background:none;border:0;color:#8b98a9;font-size:22px;cursor:pointer">×</button></div>`;
  h+=`<div style="display:grid;grid-template-columns:1fr 1fr;gap:6px;margin:10px 0;font:600 13px ui-monospace,monospace">
    <div style="background:#161c24;border-radius:10px;padding:8px">Kalshi<br>Up ${K?c(K.up)+'¢':'—'} · Down ${K?c(K.dn)+'¢':'—'}</div>
    <div style="background:#161c24;border-radius:10px;padding:8px">Polymarket US<br>Up ${Pm&&Pm.up!=null?c(Pm.up)+'¢':'—'} · Down ${Pm&&Pm.dn!=null?c(Pm.dn)+'¢':'—'}</div></div>`;
  const combos=[];
  if(K&&Pm&&Pm.dn!=null&&K.up>0.02&&K.up<0.98)combos.push({t:`Kalshi <b style="color:#34d399">UP</b> ${c(K.up)}¢ + Polymarket <b style="color:#fb7185">DOWN</b> ${c(Pm.dn)}¢`,cost:K.up+feeK(K.up)+Pm.dn+feeP(Pm.dn),sz:K.upSz,psz:Pm.dnSz});
  if(K&&Pm&&Pm.up!=null&&K.dn>0.02&&K.dn<0.98)combos.push({t:`Kalshi <b style="color:#fb7185">DOWN</b> ${c(K.dn)}¢ + Polymarket <b style="color:#34d399">UP</b> ${c(Pm.up)}¢`,cost:K.dn+feeK(K.dn)+Pm.up+feeP(Pm.up),sz:K.dnSz,psz:Pm.upSz});
  combos.sort((a,b)=>a.cost-b.cost);const b=combos[0];
  if(left<90)h+=`<div style="font:800 22px -apple-system;color:#8b98a9">Too late</div><div style="color:#8b98a9">Under 90 s left. Next window in ${Math.floor(left/60)}:${String(left%60).padStart(2,'0')}.</div>`;
  else if(!b)h+=`<div style="font:800 22px -apple-system;color:#8b98a9">Waiting for prices</div><div style="color:#8b98a9">${err||'No recent Polymarket trades on one side.'}</div>`;
  else{const prof=1-b.cost,pairs=Math.floor(budget/b.cost);
    if(prof>=0.02)h+=`<div style="font:800 30px -apple-system;color:#34d399">ARB +${(100*prof).toFixed(1)}¢</div><div style="margin:4px 0">${b.t}</div><div style="color:#c9d3df">Cost ${(100*b.cost).toFixed(1)}¢ a pair with fees. $${budget} → <b>${pairs} of each</b>, profit ≈ <b>$${(pairs*prof).toFixed(2)}</b>.${b.sz?` For sale: Kalshi ${Math.floor(b.sz)}, Polymarket US ${Math.floor(b.psz||0)}.`:''}</div><div style="color:#8b98a9;font-size:12px;margin-top:6px">Same number of contracts on both. Kalshi first, then Polymarket US within seconds. Both settle on the same BRTI average.</div>`;
    else h+=`<div style="font:800 22px -apple-system;color:#8b98a9">No arb (${(100*b.cost).toFixed(1)}¢)</div><div style="color:#8b98a9">Best pair costs ${(100*b.cost).toFixed(1)}¢ with fees${prof>0?' (gap too thin)':''}. Checking every 3 s.</div>`;}
  h+=`<div style="display:flex;gap:8px;align-items:center;margin-top:10px;color:#8b98a9;font-size:12px">Budget $<input id="arbb" value="${budget}" inputmode="decimal" style="width:70px;font:16px -apple-system;background:#0a0e14;color:#eef2f7;border:1px solid #2b333c;border-radius:8px;padding:4px 6px"><select id="arbf" style="margin-left:auto;font:13px -apple-system;background:#0a0e14;color:#eef2f7;border:1px solid #2b333c;border-radius:8px;padding:4px"><option value="0.11" ${coef==0.11?'selected':''}>App fee</option><option value="0.02085" ${coef==0.02085?'selected':''}>API fee</option></select></div>
  <div style="color:#5b6676;font-size:11px;margin-top:6px">Fees included: Kalshi 0.07, Polymarket US ${coef==0.11?'app 0.11':'API ≈0.021'}. Not financial advice.</div>`;
  const a=document.activeElement&&(document.activeElement.id==='arbb'||document.activeElement.id==='arbf');if(a)return;
  d.innerHTML=h;d.querySelector('#arbx').onclick=()=>{d.remove();clearInterval(window.__deskArb);};
  const bi=d.querySelector('#arbb');bi.onchange=()=>{budget=Math.max(1,+bi.value||100);try{localStorage.setItem('desk_arb_budget',budget);}catch(e){}run();};const fs=d.querySelector('#arbf');fs.onchange=()=>{coef=+fs.value;try{localStorage.setItem('desk_arb_fee',coef);}catch(e){}fs.blur();run();};
}
d.innerHTML='Loading…';run();clearInterval(window.__deskArb);window.__deskArb=setInterval(run,3000);
})();
