/* Invoice made on the shop tablet. Loaded only by team-stock.js, so only when the website was opened with the private team link.
   The bill prints from the tablet (AirPrint) and goes to the shop's own server box, where the showroom system picks it up as an unfinished bill. */
(function () {
  var T = window.sfBill, el = T.el, bt = T.bt, D = document, B, ov, body, foot;
  var num = function (v) { var x = parseFloat(String(v == null ? '' : v).replace(/,/g, '')); return isFinite(x) ? x : 0; };
  var nf = function (n) { return Math.round(n).toLocaleString('en-US'); }, rs = function (n) { return 'Rs ' + nf(n); };
  var get = function (k) { try { return JSON.parse(localStorage.getItem(k)); } catch (e) { return null; } }, put = function (k, v) { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} };
  var pkDate = function (d) { return new Date(d || Date.now()).toLocaleDateString('en-CA', { timeZone: 'Asia/Karachi' }); };
  var dl = function (d) { return new Date(d + 'T12:00:00+05:00').toLocaleDateString('en-GB', { timeZone: 'Asia/Karachi', day: 'numeric', month: 'long', year: 'numeric' }); };
  function fresh() {
    var p = {}; new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Karachi', day: '2-digit', month: '2-digit', hour: '2-digit', minute: '2-digit', second: '2-digit', hourCycle: 'h23' }).formatToParts(new Date()).forEach(function (x) { p[x.type] = x.value; });
    var a = new Uint8Array(8); crypto.getRandomValues(a);
    return { id: Array.from(a, function (x) { return ('0' + x.toString(16)).slice(-2); }).join(''), no: 'T-' + p.day + p.month + '-' + p.hour + p.minute + p.second, date: pkDate(), rev: 0, by: get('sf_by') || '', cust: { name: '', phone: '', addr: '' }, lines: [], x: 0, deliv: 0, pay: { m: 'Cash', amt: 0 }, take: 0, pdd: '', note: '', st: '' };
  }
  B = get('sf_bill'); if (!B || !B.lines) B = fresh();
  var save = function () { put('sf_bill', B.lines.length || B.cust.name ? B : null); badge(); };
  var off = function (l) { var g = l.q * l.p; return Math.min(g, Math.round(g * l.dv / 100)); };
  function tot() { var g = 0, d = 0; B.lines.forEach(function (l) { g += l.q * l.p; d += off(l); }); var n = Math.max(0, g - d - num(B.x)) + num(B.deliv), paid = Math.min(num(B.pay.amt) + num(B.qr), n); return { g: g, d: d, n: n, paid: paid, bal: n - paid }; }

  /* ---------- look ---------- */
  var st = el('style'); st.textContent =
    '.tmi{position:fixed;inset:0;z-index:100001;background:#eef2f9;color:#0b1f44;display:none;flex-direction:column;font:500 16px/1.4 Inter,sans-serif}.tmi.on{display:flex}.tmi *{box-sizing:border-box}' +
    '.tmi .h{background:#0b2a5b;color:#fff;padding:calc(12px + env(safe-area-inset-top)) 16px 12px;display:flex;justify-content:space-between;align-items:center;gap:12px;flex:none}.tmi .h h2{margin:0;font:600 22px Jost,sans-serif;color:#fff}.tmi .h small{display:block;font:500 13px Inter,sans-serif;opacity:.85}' +
    '.tmi .x{width:46px;height:46px;border-radius:50%;border:0;background:#fff;color:#0b2a5b;font:600 26px/1 Arial;cursor:pointer;flex:none}' +
    '.tmi .m{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:16px}.tmi .g{max-width:1080px;margin:0 auto;display:grid;gap:16px}@media(min-width:1000px){.tmi .g{grid-template-columns:1.25fr 1fr;align-items:start}}' +
    '.tmi .c{background:#fff;border-radius:16px;padding:16px;display:grid;gap:12px}.tmi .c h3{margin:0;font:600 19px Jost,sans-serif;color:#0b2a5b}' +
    '.tmi label{display:grid;gap:5px;font:600 13.5px Inter,sans-serif;color:#4c5a78;min-width:0}.tmi input,.tmi textarea{width:100%;min-width:0;border:1.5px solid #cfd8ea;border-radius:11px;padding:12px;font:500 17px Inter,sans-serif;color:#0b1f44;background:#fff}.tmi input:focus,.tmi textarea:focus{outline:0;border-color:#0b3d91}.tmi input.e{border-color:#c0392b;background:#fdf3f2}' +
    '.tmi .r{display:grid;grid-template-columns:1fr 1fr;gap:12px}.tmi .l{border-top:1px solid #dfe6f3;padding-top:12px;display:grid;gap:10px}.tmi .l:first-of-type{border-top:0;padding-top:0}.tmi .l .n{display:flex;justify-content:space-between;gap:10px;font:600 17px/1.3 Inter,sans-serif}.tmi .l .n small{display:block;font:500 13.5px Inter,sans-serif;color:#0a6b3d}.tmi .l .n small.no{color:#a93226}' +
    '.tmi .l .f{display:grid;grid-template-columns:134px 1fr 84px;gap:10px;align-items:end}.tmi .l .t{display:flex;justify-content:space-between;gap:10px;color:#4c5a78;font-size:15px}.tmi .l .t b{color:#0b1f44;font:600 17px Inter,sans-serif}' +
    '.tmi .q{display:flex;align-items:center;border:1.5px solid #cfd8ea;border-radius:11px;overflow:hidden}.tmi .q button{border:0;background:#eef3fc;color:#0b2a5b;font:600 22px/1 Arial;width:42px;height:46px;cursor:pointer;flex:none}.tmi .q b{flex:1;text-align:center;font:600 18px Inter,sans-serif;color:#0b1f44}' +
    '.tmi .rm{border:0;background:none;color:#a93226;font:600 14px Inter,sans-serif;padding:6px 0;cursor:pointer;flex:none;align-self:start}.tmi .o{border:1.5px solid #0b3d91;background:#fff;color:#0b3d91;border-radius:12px;font:600 16px Inter,sans-serif;padding:12px 16px;min-height:48px;cursor:pointer}' +
    '.tmi .lk{border:0;background:none;color:#4c5a78;font:500 14px Inter,sans-serif;text-decoration:underline;padding:8px;cursor:pointer}.tmf{position:fixed;left:16px;bottom:calc(16px + env(safe-area-inset-bottom));z-index:9990;background:#1d7a4c;color:#fff;border:2px solid #fff;border-radius:999px;font:600 17px Inter,sans-serif;padding:14px 24px;min-height:52px;box-shadow:0 8px 22px rgba(6,20,48,.35);cursor:pointer}@media(max-width:600px){.tmf{bottom:calc(80px + env(safe-area-inset-bottom))}}@media print{.tmf{display:none!important}}.tmk{position:absolute;inset:0;z-index:5;background:#fff;color:#0b1f44;display:flex;flex-direction:column;align-items:center;justify-content:safe center;gap:12px;padding:calc(16px + env(safe-area-inset-top)) 20px calc(16px + env(safe-area-inset-bottom));text-align:center;overflow-y:auto}.tmk svg{height:46px;width:auto;flex:none}.tmk h2{margin:0;font:600 26px Jost,sans-serif;color:#0b2a5b}.tmk .am{font:600 clamp(36px,8vmin,60px)/1.1 Jost,sans-serif;color:#0b2a5b}.tmk img{width:min(76vw,48vh,520px);height:auto;aspect-ratio:1;image-rendering:pixelated;border:16px solid #fff;outline:2px solid #cfd8ea;border-radius:4px;flex:none}.tmk p{margin:0;max-width:520px;font:500 17px/1.4 Inter,sans-serif}.tmk p.sm{font-size:14.5px;color:#4c5a78}.tmk .bb{display:flex;gap:12px;flex-wrap:wrap;justify-content:center;margin-top:6px}.tmi .s{display:flex;gap:8px;flex-wrap:wrap}.tmi .s button{flex:1 1 auto;border:1.5px solid #cfd8ea;background:#fff;color:#0b2a5b;border-radius:11px;padding:12px 10px;min-height:46px;font:600 15px Inter,sans-serif;cursor:pointer}.tmi .s button.on{background:#0b3d91;border-color:#0b3d91;color:#fff}' +
    '.tmi .z{display:grid;grid-template-columns:1fr auto;gap:6px 0;font-variant-numeric:tabular-nums}.tmi .z span:nth-child(2n){text-align:right}.tmi .z .b{font:600 22px Jost,sans-serif;color:#0b2a5b;border-top:1.5px solid #c9ad78;padding-top:8px}.tmi .ft{flex:none;background:#fff;border-top:1px solid #dfe6f3;padding:12px 16px calc(12px + env(safe-area-inset-bottom));display:flex;gap:10px;align-items:center;justify-content:center;flex-wrap:wrap}' +
    '.tmi .p{background:#1d7a4c;color:#fff;border:0;border-radius:12px;font:600 18px Inter,sans-serif;padding:14px 34px;min-height:52px;cursor:pointer}.tmi .ft .sn{flex-basis:100%;text-align:center;font:500 14px Inter,sans-serif;color:#4c5a78}.tmi .ft .sn.ok{color:#0a6b3d;font-weight:600}' +
    '.tmi .fd{display:grid;grid-template-columns:minmax(0,1fr);gap:2px;max-height:46vh;overflow-y:auto}.tmi .fd button{display:flex;justify-content:space-between;gap:12px;text-align:left;border:0;border-bottom:1px solid #e4eaf5;background:#fff;color:#0b1f44;font:500 16px/1.35 Inter,sans-serif;padding:12px 4px;min-height:48px;cursor:pointer}.tmi .fd button span:last-child{white-space:nowrap;flex:none;font-weight:600;color:#0a6b3d}.tmi .fd button span.no{color:#8b93a5}.tmi .em{color:#5b6680;padding:8px 0}' +
    '@media(max-width:600px){.tmi .l .f{grid-template-columns:128px 1fr 70px;gap:8px}.tmi .r.k{grid-template-columns:1fr}.tmi .p{flex:1}}' +
    /* paper */
    '.tmy{display:none}@media print{@page{size:A4;margin:11mm 12mm}html,body{background:#fff!important;margin:0!important;padding:0!important;height:auto!important;overflow:visible!important}html.tmP body>*:not(.tmy){display:none!important}html.tmP .tmy{display:block!important}}';
  D.head.append(st);
  var pst = '.tmy{color:#1a1e26;font:400 10pt/1.42 Inter,Arial,sans-serif;-webkit-print-color-adjust:exact;print-color-adjust:exact;background:#fff}.tmy *{box-sizing:border-box}' +
    '.tmy .a{display:flex;justify-content:space-between;align-items:flex-start;gap:18px;border-top:5px solid #00427a;padding-top:12px}.tmy .a svg{height:54px;width:auto;display:block}.tmy .a p{margin:6px 0 0;color:#5b6474;font-size:8.6pt}.tmy .a .w{text-align:right;flex:none}.tmy .a .w b{display:block;font:500 21pt/1.05 Jost,Inter,sans-serif;letter-spacing:.14em;color:#00427a}.tmy .a .w span{display:block;margin-top:6px;font:600 10.5pt Inter,sans-serif;color:#8a6a2a}' +
    '.tmy .ln{height:3px;background:#00427a;border-bottom:1px solid #c9ad78;margin:10px 0 12px}.tmy h4{margin:0 0 3px;font:600 7.6pt Inter,sans-serif;letter-spacing:.09em;text-transform:uppercase;color:#8a6a2a}' +
    '.tmy .i{display:grid;grid-template-columns:1fr 1fr 1.35fr .9fr;border-bottom:1px solid #e2e5ec;padding-bottom:10px;margin-bottom:12px;gap:14px;font-weight:600}.tmy .bt{display:grid;grid-template-columns:1.25fr 1fr;gap:22px;margin-bottom:14px}.tmy .bt .nm{font:600 13pt/1.25 Inter,sans-serif}.tmy .bt p{margin:2px 0 0;color:#4c5466}.tmy .am{background:#faf8f4;border-left:3px solid #c9ad78;padding:10px 14px}.tmy .am b{display:block;font:600 19pt/1.2 Jost,sans-serif;color:#00427a}.tmy .am span{color:#5b6474;font-size:8.8pt}' +
    '.tmy table{width:100%;border-collapse:collapse;font-size:9.5pt}.tmy th{background:#00427a;color:#fff;font:600 7.8pt Inter,sans-serif;letter-spacing:.04em;text-align:right;padding:7px 8px}.tmy th:nth-child(1),.tmy th:nth-child(2),.tmy td:nth-child(1),.tmy td:nth-child(2){text-align:left}.tmy td{padding:8px;text-align:right;border-bottom:1px solid #e2e5ec;vertical-align:top;font-variant-numeric:tabular-nums;white-space:nowrap}.tmy td:nth-child(2){white-space:normal;font-weight:600}.tmy td small{display:block;font-weight:400;color:#5b6474;font-size:8.2pt}.tmy tr{break-inside:avoid}' +
    '.tmy .u{display:grid;grid-template-columns:1fr 250px;gap:26px;margin-top:12px;break-inside:avoid}.tmy .u .v{display:grid;grid-template-columns:1fr auto;gap:5px 12px;align-content:start}.tmy .u .v .t{font-weight:600;color:#00427a;border-top:1px solid #c9ad78;padding-top:6px;font-size:11pt}.tmy .u .v .d{background:#00427a;color:#fff;padding:9px 11px;font:600 12.5pt Inter,sans-serif}.tmy .u .v .d+.d{margin-left:-12px;text-align:right;color:#e6cf9e}.tmy .u p{margin:0 0 9px}.tmy .wd{font-style:italic}' +
    '.tmy .bk{display:flex;justify-content:space-between;gap:16px;align-items:center;border:1px solid #e2e5ec;border-left:3px solid #c9ad78;border-radius:6px;padding:10px 14px;margin-top:14px;break-inside:avoid}.tmy .bk b{color:#00427a}.tmy .bk p{margin:2px 0 0;font-size:9.2pt}.tmy .bk .qr{text-align:center;font:600 7.8pt Inter,sans-serif;flex:none}.tmy .bk img{width:92px;height:92px;display:block;margin:0 auto 2px;image-rendering:pixelated}' +
    '.tmy .sg{display:grid;grid-template-columns:1fr 1fr;gap:60px;margin-top:44px;break-inside:avoid}.tmy .sg div{border-top:1px solid #1a1e26;padding-top:5px;font-size:8.8pt;color:#4c5466}.tmy .fn{margin-top:14px;color:#5b6474;font-size:8.2pt;border-top:1px solid #e2e5ec;padding-top:8px}.tmy .fn p{margin:0 0 3px}';
  var ps = el('style'); ps.textContent = pst; D.head.append(ps);

  /* ---------- "Invoice" button in the top bar while a bill is open ---------- */
  var bb = bt('tmf', '', function () { sync(); open(); });
  function badge() { /* stays on the screen while they look for the next product */
    var n = T.n = B.lines.length; if (n) { bb.textContent = 'Invoice (' + n + ')'; if (!bb.parentNode) D.body.append(bb); } else bb.remove();
    D.querySelectorAll('.tmb .mk').forEach(function (x) { x.textContent = n ? 'Add to invoice' : 'Make invoice'; });
  }
  /* another page or the Back button may have changed the bill: always go on with the saved one */
  var kept = (function () { try { localStorage.setItem('sf_t', '1'); localStorage.removeItem('sf_t'); return true; } catch (e) { return false; } })();
  function sync() { if (!kept) return; var s = get('sf_bill'); if (s && s.lines) B = s; else if (B.lines.length) B = fresh(); }
  addEventListener('pageshow', function (e) { if (e.persisted) { sync(); badge(); if (ov && ov.classList.contains('on')) close(); } });

  /* ---------- items ---------- */
  function lineOf(slug, name, v) { /* v = [option 1, option 2, sale price, regular price] */
    var p = Math.max(v[3] || 0, v[2] || 0), dv = p > v[2] ? Math.round((1 - v[2] / p) * 1e4) / 100 : 0; if (Math.abs(dv - Math.round(dv)) < .02) dv = Math.round(dv);
    return { s: slug, l: v[0] + '|' + v[1], n: name, z: [v[0], v[1]].filter(Boolean).join(', '), q: 1, p: p, dv: dv };
  }
  function add(l) { var o = B.lines.filter(function (x) { return x.s === l.s && x.l === l.l && x.k === l.k; })[0]; if (o) o.q++; else B.lines.push(l); B.st = ''; save(); }
  function stockOf(l) { if (l.k) { var i = T.S.items.filter(function (x) { return x[5] === l.k; })[0]; return i ? T.free(i) : 0; } return T.inStock(l.s, l.l); }
  T.run = function (what, slug, v) { sync(); if (what === 'add') { var h = D.querySelector('.pinfo h1'), n = h ? h.textContent.trim() : JSON.parse(D.getElementById('pdata').textContent).n; add(lineOf(slug, n, v)); } open(); };

  /* ---------- screen ---------- */
  function field(lab, o) { /* o: value, set, type, ph, area */
    var L = el('label', '', lab), i = el(o.area ? 'textarea' : 'input'); if (o.area) i.rows = 2; else i.type = o.type || 'text'; if (o.mode) i.inputMode = o.mode; if (o.ph) i.placeholder = o.ph; if (o.max) i.maxLength = o.max; i.autocomplete = 'off';
    i.value = o.value || ''; i.oninput = function () { i.classList.remove('e'); o.set(i.value); B.st = ''; save(); sums(); }; if (o.mode === 'numeric' || o.mode === 'decimal') i.onfocus = function () { i.select(); }; L.append(i); L.i = i; return L;
  }
  var zz, nameF, phoneF, payF;
  function sums() {
    if (!zz) return; var t = tot(); zz.textContent = '';
    var r = function (a, b, c) { zz.append(el('span', c || '', a), el('span', c || '', b)); };
    r('Total of products', rs(t.g)); if (t.d) r('Item discount', '- ' + rs(t.d)); if (num(B.x)) r('Extra discount', '- ' + rs(num(B.x))); if (num(B.deliv)) r('Delivery', rs(num(B.deliv))); r('Net amount', rs(t.n), 'b'); r(num(B.qr) ? 'Paid (with ' + rs(num(B.qr)) + ' by QR)' : 'Paid now', rs(t.paid)); r('Balance', rs(t.bal));
    B.lines.forEach(function (l) { if (l._t) l._t.textContent = rs(l.q * l.p - off(l)); if (l._o) l._o.textContent = l.dv ? rs(l.q * l.p) + ' less ' + l.dv + '%' : 'No discount'; });
  }
  function draw() {
    body.textContent = ''; foot.textContent = '';
    ov.querySelector('h2').firstChild.textContent = 'New invoice'; ov.querySelector('small').textContent = B.no + ' \u00b7 ' + dl(B.date);
    var g = el('div', 'g'), a = el('div', 'c'), b = el('div'), c1 = el('div', 'c'), c2 = el('div', 'c'); b.style.cssText = 'display:grid;gap:16px'; b.append(c1, c2); g.append(a, b); body.append(g);
    a.append(el('h3', '', 'Products')); if (!B.lines.length) a.append(el('div', 'em', 'No product yet. Tap "Add another product".'));
    B.lines.forEach(function (l, i) {
      var w = el('div', 'l'), n = el('div', 'n'), t = el('div', '', l.n + (l.z ? ', ' + l.z : '')), s = stockOf(l); t.append(el('small', s >= l.q ? '' : 'no', s ? s + ' in stock' : 'Not in stock, to be ordered'));
      n.append(t, bt('rm', 'Remove', function () { B.lines.splice(i, 1); B.st = ''; save(); draw(); }));
      var f = el('div', 'f'), q = el('label', '', 'Pieces'), qq = el('div', 'q'), qn = el('b', '', l.q), ch = function (d) { return function (e) { e.preventDefault(); l.q = Math.max(1, l.q + d); B.st = ''; save(); draw(); }; };
      var m = bt('', '\u2212', ch(-1)), p = bt('', '+', ch(1)); m.setAttribute('aria-label', 'One less'); p.setAttribute('aria-label', 'One more'); qq.append(m, qn, p); q.append(qq);
      f.append(q, field('Price (Rs)', { value: nf(l.p), mode: 'numeric', set: function (v) { l.p = Math.max(0, num(v)); } }), field('Less %', { value: String(l.dv || ''), ph: '0', mode: 'decimal', set: function (v) { l.dv = Math.min(100, Math.max(0, num(v))); } }));
      var z = el('div', 't'), o = el('span'), tt = el('b'); z.append(o, tt); w.append(n, f, z); a.append(w);
      Object.defineProperty(l, '_t', { value: tt, configurable: true, writable: true }); Object.defineProperty(l, '_o', { value: o, configurable: true, writable: true });
    });
    a.append(bt('o', 'Add another product', function () { save(); location.href = '/all-products/'; }), bt('lk', 'Product not on the website? Search by name', find));
    nameF = field('Customer name', { value: B.cust.name, max: 80, set: function (v) { B.cust.name = v; } }); phoneF = field('Phone', { value: B.cust.phone, type: 'tel', max: 30, set: function (v) { B.cust.phone = v; } });
    var r1 = el('div', 'r k'); r1.append(nameF, phoneF); c1.append(el('h3', '', 'Customer'), r1, field('Delivery address', { value: B.cust.addr, max: 200, set: function (v) { B.cust.addr = v; } }));
    var s1 = el('div', 's'); [['We deliver', 0], ['Customer takes it now', 1]].forEach(function (x) { s1.append(bt(B.take === x[1] ? 'on' : '', x[0], function () { B.take = x[1]; B.st = ''; save(); draw(); })); }); c1.append(s1);
    if (!B.take) c1.append(field('Delivery date promised', { value: B.pdd, type: 'date', set: function (v) { B.pdd = v; } }));
    c1.append(field('Note on the invoice', { value: B.note, area: 1, max: 300, set: function (v) { B.note = v; } }));
    var r2 = el('div', 'r'); r2.append(field('Extra discount (Rs)', { value: B.x ? nf(B.x) : '', ph: '0', mode: 'numeric', set: function (v) { B.x = Math.max(0, num(v)); } }), field('Delivery charges (Rs)', { value: B.deliv ? nf(B.deliv) : '', ph: '0', mode: 'numeric', set: function (v) { B.deliv = Math.max(0, num(v)); } }));
    var s2 = el('div', 's'); ['Cash', 'Card', 'Online transfer'].forEach(function (x) { s2.append(bt(B.pay.m === x ? 'on' : '', x, function () { B.pay.m = x; B.st = ''; save(); draw(); })); });
    payF = field('Paid now (Rs)', { value: B.pay.amt ? nf(B.pay.amt) : '', ph: '0', mode: 'numeric', set: function (v) { B.pay.amt = Math.max(0, num(v)); } }); var fl = bt('o', 'Paid in full', function () { B.pay.amt = Math.max(0, tot().n - num(B.qr)); B.st = ''; save(); draw(); }), r3 = el('div', 'r'); fl.style.alignSelf = 'end'; r3.append(payF, fl);
    zz = el('div', 'z'); c2.append(el('h3', '', 'Payment'), r2, s2, r3, field('Salesman', { value: B.by, max: 40, set: function (v) { B.by = v; put('sf_by', v); } }), zz); sums(); stat();
  }
  function stat() {
    foot.textContent = '';
    if (B.st) foot.append(el('div', 'sn' + (B.st === 'in' || B.st === 'ok' ? ' ok' : ''), B.st === 'ok' ? 'It is in the showroom system now, under Drafts. Umar adds the payment proof and saves it.' : B.st === 'in' ? 'Sent. It reaches the showroom system in 1 to 3 minutes.' : B.st === 'wait' ? 'Not sent yet. It will be sent by itself when the internet is back.' : 'Printed. Please enter this bill in the showroom system.'));
    foot.append(bt('p', B.rev ? 'Print again' : 'Print invoice', print)); if (B.lines.length && tot().bal >= 1) foot.append(bt('o', 'Show QR to pay', showQr)); if (B.rev) foot.append(bt('o', 'Send on WhatsApp', share));
    var c = 0, nb = bt('o', B.rev ? 'New invoice' : 'Clear', function () { if (B.lines.length && !B.rev && !c) { c = 1; nb.textContent = 'Tap again to clear'; return; } B = fresh(); save(); draw(); if (ov.dataset.p) close(); }); foot.append(nb);
  }
  function open() {
    if (!ov) {
      ov = el('div', 'tmi'); ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-label', 'Invoice'); var h = el('div', 'h'), h2 = el('h2', '', 'New invoice'), x = bt('x', '\u00d7', close); x.setAttribute('aria-label', 'Close'); h2.append(el('small')); h.append(h2, x);
      body = el('div', 'm'); foot = el('div', 'ft'); ov.append(h, body, foot); D.body.append(ov);
    }
    draw(); ov.classList.add('on'); D.documentElement.style.overflow = 'hidden';
  }
  function close() { if (ov) ov.classList.remove('on'); D.documentElement.style.overflow = ''; }

  /* ---------- add another product: every product of the website, and stock that has no page ---------- */
  var list = null;
  async function names() {
    if (list) return list; var h = new DOMParser().parseFromString(await (await fetch('/all-products/')).text(), 'text/html'), seen = {}; list = [];
    h.querySelectorAll('a[href*="products/"]').forEach(function (a) { var m = a.getAttribute('href').match(/products\/([^\/?#]+)/), t = a.querySelector('h2,h3,.nm,b,strong'), n = t && t.textContent.trim(); if (m && n && !seen[m[1]] && !/all-products/.test(m[1])) { seen[m[1]] = 1; list.push([n, m[1]]); } });
    var page = {}; Object.keys(T.S.web).forEach(function (s) { T.S.web[s].forEach(function (x) { if (x[0]) page[x[1]] = 1; }); });
    T.S.items.forEach(function (i, j) { if (!page[j] && i[5]) list.push([i[0], null, i]); }); return list;
  }
  function find() {
    body.textContent = ''; foot.textContent = ''; zz = null; ov.querySelector('h2').firstChild.textContent = 'Add product';
    var g = el('div', 'g'), c = el('div', 'c'), i = el('input'), f = el('div', 'fd'); g.style.gridTemplateColumns = '1fr'; f.style.maxHeight = 'none'; i.type = 'search'; i.placeholder = 'Search: soft, dreamer, pillow, sofa'; i.setAttribute('aria-label', 'Search product'); c.append(i, f); g.append(c); body.append(g); foot.append(bt('o', 'Back to the invoice', draw)); f.append(el('div', 'em', 'Opening the list...'));
    var row = function (a, b, no, fn) { var x = bt('', '', fn); x.append(el('span', '', a), el('span', no ? 'no' : '', b)); f.append(x); };
    var show = function () {
      var w = i.value.toLowerCase().replace(/[\u00d7*]/g, 'x').split(/\s+/).filter(Boolean), n = 0; f.textContent = '';
      list.forEach(function (x) {
        if (n > 80 || !w.every(function (y) { return x[0].toLowerCase().indexOf(y) >= 0; })) return; n++;
        if (x[1]) { var q = (T.S.web[x[1]] || []).reduce(function (s, y) { return s + T.free(T.S.items[y[1]]); }, 0); row(x[0], q ? q + ' in stock' : 'Not in stock', !q, function () { sizes(x); }); }
        else row(x[0], T.free(x[2]) ? T.free(x[2]) + ' in stock' : 'Booked', !T.free(x[2]), function () { add({ s: '', l: '', k: x[2][5], n: x[0], z: '', q: 1, p: x[2][6] || 0, dv: 0 }); draw(); });
      });
      if (!n) f.append(el('div', 'em', 'Nothing found'));
    };
    var sizes = async function (x) {
      f.textContent = ''; f.append(el('div', 'em', 'Opening ' + x[0] + '...')); var P;
      try { P = JSON.parse(new DOMParser().parseFromString(await (await fetch('/products/' + x[1] + '/')).text(), 'text/html').getElementById('pdata').textContent); } catch (e) { f.textContent = ''; f.append(el('div', 'em', 'Could not open it. Check the internet and try again.')); return; }
      if (new Date() >= new Date('2027-01-01T00:00:00+05:00')) P.v.forEach(function (v) { if (v[3] > v[2]) v[2] = v[3]; }); /* the New Year sale ends by itself, same as on the pages */
      if (P.v.length === 1) { add(lineOf(x[1], x[0], P.v[0])); draw(); return; }
      f.textContent = ''; f.append(el('h3', '', x[0])); P.v.forEach(function (v) { var s = T.inStock(x[1], v[0] + '|' + v[1]); row([v[0], v[1]].filter(Boolean).join(', ') + ' \u00b7 ' + rs(v[2]).replace(' ', '\u00a0'), s ? s + ' in stock' : 'Not in stock', !s, function () { add(lineOf(x[1], x[0], v)); draw(); }); });
      body.scrollTop = 0;
    };
    i.oninput = function () { if (list) show(); }; names().then(show, function () { list = null; f.textContent = ''; f.append(el('div', 'em', 'Could not open the list. Check the internet and try again.')); });
  }

  /* ---------- paper ---------- */
  function words(n) {
    n = Math.round(n); if (!n) return 'Zero'; var a = ' One Two Three Four Five Six Seven Eight Nine Ten Eleven Twelve Thirteen Fourteen Fifteen Sixteen Seventeen Eighteen Nineteen'.split(' '), b = '  Twenty Thirty Forty Fifty Sixty Seventy Eighty Ninety'.split(' ');
    var two = function (v) { return v < 20 ? a[v] : b[Math.floor(v / 10)] + (v % 10 ? ' ' + a[v % 10] : ''); }, three = function (v) { return v >= 100 ? a[Math.floor(v / 100)] + ' Hundred' + (v % 100 ? ' ' + two(v % 100) : '') : two(v); }, o = [];
    [[1e7, 'Crore'], [1e5, 'Lakh'], [1e3, 'Thousand']].forEach(function (x) { var k = Math.floor(n / x[0]); n %= x[0]; if (k) o.push((k > 99 ? words(k) : two(k)) + ' ' + x[1]); }); if (n) o.push(three(n)); return o.join(' ');
  }
  /* Raast QR with the amount inside: same text as on the showroom system's own invoice */
  function raast(iban, amt) {
    iban = String(iban || '').replace(/\s+/g, '').toUpperCase(); if (!/^PK\d{2}[A-Z]{4}[0-9A-Z]{16}$/.test(iban)) return '';
    var tl = function (k, v) { return k + ('0' + v.length).slice(-2) + v; }, e = pkDate(Date.now() + 30 * 864e5).split('-'), s = tl('00', '02') + tl('01', '12') + tl('02', '00') + tl('04', iban) + tl('05', String(Math.round(amt))) + tl('07', e[2] + e[1] + e[0] + '2359') + '1004', c = 0xFFFF;
    for (var i = 0; i < s.length; i++) { c ^= (s.charCodeAt(i) & 255) << 8; for (var k = 0; k < 8; k++) c = c & 0x8000 ? ((c << 1) ^ 0x1021) & 0xFFFF : (c << 1) & 0xFFFF; } return s + ('000' + c.toString(16).toUpperCase()).slice(-4);
  }
  var qrp = null; function qrLib() { return window.qrcode ? Promise.resolve() : qrp || (qrp = new Promise(function (y, n) { var s = el('script'); s.src = '/assets/team-qr.js?v1'; s.onload = y; s.onerror = function () { qrp = null; n(); }; D.head.append(s); })); }
  function paper() {
    var t = tot(), sh = T.S.shop || {}, p = el('div', 'tmy'), add = function (to, tag, c, x) { var e = el(tag, c, x); to.append(e); return e; };
    var a = add(p, 'div', 'a'), a1 = add(a, 'div'), lg = D.querySelector('header .logo svg, .logo svg'); if (lg) a1.append(lg.cloneNode(true)); add(a1, 'p', '', sh.addr || '16/1-A Jail Road, Lahore'); add(a1, 'p', '', sh.phone || ''); a1.lastChild.style.marginTop = '0'; var w = add(a, 'div', 'w'); add(w, 'b', '', 'INVOICE'); add(w, 'span', '', 'Order no. ' + B.no);
    add(p, 'div', 'ln'); var i = add(p, 'div', 'i'), cell = function (h, v) { var d = add(i, 'div'); add(d, 'h4', '', h); add(d, 'div', '', v); }; cell('Date', dl(B.date)); cell('Salesman', B.by || 'Showroom'); cell('Delivery', B.take ? 'Taken by customer' : B.pdd ? 'Promised ' + dl(B.pdd) : 'To be delivered'); cell('Payment', t.n && t.bal < 1 ? 'Paid in full' : t.paid ? 'Partly paid' : 'Payment due');
    var b = add(p, 'div', 'bt'), b1 = add(b, 'div'); add(b1, 'h4', '', 'Billed to'); add(b1, 'div', 'nm', B.cust.name || 'Walk-in customer'); if (B.cust.phone) add(b1, 'p', '', 'Phone  ' + B.cust.phone); if (B.cust.addr) add(b1, 'p', '', B.cust.addr);
    var am = add(b, 'div', 'am'); add(am, 'h4', '', t.bal >= 1 ? 'Balance due' : 'Total paid'); add(am, 'b', '', rs(t.bal >= 1 ? t.bal : t.n)); add(am, 'span', '', 'Invoice total ' + rs(t.n) + ' \u00b7 Paid ' + rs(t.paid));
    var tb = add(p, 'table'), hr = add(add(tb, 'thead'), 'tr'); ['#', 'Description', 'Price (Rs)', 'Qty', 'Discount', 'Net (Rs)'].forEach(function (x) { add(hr, 'th', '', x); }); var bd = add(tb, 'tbody');
    B.lines.forEach(function (l, n) { var r = add(bd, 'tr'); add(r, 'td', '', n + 1); var d = add(r, 'td', '', l.n); if (l.z) add(d, 'small', '', l.z); add(r, 'td', '', nf(l.p)); add(r, 'td', '', l.q); var o = add(r, 'td', '', off(l) ? '- ' + nf(off(l)) : ''); if (off(l)) add(o, 'small', '', l.dv + '% off'); add(r, 'td', '', nf(l.q * l.p - off(l))); });
    var u = add(p, 'div', 'u'), u1 = add(u, 'div'), v = add(u, 'div', 'v'), row = function (x, y, c) { add(v, 'span', c, x); add(v, 'span', c, y).style.textAlign = 'right'; };
    add(u1, 'h4', '', 'Amount in words'); add(u1, 'p', 'wd', 'Rupees ' + words(t.n) + ' Only'); add(u1, 'h4', '', 'Payment received'); add(u1, 'p', '', t.paid ? [t.paid - num(B.qr) >= 1 ? rs(t.paid - num(B.qr)) + ' by ' + B.pay.m.toLowerCase() : '', num(B.qr) ? rs(num(B.qr)) + ' by bank transfer (QR code)' : ''].filter(Boolean).join(' \u00b7 ') : 'No payment received yet.'); if (B.note.trim()) { add(u1, 'h4', '', 'Note'); add(u1, 'p', '', B.note.trim()); }
    row('Subtotal', nf(t.g)); if (t.d) row('Item discounts', '- ' + nf(t.d)); if (num(B.x)) row('Extra discount', '- ' + nf(num(B.x))); if (num(B.deliv)) row('Delivery charges', nf(num(B.deliv))); row('Net amount', rs(t.n), 't'); if (t.paid) row('Amount paid', '- ' + nf(t.paid)); row('Balance due', rs(t.bal), 'd');
    var k = sh.bank; if (k && t.bal >= 1) { var q = add(p, 'div', 'bk'), q1 = add(q, 'div'); add(q1, 'h4', '', 'Pay by bank transfer'); add(q1, 'b', '', k.title || ''); add(q1, 'p', '', k.bank || ''); if (k.acno) add(q1, 'p', '', 'Account no.  ' + k.acno); if (k.iban) add(q1, 'p', '', 'IBAN  ' + k.iban);
      var tx = raast(k.iban, t.bal); if (tx && window.qrcode) { try { var z = window.qrcode(0, 'M'); z.addData(tx); z.make(); var q2 = add(q, 'div', 'qr'), im = add(q2, 'img'); im.src = z.createDataURL(6, 0); im.alt = ''; add(q2, 'div', '', 'Scan to pay ' + rs(t.bal)); p.dataset.qr = tx; } catch (e) {} } }
    var sg = add(p, 'div', 'sg'); add(sg, 'div', '', 'Customer signature'); add(sg, 'div', '', 'For Diamond SupremeFoam Flagship Store');
    var fn = add(p, 'div', 'fn'); if (sh.terms) add(fn, 'p', '', 'Terms: ' + sh.terms); add(fn, 'p', '', 'This order gets its final invoice number when the showroom saves it. Please keep this paper for delivery.');
    return p;
  }
  async function print() {
    var bad = 0; [[nameF, B.cust.name], [phoneF, B.cust.phone]].forEach(function (x) { if (x[0] && !String(x[1]).trim()) { x[0].i.classList.add('e'); if (!bad++) x[0].i.scrollIntoView({ block: 'center' }); } });
    if (!B.lines.length) { T.toast('Add a product first.'); return; } if (B.lines.some(function (l) { return !l.p; })) { T.toast('One product has no price. Write the price first.'); return; } if (bad) { T.toast('Write the customer name and phone first.'); return; } if (num(B.pay.amt) + num(B.qr) > tot().n) { T.toast('Paid amount is more than the bill.'); return; }
    if (tot().bal >= 1) try { await qrLib(); } catch (e) {}
    D.querySelectorAll('.tmy').forEach(function (x) { x.remove(); }); var p = paper(), old = D.title; D.body.append(p); D.title = 'Invoice ' + B.no; D.documentElement.classList.add('tmP');
    if (!B.st || B.st === 'hand') { B.rev++; B.st = 'wait'; save(); var q = get('sf_billq') || {}; q[B.id] = pack(); put('sf_billq', q); send(); }
    var first = B.rev === 1 && tot().bal >= 1, done = function () { D.title = old; stat(); if (first) { first = false; showQr(); } }; addEventListener('afterprint', done, { once: true });
    if (p.querySelector('img')) await p.querySelector('img').decode().catch(function () {});
    window.print(); ov.dataset.p = 1; setTimeout(done, 1500);
  }
  /* big QR on the screen: the customer scans it with his bank app, the amount is inside the code */
  async function showQr() {
    var t = tot(), k = (T.S.shop || {}).bank, tx = k ? raast(k.iban, t.bal) : ''; if (!B.lines.length || t.bal < 1) return;
    try { await qrLib(); } catch (e) {} if (!tx || !window.qrcode) { T.toast('The QR code could not open. Check the internet and try again.'); return; }
    D.querySelectorAll('.tmk').forEach(function (x) { x.remove(); }); var z = window.qrcode(0, 'M'); z.addData(tx); z.make();
    var w = el('div', 'tmk'), im = el('img'), lg = D.querySelector('header .logo svg, .logo svg'), c = 0, b = el('div', 'bb'), ok = bt('p', 'Money received', function () { if (!c) { c = 1; ok.textContent = 'Money is in our bank? Tap again'; return; } B.qr = num(B.qr) + t.bal; B.st = ''; save(); w.remove(); draw(); T.toast('Paid in full. Print the invoice again.', 5000); });
    w.setAttribute('role', 'dialog'); w.setAttribute('aria-label', 'Scan to pay'); w.dataset.qr = tx; im.src = z.createDataURL(12, 0); im.alt = 'QR code to pay ' + rs(t.bal); if (lg) w.append(lg.cloneNode(true));
    w.append(el('h2', '', 'Scan to pay'), el('div', 'am', rs(t.bal)), im, el('p', '', 'Open your bank app and scan this code. If your app does not show the amount, please type it.'), el('p', 'sm', (k.title || '') + ' \u00b7 ' + (k.bank || '')), el('p', 'sm', 'Invoice ' + B.no));
    b.append(ok, bt('o', 'Close', function () { w.remove(); })); w.append(b); ov.append(w);
  }
  function pack() { var t = tot(), qr = Math.min(num(B.qr), t.paid), c1 = Math.max(0, t.paid - qr); return { id: B.id, no: B.no, rev: B.rev, date: B.date, by: B.by, cust: B.cust, lines: B.lines.map(function (l) { return { s: l.s, l: l.l, k: l.k || '', n: l.n, z: l.z, q: l.q, p: l.p, dv: l.dv }; }), x: num(B.x), deliv: num(B.deliv), pay: c1 ? { m: B.pay.m, amt: c1 } : { m: qr ? 'Online transfer' : B.pay.m, amt: qr }, pay2: c1 && qr ? { m: 'Online transfer', amt: qr } : null, take: B.take, pdd: B.take ? '' : B.pdd, note: [B.note.trim(), c1 && qr ? 'Paid ' + rs(c1) + ' ' + B.pay.m.toLowerCase() + ' and ' + rs(qr) + ' by QR.' : ''].filter(Boolean).join(' '), net: t.n }; }
  var going = false;
  async function send() { /* bills wait on the tablet until the shop's server has them */
    if (going) return; going = true; var q = get('sf_billq') || {};
    for (var id in q) { var r = q[id].rev, a = await T.box({ do: 'bill', bill: q[id] }), n = get('sf_billq') || {}; if (a && (a.ok || a.error === 'off')) { if (n[id] && n[id].rev === r) { delete n[id]; put('sf_billq', Object.keys(n).length ? n : null); } if (B.id === id && B.rev === r) { B.st = a.ok ? 'in' : 'hand'; save(); if (ov && foot.querySelector('.p')) stat(); } if (a.ok) { way(id, r); follow(id, 70000); } } }
    going = false;
  }
  /* bills on their way to the showroom system (sf_billw). The tablet keeps asking until each one is inside, also after "New invoice", on any page,
     and when the website is opened or shown again; the server starts the task again if a bill was missed */
  var tim = {}, last = {};
  function way(id, r) { var w = get('sf_billw') || {}; if (r) w[id] = { r: r, t: Date.now() }; else delete w[id]; put('sf_billw', Object.keys(w).length ? w : null); }
  function follow(id, ms) { clearTimeout(tim[id]); tim[id] = setTimeout(function () { ask(id); }, ms); }
  async function ask(id) {
    var w = (get('sf_billw') || {})[id]; if (!w) return; if (Date.now() - w.t > 7 * 864e5) { way(id); return; }
    last[id] = Date.now(); var a = await T.box({ do: 'check', id: id }), n = (get('sf_billw') || {})[id]; if (!n) return;
    if (a && a.error === 'bill') { way(id); return; }
    if (a && a.done && n.r === w.r) { way(id); if (B.id === id && B.rev === w.r && B.st === 'in') { B.st = 'ok'; save(); if (ov && foot.querySelector('.p')) stat(); } return; }
    if (D.visibilityState !== 'hidden') follow(id, Date.now() - n.t < 9e5 ? 40000 : 180000);
  }
  function again() { if (D.visibilityState === 'hidden') return; if (get('sf_billq')) send(); Object.keys(get('sf_billw') || {}).forEach(function (id) { if (Date.now() - (last[id] || 0) > 20000) follow(id, 1500); }); }
  function share() {
    var t = tot(), x = 'Diamond SupremeFoam Flagship Store\nInvoice ' + B.no + ', ' + dl(B.date) + '\n' + B.cust.name + (B.cust.phone ? ', ' + B.cust.phone : '') + '\n\n' + B.lines.map(function (l) { return l.q + ' x ' + l.n + (l.z ? ', ' + l.z : '') + ': ' + rs(l.q * l.p - off(l)); }).join('\n') + '\n\nTotal: ' + rs(t.n) + '\nPaid: ' + rs(t.paid) + '\nBalance: ' + rs(t.bal);
    window.open('https://wa.me/?text=' + encodeURIComponent(x), '_blank', 'noopener');
  }
  badge(); if (B.st === 'in' && !(get('sf_billw') || {})[B.id]) way(B.id, B.rev); again(); addEventListener('online', again); addEventListener('pageshow', function (e) { if (e.persisted) again(); }); D.addEventListener('visibilitychange', again);
  T.paper = paper; T.ready();
})();
