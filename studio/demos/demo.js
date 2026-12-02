/* Sample-business demo sites. Each demos/<name>.html sets window.DEMO and loads this file. */
(function () {
  var D = {
    barber: {
      name: 'Fade Factory', kind: 'Barbershop', title: 'Sharp cuts. Zero wait.', lead: 'Classic and modern cuts, beard work and hot-towel shaves. Book online in 20 seconds.',
      font: 'Bebas Neue', fontUrl: 'Bebas+Neue', body: 'Inter', bg: '#0e0e0f', card: '#18181a', ink: '#f4efe6', sub: '#a39d93', acc: '#d4a24c', accInk: '#141414', line: '#2a2a2d', dark: true,
      hero: 'radial-gradient(1200px 500px at 80% -10%,rgba(212,162,76,.35),transparent),linear-gradient(180deg,#141414,#0e0e0f)',
      cta: 'Book a cut', services: [['Haircut', 'Clipper or scissor cut, line-up, style', '$30'], ['Skin fade', 'Bald to blended, razor finish', '$35'], ['Beard trim & shape', 'Hot towel, razor line', '$18'], ['Cut + beard', 'The full package', '$45'], ['Kids cut', '12 and under', '$22'], ['Hot-towel shave', 'Straight razor, 30 minutes', '$35']],
      hours: [['Mon–Fri', '9am – 7pm'], ['Saturday', '8am – 5pm'], ['Sunday', 'Closed']],
      reviews: [['Best fade I\'ve had in years. Booked online, walked in, no wait.', 'Marcus T.'], ['Clean shop, great conversation, my son loves it here.', 'Danielle R.'], ['Worth every penny. The hot towel shave is unreal.', 'Chris P.']],
      gallery: ['#2b2116', '#3b2b17', '#1f1f22', '#4a3518', '#252527', '#33281a'], why: [['Online booking', 'Pick your barber and time.'], ['On time, every time', 'Your slot is your slot.'], ['Walk-ins welcome', 'When chairs are open.']]
    },
    detail: {
      name: 'Gloss Garage', kind: 'Mobile detailing', title: 'Showroom shine, in your driveway.', lead: 'Interior and exterior detailing, ceramic coating and paint correction. We come to you.',
      font: 'Archivo', fontUrl: 'Archivo:wght@800', body: 'Inter', bg: '#f5f7fb', card: '#ffffff', ink: '#0b1220', sub: '#5a6478', acc: '#1d4ed8', accInk: '#fff', line: '#e1e6ef', dark: false,
      hero: 'radial-gradient(900px 420px at 85% 0%,rgba(96,165,250,.45),transparent),linear-gradient(160deg,#0b1d3a,#132d63)', heroInk: '#fff',
      cta: 'Get a quote', services: [['Express wash', 'Hand wash, wheels, tires, windows', '$59'], ['Interior detail', 'Vacuum, shampoo, steam, conditioning', '$149'], ['Full detail', 'Inside and out, like new', '$229'], ['Ceramic coating', '3-year protection, gloss for days', '$699'], ['Paint correction', 'Swirl and scratch removal', 'from $399'], ['Fleet & monthly', 'Keep it clean all year', 'Ask']],
      hours: [['Mon–Sat', '7am – 6pm'], ['Sunday', 'By appointment']],
      reviews: [['They came to my office and my truck looked brand new by lunch.', 'Jason M.'], ['The ceramic coating is ridiculous. Rain just slides off.', 'Priya S.'], ['On time, professional, and the interior smells amazing.', 'Kevin L.']],
      gallery: ['#1e3a8a', '#0f172a', '#2563eb', '#1e293b', '#3b82f6', '#334155'], why: [['We come to you', 'Home or work, just need a spot.'], ['Fully insured', 'Your car is in good hands.'], ['Satisfaction promise', 'Not happy? We redo it free.']]
    },
    lawn: {
      name: 'Greenline', kind: 'Lawn & landscape', title: 'The best lawn on the block.', lead: 'Weekly mowing, cleanups, mulch and landscaping. Free quotes, reliable crews, no contracts.',
      font: 'Fraunces', fontUrl: 'Fraunces:opsz,wght@9..144,700', body: 'Inter', bg: '#f6f7f1', card: '#ffffff', ink: '#14231a', sub: '#566b5c', acc: '#2f7d3e', accInk: '#fff', line: '#dfe6d8', dark: false,
      hero: 'radial-gradient(900px 400px at 90% 0%,rgba(163,214,92,.45),transparent),linear-gradient(160deg,#eaf3df,#f6f7f1)',
      cta: 'Get a free quote', services: [['Weekly mowing', 'Mow, edge, trim, blow', 'from $40'], ['Spring & fall cleanup', 'Leaves, beds, haul-away', 'from $150'], ['Mulch & beds', 'Fresh mulch, crisp edges', 'from $120'], ['Hedge & shrub trimming', 'Shaped and tidy', 'from $75'], ['Sod & seeding', 'Fix bare and patchy spots', 'Quote'], ['Landscape design', 'Plants, stone, lighting', 'Quote']],
      hours: [['Mon–Fri', '7am – 6pm'], ['Saturday', '8am – 2pm'], ['Sunday', 'Closed']],
      reviews: [['Showed up every week like clockwork. Neighbors keep asking who we use.', 'Linda K.'], ['Quoted fast, fair price, and the beds look incredible.', 'Tom W.'], ['Finally a crew that answers the phone.', 'Andre J.']],
      gallery: ['#2f7d3e', '#5a9e3a', '#1f4d2b', '#8cc152', '#3f6b2f', '#a3d65c'], why: [['No contracts', 'Stay because you want to.'], ['Same crew each visit', 'They know your yard.'], ['Text updates', 'Know when we\'re coming.']]
    },
    clean: {
      name: 'Sparkle & Co.', kind: 'House cleaning', title: 'Come home to clean.', lead: 'Standard, deep and move-out cleaning by a background-checked team. Book in 60 seconds.',
      font: 'Playfair Display', fontUrl: 'Playfair+Display:wght@700', body: 'Inter', bg: '#fdf7f9', card: '#ffffff', ink: '#2a1630', sub: '#7a5d80', acc: '#b63f86', accInk: '#fff', line: '#f0dfe7', dark: false,
      hero: 'radial-gradient(900px 420px at 90% 0%,rgba(247,178,201,.6),transparent),linear-gradient(160deg,#fbeaf1,#fdf7f9)',
      cta: 'Book a cleaning', services: [['Standard clean', 'Kitchen, baths, floors, dusting', 'from $120'], ['Deep clean', 'Baseboards, inside appliances, detail', 'from $220'], ['Move-in / move-out', 'Empty home, top to bottom', 'from $260'], ['Recurring', 'Weekly or every 2 weeks, 15% off', 'Save'], ['Airbnb turnover', 'Fast, photo-checked', 'from $95'], ['Office cleaning', 'After hours', 'Quote']],
      hours: [['Mon–Sat', '8am – 6pm'], ['Sunday', 'Closed']],
      reviews: [['I walked in and actually gasped. Every corner was spotless.', 'Rachel G.'], ['Reliable, friendly, and they remember how I like things.', 'Omar H.'], ['Got my full deposit back thanks to their move-out clean.', 'Brittany N.']],
      gallery: ['#f7b2c9', '#c0569b', '#fbe1ea', '#8e3b73', '#f3c6d6', '#e48ab0'], why: [['Background-checked', 'Trusted, insured team.'], ['Bring nothing', 'All supplies included.'], ['24-hour guarantee', 'Missed a spot? We come back.']]
    }
  };
  var b = D[window.DEMO] || D.barber, S = window.STUDIO || {};
  document.title = b.name + ' · ' + b.kind;
  var l = document.createElement('link'); l.rel = 'stylesheet'; l.href = 'https://fonts.googleapis.com/css2?family=' + b.fontUrl + '&family=Inter:wght@400;500;600;700&display=swap'; document.head.appendChild(l);
  var heroInk = b.heroInk || b.ink, heroSub = b.heroInk ? 'rgba(255,255,255,.8)' : b.sub;
  var css = ':root{--bg:' + b.bg + ';--card:' + b.card + ';--ink:' + b.ink + ';--sub:' + b.sub + ';--acc:' + b.acc + ';--accInk:' + b.accInk + ';--line:' + b.line + '}' +
    '*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif;-webkit-font-smoothing:antialiased;padding-bottom:76px}' +
    '.wrap{max-width:1040px;margin:0 auto;padding:0 20px}h1,h2,.nm{font-family:"' + b.font + '",Georgia,serif;line-height:1.05;margin:0;letter-spacing:' + (b.font === 'Bebas Neue' ? '.02em' : '-.02em') + '}' +
    'h1{font-size:clamp(42px,8vw,76px)}h2{font-size:clamp(30px,5vw,44px);margin-bottom:18px}' +
    '.demo{background:#111;color:#fff;font-size:12.5px;text-align:center;padding:7px 12px}.demo a{color:#9fe3c9}' +
    'nav{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}' +
    'nav .wrap{display:flex;justify-content:space-between;align-items:center;height:60px}.nm{font-size:24px}' +
    '.btn{display:inline-flex;align-items:center;justify-content:center;min-height:50px;padding:0 24px;border-radius:14px;background:var(--acc);color:var(--accInk);font-weight:700;text-decoration:none;border:0;font-size:16px;cursor:pointer}' +
    '.btn.o{background:transparent;color:inherit;border:1.5px solid currentColor;opacity:.9}.btn.sm{min-height:40px;padding:0 16px;font-size:14px}' +
    '.hero{background:' + b.hero + ';color:' + heroInk + ';padding:70px 0 60px}.hero p{color:' + heroSub + ';font-size:19px;max-width:520px;margin:16px 0 26px}' +
    '.stars{display:inline-flex;gap:8px;align-items:center;font-weight:600;font-size:14px;margin-bottom:16px}.stars i{color:#f5b301;font-style:normal;letter-spacing:2px}' +
    '.row{display:flex;gap:12px;flex-wrap:wrap}section{padding:60px 0}' +
    '.why{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-top:-30px;position:relative}' +
    '.why div{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px 20px;box-shadow:0 18px 40px -26px rgba(0,0,0,.35)}.why b{display:block}.why span{color:var(--sub);font-size:14px}' +
    '.svc{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:12px}' +
    '.svc div{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:18px 20px;display:flex;justify-content:space-between;gap:14px}' +
    '.svc b{display:block;font-size:17px}.svc span{color:var(--sub);font-size:14px}.svc em{font-style:normal;font-weight:700;color:var(--acc);white-space:nowrap;font-size:17px}' +
    '.gal{display:grid;grid-template-columns:repeat(3,1fr);gap:10px}.gal i{aspect-ratio:1;border-radius:16px;display:block;position:relative;overflow:hidden}' +
    '.gal i::after{content:"";position:absolute;inset:0;background:radial-gradient(circle at 30% 20%,rgba(255,255,255,.28),transparent 55%)}' +
    '.rev{display:grid;grid-template-columns:repeat(auto-fit,minmax(250px,1fr));gap:12px}.rev div{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:20px}' +
    '.rev p{margin:8px 0 10px}.rev small{color:var(--sub);font-weight:600}' +
    '.two{display:grid;grid-template-columns:1fr 1fr;gap:18px}@media(max-width:720px){.two{grid-template-columns:1fr}}' +
    '.box{background:var(--card);border:1px solid var(--line);border-radius:20px;padding:22px}' +
    '.hrs div{display:flex;justify-content:space-between;padding:9px 0;border-bottom:1px solid var(--line)}.hrs div:last-child{border:0}' +
    'form label{display:block;font-size:13px;font-weight:600;color:var(--sub);margin:0 0 10px}' +
    'form input,form select{display:block;width:100%;margin-top:5px;min-height:46px;border-radius:12px;border:1px solid var(--line);background:var(--bg);color:var(--ink);padding:0 12px;font:16px Inter}' +
    '.map{height:180px;border-radius:16px;margin-top:14px;background:linear-gradient(135deg,var(--line),transparent),repeating-linear-gradient(45deg,transparent 0 22px,rgba(127,127,127,.12) 22px 24px),repeating-linear-gradient(-45deg,transparent 0 30px,rgba(127,127,127,.1) 30px 32px);display:grid;place-items:center;color:var(--sub);font-weight:600}' +
    '.bar{position:fixed;left:0;right:0;bottom:0;z-index:6;display:grid;grid-template-columns:1fr 1fr 1.3fr;gap:8px;padding:10px 12px calc(10px + env(safe-area-inset-bottom));background:var(--card);border-top:1px solid var(--line)}' +
    '.bar a{min-height:48px;font-size:15px;padding:0 8px}footer{text-align:center;color:var(--sub);font-size:13px;padding:26px 0 30px}' +
    '@media(min-width:800px){.bar{display:none}body{padding-bottom:0}}.ok{display:none;margin-top:10px;font-weight:600;color:var(--acc)}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);
  var e = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var back = '../index.html', who = S.brand || 'Local Lift';
  document.body.innerHTML =
    '<div class="demo">Sample website made by <a href="' + back + '">' + e(who) + '</a>. This business is fictional. <a href="' + back + '">Get one like this →</a></div>' +
    '<nav><div class="wrap"><span class="nm">' + e(b.name) + '</span><a class="btn sm" href="#book">' + e(b.cta) + '</a></div></nav>' +
    '<header class="hero"><div class="wrap"><div class="stars"><i>★★★★★</i>4.9 · sample reviews</div><h1>' + e(b.title) + '</h1><p>' + e(b.lead) + '</p>' +
    '<div class="row"><a class="btn" href="#book">' + e(b.cta) + '</a><a class="btn o" href="#services">See prices</a></div></div></header>' +
    '<div class="wrap"><div class="why">' + b.why.map(function (w) { return '<div><b>' + e(w[0]) + '</b><span>' + e(w[1]) + '</span></div>'; }).join('') + '</div></div>' +
    '<section id="services"><div class="wrap"><h2>Services &amp; prices</h2><div class="svc">' + b.services.map(function (s) { return '<div><span><b>' + e(s[0]) + '</b>' + e(s[1]) + '</span><em>' + e(s[2]) + '</em></div>'; }).join('') + '</div></div></section>' +
    '<section style="padding-top:0"><div class="wrap"><h2>Our work</h2><div class="gal">' + b.gallery.map(function (g, i) { return '<i style="background:linear-gradient(' + (135 + i * 30) + 'deg,' + g + ',' + b.gallery[(i + 2) % 6] + ')"></i>'; }).join('') + '</div><p style="color:var(--sub);font-size:13px">Your real photos go here.</p></div></section>' +
    '<section style="padding-top:0"><div class="wrap"><h2>What customers say</h2><div class="rev">' + b.reviews.map(function (r) { return '<div><div style="color:#f5b301;letter-spacing:2px">★★★★★</div><p>“' + e(r[0]) + '”</p><small>' + e(r[1]) + ' · sample review</small></div>'; }).join('') + '</div></div></section>' +
    '<section id="book" style="padding-top:0"><div class="wrap two"><div class="box"><h2 style="font-size:32px">' + e(b.cta) + '</h2><form onsubmit="event.preventDefault();this.querySelector(\'.ok\').style.display=\'block\'">' +
    '<label>Name<input required autocomplete="name"></label><label>Phone<input required type="tel" autocomplete="tel"></label>' +
    '<label>Service<select>' + b.services.map(function (s) { return '<option>' + e(s[0]) + '</option>'; }).join('') + '</select></label><label>Preferred day<input type="date"></label>' +
    '<button class="btn" style="width:100%">Send request</button><div class="ok">Demo: on a real site this goes straight to the owner\'s phone.</div></form></div>' +
    '<div class="box"><h2 style="font-size:32px">Hours &amp; location</h2><div class="hrs">' + b.hours.map(function (h) { return '<div><span>' + e(h[0]) + '</span><b>' + e(h[1]) + '</b></div>'; }).join('') + '</div><div class="map">Map of your location</div></div></div></section>' +
    '<footer>© ' + e(b.name) + ' (sample business) · Site by <a href="' + back + '" style="color:inherit">' + e(who) + '</a></footer>' +
    '<div class="bar"><a class="btn o" href="#book">Text</a><a class="btn o" href="#book">Call</a><a class="btn" href="#book">' + e(b.cta) + '</a></div>';
})();
