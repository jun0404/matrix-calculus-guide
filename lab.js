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
    var W = wide(box), Hh = o.h || 220, l = 46, r = 12, t = 12, b = o.xl ? 46 : 30, xs = [], ys = [];
    series.forEach(function (s) { s.y.forEach(function (v, i) { if (isFinite(v)) { ys.push(v); xs.push(s.x ? s.x[i] : i); } }); });
    if (o.yin) ys = ys.concat(o.yin);
    var x0 = Math.min.apply(null, xs), x1 = Math.max.apply(null, xs), y0 = Math.min.apply(null, ys), y1 = Math.max.apply(null, ys); if (y1 - y0 < 1e-9) { y0 -= 1; y1 += 1; } if (x1 === x0) x1 = x0 + 1; var p = (y1 - y0) * 0.07; y0 -= p; y1 += p;
    var X = function (v) { return l + (W - l - r) * (v - x0) / (x1 - x0); }, Y = function (v) { return Hh - b - (Hh - t - b) * (v - y0) / (y1 - y0); };
    box.innerHTML = ''; var s = el('svg', { viewBox: '0 0 ' + W + ' ' + Hh, role: 'img', 'aria-label': o.label }, box);
    ticks(y0, y1, 4).forEach(function (v) { el('line', { x1: l, x2: W - r, y1: Y(v), y2: Y(v), 'class': 'gr' }, s); el('text', { x: l - 6, y: Y(v) + 4, 'text-anchor': 'end' }, s, String(+v.toPrecision(3)).replace('-', '\u2212')); });
    ticks(x0, x1, 6).forEach(function (v) { el('text', { x: X(v), y: Hh - b + 20, 'text-anchor': 'middle' }, s, String(+v.toPrecision(3))); });
    if (o.xl) el('text', { x: W - r, y: Hh - 6, 'text-anchor': 'end', 'class': 'ax' }, s, o.xl);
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

  function refs(box) { var R = {}; box.querySelectorAll('[data-r]').forEach(function (e) { R[e.getAttribute('data-r')] = e; }); return R; }
  function num(v, d, lo, hi) { var x = parseFloat(String(v).replace(',', '.')); return isFinite(x) ? Math.min(hi, Math.max(lo, x)) : d; }
  function list(a) { return a.map(function (x) { return +(+x).toPrecision(6); }).join('_'); }
  function vec(w) { return '(' + fmt(w[0]) + ', ' + fmt(w[1]) + ')'; }
  function six(x) { return isFinite(x) && x < 1e6 ? x.toFixed(6) : fmt(x); }
  var CA = 'var(--fig-a)', CB = 'var(--fig-b)', CC = 'var(--fig-c)', CT = 'var(--text-muted)';

  /* ---------- 2. attention and gradient descent ---------- */
  root.LAB.reg.attn = function (box, host, H) {
    var D0 = { X: [[1, 0], [1, 1]], y: [2, 1], q: [0, 1], eta: 1, K: 4, sch: 'c', k: 0, soft: false }, st;
    var q0 = query('attn') || {};
    function start(o) {
      st = JSON.parse(JSON.stringify(D0)); if (!o) return;
      if (o.d) { var v = o.d.split('_').map(Number); if (v.length >= 3 && v.length <= 15 && v.length % 3 === 0 && v.every(isFinite)) { st.X = []; st.y = []; for (var i = 0; i < v.length; i += 3) { st.X.push([v[i], v[i + 1]]); st.y.push(v[i + 2]); } } }
      if (o.q) { var w = o.q.split('_').map(Number); if (w.length === 2 && w.every(isFinite)) st.q = w; }
      st.eta = num(o.e, 1, -20, 20); st.K = Math.round(num(o.K, 4, 1, 60)); st.k = Math.min(st.K, Math.round(num(o.k, 0, 0, 60))); if ('cab'.indexOf(o.s) >= 0 && o.s) st.sch = o.s; st.soft = o.m === '1';
    }
    start(q0);
    box.innerHTML = '<div class="labbig" aria-live="polite"><span data-r="big"></span></div>' +
      '<div class="labbar"><button class="btn small" type="button" data-r="back">One layer back</button><button class="btn small primary" type="button" data-r="fwd">One layer forward</button><button class="btn small" type="button" data-r="end">Last layer</button><button class="btn small" type="button" data-r="reset">Reset</button></div>' +
      '<div class="two"><div><h4>Attention: residuals and contributions</h4><div data-r="A"></div></div><div><h4>Gradient descent: the weight</h4><div data-r="G"></div></div></div>' +
      '<label class="labcheck"><input type="checkbox" data-r="soft"> Compare with softmax weights (same keys, query and values)</label><div data-r="S"></div>' +
      '<details open><summary>Change the prompt, the step or the number of layers</summary><div data-r="E"></div><div class="labbar"><label>Steps <select data-r="sch"><option value="c">the same step in every layer</option><option value="a">1/larger eigenvalue, then 1/smaller</option><option value="b">1/smaller eigenvalue, then 1/larger</option></select></label><label>Step size <input type="number" step="any" data-r="eta" inputmode="decimal"></label><label>Layers <input type="number" min="1" max="60" step="1" data-r="K" inputmode="numeric"></label></div></details>' +
      '<div class="labfig" data-r="fig"></div><p class="labhint">Prediction for the query after each layer. The dashed line is the exact fit.</p>' +
      '<details><summary>The two eigenmodes</summary><div data-r="M"></div></details><details><summary>All layers as a table</summary><div data-r="T"></div></details>' +
      '<p class="labfoot"><button class="btn small" type="button" data-r="share">Copy a link to this setting</button></p>';
    var R = refs(box), last = null;
    function etas() { var G = M.gram(st.X), e = M.eig2(G[0], G[1], G[2]), a = []; if (st.sch !== 'c' && e[1] > 1e-9) { a = st.sch === 'a' ? [1 / e[0], 1 / e[1]] : [1 / e[1], 1 / e[0]]; return a; } for (var i = 0; i < st.K; i++) a.push(st.eta); return a; }
    function editor() {
      R.E.innerHTML = '<div class="tablewrap"><table class="num labedit"><tr><th scope="col">Token</th><th scope="col">x, first</th><th scope="col">x, second</th><th scope="col">y</th><th scope="col"></th></tr>' + st.X.map(function (x, i) { return '<tr><th scope="row">example ' + (i + 1) + '</th>' + [x[0], x[1], st.y[i]].map(function (v, j) { return '<td><input type="number" step="any" inputmode="decimal" data-c="' + i + ',' + j + '" value="' + v + '" aria-label="example ' + (i + 1) + ', ' + ['first coordinate', 'second coordinate', 'label'][j] + '"></td>'; }).join('') + '<td>' + (st.X.length > 1 ? '<button class="btn small" type="button" data-del="' + i + '" aria-label="Remove example ' + (i + 1) + '">Remove</button>' : '') + '</td></tr>'; }).join('') +
        '<tr><th scope="row">query</th>' + [0, 1].map(function (j) { return '<td><input type="number" step="any" inputmode="decimal" data-c="q,' + j + '" value="' + st.q[j] + '" aria-label="query, coordinate ' + (j + 1) + '"></td>'; }).join('') + '<td></td><td></td></tr></table></div>' + (st.X.length < 5 ? '<p><button class="btn small" type="button" data-add="1">Add an example</button></p>' : '');
    }
    function draw() {
      var es = etas(), run = M.gd(st.X, st.y, st.q, es), w = M.exactFit(st.X, st.y), ex = M.dot(w, st.q), n = st.X.length, G = M.gram(st.X), ev = M.eig2(G[0], G[1], G[2]); last = run;
      if (st.k > es.length) st.k = es.length; var k = st.k, s = k ? run[k - 1] : null, two = st.sch !== 'c' && es.length === 2;
      R.big.innerHTML = 'After <strong>' + k + '</strong> of ' + es.length + ' layers the prediction for the query is <strong>' + fmt(s ? s.pred2 : 0) + '</strong>. The exact fit gives <strong>' + fmt(ex) + '</strong>.' + (st.sch !== 'c' && !two ? ' The matrix has rank one, so there is only one reciprocal step. The step size below is used.' : '');
      R.back.disabled = k === 0; R.fwd.disabled = k >= es.length; R.end.disabled = k >= es.length;
      if (!s) {
        R.A.innerHTML = '<p>Start: every example carries its label as the residual, and the query carries the prediction 0.</p>' + table(['i', 'residual', '\u27e8x<sub>i</sub>, x\u27e9'], st.y.map(function (y, i) { return [i + 1, fmt(y), fmt(M.dot(st.X[i], st.q))]; }));
        R.G.innerHTML = '<p>Start: w = (0, 0). Residuals y \u2212 Xw are the labels.</p>'; R.S.innerHTML = '';
      } else {
        R.A.innerHTML = '<p>Layer ' + k + ', step ' + fmt(s.eta) + '. Both sides use the residuals before the update.</p>' + table(['i', 'residual before', '\u27e8x<sub>i</sub>, x\u27e9', 'contribution'], s.r.map(function (r, i) { return [i + 1, fmt(r), fmt(s.ip[i]), fmt(s.con[i])]; }).concat([['sum', '', '', '<strong>' + fmt(s.con.reduce(function (a, b) { return a + b; }, 0)) + '</strong>']])) + '<p>Prediction: ' + fmt(s.pred) + (s.pred2 < s.pred ? ' \u2212 ' : ' + ') + fmt(Math.abs(s.pred2 - s.pred)) + ' = <strong>' + fmt(s.pred2) + '</strong></p>';
        R.G.innerHTML = '<p>Step ' + k + '. The update is the step times the mean of residual times input.</p>' + table(['Quantity', 'Value'], [['w before', vec(s.w)], ['residuals y \u2212 Xw', s.rg.map(function (r) { return fmt(r); }).join(', ')], ['update of w', vec(s.dw)], ['w after', '<strong>' + vec(s.w2) + '</strong>']]) + '<p>Prediction \u27e8w, x\u27e9 = <strong>' + fmt(s.predw2) + '</strong>. ' + (Math.abs(s.predw2 - s.pred2) < 1e-7 * (1 + Math.abs(s.pred2)) ? 'Equal to the attention side, up to rounding.' : 'The two sides differ by rounding: ' + fmt(s.predw2 - s.pred2) + '.') + '</p>';
        R.S.innerHTML = !st.soft ? '' : table(['i', 'weight, linear: \u27e8x<sub>i</sub>, x\u27e9/n', 'weight, softmax', 'contribution with softmax'], s.r.map(function (r, i) { return [i + 1, fmt(s.ip[i] / n), fmt(s.sm[i]), fmt(s.consm[i])]; }).concat([['sum', fmt(s.ip.reduce(function (a, b) { return a + b; }, 0) / n), '1.0000', '<strong>' + fmt(s.softmax) + '</strong>']])) + '<p>In this layer the linear sum is ' + fmt(s.pred2 - s.pred) + ' and the softmax sum is ' + fmt(s.softmax) + '. Softmax weights are positive and add up to 1. The linear weights have no such restriction. So the equality that fails is the one between the weights, not the bookkeeping of residuals.</p>';
      }
      var P = [0].concat(run.map(function (x) { return x.pred2; })), cut = P.map(function (v) { return Math.abs(v) < 1e4 ? v : NaN; }), pl = lines(R.fig, [{ y: cut, c: CA, w: 2.4 }, { y: P.map(function () { return ex; }), c: CB, d: '6 5' }], { h: 210, label: 'Prediction after each layer and exact fit', xl: 'layer', yin: [0, ex] });
      if (isFinite(cut[k])) el('circle', { cx: pl.X(k), cy: pl.Y(cut[k]), r: 6, fill: CA }, pl.svg);
      R.M.innerHTML = table(['eigenvalue \u03bb of X\u1d40X/n', 'factor of one step 1 \u2212 \u03b7\u03bb', 'what happens', 'factor after ' + k + ' layers'], ev.map(function (l) { var f = es.map(function (e) { return 1 - e * l; }), g = f[0], pr = f.slice(0, k).reduce(function (a, b) { return a * b; }, 1); return [fmt(l, 6), two ? f.map(function (x) { return fmt(x); }).join(', then ') : fmt(g), two ? 'removed by its own step' : Math.abs(l) < 1e-12 ? 'never changes: no information in the data' : Math.abs(g) < 1e-9 ? 'gone after one step' : Math.abs(Math.abs(g) - 1) < 1e-9 ? 'on the boundary: the error keeps its size' + (g < 0 ? ' and changes its sign' : '') : Math.abs(g) > 1 ? 'grows' + (g < 0 ? ' and changes its sign' : '') : g < 0 ? 'shrinks and changes its sign' : 'shrinks', fmt(pr)]; })) + '<p>' + (ev[0] > 0 ? 'A constant step is stable for 0 &lt; \u03b7 &lt; 2/\u03bb<sub>max</sub> = ' + fmt(2 / ev[0]) + '.' : 'All inputs are zero. Nothing can be learned.') + '</p>';
      R.T.innerHTML = table(['layer', 'step', 'w', 'residuals', 'prediction'], [[0, '', '(0, 0)', st.y.map(function (y) { return fmt(y); }).join(', '), fmt(0)]].concat(run.map(function (x, i) { return [i + 1, fmt(x.eta), vec(x.w2), x.r2.map(function (r) { return fmt(r); }).join(', '), fmt(x.pred2)]; })).map(function (r, i) { r.cls = i === k ? 'cur' : ''; return r; }));
      R.eta.value = st.eta; R.K.value = st.K; R.sch.value = st.sch; R.soft.checked = st.soft; R.eta.disabled = R.K.disabled = two;
    }
    R.fwd.addEventListener('click', function () { st.k++; draw(); }); R.back.addEventListener('click', function () { st.k--; draw(); }); R.end.addEventListener('click', function () { st.k = etas().length; draw(); });
    R.reset.addEventListener('click', function () { start(null); editor(); draw(); });
    R.soft.addEventListener('change', function () { st.soft = R.soft.checked; if (st.soft && !st.k) st.k = 1; draw(); });
    R.sch.addEventListener('change', function () { st.sch = R.sch.value; if (st.sch !== 'c') st.k = Math.min(st.k, 2); draw(); });
    R.eta.addEventListener('change', function () { st.eta = num(R.eta.value, 1, -20, 20); draw(); }); R.K.addEventListener('change', function () { st.K = Math.round(num(R.K.value, 4, 1, 60)); draw(); });
    R.E.addEventListener('change', function (e) { var c = e.target.getAttribute('data-c'); if (!c) return; c = c.split(','); var j = +c[1], old = c[0] === 'q' ? st.q[j] : j < 2 ? st.X[+c[0]][j] : st.y[+c[0]], v = num(e.target.value, old, -50, 50); e.target.value = v; if (c[0] === 'q') st.q[j] = v; else if (j < 2) st.X[+c[0]][j] = v; else st.y[+c[0]] = v; draw(); });
    R.E.addEventListener('click', function (e) { var d = e.target.closest('[data-del]'); if (d) { var i = +d.getAttribute('data-del'); st.X.splice(i, 1); st.y.splice(i, 1); editor(); draw(); var f = R.E.querySelector('input'); if (f) f.focus(); } else if (e.target.closest('[data-add]')) { st.X.push([0, 1]); st.y.push(0); editor(); draw(); var g = R.E.querySelector('[data-c="' + (st.X.length - 1) + ',0"]'); if (g) g.focus(); } });
    R.share.addEventListener('click', function () { var d = []; st.X.forEach(function (x, i) { d.push(x[0], x[1], st.y[i]); }); share('attn', host, { d: list(d), q: list(st.q), e: st.eta, K: st.K, k: st.k, s: st.sch, m: st.soft ? 1 : 0 }, H); });
    editor(); draw(); onWidth(R.fig, draw);
  };

  /* ---------- 3. two samplers ---------- */
  root.LAB.reg.samp = function (box, host, H) {
    var D0 = { v0: 4, T: 1, N: 20, c: 1, init: 'exact', solver: 'exact', kind: 'sde', seed: 1, view: 'paths' }, st, stop = null, o = query('samp') || {};
    st = JSON.parse(JSON.stringify(D0));
    ['v0', 'T', 'N', 'c', 'seed'].forEach(function (k) { if (o[k] !== undefined) st[k] = num(o[k], D0[k], k === 'v0' ? 0.05 : k === 'T' ? 0.05 : k === 'N' ? 1 : 0, k === 'N' ? 200 : k === 'T' ? 8 : k === 'v0' ? 25 : k === 'c' ? 3 : 1e6); }); st.N = Math.round(st.N);
    if (o.init === 'normal') st.init = 'normal'; if (/^(euler|frozen)$/.test(o.solver)) st.solver = o.solver; if (o.view === 'var' || o.view === 'end') st.view = o.view;
    var SN = { exact: 'exact solution', euler: 'Euler', frozen: 'frozen score' };
    box.innerHTML = '<div class="labbar"><label>Start <select data-r="init"><option value="exact">the exact law at time T</option><option value="normal">standard normal</option></select></label><label>Solver <select data-r="solver"><option value="exact">exact solution</option><option value="euler">Euler</option><option value="frozen">frozen score</option></select></label><label>Steps <input type="number" min="1" max="200" step="1" data-r="N" inputmode="numeric"></label></div>' +
      '<div class="labbar"><label>Data variance <input type="number" step="any" data-r="v0" inputmode="decimal"></label><label>Horizon T <input type="number" step="any" data-r="T" inputmode="decimal"></label><label>Score multiplied by <input type="number" step="any" data-r="c" inputmode="decimal"></label><button class="btn small" type="button" data-r="seed">New noise</button><button class="btn small" type="button" data-r="reset">Reset</button></div>' +
      '<p class="labhint" data-r="diff"></p><div class="labtabs" role="group" aria-label="What to show"><button class="btn small" type="button" data-v="paths">Single paths</button><button class="btn small" type="button" data-v="var">Laws at each time</button><button class="btn small" type="button" data-v="end">Error at the end</button></div>' +
      '<div data-r="out"></div><div class="labfig" data-r="fig"></div><div data-r="leg"></div><div data-r="tab"></div><p class="labfoot"><button class="btn small" type="button" data-r="share">Copy a link to this setting</button></p>';
    var R = refs(box);
    function opt(kind) { return { kind: kind, solver: st.solver, v0: st.v0, T: st.T, N: st.N, c: st.c, init: st.init }; }
    function sim(steps, kind, z, s0) { var y = z() * s0, out = [y], k; for (k = 0; k < steps.length; k++) { y = steps[k][0] * y + (steps[k][1] ? steps[k][1] * z() : 0); out.push(y); } return out; }
    function draw() {
      if (stop) { stop(); stop = null; }
      ['v0', 'T', 'N', 'c', 'init', 'solver'].forEach(function (k) { R[k].value = st[k]; }); box.querySelectorAll('[data-v]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-v') === st.view)); });
      var ch = []; if (st.init !== 'exact') ch.push('the start'); if (st.solver !== 'exact') ch.push('the solver'); if (st.c !== 1) ch.push('the score');
      R.diff.textContent = ch.length === 0 ? 'Everything is exact now. Both samplers must return the data law.' : ch.length === 1 ? 'Changed against the exact samplers: ' + ch[0] + '. All error at the end comes from this change.' : 'Changed against the exact samplers: ' + ch.join(', ') + '. Several changes act together, so the error at the end cannot be assigned to one of them.';
      var S = M.variances(opt('sde')), O = M.variances(opt('ode')), h = S.h, t = S.v.map(function (_, k) { return k * h; }), vt = t.map(function (s) { return M.vt(st.v0, st.T - s); }), s0 = Math.sqrt(S.v[0]);
      R.leg.innerHTML = legend([[CA, '', 'random sampler'], [CB, '7 4', 'deterministic sampler']].concat(st.view === 'var' ? [[CT, '2 4', 'exact law']] : []));
      if (st.view === 'paths') {
        var z = M.normal(M.rng(st.seed)), ser = [], qa = 0, q0 = 0, F = Math.max(1, Math.ceil(200 / st.N));
        for (var p = 0; p < 4; p++) { var y0 = z(), a = [y0 * s0], b = [y0 * s0]; for (var k = 0; k < st.N; k++) { a.push(S.steps[k][0] * a[k] + S.steps[k][1] * z()); b.push(O.steps[k][0] * b[k]); } ser.push({ x: t, y: a, c: CA, w: 1.4 }); ser.push({ x: t, y: b, c: CB, w: 2, d: '7 4' }); if (p === 0) { for (k = 0; k < st.N; k++) { qa += Math.pow(a[k + 1] - a[k], 2); q0 += Math.pow(b[k + 1] - b[k], 2); } } }
        lines(R.fig, ser, { h: 260, label: 'Four starting points, each with one random and one deterministic path', xl: 'reversed time s' });
        R.out.innerHTML = '<p>Four starting points. From each one starts one random and one deterministic path. For the first pair the sum of squared increments over the ' + st.N + ' steps is <strong>' + fmt(qa) + '</strong> for the random path and <strong>' + fmt(q0) + '</strong> for the deterministic one. For many steps they approach 2T = ' + fmt(2 * st.T) + ' and 0. The paths are different objects even where the laws at each time agree.</p>'; R.tab.innerHTML = '';
      } else if (st.view === 'var') {
        lines(R.fig, [{ x: t, y: vt, c: CT, d: '2 4', w: 3 }, { x: t, y: S.v, c: CA, w: 2 }, { x: t, y: O.v, c: CB, d: '7 4', w: 2 }], { h: 240, label: 'Variance at each time', xl: 'reversed time s', yin: [0] });
        R.out.innerHTML = '<p>All laws are centered Gaussians, so the variance describes them completely. The curves are exact calculations. The table adds a simulation with 4000 paths and its uncertainty.</p>'; mc(S, O, t, vt);
      } else {
        R.fig.innerHTML = ''; R.leg.innerHTML = ''; var row = function (n, V) { var v = V.v[st.N]; return [n, fmt(v), six(M.w2(v, st.v0))]; };
        var ref = function (kind, init, solver, c) { var v = M.variances({ kind: kind, solver: solver, v0: st.v0, T: st.T, N: st.N, c: c, init: init }).v[st.N]; return six(M.w2(v, st.v0)); };
        R.out.innerHTML = '<p>Distance W<sub>2</sub> between the law at the end and the data law N(0, ' + fmt(st.v0, 2) + '). This is a Wasserstein distance, not a total variation distance.</p>' + table(['Your setting', 'variance at the end', 'W<sub>2</sub> error'], [row('random sampler', S), row('deterministic sampler', O)]);
        R.tab.innerHTML = table(['Only this is changed', 'random', 'deterministic'], [['nothing', ref('sde', 'exact', 'exact', 1), ref('ode', 'exact', 'exact', 1)], ['start from N(0,1)', ref('sde', 'normal', 'exact', 1), ref('ode', 'normal', 'exact', 1)], ['Euler with ' + st.N + ' steps', ref('sde', 'exact', 'euler', 1), ref('ode', 'exact', 'euler', 1)], ['frozen score with ' + st.N + ' steps', ref('sde', 'exact', 'frozen', 1), ref('ode', 'exact', 'frozen', 1)], ['score times ' + (st.c === 1 ? '1.1' : fmt(st.c, 2)), ref('sde', 'exact', 'exact', st.c === 1 ? 1.1 : st.c), ref('ode', 'exact', 'exact', st.c === 1 ? 1.1 : st.c)]], 'W<sub>2</sub> error of single changes');
      }
    }
    function mc(S, O, t, vt) {
      var z = M.normal(M.rng(st.seed + 1000)), n = 4000, N = st.N, pick = [0, 0.25, 0.5, 0.75, 1].map(function (f) { return Math.round(f * N); }).filter(function (k, i, a) { return a.indexOf(k) === i; }), A = pick.map(function () { return 0; }), done = 0, dead = false; stop = function () { dead = true; };
      function show() { R.tab.innerHTML = table(['time s', 'exact law', 'random, calculated', 'random, simulated', 'deterministic, calculated'], pick.map(function (k, i) { var v = A[i] / Math.max(1, done); return [fmt(t[k], 3), fmt(vt[k]), fmt(S.v[k]), done ? fmt(v, 3) + ' \u00b1 ' + fmt(2 * v * Math.sqrt(2 / done), 3) : '', fmt(O.v[k])]; }), 'Variance at five times, ' + done + ' simulated paths, seed ' + (st.seed + 1000) + ', two standard errors'); }
      show(); (function go() { if (dead || !host.isConnected) return; for (var j = 0; j < 250 && done < n; j++) { var y = sim(S.steps, 'sde', z, Math.sqrt(S.v[0])); pick.forEach(function (k, i) { A[i] += y[k] * y[k]; }); done++; } if (done < n) setTimeout(go, 0); else show(); })();
    }
    var LIM = { v0: [0.05, 25], T: [0.05, 8], N: [1, 200], c: [0, 3] };
    Object.keys(LIM).forEach(function (k) { R[k].addEventListener('change', function () { st[k] = num(R[k].value, st[k], LIM[k][0], LIM[k][1]); if (k === 'N') st.N = Math.round(st.N); draw(); }); });
    ['init', 'solver'].forEach(function (k) { R[k].addEventListener('change', function () { st[k] = R[k].value; draw(); }); });
    box.querySelectorAll('[data-v]').forEach(function (b) { b.addEventListener('click', function () { st.view = b.getAttribute('data-v'); draw(); }); });
    R.seed.addEventListener('click', function () { st.seed++; draw(); }); R.reset.addEventListener('click', function () { st = JSON.parse(JSON.stringify(D0)); draw(); });
    R.share.addEventListener('click', function () { share('samp', host, { v0: st.v0, T: st.T, N: st.N, c: st.c, init: st.init, solver: st.solver, seed: st.seed, view: st.view }, H); });
    draw(); onWidth(R.fig, draw);
  };
})(typeof window === 'undefined' ? globalThis : window);
