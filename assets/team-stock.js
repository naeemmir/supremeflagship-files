/* Team stock view. Runs only when the website was opened with the private team link.
   Stock comes from /assets/team-stock.json, which is locked: it opens only with the code in that link. */
(async function () {
  var K = window.sfTeam; if (!K) return;
  function b(s) { s = s.replace(/-/g, '+').replace(/_/g, '/'); while (s.length % 4) s += '='; return Uint8Array.from(atob(s), function (c) { return c.charCodeAt(0); }); }
  var S, last = '';
  async function take(tries) { /* newest stock file; true when it is new */
    var r = null;
    for (var n = 0; n < tries && !r; n++) { /* weak internet: try again */
      try { var q0 = await fetch('/assets/team-stock.json?t=' + Date.now(), { cache: 'no-store' }); if (q0.ok) r = await q0.json(); } catch (x) {}
      if (!r && n < tries - 1) await new Promise(function (y) { setTimeout(y, 900 * (n + 1)); });
    }
    if (!r || r.iv === last) return false;
    var k = await crypto.subtle.importKey('raw', b(K), 'AES-GCM', false, ['decrypt']);
    S = JSON.parse(new TextDecoder().decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: b(r.iv) }, k, b(r.d)))); last = r.iv; return true;
  }
  try { if (!await take(4)) return; } catch (e) { try { if (e && e.name === 'OperationError') sessionStorage.removeItem('sf_team'); } catch (x) {} return; }

  var I, W, at, old, when, D = document;
  function el(t, c, x) { var e = D.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function bt(c, x, f) { var e = el('button', c, x); e.type = 'button'; e.onclick = f; return e; }
  function set() {
    I = S.items; W = S.web; at = new Date(S.at); old = Date.now() - at > 20 * 36e5;
    when = at.toLocaleString('en-GB', { timeZone: 'Asia/Karachi', day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit', hour12: true });
  }
  set();
  function free(x) { return Math.max(0, x[2] + x[3] - x[4]); }
  function where(x) { var p = []; if (x[2]) p.push('Showroom ' + x[2]); if (x[3]) p.push('Safawala ' + x[3]); if (x[4]) p.push(x[4] + ' booked'); return p.join(' \u00b7 '); }

  var st = el('style'); st.textContent =
    '.tms{background:#0b2a5b;color:#fff;display:flex;gap:10px 16px;align-items:center;justify-content:center;flex-wrap:wrap;padding:8px 14px;font:500 15px/1.3 Inter,sans-serif}' +
    '.tms.old{background:#a31621}.tms button{font:600 15px Inter,sans-serif;background:#fff;color:#0b2a5b;border:0;border-radius:999px;padding:9px 18px;min-height:42px;cursor:pointer}.tms button.g{background:#1d7a4c;color:#fff}.tms button[disabled]{opacity:.75}.tms .tb{display:flex;gap:8px;flex-wrap:wrap;justify-content:center}' +
    '.tmr{display:inline-flex;align-items:center;gap:8px}.tmr:before{content:"";width:17px;height:17px;flex:none;background:currentColor;-webkit-mask:var(--ri) center/contain no-repeat;mask:var(--ri) center/contain no-repeat;--ri:url("data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 24 24%27 fill=%27none%27 stroke=%27%23000%27 stroke-width=%272.8%27 stroke-linecap=%27round%27 stroke-linejoin=%27round%27%3E%3Cpath d=%27M20.5 12a8.5 8.5 0 1 1-2.6-6.1L21 8.6M21 3.2v5.4h-5.4%27/%3E%3C/svg%3E")}.tmr.go:before{animation:tmr 1s linear infinite}@keyframes tmr{to{transform:rotate(360deg)}}' +
    '.tmt{position:fixed;left:50%;bottom:calc(26px + env(safe-area-inset-bottom));transform:translateX(-50%);z-index:100005;background:#0b1f44;color:#fff;border-radius:999px;padding:13px 22px;font:600 15px/1.3 Inter,sans-serif;max-width:88vw;text-align:center;box-shadow:0 6px 24px rgba(0,0,0,.28)}' +
    '.tmp{position:fixed;left:0;right:0;top:0;z-index:100004;display:flex;justify-content:center;pointer-events:none}.tmp span{background:#0b2a5b;color:#fff;font:600 14px Inter,sans-serif;border-radius:0 0 14px 14px;padding:calc(10px + env(safe-area-inset-top)) 20px 10px}' +
    '.tmb .mk{display:block;width:100%;margin-top:14px;background:#1d7a4c;color:#fff;border:0;border-radius:12px;font:600 17px Inter,sans-serif;padding:14px;min-height:50px;cursor:pointer}' +
    '.tmb{border:2px solid #0b3d91;border-radius:14px;padding:14px 16px;background:#f3f7ff;color:#0b1f44;font:500 15px/1.4 Inter,sans-serif}' +
    '.tmb.no{border-color:#c0392b;background:#fdf3f2}.tmb b.tmn{display:block;font:600 23px/1.2 Jost,sans-serif;color:#0a6b3d}.tmb.no b.tmn{color:#a93226}' +
    '.tmb ul{list-style:none;margin:10px 0 0;padding:8px 0 0;border-top:1px solid #cfdcf3}.tmb li{display:flex;justify-content:space-between;gap:12px;padding:4px 0}.tmb li span:last-child{white-space:nowrap;flex:none;font-weight:600}.tmb li.on{color:#0a6b3d;font-weight:600}' +
    '.tmc{font:600 14px Inter,sans-serif;color:#0a6b3d;margin-top:2px}.tmc.no{color:#8b93a5;font-weight:500}' +
    'table.pt td.tmq,table.pt th.tmq{text-align:right;white-space:nowrap}table.pt td.tmq{color:#0a6b3d;font-weight:600}table.pt td.tmq.no{color:#a0a7b8;font-weight:500}' +
    '.tmo{position:fixed;inset:0;z-index:100000;background:#fff;color:#0b1f44;display:none;flex-direction:column;font:500 16px/1.4 Inter,sans-serif}.tmo.on{display:flex}' +
    '.tmo .hd2{background:#0b2a5b;color:#fff;padding:calc(12px + env(safe-area-inset-top)) 16px 12px;display:grid;gap:10px}.tmo .hd2>div{display:flex;justify-content:space-between;align-items:center;gap:12px}' +
    '.tmo h2{margin:0;font:600 22px Jost,sans-serif;color:#fff}.tmo h2 small{display:block;font:500 13px Inter,sans-serif;opacity:.85}.tmo .x{width:46px;height:46px;border-radius:50%;border:0;background:#fff;color:#0b2a5b;font:600 26px/1 Arial;cursor:pointer;flex:none}' +
    '.tmo .rr{display:flex;gap:10px;align-items:center}.tmo .rr .tmr{border:0;border-radius:999px;background:#fff;color:#0b2a5b;font:600 15px Inter,sans-serif;padding:11px 18px;cursor:pointer}.tmo input{width:100%;box-sizing:border-box;border:0;border-radius:12px;padding:13px 14px;font:500 17px Inter,sans-serif;color:#0b1f44;background:#fff}' +
    '.tmo .cs{display:flex;gap:8px;overflow-x:auto;padding:12px 16px 4px;flex:none}.tmo .cs button{flex:none;border:1px solid #cfdcf3;background:#f3f7ff;color:#0b2a5b;border-radius:999px;padding:9px 15px;font:600 14px Inter,sans-serif;cursor:pointer}.tmo .cs button.on{background:#0b3d91;color:#fff;border-color:#0b3d91}' +
    '.tmo .ls{flex:1;overflow-y:auto;-webkit-overflow-scrolling:touch;padding:4px 16px calc(24px + env(safe-area-inset-bottom))}.tmo table{width:100%;max-width:900px;margin:0 auto;border-collapse:collapse}.tmo th{position:sticky;top:0;background:#fff;text-align:right;font:600 13px/1.25 Inter,sans-serif;color:#5b6680;padding:10px 6px;border-bottom:2px solid #0b2a5b;vertical-align:bottom}.tmo th:first-child,.tmo td:first-child{text-align:left}' +
    '.tmo td{padding:11px 6px;border-bottom:1px solid #e4eaf5;text-align:right;font-variant-numeric:tabular-nums}.tmo td.f{font:600 18px Jost,sans-serif;color:#0a6b3d}.tmo tr.z td{color:#a0a7b8}.tmo tr.z td.f{color:#a93226}.tmo td a{color:#0b3d91;text-decoration:none}.tmo .em{text-align:center;padding:40px 0;color:#5b6680}' +
    '@media(max-width:600px){table.pt th,table.pt td{padding:10px 4px!important;font-size:13.5px}.tmo td,.tmo th{padding:10px 4px;font-size:14px}.tmo th{font-size:12px}}@media print{.tms,.tmb,.tmc,.tmq,.tmo,.tmt,.tmp{display:none!important}}';
  D.head.appendChild(st);

  /* 1. thin line at the very top of every page, with the Refresh button */
  var here = (location.pathname.match(/\/products\/([^\/]+)/) || [])[1], bar = el('div', 'tms'), txt = el('span'), tb = el('div', 'tb'), rf = [], redraw = [];
  function rfb() { var x = bt('tmr', 'Refresh', refresh); rf.push(x); return x; }
  tb.append(rfb(), bt('', 'See all stock', open)); bar.append(txt, tb); D.body.insertBefore(bar, D.body.firstChild);
  redraw.push(function () {
    var q = (W[here] || []).reduce(function (s, x) { return s + free(I[x[1]]); }, 0); bar.classList.toggle('old', old);
    txt.textContent = (here && !old ? (q ? q + ' in stock' : 'Not in stock') + ' \u00b7 ' : old ? 'Old stock: ' : 'Stock at ') + when;
  });
  var tt; function toast(x, ms) { D.querySelectorAll('.tmt').forEach(function (e) { e.remove(); }); clearTimeout(tt); if (!x) return; var t = el('div', 'tmt', x); t.setAttribute('role', 'status'); if (D.querySelector('.tmi.on')) t.style.bottom = 'calc(' + (D.querySelector('.tmi.on .ft').offsetHeight + 14) + 'px)'; D.body.append(t); if (ms !== 0) tt = setTimeout(function () { t.remove(); }, ms || 3500); }
  /* ask the shop's server for the stock of this minute; if it can't, take the newest saved stock */
  async function box(o) { try { var r = await fetch('/api/team_box.php', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(Object.assign({ t: K }, o)) }); if (r.status === 404) return { ok: false, error: 'off' }; return await r.json(); } catch (e) { return null; } }
  var busy = false;
  async function refresh() {
    if (busy) return; busy = true; var t0 = Date.now(), lab = function (x) { rf.forEach(function (y) { y.textContent = x; y.disabled = x !== 'Refresh'; y.classList.toggle('go', y.disabled); }); };
    lab('Updating...'); var got = false;
    try {
      got = await take(2); if (got) { set(); redraw.forEach(function (f) { f(); }); }
      var a = await box({ do: 'refresh' });
      if (a && a.ok) {
        toast('Collecting the stock. It takes 1 to 2 minutes, you can keep working.', 6000); got = false;
        while (Date.now() - t0 < 3e5 && !got) { await new Promise(function (y) { setTimeout(y, 5000); }); try { got = await take(1); } catch (x) {} }
        if (got) { set(); redraw.forEach(function (f) { f(); }); toast('Stock is new: ' + when, 4500); } else toast('No new stock came. This is the stock of ' + when + '.', 6000);
      } else toast(got ? 'Stock is new: ' + when : 'This is the newest saved stock: ' + when, 5000);
    } catch (e) { toast('No internet. This is the stock of ' + when + '.', 5000); }
    lab('Refresh'); busy = false;
  }
  /* page pulled down or reloaded: refresh too, if the stock is older than 5 minutes */
  try { var nv = performance.getEntriesByType('navigation')[0]; if (nv && nv.type === 'reload' && Date.now() - at > 3e5) setTimeout(refresh, 400); } catch (e) {}
  if (navigator.standalone || matchMedia('(display-mode: standalone)').matches) (function () { /* opened from the Home Screen: there is no pull-down of its own */
    var y0 = null, p = null, d = 0;
    addEventListener('touchstart', function (e) { y0 = scrollY <= 0 && e.touches.length === 1 && !e.target.closest('.tmo,.tmi') ? e.touches[0].clientY : null; d = 0; }, { passive: true });
    addEventListener('touchmove', function (e) { if (y0 === null) return; d = e.touches[0].clientY - y0; if (d > 40) { if (!p) { p = el('div', 'tmp'); p.append(el('span')); D.body.append(p); } p.firstChild.textContent = d > 110 ? 'Let go to refresh the stock' : 'Pull down to refresh'; } else if (p) { p.remove(); p = null; } }, { passive: true });
    addEventListener('touchend', function () { if (p) { p.remove(); p = null; } if (y0 !== null && d > 110) refresh(); y0 = null; }, { passive: true });
  })();

  /* 2. product page: stock of the chosen size, then every size that is in stock */
  var pd = D.getElementById('pdata'), anc = D.getElementById('stock');
  if (here && pd && anc) {
    var P = JSON.parse(pd.textContent), R = W[here] || [], card = el('div', 'tmb'), cur = P.v[0]; anc.after(card);
    var lab = function (v) { return [v[0], v[1]].filter(Boolean).join(', '); };
    var find = function (a, c) { var h = R.filter(function (x) { return x[0] === a + '|' + c; }); return h.length ? h.map(function (x) { return I[x[1]]; }) : []; };
    var sum = function (l) { return l.reduce(function (s, x) { return s + free(x); }, 0); };
    var draw = function () {
      var c = function (n) { var g = D.querySelectorAll('#opts .chips')[n], p = g && g.querySelector('[aria-pressed="true"]'); return p ? p.getAttribute('data-v') : null; };
      var a = c(0), t = c(1), v = P.v.filter(function (x) { return (a === null || x[0] === a) && (t === null || x[1] === t); })[0] || P.v[0];
      if (a !== null && t === null && !P.v.some(function (x) { return x[0] === a; })) v = P.v.filter(function (x) { return x[1] === a; })[0] || v;
      var got = find(v[0], v[1]), q = sum(got), near = R.filter(function (x) { return !x[0] && free(I[x[1]]); }), many = P.v.length > 1;
      cur = v; card.textContent = ''; card.classList.toggle('no', !q && !near.length);
      if (q || !near.length) {
        card.append(el('b', 'tmn', q ? q + ' in stock' : got.some(function (x) { return x[2] + x[3]; }) ? 'Already booked' : (many ? 'This size is not in stock' : 'Not in stock now')));
        got.forEach(function (x) { if (where(x)) card.append(el('div', '', where(x))); });
      }
      var ul = el('ul'), seen = 0;
      if (many) P.v.forEach(function (y) { var g = find(y[0], y[1]), s = sum(g); if (!s) return; seen++; var li = el('li', y === v ? 'on' : ''); li.append(el('span', '', lab(y)), el('span', '', s + ' in stock')); ul.append(li); });
      near.forEach(function (x) { seen++; var li = el('li'); li.append(el('span', '', I[x[1]][0]), el('span', '', free(I[x[1]]) + ' in stock')); ul.append(li); });
      if (seen) card.append(ul);
      card.append(bt('mk', window.sfBill && sfBill.n ? 'Add to invoice' : 'Make invoice', function () { bill('add', here, cur); }));
    };
    redraw.push(function () { R = W[here] || []; draw(); }); var op = D.getElementById('opts'); if (op) new MutationObserver(function () { draw(); }).observe(op, { childList: true, subtree: true, attributes: true, attributeFilter: ['aria-pressed'] });
    /* stock column in "All sizes and prices" */
    redraw.push(function () {
      D.querySelectorAll('.tmq').forEach(function (x) { x.remove(); });
      if (R.some(function (x) { return x[0]; })) D.querySelectorAll('table.pt').forEach(function (tb) {
        var hr = tb.querySelector('thead tr'); if (!hr) return; hr.append(el('th', 'tmq', 'Stock'));
        tb.querySelectorAll('tbody tr').forEach(function (tr) {
          var c = [].filter.call(tr.cells, function (x) { return !x.classList.contains('n'); }).map(function (x) { return x.textContent.trim(); });
          var v = P.v.filter(function (y) { return lab(y) === c.filter(Boolean).join(', '); })[0], s = v ? sum(find(v[0], v[1])) : null;
          tr.append(el('td', 'tmq' + (s ? '' : ' no'), s === null ? '' : s ? String(s) : '0'));
        });
      });
    });
  }

  /* 3. product cards */
  function cards() {
    D.querySelectorAll('a.card[href*="products/"]:not([data-tm])').forEach(function (a) {
      a.setAttribute('data-tm', '1'); var m = a.getAttribute('href').match(/products\/([^\/?#]+)/), tx = a.querySelector('.tx'); if (!m || !tx) return;
      var q = (W[m[1]] || []).reduce(function (s, x) { return s + free(I[x[1]]); }, 0); tx.append(el('div', 'tmc' + (q ? '' : ' no'), q ? q + ' in stock' : 'Not in stock'));
    });
  }
  redraw.push(function () { D.querySelectorAll('.tmc').forEach(function (x) { x.remove(); }); D.querySelectorAll('[data-tm]').forEach(function (x) { x.removeAttribute('data-tm'); }); cards(); });
  redraw.forEach(function (f) { f(); }); new MutationObserver(cards).observe(D.body, { childList: true, subtree: true });

  /* 4. full stock list with search */
  var ov, cat = '', list, tm;
  function open() {
    if (!ov) {
      ov = el('div', 'tmo'); ov.setAttribute('role', 'dialog'); ov.setAttribute('aria-label', 'All stock');
      var h = el('div', 'hd2'), t = el('div'), h2 = el('h2', '', 'All stock'); tm = el('small'); h2.append(tm); var x = bt('x', '\u00d7', close), rr = el('div', 'rr'); x.setAttribute('aria-label', 'Close'); rr.append(rfb(), x); t.append(h2, rr);
      var q = el('input'); q.type = 'search'; q.placeholder = 'Search: soft 78x72, dreamer, pillow'; q.setAttribute('aria-label', 'Search stock'); h.append(t, q);
      var cs = el('div', 'cs'), ls = el('div', 'ls'), names = I.map(function (i) { return i[1]; }).filter(function (c, n, l) { return l.indexOf(c) === n; });
      [''].concat(names).forEach(function (c) { var cb = bt(c === cat ? 'on' : '', c || 'All', function () { cat = c; cs.querySelectorAll('button').forEach(function (y) { y.classList.toggle('on', y === cb); }); list(); ls.scrollTop = 0; }); cs.append(cb); });
      list = function () {
        tm.textContent = when; var link = {}; Object.keys(W).forEach(function (s) { W[s].forEach(function (x) { link[x[1]] = s; }); });
        var w = q.value.toLowerCase().replace(/[×*]/g, 'x').replace(/(\d)\s*x\s*(?=\d)/g, '$1x').split(/\s+/).filter(Boolean), tb = el('table'), hr = el('tr'), n = 0;
        ['Item', 'Showroom', 'Safawala', 'Booked', 'Free to sell'].forEach(function (y) { hr.append(el('th', '', y)); }); tb.append(hr);
        I.forEach(function (i, j) {
          var s = (i[0] + ' ' + i[1]).toLowerCase(); if (cat && i[1] !== cat || !w.every(function (y) { return s.indexOf(y) >= 0; })) return;
          n++; var tr = el('tr', free(i) ? '' : 'z'), nm = el('td'); if (link[j]) { var a = el('a', '', i[0]); a.href = '/products/' + link[j] + '/'; nm.append(a); } else nm.textContent = i[0];
          tr.append(nm, el('td', '', i[2] || '-'), el('td', '', i[3] || '-'), el('td', '', i[4] || '-'), el('td', 'f', free(i))); tb.append(tr);
        });
        ls.textContent = ''; ls.append(n ? tb : el('div', 'em', 'Nothing found'));
      };
      q.oninput = list; list(); redraw.push(list); ov.append(h, cs, ls); D.body.append(ov);
      D.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
    }
    ov.classList.add('on'); D.documentElement.style.overflow = 'hidden';
  }
  function close() { if (ov) ov.classList.remove('on'); D.documentElement.style.overflow = ''; }

  /* 5. invoice on the tablet (assets/team-bill.js) */
  var T = window.sfBill = { K: K, get S() { return S; }, free: free, el: el, bt: bt, toast: toast, box: box, bar: tb, bar0: bar, inStock: function (s, l) { return (W[s] || []).filter(function (x) { return x[0] === l; }).reduce(function (n, x) { return n + free(I[x[1]]); }, 0); } }, q = [];
  function bill() { var a = arguments; T.run ? T.run.apply(null, a) : q.push(a); }
  T.ready = function () { q.splice(0).forEach(function (a) { T.run.apply(null, a); }); };
  var js = el('script'); js.src = '/assets/team-bill.js?v4'; D.head.append(js);
})();
