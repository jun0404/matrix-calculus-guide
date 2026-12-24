/* Experiments of the graduate lessons. Loaded only when a page contains one. Each experiment is a box
   <div class="box lab" data-lab="name"> whose static text stays below the live part, so a reader without scripts, or after an
   error, still has the mathematics. All calculations are plain functions in LAB.math, so tools/numcheck/labs.js can test them. */
(function (root) {
  'use strict';
  var M = {};

  /* ---------- calculations ---------- */
  M.rng = function (seed) {                                   // mulberry32: small, seeded, the same on every machine
    var a = seed >>> 0;
    return function () { a = (a + 0x6D2B79F5) >>> 0; var t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  };
  M.normal = function (u) { var spare = null; return function () { if (spare !== null) { var z = spare; spare = null; return z; } var r = Math.sqrt(-2 * Math.log(1 - u())), t = 2 * Math.PI * u(); spare = r * Math.sin(t); return r * Math.cos(t); }; };
  M.gcd = function (a, b) { while (b) { var t = a % b; a = b; b = t; } return a; };
  M.ends = function (tie) { var K = [0]; for (var i = 1; i <= tie.length; i++) if (i === tie.length || !tie[i]) K.push(i); return K; };   // tie[i]: point i+1 has the value of point i
  M.prefix = function (s) { var S = [0]; s.forEach(function (x) { S.push(S[S.length - 1] + x); }); return S; };
  M.maxOver = function (S, K) { return Math.max.apply(null, K.map(function (k) { return S[k]; })); };
  M.enumerate = function (n, K) {                             // sum of the maxima over all 2^n sign vectors
    var tot = 0, rows = [];
    for (var b = 0; b < (1 << n); b++) { var s = []; for (var i = 0; i < n; i++) s.push(b >> (n - 1 - i) & 1 ? -1 : 1); var m = M.maxOver(M.prefix(s), K); tot += m; if (n <= 6) rows.push([s, m]); }
    var den = n * (1 << n), g = M.gcd(tot, den) || 1;
    return { num: tot / g, den: den / g, value: tot / den, rows: rows };
  };
  M.recursion = function (n, K) {                             // the same mean by a recursion over (position, running maximum)
    var ok = {}; K.forEach(function (k) { ok[k] = 1; });
    var P = {}; P['0,0'] = 1;
    for (var k = 1; k <= n; k++) { var Q = {}; for (var key in P) { var q = key.split(','), S = +q[0], m = +q[1]; [-1, 1].forEach(function (e) { var t = S + e, mm = ok[k] ? Math.max(m, t) : m, kk = t + ',' + mm; Q[kk] = (Q[kk] || 0) + P[key] / 2; }); } P = Q; }
    var e = 0; for (var z in P) e += P[z] * +z.split(',')[1]; return e / n;
  };
  M.drawMax = function (u, n, K, ok) { var S = 0, m = 0; for (var k = 1; k <= n; k++) { S += u() < 0.5 ? 1 : -1; if (ok[k] && S > m) m = S; } return m / n; };

  M.dot = function (a, b) { return a[0] * b[0] + a[1] * b[1]; };
  M.eig2 = function (a, b, c) { var m = (a + c) / 2, d = Math.sqrt((a - c) * (a - c) / 4 + b * b); return [m + d, m - d]; };           // of [[a,b],[b,c]]
  M.gram = function (X) { var n = X.length, a = 0, b = 0, c = 0; X.forEach(function (x) { a += x[0] * x[0]; b += x[0] * x[1]; c += x[1] * x[1]; }); return [a / n, b / n, c / n]; };
  M.exactFit = function (X, y) {                              // least squares solution of minimum norm
    var G = M.gram(X), n = X.length, r = [0, 0]; X.forEach(function (x, i) { r[0] += x[0] * y[i] / n; r[1] += x[1] * y[i] / n; });
    var D = G[0] * G[2] - G[1] * G[1], t = G[0] + G[2];
    if (D > 1e-12 * t * t) return [(G[2] * r[0] - G[1] * r[1]) / D, (G[0] * r[1] - G[1] * r[0]) / D];
    return t > 0 ? [r[0] / t, r[1] / t] : [0, 0];             // rank one: G^+ = G / t^2, and G r = t r
  };
  M.gd = function (X, y, q, etas) {                           // both algorithms, step by step, from the residuals before the update
    var n = X.length, w = [0, 0], r = y.slice(), p = 0, pf = 0, out = [];
    etas.forEach(function (eta) {
      var rg = X.map(function (x, i) { return y[i] - M.dot(w, x); });
      var dw = [0, 0]; X.forEach(function (x, i) { dw[0] += eta / n * rg[i] * x[0]; dw[1] += eta / n * rg[i] * x[1]; });
      var ip = X.map(function (x) { return M.dot(x, q); }), con = X.map(function (x, i) { return eta / n * r[i] * ip[i]; });
      var mx = Math.max.apply(null, ip), e = ip.map(function (v) { return Math.exp(v - mx); }), Z = e.reduce(function (a, b) { return a + b; }, 0);
      var sm = e.map(function (v) { return v / Z; }), consm = sm.map(function (a, i) { return eta * a * r[i]; });
      var st = { eta: eta, w: w.slice(), r: r.slice(), rg: rg, dw: dw, ip: ip, con: con, sm: sm, consm: consm, pred: p, predw: M.dot(w, q) };
      var r2 = X.map(function (xj, j) { return r[j] - X.reduce(function (s, xi, i) { return s + eta / n * r[i] * M.dot(xi, xj); }, 0); });
      w = [w[0] + dw[0], w[1] + dw[1]]; p += con.reduce(function (a, b) { return a + b; }, 0); r = r2;
      st.w2 = w.slice(); st.pred2 = p; st.predw2 = M.dot(w, q); st.r2 = r.slice(); st.softmax = consm.reduce(function (a, b) { return a + b; }, 0); out.push(st);
    });
    return out;
  };

  M.vt = function (v0, t) { return 1 + (v0 - 1) * Math.exp(-2 * t); };
  /* One step of a scheme is Y -> a Y + b xi. kind: ode or sde, solver: exact, euler, frozen. c multiplies the score. */
  M.step = function (kind, solver, v0, T, s, h, c) {
    var v = M.vt(v0, T - s), E = Math.exp(h);
    if (kind === 'ode') return solver === 'euler' ? [1 + h * (1 - c / v), 0] : [E - (E - 1) * c / v, 0];
    return solver === 'euler' ? [1 + h * (1 - 2 * c / v), Math.sqrt(2 * h)] : [E - 2 * (E - 1) * c / v, Math.sqrt(E * E - 1)];
  };
  M.exactStep = function (kind, v0, T, s, h, c) {             // exact transition of the linear equation, by a fine composition of midpoint factors
    var a = 1, b2 = 0, m = 400, d = h / m;
    for (var i = 0; i < m; i++) { var v = M.vt(v0, T - s - (i + 0.5) * d), g = kind === 'ode' ? 1 - c / v : 1 - 2 * c / v, e = Math.exp(g * d); a *= e; b2 = b2 * e * e + (kind === 'ode' ? 0 : (Math.abs(g) < 1e-12 ? 2 * d : (e * e - 1) / g)); }
    return [a, Math.sqrt(b2)];
  };
  M.variances = function (o) {                                // exact variance of the scheme at every grid time
    var h = o.T / o.N, v = o.init === 'exact' ? M.vt(o.v0, o.T) : 1, out = [v], st = [];
    for (var k = 0; k < o.N; k++) { var q = o.solver === 'exact' ? M.exactStep(o.kind, o.v0, o.T, k * h, h, o.c) : M.step(o.kind, o.solver, o.v0, o.T, k * h, h, o.c); st.push(q); v = q[0] * q[0] * v + q[1] * q[1]; out.push(v); }
    return { v: out, steps: st, h: h };
  };
  M.w2 = function (v, v0) { return Math.abs(Math.sqrt(v) - Math.sqrt(v0)); };

  root.LAB = { math: M, reg: {}, mount: mount };
  if (typeof document === 'undefined') return;

  /* ---------- drawing and controls ---------- */
  var NS = 'http://www.w3.org/2000/svg';
  function el(tag, at, par, txt) { var e = document.createElementNS(NS, tag); for (var k in at) e.setAttribute(k, at[k]); if (txt !== undefined) e.textContent = txt; if (par) par.appendChild(e); return e; }
  function fmt(x, d) { if (!isFinite(x)) return 'not finite'; var a = Math.abs(x); if (a && (a >= 1e6 || a < 1e-4)) return x.toExponential(2).replace('-', '\u2212'); return x.toFixed(d === undefined ? 4 : d).replace(/^-(?=0*\.?0*$)/, '').replace('-', '\u2212'); }
  function table(head, rows, cap) { return '<div class="tablewrap"><table class="num">' + (cap ? '<caption>' + cap + '</caption>' : '') + '<tr>' + head.map(function (h) { return '<th scope="col">' + h + '</th>'; }).join('') + '</tr>' + rows.map(function (r) { return '<tr' + (r.cls ? ' class="' + r.cls + '"' : '') + '>' + r.map(function (c, i) { return i ? '<td>' + c + '</td>' : '<th scope="row">' + c + '</th>'; }).join('') + '</tr>'; }).join('') + '</table></div>'; }
  function query(name) { var o = {}; try { new URLSearchParams(location.search).forEach(function (v, k) { o[k] = v; }); } catch (e) { return null; } return o.lab === name ? o : null; }
  function share(name, host, o, H) {                          // only public parameters and the seed go into the address
    var u = location.origin + location.pathname + '?' + new URLSearchParams(Object.assign({ lab: name }, o)).toString() + '#' + host.id;
    if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(u).then(function () { H.toast('Link copied. It holds the settings, not your notes.'); }, function () { window.prompt('Copy this link', u); });
    else window.prompt('Copy this link', u);
  }
  function lines(box, series, o) {                            // a line chart. series: {y:[..], x:[..], c:color, d:dash, t:name}
    var W = wide(box), Hh = o.h || 220, l = 46, r = 12, t = 12, b = 30, xs = [], ys = [];
    series.forEach(function (s) { s.y.forEach(function (v, i) { if (isFinite(v)) { ys.push(v); xs.push(s.x ? s.x[i] : i); } }); });
    if (o.yin) ys = ys.concat(o.yin);
    var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys); if (y1 - y0 < 1e-9) { y0 -= 1; y1 += 1; } if (x1 === x0) x1 = x0 + 1; var p = (y1 - y0) * 0.07; y0 -= p; y1 += p;
    var X = function (v) { return l + (W - l - r) * (v - x0) / (x1 - x0); }, Y = function (v) { return Hh - b - (Hh - t - b) * (v - y0) / (y1 - y0); };
    box.innerHTML = ''; var s = el('svg', { viewBox: '0 0 ' + W + ' ' + Hh, role: 'img', 'aria-label': o.label }, box);
    ticks(y0, y1, 4).forEach(function (v) { el('line', { x1: l, x2: W - r, y1: Y(v), y2: Y(v), 'class': 'gr' }, s); el('text', { x: l - 6, y: Y(v) + 4, 'text-anchor': 'end' }, s, String(+v.toPrecision(3)).replace('-', '\u2212')); });
    ticks(x0, x1, 6).forEach(function (v) { el('text', { x: X(v), y: Hh - 10, 'text-anchor': 'middle' }, s, String(+v.toPrecision(3))); });
    if (o.xl) el('text', { x: W - r, y: Hh - 10, 'text-anchor': 'end', 'class': 'ax' }, s, o.xl);
    series.forEach(function (q) { var d = ''; q.y.forEach(function (v, i) { if (isFinite(v)) d += (d ? 'L' : 'M') + X(q.x ? q.x[i] : i).toFixed(1) + ' ' + Y(v).toFixed(1); }); el('path', { d: d, fill: 'none', stroke: q.c, 'stroke-width': q.w || 2, 'stroke-dasharray': q.d || 'none', 'stroke-linejoin': 'round' }, s); if (q.dots) q.y.forEach(function (v, i) { el('circle', { cx: X(q.x ? q.x[i] : i), cy: Y(v), r: 3, fill: q.c }, s); }); });
    return { X: X, Y: Y, svg: s };
  }
  function ticks(a, b, n) { var s = Math.pow(10, Math.floor(Math.log10((b - a) / n))), e = (b - a) / n / s; s *= e > 5 ? 10 : e > 2 ? 5 : e > 1 ? 2 : 1; var o = []; for (var v = Math.ceil(a / s) * s; v <= b + 1e-9; v += s) o.push(Math.abs(v) < 1e-12 ? 0 : v); return o; }
  function legend(items) { return '<p class="lableg">' + items.map(function (i) { return '<span><svg viewBox="0 0 26 8" aria-hidden="true"><line x1="1" x2="25" y1="4" y2="4" stroke="' + i[0] + '" stroke-width="2.4" stroke-dasharray="' + (i[1] || 'none') + '"/></svg>' + i[2] + '</span>'; }).join('') + '</p>'; }

  function wide(e) { return Math.max(290, Math.min(760, Math.round(e.clientWidth || 640))); }
  function onWidth(e, f) { var w = e.clientWidth; if (window.ResizeObserver) new ResizeObserver(function () { if (e.clientWidth && Math.abs(e.clientWidth - w) > 4) { w = e.clientWidth; f(); } }).observe(e); }

  function mount(host, H) {
    var name = host.getAttribute('data-lab'), f = root.LAB.reg[name];
    if (!f || host._lab) return; host._lab = 1;
    var live = document.createElement('div'); live.className = 'lablive';
    var st = host.querySelector('.labstatic');
    try {
      host.insertBefore(live, st); f(live, host, H);
      var d = document.createElement('details'); d.className = 'labwords'; d.innerHTML = '<summary>The same without the experiment</summary>'; host.insertBefore(d, st); d.appendChild(st);
    } catch (e) { live.remove(); host._lab = 0; var p = document.createElement('p'); p.className = 'laberr'; p.textContent = 'The experiment did not start. The text below gives the calculation.'; host.insertBefore(p, st); }
  }

  /* ---------- 1. thresholds ---------- */
  root.LAB.reg.thr = function (box, host, H) {
    var q = query('thr') || {}, S0 = [1, -1, 1, 1], st, stop = null, Wd = 640;
    function start(o) { o = o || {}; var s = o.s ? o.s.split('').map(function (c) { return c === '-' ? -1 : 1; }) : S0.slice(), n = s.length; if (n < 2 || n > 200) { s = S0.slice(); n = 4; } var t = (o.t || '').split('').map(function (c) { return c === '1'; }); st = { s: s, tie: s.map(function (_, i) { return i > 0 && !!t[i]; }), k: Math.min(n, Math.max(0, o.k === undefined ? 0 : +o.k || 0)), seed: +o.seed || 1 }; }
    start(q); var guess = H.store.get('lab:thr:guess', null);
    box.innerHTML = '<p>Drag the line or use the slider. A threshold takes all points on its left. Tap a sign to change it.</p>' +
      '<div class="labbar"><label>Example <select data-r="pre"><option value="0">four points, all distinct</option><option value="1">first two tied</option><option value="2">all four tied</option><option value="3">your own</option></select></label>' +
      '<label>Points <input data-r="n" type="number" min="2" max="200" step="1" inputmode="numeric"></label><button class="btn small" type="button" data-r="new">New signs</button><button class="btn small" type="button" data-r="reset">Reset</button></div>' +
      '<div class="labfig" data-r="fig"></div><label class="labslide">Threshold <input data-r="sl" type="range" min="0" step="1"></label><p class="labnow" data-r="now" aria-live="polite"></p>' +
      '<div data-r="res"></div><div class="labguess" data-r="gs"></div><details><summary>The numbers as a table</summary><div data-r="tab"></div></details><details data-r="allbox"><summary>All sign vectors</summary><div data-r="all"></div></details>' +
      '<p class="labfoot"><button class="btn small" type="button" data-r="share">Copy a link to this setting</button></p>';
    var R = {}; box.querySelectorAll('[data-r]').forEach(function (e) { R[e.getAttribute('data-r')] = e; });
    function K() { return M.ends(st.tie); }
    function xs() { var x = [], v = 0; st.s.forEach(function (_, i) { if (!st.tie[i]) v++; x.push(v); }); return x; }
    function draw() {
      var n = st.s.length, k0 = K(), S = M.prefix(st.s), W = Wd = wide(R.fig), l = 30, w = (W - 2 * l) / n, X = function (k) { return l + k * w; }, big = n <= 16;
      if (k0.indexOf(st.k) < 0) st.k = k0.reduce(function (a, b) { return Math.abs(b - st.k) < Math.abs(a - st.k) ? b : a; });
      var hi = Math.max.apply(null, S), lo = Math.min.apply(null, S), m = M.maxOver(S, k0), Hh = 250, y0 = 92, y1 = 236, Y = function (v) { return hi === lo ? (y0 + y1) / 2 : y1 - (y1 - y0) * (v - lo) / (hi - lo); };
      R.fig.innerHTML = ''; var g = el('svg', { viewBox: '0 0 ' + W + ' ' + Hh, role: 'img', 'aria-label': 'Points with signs above, prefix sums below. The table below has all numbers.' }, R.fig);
      el('rect', { x: 0, y: 8, width: X(st.k), height: 52, 'class': 'thrsel' }, g);
      for (var i = 0; i < n; i++) {
        var cx = X(i + 0.5), pos = st.s[i] > 0, tied = st.tie[i];
        if (tied) el('line', { x1: X(i - 0.5), x2: cx, y1: 34, y2: 34, 'class': 'thrtie' }, g);
        var pt = el('g', { 'class': 'thrpt ' + (pos ? 'pos' : 'neg'), 'data-i': i }, g);
        if (big) { el('rect', { x: cx - Math.min(w / 2, 22), y: 8, width: Math.min(w, 44), height: 52, fill: 'transparent' }, pt); if (pos) el('circle', { cx: cx, cy: 34, r: 13 }, pt); else el('rect', { x: cx - 12, y: 22, width: 24, height: 24, rx: 3 }, pt); el('text', { x: cx, y: 40, 'text-anchor': 'middle' }, pt, pos ? '+' : '\u2212'); }
        else el('rect', { x: X(i) + w * 0.1, y: pos ? 20 : 34, width: Math.max(1, w * 0.8), height: 14 }, pt);
      }
      el('text', { x: l, y: 78, 'class': 'ax' }, g, 'points in sorted order'); el('text', { x: W - l, y: 78, 'text-anchor': 'end', 'class': 'ax' }, g, 'prefix sums below');
      el('line', { x1: l, x2: W - l, y1: Y(0), y2: Y(0), 'class': 'gr' }, g); el('line', { x1: l, x2: W - l, y1: Y(m), y2: Y(m), 'class': 'thrmax' }, g);
      el('text', { x: W - l + 4, y: Y(m) + 4 }, g, String(m)); el('text', { x: 6, y: Y(0) + 4 }, g, '0');
      el('path', { d: S.map(function (v, k) { return (k ? 'L' : 'M') + X(k).toFixed(1) + ' ' + Y(v).toFixed(1); }).join(''), 'class': 'thrwalk' }, g);
      if (n <= 60) S.forEach(function (v, k) { var on = k0.indexOf(k) >= 0; el('circle', { cx: X(k), cy: Y(v), r: big ? 5 : 2.5, 'class': on ? 'thrk' : 'thrno' }, g); });
      var L = el('g', { 'class': 'thrline' }, g); el('line', { x1: X(st.k), x2: X(st.k), y1: 2, y2: Hh - 4 }, L); el('circle', { cx: X(st.k), cy: Y(S[st.k]), r: 8, 'class': 'thrcur' }, L); el('rect', { x: X(st.k) - 22, y: 0, width: 44, height: Hh, fill: 'transparent', 'class': 'thrgrab' }, L);
      R.sl.max = k0.length - 1; R.sl.value = k0.indexOf(st.k); R.n.value = n;
      var say = (st.k === 0 ? 'Threshold to the left of all points' : 'Threshold after ' + st.k + ' of ' + n + ' points') + ': prefix sum ' + String(S[st.k]).replace('-', '\u2212') + ', normalized ' + fmt(S[st.k] / n) + '. ' + (S[st.k] === m ? 'This is the largest value for these signs.' : 'The largest value for these signs is ' + m + '.');
      R.now.textContent = say; R.sl.setAttribute('aria-valuetext', say);
      R.tab.innerHTML = table(['k', 'point', 'sign', 'tied with the one before', 'prefix sum', 'possible threshold'], S.map(function (v, k) { var r = [k, k ? 'x' + '<sub>(' + k + ')</sub> = ' + xs()[k - 1] : 'none', k ? '<button type="button" class="tgl" data-i="' + (k - 1) + '" aria-label="Change the sign of point ' + k + '">' + (st.s[k - 1] > 0 ? '+1' : '\u22121') + '</button>' : '', k > 1 ? '<label class="tgl"><input type="checkbox" data-t="' + (k - 1) + '"' + (st.tie[k - 1] ? ' checked' : '') + ' aria-label="Point ' + k + ' has the same value as point ' + (k - 1) + '"></label>' : '', String(v).replace('-', '\u2212'), k0.indexOf(k) >= 0 ? 'yes' : 'no']; if (k === st.k) r.cls = 'cur'; return r; }).slice(0, 61)) + (n > 60 ? '<p>The first 60 points.</p>' : '');
    }
    function means() {
      if (stop) { stop(); stop = null; }
      var n = st.s.length, k0 = K(), S = M.prefix(st.s), m = M.maxOver(S, k0), one = ['One draw: the signs above', m + '/' + n + ' = ' + fmt(m / n), 'the supremum for this sign vector only'];
      if (n <= 12) {
        var e = M.enumerate(n, k0); R.res.innerHTML = table(['Quantity', 'Value', 'What it is'], [one, ['Mean over all signs', '<strong>' + e.num + '/' + e.den + '</strong> = ' + fmt(e.value), 'exact, from all ' + (1 << n) + ' sign vectors']]);
        R.allbox.hidden = n > 6; R.all.innerHTML = n > 6 ? '' : table(['signs', 'largest prefix sum'], e.rows.map(function (r) { return [r[0].map(function (x) { return x > 0 ? '+' : '\u2212'; }).join(' '), r[1]]; }).concat([['sum', e.rows.reduce(function (a, r) { return a + r[1]; }, 0) + ', divided by ' + n + '\u00b7' + (1 << n)]]));
        return;
      }
      R.allbox.hidden = true; var ok = {}; k0.forEach(function (k) { ok[k] = 1; });
      var u = M.rng(st.seed), N = 0, a = 0, b = 0, T = 20000, dead = false, ex = n <= 120 ? M.recursion(n, k0) : null; stop = function () { dead = true; };
      R.res.innerHTML = table(['Quantity', 'Value', 'What it is'], [one, ['Mean over all signs, simulated', '<span data-s="v"></span>', '<span data-s="t"></span> <button class="btn small" type="button" data-s="c">Stop</button>']].concat(ex === null ? [] : [['Mean over all signs, exact', fmt(ex), 'by a recursion over position and running maximum']]));
      var c = R.res.querySelector('[data-s="c"]'); c.addEventListener('click', function () { dead = true; c.hidden = true; });
      (function go() {
        if (dead || !R.res.contains(c)) return;
        for (var i = 0; i < 500 && N < T; i++) { var z = M.drawMax(u, n, k0, ok); N++; a += z; b += z * z; }
        var mu = a / N, se = Math.sqrt(Math.max(0, b / N - mu * mu) / N); R.res.querySelector('[data-s="v"]').textContent = fmt(mu) + ' \u00b1 ' + fmt(2 * se); R.res.querySelector('[data-s="t"]').textContent = N + ' draws, seed ' + st.seed + ', two standard errors';
        if (N < T) setTimeout(go, 0); else c.hidden = true;
      })();
    }
    function bounds() {
      var n = st.s.length, k0 = K(), O = [['log', 'like \u221a(log n / n)'], ['root', 'like 1/\u221an'], ['mid', 'something between']];
      if (!guess) { R.gs.innerHTML = '<fieldset><legend>Your prediction. For large n and distinct points the mean over all signs behaves</legend>' + O.map(function (o) { return '<button class="btn small" type="button" data-g="' + o[0] + '">' + o[1] + '</button>'; }).join(' ') + '</fieldset><p class="labhint">The bounds appear after your prediction.</p>'; return; }
      R.gs.innerHTML = '<p>Your prediction: ' + O.filter(function (o) { return o[0] === guess; })[0][1] + '. <button class="btn small" type="button" data-g="">Change it</button></p>' + table(['Bound for the mean', 'Value for n = ' + n, 'Uses'], [['Massart, \u221a(2 log|K| / n)', fmt(Math.sqrt(2 * Math.log(k0.length) / n)), 'the number |K| = ' + k0.length + ' of patterns'], ['Upper bound 1/\u221an', fmt(1 / Math.sqrt(n)), 'the walk, Theorem of section 2'], ['Lower bound 1/(2\u221a(3n))', fmt(1 / (2 * Math.sqrt(3 * n))), 'the two end points']]) + '<p class="labhint">Try 4, 25, 100 points with new signs, and compare how the first two rows change. Section 2 proves the last two rows.</p>';
    }
    function all() { draw(); means(); bounds(); }
    function setK(k) { st.k = k; draw(); }
    R.sl.addEventListener('input', function () { setK(K()[+R.sl.value]); });
    R.pre.addEventListener('change', function () { var v = R.pre.value; if (v === '3') return; start({ s: '+-++', t: v === '1' ? '0100' : v === '2' ? '0111' : '0000' }); all(); });
    function own() { R.pre.value = '3'; }
    function signs(n) { var u = M.rng(st.seed * 7919 + n); return Array.from({ length: n }, function () { return u() < 0.5 ? 1 : -1; }); }
    R.n.addEventListener('change', function () { var n = Math.min(200, Math.max(2, Math.round(+R.n.value) || 4)); st = { s: signs(n), tie: Array(n).fill(false), k: 0, seed: st.seed }; own(); all(); });
    R['new'].addEventListener('click', function () { st.seed++; st.s = signs(st.s.length); own(); all(); });
    R.reset.addEventListener('click', function () { start({}); R.pre.value = '0'; all(); });
    R.share.addEventListener('click', function () { share('thr', host, { s: st.s.map(function (x) { return x > 0 ? '+' : '-'; }).join(''), t: st.tie.map(Number).join(''), k: st.k, seed: st.seed }, H); });
    R.gs.addEventListener('click', function (e) { var b = e.target.closest('[data-g]'); if (!b) return; guess = b.getAttribute('data-g') || null; H.store.set('lab:thr:guess', guess); bounds(); });
    R.tab.addEventListener('click', function (e) { var b = e.target.closest('button[data-i]'); if (!b) return; var i = +b.getAttribute('data-i'); st.s[i] = -st.s[i]; own(); draw(); means(); var x = R.tab.querySelector('button[data-i="' + i + '"]'); if (x) x.focus(); });
    R.tab.addEventListener('change', function (e) { var b = e.target.closest('input[data-t]'); if (!b) return; var i = +b.getAttribute('data-t'); st.tie[i] = b.checked; own(); all(); var x = R.tab.querySelector('input[data-t="' + i + '"]'); if (x) x.focus(); });
    var drag = false, moved = false, down = null;
    function near(e) { var r = R.fig.querySelector('svg').getBoundingClientRect(), n = st.s.length, x = (e.clientX - r.left) / r.width * Wd, k = (x - 30) / ((Wd - 60) / n); return K().reduce(function (a, b) { return Math.abs(b - k) < Math.abs(a - k) ? b : a; }); }
    R.fig.addEventListener('pointerdown', function (e) { down = e.target.closest('.thrpt'); drag = !!e.target.closest('.thrgrab') || !down; moved = false; if (drag) { R.fig.setPointerCapture(e.pointerId); } });
    R.fig.addEventListener('pointermove', function (e) { if (!drag) return; var k = near(e); if (k !== st.k) { moved = true; setK(k); } });
    R.fig.addEventListener('pointerup', function (e) { if (!drag && down) { var i = +down.getAttribute('data-i'); st.s[i] = -st.s[i]; own(); draw(); means(); } else if (drag && !moved) setK(near(e)); drag = false; down = null; });
    R.fig.addEventListener('pointercancel', function () { drag = false; });
    var ts = st.tie.map(Number).join(''); R.pre.value = st.s.length === 4 && st.s.join() === S0.join() ? (ts === '0000' ? '0' : ts === '0100' ? '1' : ts === '0111' ? '2' : '3') : '3';
    all(); onWidth(R.fig, draw);
  };
})(typeof window === 'undefined' ? globalThis : window);
