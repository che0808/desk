(()=>{
/* Up/Down Desk v4: Polymarket BTC + ETH up/down (15m, 1h) live assessor. Tap to open, tap again to close. */
const ID='bd-desk';const SA=!!window.__deskStandalone;const old=document.getElementById(ID);
if(old){old.remove();try{window.__bdStop();}catch(e){}return;}
const ET='America/New_York',SPAN={'15m':900,'1h':3600},FEE=0.003;
const TABS={'BTC 15m':['btc','15m'],'BTC 1h':['btc','1h'],'ETH 15m':['eth','15m'],'ETH 1h':['eth','1h']};
const ls={get:k=>{try{return localStorage.getItem(k);}catch(e){return null;}},set:(k,v)=>{try{localStorage.setItem(k,v);}catch(e){}}};
let TAB=ls.get('bd_tab2');if(!TABS[TAB])TAB='BTC 15m';const COIN=()=>TABS[TAB][0],KIND=()=>TABS[TAB][1],CN=()=>COIN().toUpperCase();let SHOW=ls.get('bd_more')==='1';
const j=async(u,o)=>{const r=await fetch(u,Object.assign({cache:'no-store'},o||{}));if(!r.ok)throw new Error(r.status);return r.json();};
const c=x=>Math.round(x*100),$=n=>'$'+(Math.abs(n)<10000?n.toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:2}):Math.round(n).toLocaleString()),$2=n=>'$'+n.toLocaleString(undefined,{minimumFractionDigits:2,maximumFractionDigits:2});
const sg=n=>(n>=0?'+':'−')+(Math.abs(n)<100&&COIN()==='eth'?'$'+Math.abs(n).toFixed(2):'$'+Math.abs(Math.round(n)).toLocaleString());
const mm=s=>{s=Math.max(0,Math.floor(s));return `${Math.floor(s/60)}:${String(s%60).padStart(2,'0')}`;};
const Phi=z=>{const t=1/(1+0.2316419*Math.abs(z)),d=0.3989423*Math.exp(-z*z/2),p=d*t*(0.3193815+t*(-0.3565638+t*(1.781478+t*(-1.821256+t*1.330274))));return z>0?1-p:p;};
const PhiInv=p=>{let lo=-8,hi=8;for(let i=0;i<60;i++){const m=(lo+hi)/2;if(Phi(m)<p)lo=m;else hi=m;}return (lo+hi)/2;};
const etTime=t=>new Date(t*1000).toLocaleTimeString('en-US',{timeZone:ET,hour:'numeric',minute:'2-digit'});
const nowS=()=>Date.now()/1000;
/* ---------- state ---------- */
const newS=()=>({cb:null,cbAt:0,cs:[],trades:[],flow:0.5,fund:null,v1:null,pm:{},tgt:{},samp:[]});
const SC={btc:newS(),eth:newS()},CLS={btc:{px:null,at:0,hist:[]},eth:{px:null,at:0,hist:[]}};
let S=SC[COIN()],CL=CLS[COIN()];const useCoin=()=>{S=SC[COIN()];CL=CLS[COIN()];};
const timers=[];let ws=null;
window.__bdStop=()=>{timers.forEach(clearInterval);try{ws&&ws.close();}catch(e){}};
/* ---------- Chainlink live feed (what Polymarket settles on) ---------- */
function clStart(){try{
  ws=new WebSocket('wss://ws-live-data.polymarket.com');
  ws.onopen=()=>{ws.send(JSON.stringify({action:'subscribe',subscriptions:[{topic:'crypto_prices_chainlink',type:'*',filters:'{"symbol":"btc/usd"}'},{topic:'crypto_prices_chainlink',type:'*',filters:'{"symbol":"eth/usd"}'}]}));};
  ws.onmessage=m=>{let o;try{o=JSON.parse(m.data);}catch(e){return;}const p=o&&o.payload;if(!p)return;
    const sym=String(p.symbol||'').toLowerCase().slice(0,3);const L=CLS[sym];if(!L)return;
    for(const q of (Array.isArray(p.data)?p.data:[p])){const v=+(q.value??q.price),t0=+(q.timestamp??o.timestamp);if(!(v>0&&t0>0))continue;const t=t0>1e12?t0/1000:t0;
      L.hist.push([t,v]);if(t>=L.at){L.at=t;L.px=v;}
      for(const sp of [900,3600]){const st=Math.floor(t/sp)*sp;if(t-st<=2){const k=`bd_cl_${sym}_${sp}_${st}`;if(!ls.get(k))ls.set(k,String(v));}}}
    if(L.hist.length>4000)L.hist=L.hist.slice(-3000);};
  ws.onclose=()=>{setTimeout(()=>{if(document.getElementById(ID))clStart();},3000);};
  timers.push(setInterval(()=>{try{ws.readyState===1&&ws.send('PING');}catch(e){}},5000));
}catch(e){}}
const clLive=()=>CL.px&&nowS()-CL.at<15;
const price=()=>clLive()?CL.px:S.cb;
/* ---------- fetchers ---------- */
async function fetchFast(){
  const S=SC[COIN()],P=CN()+'-USD';
  try{const [tk,tr]=await Promise.all([j(`https://api.exchange.coinbase.com/products/${P}/ticker?_=`+Date.now()),j(`https://api.exchange.coinbase.com/products/${P}/trades?limit=1000&_=`+Date.now())]);
    S.cb=+tk.price;S.cbAt=nowS();let b=0,s=0;const pts=[];
    for(const x of tr){const q=+x.size;if(x.side==='sell')b+=q;else s+=q;pts.push([Date.parse(x.time)/1000,+x.price]);}
    S.flow=b/(b+s);S.trades=pts.reverse();}catch(e){}
  try{await pmFetch(COIN(),KIND());}catch(e){}
}
async function fetchSlow(){
  const S=SC[COIN()],P=CN()+'-USD',H=CN();
  try{const cs=await j(`https://api.exchange.coinbase.com/products/${P}/candles?granularity=60&_=`+Date.now());cs.sort((a,b)=>a[0]-b[0]);S.cs=cs;
    const cl=cs.slice(-31).map(r=>r[4]);let q=0;for(let i=1;i<cl.length;i++)q+=Math.log(cl[i]/cl[i-1])**2;S.v1=Math.sqrt(q/(cl.length-1));}catch(e){}
  try{const h=await j('https://api.hyperliquid.xyz/info',{method:'POST',headers:{'Content-Type':'application/json'},body:'{"type":"metaAndAssetCtxs"}'});const i=h[0].universe.findIndex(u=>u.name===H);S.fund=+h[1][i].funding;}catch(e){}
}
async function pmFetch(coin,kind){
  const S=SC[coin],sp=SPAN[kind],now=nowS(),st=Math.floor(now/sp)*sp,key=kind+st;
  let ev=S.pm[key];
  if(!ev){const e=await j(`https://gamma-api.polymarket.com/events?slug=${coin}-updown-${kind}-${st}`);if(!e.length)return;ev=S.pm[key]={cid:e[0].markets[0].conditionId};}
  const r=await j(`https://data-api.polymarket.com/v2/trades?conditionId=${ev.cid}&limit=40&_=${Date.now()}`);
  const tr=(r.data||[]).filter(x=>now-x.timestamp<120).slice(0,7);
  if(tr.length){const ups=tr.map(x=>x.outcome==='Up'?+x.price:1-(+x.price)).sort((a,b)=>a-b);ev.up=ups[Math.floor(ups.length/2)];ev.age=now-tr[0].timestamp;ev.at=now;}
  await resolveTarget(coin,kind,st);
}
/* ---------- target: never ask ---------- */
const VARIANT={'15m':['fifteen','fifteenminute','fifteenMinute','15m'],'1h':['hourly','onehour','1h']};
async function resolveTarget(coin,kind,st){
  const S=SC[coin],sp=SPAN[kind],k=`bd_tgt_${coin}_${kind}_${st}`,T=S.tgt[k];
  if(T&&T.exact)return;
  const saved=ls.get(k);if(saved){S.tgt[k]={v:+saved,exact:true,src:'saved'};return;}
  const cl=ls.get(`bd_cl_${coin}_${sp}_${st}`);
  if(T&&nowS()-T.tried<10)return;S.tgt[k]=Object.assign(T||{},{tried:nowS()});
  /* 1. Polymarket official (published for windows that started at this time) */
  for(const kk of ['5m','15m']){try{const e=await j(`https://gamma-api.polymarket.com/events?slug=${coin}-updown-${kk}-${st}`);const p=e.length&&e[0].eventMetadata&&e[0].eventMetadata.priceToBeat;
    if(p){S.tgt[k]={v:+p,exact:true,src:'official'};ls.set(k,String(p));return;}}catch(x){}}
  /* 2. Polymarket site price endpoint (works when this runs on polymarket.com) */
  const iso=t=>new Date(t*1000).toISOString();
  for(const v of VARIANT[kind]){try{const o=await j(`${location.origin.includes('polymarket')?location.origin:'https://polymarket.com'}/api/crypto/crypto-price?symbol=${coin.toUpperCase()}&eventStartTime=${encodeURIComponent(iso(st))}&variant=${v}&endDate=${encodeURIComponent(iso(st+sp))}`);
    const p=o&&(o.openPrice??(o.data&&o.data.openPrice));if(p){S.tgt[k]={v:+p,exact:true,src:'official'};ls.set(k,String(p));return;}}catch(x){}}
  /* 3. Chainlink tick captured at the start while open */
  if(cl){S.tgt[k]={v:+cl,exact:true,src:'live feed'};return;}
}
function target(kind,st,up,px,sd){
  const T=S.tgt[`bd_tgt_${COIN()}_${kind}_${st}`];if(T&&T.exact)return T;
  if(up!=null&&px&&sd&&up>0.03&&up<0.97)return {v:px/Math.exp(PhiInv(up)*sd),exact:false,src:'implied by the market'};
  return null;
}
function series(t0){const pts=[];for(const x of S.cs)if(x[0]+60>=t0&&x[0]+60<=nowS())pts.push([x[0]+60,x[4]]);
  for(const a of [S.trades,CL.hist,S.samp])for(const p of a)if(p[0]>=t0)pts.push(p);pts.sort((a,b)=>a[0]-b[0]);return pts;}
function pxAt(t){const pts=series(t-120);let best=null;for(const p of pts){if(p[0]<=t)best=p;else break;}return best?best[1]:null;}
function momentum(px,v1){const now=nowS(),p1=pxAt(now-60),p3=pxAt(now-180);
  const d1=p1?px-p1:0,d3=p3?px-p3:0,u=v1*px;/* thresholds from the 90-day test: 10% most extreme moves */
  return {d1,d3,fast1:p1&&d1<=-1.30*u,fast3:p3&&d3<=-2.31*u,up1:p1&&d1>=1.30*u,up3:p3&&d3>=2.31*u};}
/* ---------- assessment ---------- */
function assess(){
  useCoin();const coin=COIN(),kind=KIND(),sp=SPAN[kind],now=nowS(),st=Math.floor(now/sp)*sp,left=st+sp-now,px=price();
  const ev=S.pm[kind+st]||{},up=ev.at&&now-ev.at<30?ev.up:null;
  const v1=S.v1||0.0007,sd=v1*Math.sqrt(Math.max(left,15)/60);
  const T=px?target(kind,st,up,px,sd):null;
  const A={kind,sp,st,left,px,up,T,sd,usd1:v1*(px||0)};
  if(!px)return Object.assign(A,{act:'SKIP',why:'Loading prices…'});
  if(!T)return Object.assign(A,{act:'SKIP',why:'Waiting for the first trades in this window.'});
  A.fairUp=Phi(Math.log(px/T.v)/sd);A.dist=px-T.v;
  if(up==null)return Object.assign(A,{act:'SKIP',why:'No trades in the last 30 seconds, so no reliable price.'});
  const upAsk=Math.min(0.99,up+0.01),dnAsk=Math.min(0.99,1-up+0.01);A.upAsk=upAsk;A.dnAsk=dnAsk;
  /* 1h patterns first */
  if(kind==='1h'&&coin==='btc'){
    const fav=upAsk>=0.90&&upAsk<=0.98?'Up':dnAsk>=0.90&&dnAsk<=0.98?'Down':null;
    if(fav&&left>=900&&left<=1740)return Object.assign(A,{act:'BUY',side:fav,pay:fav==='Up'?upAsk:dnAsk,hold:true,conf:'Medium',why:'Near-certain side with 15–29 min left. This pattern made money in 90 days of past data (+0.7–1.9¢ a contract).'});
    const h60=Math.max(...S.cs.filter(x=>x[0]>=now-3600&&x[0]<now-120).map(x=>x[2]));
    if(left>2400&&px>h60&&dnAsk>=0.10&&dnAsk<=0.90)return Object.assign(A,{act:'BUY',side:'Down',pay:dnAsk+0.01,tp:dnAsk+0.04,conf:'Medium',why:`BTC broke above its 60-min high (${$(h60)}) early in the hour. This fade made +4.7¢ a contract in past data.`});
  }
  const minLeft={'15m':90,'1h':240}[kind];
  if(left<minLeft)return Object.assign(A,{act:'SKIP',why:`Too late in this window. Next one starts ${etTime(st+sp)}.`});
  A.mom=momentum(px,v1);
  let skipWhy=null;
  if(T.exact){
    const evUp=A.fairUp-upAsk-FEE*upAsk,evDn=(1-A.fairUp)-dnAsk-FEE*dnAsk;A.evUp=evUp;A.evDn=evDn;
    const side=evUp>=evDn?'Up':'Down',ev1=Math.max(evUp,evDn),pay=side==='Up'?upAsk:dnAsk,fair=side==='Up'?A.fairUp:1-A.fairUp;
    const z=Math.log(px/T.v)/sd,unc=clLive()?0:0.3989*Math.exp(-z*z/2)*0.00035/sd;/* Coinbase can sit ~0.035% off the settlement feed */
    const need={'15m':0.03,'1h':0.03}[kind]+unc;
    if(ev1>=need&&pay>=0.05&&pay<=0.95){
      const against=(side==='Up'&&S.flow<0.38)||(side==='Down'&&S.flow>0.62);
      const cut=side==='Up'?px-1.5*A.usd1:px+1.5*A.usd1;
      return Object.assign(A,{act:'BUY',side,pay:Math.min(pay+0.01,fair-need+0.01),tp:Math.min(0.97,fair+0.03),cut,ev:ev1,conf:'Low',against,
        why:`My odds ${c(fair)}% vs price ${c(pay)}¢: about +${c(ev1)}¢ expected per contract.`});}
    skipWhy=`Price is fair (my odds Up ${c(A.fairUp)}% vs market ${c(up)}¢). No profit after fees.`;
  }else skipWhy='Need the exact target for a price call. Type it in below, or wait and it locks in by itself.';
  /* momentum: tested on 90 days of Polymarket 15-min (hold Down after a hard drop: about +2c, both halves positive) */
  const M=A.mom;
  if(coin==='btc'&&kind==='15m'&&dnAsk>=0.10&&dnAsk<=0.90&&(M.fast1||(M.fast3&&left>600))){
    const drop=M.fast1?`${sg(M.d1)} in the last minute`:`${sg(M.d3)} in the last 3 minutes`;
    return Object.assign(A,{act:'BUY',side:'Down',pay:Math.min(0.92,dnAsk+0.02),hold:true,conf:'Low',momentum:true,
      why:`Momentum: BTC fell ${drop}. In 90 days of past data, buying Down after a drop like this and holding made about +2¢ a contract (won 62–77%). Selling early lost money, so hold.`});}
  if(coin==='btc'&&kind==='15m'&&(M.up1||M.up3))skipWhy+=' BTC is rising fast, but buying Up on spikes lost money in past data.';
  return Object.assign(A,{act:'SKIP',why:skipWhy});
}
/* ---------- chart ---------- */
function chart(A){
  const W=320,H=120,pad=4,now=nowS(),t0=A.st,t1=A.st+A.sp;
  const pts=series(t0);
  if(pts.length<2)return '';
  const tv=A.T?A.T.v:null;let lo=Math.min(...pts.map(p=>p[1])),hi=Math.max(...pts.map(p=>p[1]));
  if(tv){lo=Math.min(lo,tv);hi=Math.max(hi,tv);}const m=(hi-lo)*0.12+(hi*0.00008);lo-=m;hi+=m;
  const X=t=>pad+(W-2*pad)*(t-t0)/(t1-t0),Y=v=>pad+(H-2*pad)*(1-(v-lo)/(hi-lo));
  const step=Math.max(1,Math.floor(pts.length/220));let dpath='';
  pts.forEach((p,i)=>{if(i%step&&i!==pts.length-1)return;dpath+=(dpath?'L':'M')+X(p[0]).toFixed(1)+' '+Y(p[1]).toFixed(1);});
  const last=pts[pts.length-1],col=tv==null?'#e8edf2':last[1]>=tv?'#4ade80':'#f87171';
  return `<svg viewBox="0 0 ${W} ${H}" width="100%" style="display:block;margin:8px 0 2px;background:#0b0f13;border-radius:8px">
   ${tv?`<line x1="${pad}" x2="${W-pad}" y1="${Y(tv)}" y2="${Y(tv)}" stroke="#94a3b8" stroke-dasharray="4 4" stroke-width="1"/><text x="${W-pad-2}" y="${Y(tv)-4}" fill="#94a3b8" font-size="10" text-anchor="end">target ${$(tv)}</text>`:''}
   <line x1="${X(now)}" x2="${X(now)}" y1="${pad}" y2="${H-pad}" stroke="#334155" stroke-width="1"/>
   <path d="${dpath}" fill="none" stroke="${col}" stroke-width="2" stroke-linejoin="round"/>
   <circle cx="${X(last[0])}" cy="${Y(last[1])}" r="3.5" fill="${col}"/>
   <text x="${pad+2}" y="${H-pad-3}" fill="#64748b" font-size="10">${etTime(t0)}</text><text x="${W-pad-2}" y="${H-pad-3}" fill="#64748b" font-size="10" text-anchor="end">${etTime(t1)}</text></svg>`;
}
/* ---------- log ---------- */
function logCall(A){const a=JSON.parse(ls.get('bd_calls')||'[]'),m=`PM-${COIN()}-${A.kind}-${A.st}`;if(a.some(x=>x.market===m))return;
  a.push({time:new Date().toISOString(),market:m,side:A.side,price:A.pay,fair:A.side==='Up'?A.fairUp:1-A.fairUp,target:A.T&&A.T.v});ls.set('bd_calls',JSON.stringify(a.slice(-500)));}
function exportCalls(){const a=JSON.parse(ls.get('bd_calls')||'[]');const csv=['time,market,side,price,fair,target'].concat(a.map(x=>[x.time,x.market,x.side,x.price,x.fair,x.target].join(','))).join('\n');
  (navigator.clipboard?navigator.clipboard.writeText(csv):Promise.reject()).then(()=>alert(a.length+' calls copied. Paste them to Claude for scoring.'),()=>prompt('Copy your call log:',csv));}
/* ---------- render ---------- */
const d=document.createElement('div');d.id=ID;
d.style.cssText='position:fixed;top:max(10px,env(safe-area-inset-top));right:10px;z-index:2147483647;width:360px;max-width:calc(100vw - 20px);max-height:calc(100vh - 20px);overflow:auto;-webkit-overflow-scrolling:touch;background:#0f1317;color:#e8edf2;font:15px/1.45 -apple-system,system-ui,sans-serif;border:1px solid #2b333c;border-radius:14px;box-shadow:0 10px 32px rgba(0,0,0,.5);padding:12px 14px;text-align:left';
if(SA)d.style.cssText='max-width:520px;margin:0 auto;background:#0f1317;color:#e8edf2;font:16px/1.45 -apple-system,system-ui,sans-serif;padding:max(14px,env(safe-area-inset-top)) max(16px,env(safe-area-inset-right)) max(24px,env(safe-area-inset-bottom)) max(16px,env(safe-area-inset-left));text-align:left';
document.body.appendChild(d);
const body=document.createElement('div'),tbox=document.createElement('div');d.append(body,tbox);
tbox.style.cssText='margin-top:10px;padding-top:10px;border-top:1px solid #2b333c';
tbox.innerHTML='<div data-l style="font-size:13px;color:#93a4b5;margin-bottom:6px">Target from your app</div><div style="display:flex;gap:8px"><input data-i type="text" inputmode="decimal" placeholder="e.g. 59523.81" style="flex:1;min-width:0;font:16px -apple-system,system-ui;padding:8px 10px;border-radius:8px;border:1px solid #334155;background:#0b0f13;color:#e8edf2"><button data-s style="background:#1e3a5f;color:#e8edf2;border:1px solid #60a5fa;border-radius:8px;min-height:40px;padding:0 14px;font:600 14px -apple-system,system-ui;cursor:pointer">Set</button></div>';
const inp=tbox.querySelector('[data-i]'),lab=tbox.querySelector('[data-l]');
function setTarget(){const v=parseFloat(String(inp.value).replace(/[$,\s]/g,''));if(!(v>10)){inp.style.borderColor='#f87171';return;}
  const sp=SPAN[KIND()],st=Math.floor(nowS()/sp)*sp,k=`bd_tgt_${COIN()}_${KIND()}_${st}`;ls.set(k,String(v));S.tgt[k]={v,exact:true,src:'you entered'};inp.value='';inp.blur();inp.style.borderColor='#334155';render();}
tbox.querySelector('[data-s]').onclick=setTarget;inp.onkeydown=e=>{if(e.key==='Enter')setTarget();};
const dim=s=>`<span style="color:#93a4b5">${s}</span>`;
const btn='background:#1a2028;color:#e8edf2;border:1px solid #334155;border-radius:8px;min-height:36px;padding:0 12px;font:600 13px -apple-system,system-ui;cursor:pointer';
function render(){
  useCoin();const px=price();if(px&&(!S.samp.length||nowS()-S.samp[S.samp.length-1][0]>=1))S.samp.push([nowS(),px]);if(S.samp.length>4000)S.samp=S.samp.slice(-3000);
  const A=assess();const name=CN()+' '+{'15m':'15-min','1h':'1-hour'}[A.kind];
  let big,col,lines=[];
  if(A.act==='BUY'){big='BUY '+A.side.toUpperCase();col=A.side==='Up'?'#4ade80':'#f87171';
    lines.push(`Pay up to <b>${c(A.pay)}¢</b>`);
    lines.push(A.hold?'Hold it to the end':`Sell at <b>${c(A.tp)}¢</b>, or hold to the end`);
    if(A.cut)lines.push(`Get out if ${CN()} goes ${A.side==='Up'?'below':'above'} <b>${$(A.cut)}</b>`);
    lines.push(`Confidence: <b>${A.conf}</b>${A.ev?` · expected <b>+${c(A.ev)}¢</b> per contract`:''}`);
    if(A.against)lines.push('<span style="color:#facc15">Traders are pushing the other way. Go smaller.</span>');
    logCall(A);
  }else{big='SKIP';col='#94a3b8';lines.push(A.why);}
  let h=`<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px"><b style="font-size:15px">Up/Down Desk</b>${SA?'':'<button data-a="c" style="background:none;border:0;color:#93a4b5;font-size:24px;line-height:1;cursor:pointer;padding:0 4px">×</button>'}</div>
  <div style="display:grid;grid-template-columns:1fr 1fr 1fr 1fr;gap:6px;margin-bottom:10px">${Object.keys(TABS).map(t=>`<button data-tab="${t}" style="min-width:0;padding:0;min-height:36px;border-radius:8px;border:1px solid ${t===TAB?'#60a5fa':'#334155'};background:${t===TAB?'#1e3a5f':'#1a2028'};color:#e8edf2;font:600 13px -apple-system,system-ui;cursor:pointer">${t}</button>`).join('')}</div>
  <div style="display:flex;justify-content:space-between">${dim(`${name} · ${etTime(A.st)}–${etTime(A.st+A.sp)}`)}<b>${mm(A.left)} left</b></div>
  <div style="display:flex;justify-content:space-between;align-items:baseline;margin-top:4px"><span style="font:700 20px -apple-system,system-ui">${px?$2(px):'—'}</span>${A.T?`<span style="color:${A.dist>=0?'#4ade80':'#f87171'};font-weight:600">${sg(A.dist)} vs target</span>`:''}</div>
  ${chart(A)}
  ${A.mom?`<div style="font-size:13px;color:#93a4b5">Momentum: <b style="color:${A.mom.d1<0?'#f87171':'#4ade80'}">${sg(A.mom.d1)}</b> last 1 min · <b style="color:${A.mom.d3<0?'#f87171':'#4ade80'}">${sg(A.mom.d3)}</b> last 3 min${A.mom.fast1||A.mom.fast3?' · <b style="color:#f87171">falling hard</b>':A.mom.up1||A.mom.up3?' · <b style="color:#4ade80">rising hard</b>':''}</div>`:''}
  <div style="font:800 32px/1.1 -apple-system,system-ui;color:${col};margin:8px 0 4px">${big}</div>
  ${lines.map(l=>`<div style="margin:3px 0">${l}</div>`).join('')}`;
  if(A.act==='BUY'&&A.why)h+=`<div style="margin-top:4px;font-size:13px">${dim(A.why)}</div>`;
  if(SHOW){h+=`<div style="margin-top:10px;padding-top:8px;border-top:1px solid #2b333c;font-size:13px;display:grid;grid-template-columns:auto 1fr;gap:2px 12px">
    ${dim('Target')}<span>${A.T?`${$2(A.T.v)} ${dim('('+A.T.src+')')}`:'—'}</span>
    ${dim('Market')}<span>${A.up!=null?`Up ${c(A.up)}¢ · Down ${100-c(A.up)}¢`:'—'}</span>
    ${dim('My odds')}<span>${A.fairUp!=null?`Up ${c(A.fairUp)}% · Down ${100-c(A.fairUp)}%`:'—'}</span>
    ${dim('Price feed')}<span>${clLive()?'Chainlink live (same as your app)':'Coinbase (live feed not connected)'}</span>
    ${dim('Order flow')}<span>${Math.round(S.flow*100)}% buys</span>
    ${dim('Funding')}<span>${S.fund==null?'—':(S.fund*100).toFixed(4)+'%'}</span>
    ${dim('1-min swing')}<span>≈ $${Math.round(A.usd1||0)}</span></div>`;}
  h+=`<div style="margin-top:10px;display:flex;gap:8px;flex-wrap:wrap"><button data-a="m" style="${btn}">${SHOW?'Hide details':'Details'}</button><button data-a="x" style="${btn}">Copy log</button></div>
  <div style="color:#64748b;font-size:11px;margin-top:8px">Price every second, market every 5s. "Low" calls are my math, not proven. Bet small. Not financial advice.</div>`;
  body.innerHTML=h;
  lab.innerHTML=A.T&&A.T.exact?`Target: <b style="color:#e8edf2">${$2(A.T.v)}</b> (${A.T.src}). Wrong? Type the one in your app:`:`<b style="color:#facc15">Type the Target from your app</b> to get a call right away:`;
  body.querySelectorAll('button[data-tab]').forEach(b=>b.onclick=()=>{TAB=b.dataset.tab;ls.set('bd_tab2',TAB);useCoin();Promise.all([fetchSlow(),fetchFast()]).then(render);render();});
  body.querySelectorAll('button[data-a]').forEach(b=>b.onclick=()=>{const a=b.dataset.a;if(a==='c'){d.remove();window.__bdStop();}else if(a==='m'){SHOW=!SHOW;ls.set('bd_more',SHOW?'1':'0');render();}else exportCalls();});
}
body.innerHTML='Loading…';clStart();
Promise.all([fetchSlow(),fetchFast()]).then(render);
timers.push(setInterval(render,1000),setInterval(fetchFast,5000),setInterval(fetchSlow,30000));
})();
