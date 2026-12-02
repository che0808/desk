/* Premium sample-business sites. Each demos/<name>.html sets window.DEMO and loads this file.
   Photos: Unsplash (free license), hosted in ../img. */
(function () {
  var D = {
    barber: {
      name: 'Fade Factory', short: 'Fade Factory', kind: 'Barbershop', est: 'Est. 2016', area: 'Downtown',
      eyebrow: 'Barbershop · Downtown', title: 'Sharp cuts.<br><em>Zero wait.</em>', lead: 'Precision fades, beard sculpting and hot-towel shaves from barbers who take their time with you.',
      font: 'Bebas Neue', fontUrl: 'Bebas+Neue', serif: 'Playfair Display', serifUrl: 'Playfair+Display:ital,wght@0,600;1,500',
      th: { bg: '#0c0c0d', bg2: '#141416', card: '#19191c', ink: '#f5f0e8', sub: '#a8a196', acc: '#d6a74f', accL: '#e9bf6a', accInk: '#151515', line: 'rgba(255,255,255,.09)' },
      cta: 'Book a chair', stats: [['4.9', 'Google rating'], ['12k+', 'cuts a year'], ['6', 'master barbers']],
      featured: [['Signature fade', 'Skin to blended in 45 minutes, finished with a straight razor.', '$35', 1], ['Beard sculpt', 'Hot towel, shape, razor line and oil.', '$18', 3], ['The full service', 'Cut, beard, hot towel and style.', '$45', 2]],
      menu: [['Haircut', '$30'], ['Skin fade', '$35'], ['Beard trim & shape', '$18'], ['Cut + beard', '$45'], ['Kids cut (12 & under)', '$22'], ['Hot-towel shave', '$35'], ['Line-up', '$12'], ['Grey blending', '$25']],
      about: ['Built for the regulars.', 'Fade Factory started as one chair and a lot of patience. Today it\'s six barbers, zero rush, and the same rule: you leave looking better than you walked in, every single time.'],
      reviews: [['Best fade I\'ve had in years. Booked online, walked in, sat straight down.', 'Marcus T.'], ['Clean shop, great conversation, and my son actually looks forward to haircuts now.', 'Danielle R.'], ['The hot-towel shave is unreal. Worth every penny.', 'Chris P.'], ['On time, every time. That alone keeps me coming back.', 'Andre W.']],
      hours: [['Mon – Fri', '9am – 7pm'], ['Saturday', '8am – 5pm'], ['Sunday', 'Closed']],
      faq: [['Do you take walk-ins?', 'Yes, whenever a chair is open. Booking guarantees your time.'], ['How long is a cut?', 'About 30–45 minutes. We don\'t rush.'], ['Can I pick my barber?', 'Yes, choose when you book.']],
      perks: ['Free line-up between cuts', 'Complimentary drink', 'Card, cash or Apple Pay']
    },
    detail: {
      name: 'Gloss Garage', short: 'Gloss Garage', kind: 'Mobile detailing', est: 'Fully insured', area: 'We come to you',
      eyebrow: 'Mobile detailing · We come to you', title: 'Showroom shine,<br><em>in your driveway.</em>', lead: 'Hand washes, deep interiors, paint correction and ceramic coating, done at your home or office.',
      font: 'Archivo', fontUrl: 'Archivo:wght@800;900', serif: 'Archivo', serifUrl: 'Archivo:ital,wght@1,500',
      th: { bg: '#07090d', bg2: '#0d1118', card: '#121722', ink: '#eef3fb', sub: '#93a0b6', acc: '#4f8dff', accL: '#8fb6ff', accInk: '#fff', line: 'rgba(255,255,255,.09)' },
      cta: 'Get a quote', stats: [['2,400+', 'cars detailed'], ['4.9', 'Google rating'], ['3 yr', 'coating warranty']],
      featured: [['Full detail', 'Inside and out. Foam bath, clay, polish, shampoo, steam.', '$229', 1], ['Ceramic coating', 'Deep gloss and 3 years of protection.', '$699', 3], ['Interior reset', 'Seats, carpets and vents, like the day you bought it.', '$149', 4]],
      menu: [['Express wash', '$59'], ['Interior detail', '$149'], ['Full detail', '$229'], ['Paint correction', 'from $399'], ['Ceramic coating', '$699'], ['Headlight restoration', '$79'], ['Pet hair removal', '+$40'], ['Monthly maintenance', 'from $99/mo']],
      about: ['Your car, treated like ours.', 'Gloss Garage brings a fully equipped detailing rig, water and power to wherever you are. No drop-off, no waiting room, just a car that looks new when you walk back outside.'],
      reviews: [['They came to my office and my truck looked brand new by lunch.', 'Jason M.'], ['The ceramic coating is ridiculous. Rain just slides right off.', 'Priya S.'], ['On time, professional, and the interior smells amazing.', 'Kevin L.'], ['Got my lease return inspection with zero charges. Paid for itself.', 'Sam D.']],
      hours: [['Mon – Sat', '7am – 6pm'], ['Sunday', 'By appointment']],
      faq: [['Do you need my water or power?', 'No. We bring everything.'], ['How long does a full detail take?', '3–4 hours depending on the car.'], ['What if it rains?', 'We reschedule for free, or work under cover if you have it.']],
      perks: ['Satisfaction guarantee', 'Fully insured', 'Eco-safe products']
    },
    lawn: {
      name: 'Greenline Lawn & Landscape', short: 'Greenline', kind: 'Lawn & landscape', est: 'Family owned', area: 'Serving the whole county',
      eyebrow: 'Lawn care & landscaping', title: 'The best lawn<br><em>on the block.</em>', lead: 'Weekly mowing, seasonal cleanups and landscape design from a crew that shows up when they say they will.',
      font: 'Fraunces', fontUrl: 'Fraunces:opsz,wght@9..144,600;9..144,700', serif: 'Fraunces', serifUrl: 'Fraunces:ital,opsz,wght@1,9..144,500',
      th: { bg: '#f5f3ec', bg2: '#ecebe1', card: '#ffffff', ink: '#16241b', sub: '#5d6d61', acc: '#2e6b3f', accL: '#b5e6a1', accInk: '#fff', line: 'rgba(22,36,27,.1)', light: 1 },
      cta: 'Get a free quote', stats: [['850+', 'yards cared for'], ['4.9', 'Google rating'], ['0', 'contracts required']],
      featured: [['Weekly lawn care', 'Mow, edge, trim and blow. Same crew, same day each week.', 'from $40', 1], ['Landscape design', 'New beds, plants, stone and lighting, planned with you.', 'Free quote', 2], ['Seasonal cleanup', 'Leaves, beds and branches, hauled away.', 'from $150', 3]],
      menu: [['Weekly mowing', 'from $40'], ['Bi-weekly mowing', 'from $50'], ['Spring / fall cleanup', 'from $150'], ['Mulch & bed refresh', 'from $120'], ['Hedge & shrub trimming', 'from $75'], ['Aeration & overseeding', 'from $140'], ['Sod installation', 'Quote'], ['Landscape design', 'Free quote']],
      about: ['A yard you\'re proud to come home to.', 'Greenline is a family crew that treats every yard like it\'s the one next to ours. Clear prices, text updates before every visit, and no contracts, ever. You stay because the lawn looks great.'],
      reviews: [['Showed up every week like clockwork. Neighbors keep asking who we use.', 'Linda K.'], ['Quoted fast, fair price, and the new beds look incredible.', 'Tom W.'], ['Finally a crew that answers the phone and texts before they come.', 'Andre J.'], ['Our backyard went from embarrassing to our favorite room.', 'Megan F.']],
      hours: [['Mon – Fri', '7am – 6pm'], ['Saturday', '8am – 2pm'], ['Sunday', 'Closed']],
      faq: [['Do I need to sign a contract?', 'Never. Pause or cancel any time.'], ['Do I need to be home?', 'No. We text when we\'re on the way and when we\'re done.'], ['How fast can you start?', 'Usually within the week.']],
      perks: ['Text alerts before each visit', 'Licensed & insured', 'No contracts']
    },
    clean: {
      name: 'Sparkle & Co.', short: 'Sparkle & Co.', kind: 'Home cleaning', est: 'Background-checked team', area: 'Homes & apartments',
      eyebrow: 'Home cleaning', title: 'Come home<br><em>to clean.</em>', lead: 'Standard, deep and move-out cleaning by a trusted, background-checked team. Book in sixty seconds.',
      font: 'Playfair Display', fontUrl: 'Playfair+Display:wght@600;700', serif: 'Playfair Display', serifUrl: 'Playfair+Display:ital,wght@1,500',
      th: { bg: '#fbf8f5', bg2: '#f3ede7', card: '#ffffff', ink: '#231a1f', sub: '#76666e', acc: '#a8466f', accL: '#ffc2da', accInk: '#fff', line: 'rgba(35,26,31,.1)', light: 1 },
      cta: 'Book a cleaning', stats: [['3,000+', 'homes cleaned'], ['4.9', 'Google rating'], ['24 hr', 're-clean guarantee']],
      featured: [['Standard clean', 'Kitchen, bathrooms, floors, dusting, beds made.', 'from $120', 3], ['Deep clean', 'Baseboards, inside appliances, every detail.', 'from $220', 2], ['Move-out clean', 'Top to bottom, deposit-ready.', 'from $260', 4]],
      menu: [['Standard clean', 'from $120'], ['Deep clean', 'from $220'], ['Move-in / move-out', 'from $260'], ['Weekly / bi-weekly', '15% off'], ['Inside fridge or oven', '+$35'], ['Interior windows', '+$40'], ['Airbnb turnover', 'from $95'], ['Office cleaning', 'Quote']],
      about: ['Your home, cared for like ours.', 'Every Sparkle & Co. cleaner is background-checked, trained and insured. We bring every supply, follow your checklist, and if anything is missed we come back within 24 hours, free.'],
      reviews: [['I walked in and actually gasped. Every corner was spotless.', 'Rachel G.'], ['Reliable, friendly, and they remember exactly how I like things.', 'Omar H.'], ['Got my full deposit back thanks to their move-out clean.', 'Brittany N.'], ['Booking took a minute. Coming home to it felt like a vacation.', 'Lauren P.']],
      hours: [['Mon – Sat', '8am – 6pm'], ['Sunday', 'Closed']],
      faq: [['Do I need to be home?', 'No. Many clients leave a key or code.'], ['Do you bring supplies?', 'Yes, everything, including eco-friendly options.'], ['What if something is missed?', 'Tell us within 24 hours and we re-clean free.']],
      perks: ['All supplies included', 'Insured & bonded', 'Pet friendly']
    }
  };
  var key = window.DEMO in D ? window.DEMO : 'barber', b = D[key], T = b.th, S = window.STUDIO || {};
  var img = function (n) { return '../img/' + key + '-' + n + '.jpg'; };
  var e = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  document.title = b.short + ' · ' + b.kind;
  var l = document.createElement('link'); l.rel = 'stylesheet';
  l.href = 'https://fonts.googleapis.com/css2?family=' + b.fontUrl + '&family=' + b.serifUrl + '&family=Inter:wght@400;500;600;700&display=swap'; document.head.appendChild(l);
  var big = b.font === 'Bebas Neue';
  var css = ':root{--bg:' + T.bg + ';--bg2:' + T.bg2 + ';--card:' + T.card + ';--ink:' + T.ink + ';--sub:' + T.sub + ';--acc:' + T.acc + ';--accInk:' + T.accInk + ';--line:' + T.line + ';--r:22px}' +
    '*{box-sizing:border-box}html{scroll-behavior:smooth;overflow-x:hidden}body{overflow-x:hidden}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased;padding-bottom:84px}img{display:block;max-width:100%}' +
    'a{color:inherit}.wrap{max-width:1160px;margin:0 auto;padding:0 22px}' +
    '.disp{font-family:"' + b.font + '",Georgia,serif;font-weight:' + (big ? 400 : 700) + ';letter-spacing:' + (big ? '.01em' : '-.025em') + ';line-height:' + (big ? '.92' : '1.02') + ';margin:0}' +
    '.disp em{font-family:"' + b.serif + '",Georgia,serif;font-style:italic;font-weight:500;color:var(--acc);letter-spacing:-.01em}' +
    '.eyebrow{font-size:12.5px;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:var(--acc)}' +
    'h2.disp{font-size:clamp(' + (big ? '46px,7vw,84px' : '34px,5vw,58px') + ')}' +
    '.demo{position:relative;z-index:30;background:#000;color:#bdbdbd;font-size:12px;text-align:center;padding:8px 12px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.demo a{color:#7fe0bd;font-weight:600}' +
    /* nav */
    'nav{position:fixed;left:0;right:0;top:33px;z-index:20;transition:background .3s,top .3s,border-color .3s;border-bottom:1px solid transparent}' +
    'nav.s{top:0;background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(16px) saturate(1.4);-webkit-backdrop-filter:blur(16px) saturate(1.4);border-color:var(--line)}' +
    'nav .wrap{display:flex;align-items:center;justify-content:space-between;height:70px}nav .nm{font-size:' + (big ? '30px' : '22px') + ';color:#fff;text-decoration:none}nav.s .nm{color:var(--ink)}' +
    'nav .links{display:flex;gap:28px;font-size:14.5px;font-weight:500}nav .links a{text-decoration:none;color:rgba(255,255,255,.82)}nav.s .links a{color:var(--sub)}' +
    '@media(max-width:860px){nav .links{display:none}}' +
    '.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;min-height:54px;padding:0 28px;border-radius:999px;background:var(--acc);color:var(--accInk);font-weight:650;text-decoration:none;border:0;font-size:16px;cursor:pointer;transition:transform .2s,box-shadow .2s;box-shadow:0 14px 34px -14px var(--acc)}' +
    '.btn:hover{transform:translateY(-2px)}.btn.g{background:rgba(255,255,255,.1);color:#fff;box-shadow:none;border:1px solid rgba(255,255,255,.28);backdrop-filter:blur(8px)}.btn.sm{min-height:42px;padding:0 18px;font-size:14px}' +
    '.btn svg{width:18px;height:18px}' +
    /* hero */
    '.hero{position:relative;min-height:min(100svh,920px);display:flex;align-items:flex-end;color:#fff;overflow:hidden;background:#000}' +
    '.hero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transform:scale(1.06);animation:kb 18s ease-out forwards}@keyframes kb{to{transform:scale(1)}}' +
    '.hero::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.55) 0%,rgba(0,0,0,.15) 35%,rgba(0,0,0,.55) 70%,rgba(0,0,0,.9) 100%)}' +
    '.hero .wrap{position:relative;z-index:2;width:100%;padding-top:150px;padding-bottom:64px}' +
    '.hero h1 em,.cta h2 em{color:' + T.accL + ' !important}.hero h1{font-size:clamp(' + (big ? '64px,13vw,168px' : '48px,8.6vw,108px') + ');margin:18px 0 22px;color:#fff}.hero h1 em{color:var(--acc)}' +
    '.hero p.lead{font-size:clamp(17px,2vw,20px);max-width:560px;color:rgba(255,255,255,.84);margin:0 0 32px}' +
    '.hero .row{display:flex;gap:12px;flex-wrap:wrap}' +
    '.badge{display:inline-flex;align-items:center;gap:10px;background:rgba(255,255,255,.12);border:1px solid rgba(255,255,255,.2);backdrop-filter:blur(10px);-webkit-backdrop-filter:blur(10px);border-radius:999px;padding:7px 14px 7px 8px;font-size:13.5px;font-weight:600}' +
    '.badge .g{width:24px;height:24px;border-radius:50%;background:#fff;display:grid;place-items:center;color:#4285f4;font:800 14px Inter}.badge i{color:#fbbc05;font-style:normal;letter-spacing:1px}' +
    '.next{position:absolute;right:22px;bottom:64px;z-index:3;background:rgba(15,15,18,.6);border:1px solid rgba(255,255,255,.16);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px);border-radius:18px;padding:14px 18px;font-size:13px;color:rgba(255,255,255,.75)}' +
    '.next b{display:block;color:#fff;font-size:17px}.next .dot{display:inline-block;width:8px;height:8px;border-radius:50%;background:#34d399;margin-right:7px;box-shadow:0 0 0 4px rgba(52,211,153,.22);animation:pl 1.8s infinite}@keyframes pl{50%{box-shadow:0 0 0 8px rgba(52,211,153,0)}}' +
    '@media(max-width:860px){.next{display:none}}' +
    /* strip */
    '.strip{border-bottom:1px solid var(--line);background:var(--bg2)}.strip .wrap{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;padding-top:28px;padding-bottom:28px}' +
    '.strip b{display:block;font-family:"' + b.font + '",serif;font-size:clamp(' + (big ? '34px,5vw,52px' : '28px,4vw,42px') + ');line-height:1;font-weight:' + (big ? 400 : 700) + '}.strip span{color:var(--sub);font-size:13.5px}' +
    'section{padding:clamp(70px,10vw,120px) 0}.head{display:flex;justify-content:space-between;align-items:flex-end;gap:20px;flex-wrap:wrap;margin-bottom:38px}.head p{color:var(--sub);max-width:420px;margin:0}' +
    /* featured */
    '.feat{display:grid;grid-template-columns:repeat(3,1fr);gap:18px}@media(max-width:900px){.feat{grid-template-columns:1fr}}' +
    '.fc{text-decoration:none;position:relative;border-radius:var(--r);overflow:hidden;min-height:420px;display:flex;align-items:flex-end;color:#fff;isolation:isolate}' +
    '.fc img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2;transition:transform .7s}.fc:hover img{transform:scale(1.05)}' +
    '.fc::after{content:"";position:absolute;inset:0;z-index:-1;background:linear-gradient(180deg,transparent 35%,rgba(0,0,0,.86))}' +
    '.fc div{padding:26px}.fc h3{font-size:24px;margin:0 0 6px;font-weight:700;letter-spacing:-.01em}.fc p{margin:0 0 14px;color:rgba(255,255,255,.8);font-size:15px}' +
    '.fc .pr{display:inline-block;background:rgba(255,255,255,.16);backdrop-filter:blur(8px);border:1px solid rgba(255,255,255,.25);border-radius:999px;padding:5px 13px;font-weight:700;font-size:14px}' +
    /* menu */
    '.menu{display:grid;grid-template-columns:1fr 1fr;gap:0 56px;margin-top:10px}@media(max-width:760px){.menu{grid-template-columns:1fr}}' +
    '.menu div{display:flex;align-items:baseline;gap:12px;padding:16px 0;border-bottom:1px solid var(--line);font-size:17px}.menu i{flex:1;border-bottom:1px dotted var(--sub);opacity:.5;transform:translateY(-4px)}.menu b{font-weight:700;color:var(--acc)}' +
    /* about */
    '.about{display:grid;grid-template-columns:1.05fr 1fr;gap:clamp(30px,6vw,80px);align-items:center}@media(max-width:860px){.about{grid-template-columns:1fr}}' +
    '.stack{position:relative;aspect-ratio:4/5}.stack img{position:absolute;border-radius:var(--r);object-fit:cover;box-shadow:0 30px 70px -30px rgba(0,0,0,.6)}' +
    '.stack img:first-child{inset:0 22% 14% 0;width:78%;height:86%}.stack img:last-child{right:0;bottom:0;width:52%;height:52%;border:6px solid var(--bg)}' +
    '.about p.big{font-size:19px;color:var(--sub);margin:22px 0 26px}.perks{list-style:none;padding:0;margin:0 0 30px;display:grid;gap:12px}' +
    '.perks li{display:flex;gap:12px;align-items:center;font-weight:600}.perks li::before{content:"";width:26px;height:26px;flex:none;border-radius:50%;background:var(--acc) url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 24 24%27 fill=%27none%27 stroke=%27white%27 stroke-width=%273%27 stroke-linecap=%27round%27 stroke-linejoin=%27round%27%3E%3Cpath d=%27M5 12l5 5 9-10%27/%3E%3C/svg%3E") center/14px no-repeat}' +
    /* gallery */
    '.gal{display:grid;grid-template-columns:repeat(3,1fr);grid-auto-rows:250px;gap:12px}.gal img{width:100%;height:100%;object-fit:cover;border-radius:16px;cursor:zoom-in;transition:filter .3s}.gal img:hover{filter:brightness(1.08)}' +
    '.gal img:nth-child(1){grid-row:span 2;grid-column:span 2}' +
    '@media(max-width:760px){.gal{grid-template-columns:1fr 1fr;grid-auto-rows:160px}.gal img:nth-child(1){grid-row:span 1}.gal img:nth-child(6){grid-column:span 2}}' +
    '.lb{position:fixed;inset:0;z-index:50;background:rgba(0,0,0,.92);display:none;align-items:center;justify-content:center;padding:20px}.lb.on{display:flex}.lb img{max-height:90vh;border-radius:14px}' +
    /* reviews */
    '.revs{display:grid;grid-template-columns:repeat(4,1fr);gap:14px}@media(max-width:1000px){.revs{grid-template-columns:1fr 1fr}}@media(max-width:620px){.revs{display:flex;overflow-x:auto;scroll-snap-type:x mandatory;margin:0 -22px;padding:0 22px 8px}.revs>div{flex:0 0 84%;scroll-snap-align:center}}' +
    '.revs>div{background:var(--card);border:1px solid var(--line);border-radius:var(--r);padding:24px;display:flex;flex-direction:column}' +
    '.revs .st{color:#fbbc05;letter-spacing:2px}.revs p{margin:12px 0 18px;font-size:16.5px;flex:1}.revs .who{display:flex;align-items:center;gap:10px;font-weight:650;font-size:14px}' +
    '.revs .av{width:36px;height:36px;border-radius:50%;background:var(--acc);color:var(--accInk);display:grid;place-items:center;font-weight:700}.revs small{display:block;color:var(--sub);font-weight:500;font-size:12px}' +
    /* booking */
    '.book{display:grid;grid-template-columns:1.25fr 1fr;gap:18px}.book>*,.about>*,.feat>*{min-width:0}@media(max-width:900px){.book{grid-template-columns:1fr}}' +
    '.panel{background:var(--card);border:1px solid var(--line);border-radius:26px;padding:clamp(22px,3vw,34px)}' +
    '.lbl{font-size:12.5px;font-weight:700;letter-spacing:.12em;text-transform:uppercase;color:var(--sub);margin:22px 0 10px}.lbl:first-of-type{margin-top:0}' +
    '.chips{display:flex;gap:8px;overflow-x:auto;padding-bottom:4px}.chips button{flex:none;border:1px solid var(--line);background:var(--bg);color:var(--ink);border-radius:14px;padding:10px 14px;font:600 14px Inter;cursor:pointer;min-width:64px;transition:all .15s}' +
    '.chips button small{display:block;font-weight:500;color:var(--sub);font-size:11.5px}.chips button.on{background:var(--acc);color:var(--accInk);border-color:var(--acc)}.chips button.on small{color:inherit;opacity:.8}' +
    '.chips.wrap_{flex-wrap:wrap}.chips button[disabled]{opacity:.35;text-decoration:line-through;cursor:not-allowed}' +
    'form input,form select{display:block;width:100%;min-height:52px;border-radius:14px;border:1px solid var(--line);background:var(--bg);color:var(--ink);padding:0 14px;font:16px Inter;margin-bottom:10px}' +
    '.two{display:grid;grid-template-columns:1fr 1fr;gap:10px}@media(max-width:520px){.two{grid-template-columns:1fr}}' +
    '.sum{display:flex;justify-content:space-between;align-items:center;gap:12px;margin:14px 0;padding:14px 16px;border-radius:14px;background:var(--bg2);font-size:14.5px}' +
    '.ok{display:none;text-align:center;padding:30px 10px}.ok .ck{width:64px;height:64px;border-radius:50%;background:var(--acc);margin:0 auto 14px;display:grid;place-items:center}.ok .ck svg{width:30px;stroke:var(--accInk)}' +
    '.hrs div{display:flex;justify-content:space-between;padding:13px 0;border-bottom:1px solid var(--line)}.hrs div:last-child{border:0}.hrs .now{color:var(--acc);font-weight:700}' +
    '.faq details{border-bottom:1px solid var(--line);padding:16px 0}.faq summary{cursor:pointer;font-weight:650;list-style:none;display:flex;justify-content:space-between}.faq summary::after{content:"+";color:var(--acc);font-size:20px;line-height:1}.faq details[open] summary::after{content:"–"}.faq p{color:var(--sub);margin:8px 0 0}' +
    /* cta + footer */
    '.cta{position:relative;border-radius:30px;overflow:hidden;color:#fff;text-align:center;padding:clamp(60px,9vw,110px) 22px;isolation:isolate}.cta img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:-2}' +
    '.cta::after{content:"";position:absolute;inset:0;z-index:-1;background:rgba(0,0,0,.62)}.cta h2{color:#fff;margin-bottom:24px}' +
    'footer{padding:60px 0 40px;color:var(--sub);font-size:14px}footer .wrap{display:flex;justify-content:space-between;gap:20px;flex-wrap:wrap}footer .nm{font-size:' + (big ? '34px' : '24px') + ';color:var(--ink)}' +
    '.bar{position:fixed;left:10px;right:10px;bottom:calc(10px + env(safe-area-inset-bottom));z-index:25;display:grid;grid-template-columns:56px 56px 1fr;gap:8px;padding:8px;border-radius:999px;background:color-mix(in srgb,var(--card) 88%,transparent);backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);border:1px solid var(--line);box-shadow:0 20px 40px -18px rgba(0,0,0,.5);transform:translateY(130%);transition:transform .35s}' +
    '.bar.on{transform:none}.bar a{min-height:50px;padding:0}.bar .ic{background:var(--bg2);color:var(--ink);box-shadow:none}.bar .ic svg{width:21px;height:21px}' +
    '@media(min-width:861px){.bar{display:none}body{padding-bottom:0}}' +
    '.rv{opacity:0;transform:translateY(26px);transition:opacity .8s cubic-bezier(.2,.7,.2,1),transform .8s cubic-bezier(.2,.7,.2,1)}.rv.in{opacity:1;transform:none}' +
    '@media(prefers-reduced-motion:reduce){.rv{opacity:1;transform:none}.hero img{animation:none}}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  var I = {
    cal: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/></svg>',
    ph: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1 1 .4 1.9.7 2.8a2 2 0 0 1-.5 2.1L8 9.9a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></svg>',
    msg: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M21 12a8 8 0 0 1-11.6 7.1L3 21l1.9-6.4A8 8 0 1 1 21 12z"/></svg>',
    ar: '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>'
  };
  var who = S.brand || 'Local Lift', back = '../index.html';
  /* booking slots: next 7 days, closed days and a few taken slots */
  var days = [], now = new Date(), times = ['9:00', '10:30', '12:00', '1:30', '3:00', '4:30', '6:00'];
  for (var k = 0; k < 7; k++) { var d = new Date(now.getFullYear(), now.getMonth(), now.getDate() + k); days.push(d); }
  var closed = function (d) { return d.getDay() === 0; };
  var taken = function (di, ti) { return ((di * 7 + ti * 3 + key.length) % 5) === 0; };
  var nextSlot = (function () { for (var di = 0; di < 7; di++) { if (closed(days[di])) continue; for (var ti = 0; ti < times.length; ti++) { if (di === 0 && ti < 4) continue; if (!taken(di, ti)) return (di === 0 ? 'Today' : di === 1 ? 'Tomorrow' : days[di].toLocaleDateString('en-US', { weekday: 'long' })) + ', ' + times[ti] + (ti < 2 ? ' am' : ' pm'); } } return 'This week'; })();

  var html =
    '<div class="demo" id="demo">Sample site · fictional business · <a href="' + back + '">Get one like this from ' + e(who) + ' →</a></div>' +
    '<nav id="nav"><div class="wrap"><a class="nm disp" href="#top">' + e(b.short) + '</a><div class="links"><a href="#services">Services</a><a href="#about">About</a><a href="#work">Work</a><a href="#reviews">Reviews</a></div><a class="btn sm" href="#book">' + e(b.cta) + '</a></div></nav>' +
    '<header class="hero" id="top"><img src="' + img('hero') + '" alt="" fetchpriority="high"><div class="wrap">' +
    '<span class="badge"><span class="g">G</span><i>★★★★★</i>4.9 · sample rating</span>' +
    '<h1 class="disp">' + b.title + '</h1><p class="lead">' + e(b.lead) + '</p>' +
    '<div class="row"><a class="btn" href="#book">' + I.cal + e(b.cta) + '</a><a class="btn g" href="#services">View services ' + I.ar + '</a></div></div>' +
    '<div class="next"><span class="dot"></span>Next available<b>' + e(nextSlot) + '</b></div></header>' +
    '<div class="strip"><div class="wrap">' + b.stats.map(function (s) { return '<div class="rv"><b>' + e(s[0]) + '</b><span>' + e(s[1]) + '</span></div>'; }).join('') + '</div></div>' +
    '<section id="services"><div class="wrap"><div class="head rv"><div><div class="eyebrow">Services</div><h2 class="disp" style="margin-top:10px">What we do <em>best</em></h2></div><p>Clear prices, no surprises. Every service is booked online in under a minute.</p></div>' +
    '<div class="feat">' + b.featured.map(function (f, i) { return '<a class="fc rv" href="#book" style="transition-delay:' + i * 90 + 'ms"><img src="' + img(f[3]) + '" alt="" loading="lazy"><div><h3>' + e(f[0]) + '</h3><p>' + e(f[1]) + '</p><span class="pr">' + e(f[2]) + '</span></div></a>'; }).join('') + '</div>' +
    '<div class="lbl rv" style="margin-top:56px">Full price list</div><div class="menu rv">' + b.menu.map(function (m) { return '<div><span>' + e(m[0]) + '</span><i></i><b>' + e(m[1]) + '</b></div>'; }).join('') + '</div></div></section>' +
    '<section id="about" style="background:var(--bg2)"><div class="wrap about"><div class="stack rv"><img src="' + img(5) + '" alt="" loading="lazy"><img src="' + img(6) + '" alt="" loading="lazy"></div>' +
    '<div class="rv"><div class="eyebrow">' + e(b.est) + ' · ' + e(b.area) + '</div><h2 class="disp" style="margin-top:12px">' + e(b.about[0]) + '</h2><p class="big">' + e(b.about[1]) + '</p>' +
    '<ul class="perks">' + b.perks.map(function (p) { return '<li>' + e(p) + '</li>'; }).join('') + '</ul><a class="btn" href="#book">' + e(b.cta) + ' ' + I.ar + '</a></div></div></section>' +
    '<section id="work"><div class="wrap"><div class="head rv"><div><div class="eyebrow">Our work</div><h2 class="disp" style="margin-top:10px">See for <em>yourself</em></h2></div><p>Real work, real results. Tap any photo to see it bigger.</p></div>' +
    '<div class="gal rv">' + [1, 2, 3, 4, 5, 6].map(function (n) { return '<img src="' + img(n) + '" alt="" loading="lazy">'; }).join('') + '</div></div></section>' +
    '<section id="reviews" style="background:var(--bg2)"><div class="wrap"><div class="head rv"><div><div class="eyebrow">Reviews</div><h2 class="disp" style="margin-top:10px">Loved <em>locally</em></h2></div><p><b style="color:var(--ink)">4.9 ★</b> average rating (sample reviews for this demo).</p></div>' +
    '<div class="revs">' + b.reviews.map(function (r, i) { return '<div class="rv" style="transition-delay:' + i * 80 + 'ms"><div class="st">★★★★★</div><p>“' + e(r[0]) + '”</p><div class="who"><span class="av">' + e(r[1][0]) + '</span><span>' + e(r[1]) + '<small>Sample review</small></span></div></div>'; }).join('') + '</div></div></section>' +
    '<section id="book"><div class="wrap"><div class="head rv"><div><div class="eyebrow">Book online</div><h2 class="disp" style="margin-top:10px">Pick a <em>time</em></h2></div><p>Choose a service and a time. You\'ll get a text to confirm.</p></div>' +
    '<div class="book"><div class="panel rv"><form id="bf"><div class="lbl">Service</div><div class="chips wrap_" id="svc">' + b.menu.slice(0, 6).map(function (m, i) { return '<button type="button" data-v="' + e(m[0]) + '" data-p="' + e(m[1]) + '" class="' + (i ? '' : 'on') + '">' + e(m[0]) + '<small>' + e(m[1]) + '</small></button>'; }).join('') + '</div>' +
    '<div class="lbl">Day</div><div class="chips" id="day">' + days.map(function (d, i) { return '<button type="button" data-i="' + i + '" ' + (closed(d) ? 'disabled' : '') + '><small>' + (i === 0 ? 'Today' : d.toLocaleDateString('en-US', { weekday: 'short' })) + '</small>' + d.getDate() + '</button>'; }).join('') + '</div>' +
    '<div class="lbl">Time</div><div class="chips wrap_" id="tm"></div>' +
    '<div class="sum" id="sum"></div><div class="two"><input required placeholder="Your name" autocomplete="name"><input required type="tel" placeholder="Phone number" autocomplete="tel"></div>' +
    '<button class="btn" style="width:100%">Confirm booking ' + I.ar + '</button></form>' +
    '<div class="ok" id="ok"><div class="ck"><svg viewBox="0 0 24 24" fill="none" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5 9-10"/></svg></div><h3 class="disp" style="font-size:30px">You\'re booked.</h3><p style="color:var(--sub)">This is a demo. On a real site, the business gets your booking instantly and you get a confirmation text.</p></div></div>' +
    '<div class="panel rv"><div class="lbl">Hours</div><div class="hrs">' + b.hours.map(function (h) { return '<div><span>' + e(h[0]) + '</span><b>' + e(h[1]) + '</b></div>'; }).join('') + '</div>' +
    '<div class="lbl" style="margin-top:28px">Questions</div><div class="faq">' + b.faq.map(function (f) { return '<details><summary>' + e(f[0]) + '</summary><p>' + e(f[1]) + '</p></details>'; }).join('') + '</div></div></div></div></section>' +
    '<section style="padding-top:0"><div class="wrap"><div class="cta rv"><img src="' + img('hero') + '" alt="" loading="lazy"><h2 class="disp">' + (big ? 'Look sharp <em>this week.</em>' : 'Ready when <em>you are.</em>') + '</h2><a class="btn" href="#book">' + I.cal + e(b.cta) + '</a></div></div></section>' +
    '<footer><div class="wrap"><div><div class="nm disp">' + e(b.short) + '</div><div>' + e(b.kind) + ' · ' + e(b.area) + '</div></div><div style="text-align:right">© ' + new Date().getFullYear() + ' ' + e(b.name) + ' (sample business)<br>Website by <a href="' + back + '">' + e(who) + '</a> · Photos: Unsplash</div></div></footer>' +
    '<div class="bar" id="bar"><a class="btn ic" href="#book" aria-label="Call">' + I.ph + '</a><a class="btn ic" href="#book" aria-label="Text">' + I.msg + '</a><a class="btn" href="#book">' + e(b.cta) + '</a></div>' +
    '<div class="lb" id="lb"><img alt=""></div>';
  document.body.innerHTML = html;

  /* interactions */
  var nav = document.getElementById('nav'), bar = document.getElementById('bar');
  var dh = document.getElementById('demo').offsetHeight; nav.style.top = dh + 'px';
  var onS = function () { var y = window.scrollY; nav.classList.toggle('s', y > 40); nav.style.top = y > 40 ? '0px' : Math.max(0, dh - y) + 'px'; bar.classList.toggle('on', y > 500); };
  window.addEventListener('scroll', onS, { passive: true }); onS();
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { x.target.classList.add('in'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -8% 0px' }) : null;
  document.querySelectorAll('.rv').forEach(function (el) { io ? io.observe(el) : el.classList.add('in'); });
  var lb = document.getElementById('lb');
  document.querySelectorAll('.gal img').forEach(function (im) { im.onclick = function () { lb.querySelector('img').src = im.src; lb.classList.add('on'); }; });
  lb.onclick = function () { lb.classList.remove('on'); };
  var sel = { svc: b.menu[0][0], price: b.menu[0][1], day: null, time: null };
  var sumEl = document.getElementById('sum');
  var drawSum = function () { sumEl.innerHTML = '<span><b>' + e(sel.svc) + '</b><br>' + (sel.day != null ? days[sel.day].toLocaleDateString('en-US', { weekday: 'long', month: 'short', day: 'numeric' }) + (sel.time ? ' · ' + sel.time : ' · pick a time') : 'Pick a day') + '</span><b>' + e(sel.price) + '</b>'; };
  var drawTimes = function () { var tm = document.getElementById('tm'); if (sel.day == null) { tm.innerHTML = '<span style="color:var(--sub);font-size:14px">Pick a day first</span>'; return; }
    tm.innerHTML = times.map(function (t, ti) { var lab = t + (ti < 2 ? ' am' : ' pm'), off = taken(sel.day, ti) || (sel.day === 0 && ti < 4); return '<button type="button" data-t="' + lab + '" ' + (off ? 'disabled' : '') + ' class="' + (sel.time === lab ? 'on' : '') + '">' + lab + '</button>'; }).join('');
    tm.querySelectorAll('button').forEach(function (bt) { bt.onclick = function () { sel.time = bt.dataset.t; drawTimes(); drawSum(); }; }); };
  document.querySelectorAll('#svc button').forEach(function (bt) { bt.onclick = function () { document.querySelectorAll('#svc button').forEach(function (x) { x.classList.remove('on'); }); bt.classList.add('on'); sel.svc = bt.dataset.v; sel.price = bt.dataset.p; drawSum(); }; });
  var dayBtns = document.querySelectorAll('#day button');
  dayBtns.forEach(function (bt) { bt.onclick = function () { dayBtns.forEach(function (x) { x.classList.remove('on'); }); bt.classList.add('on'); sel.day = +bt.dataset.i; sel.time = null; drawTimes(); drawSum(); }; });
  var first = Array.prototype.find.call(dayBtns, function (x) { return !x.disabled && x.dataset.i !== '0'; }); if (first) first.click(); else { drawTimes(); drawSum(); }
  document.getElementById('bf').onsubmit = function (ev) { ev.preventDefault(); if (!sel.time) { document.getElementById('tm').scrollIntoView({ block: 'center', behavior: 'smooth' }); return; } this.style.display = 'none'; document.getElementById('ok').style.display = 'block'; };
})();
