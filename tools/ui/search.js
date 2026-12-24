  /* Search with aliases, symbols, exact numbers and filters. Replaces the first version of runSearch (tools/arrange.py). */
  var SX = null, SF = { lv: '', pf: '', tq: '', us: '', tm: '', pr: '' };
  var ALIAS = [['ito', 'itô'], ['rademacher', 'thresholds'], ['girsanov', 'change of measure', 'changing measure'], ['schrodinger', 'schrödinger'], ['cramer', 'cramér'], ['holder', 'hölder'], ['levy', 'lévy'], ['gronwall', 'grönwall'], ['poincare', 'poincaré'], ['lasso', 'soft-threshold', 'soft threshold'], ['dudley', 'chaining', 'entropy integral'], ['massart', 'finite class'], ['minimax', 'le cam', 'fano'], ['dml', 'double machine learning', 'orthogonal score'], ['ntk', 'tangent kernel'], ['icl', 'in-context'], ['ode', 'probability flow'], ['sde', 'stochastic equation', 'stochastic differential'], ['ot', 'optimal transport', 'wasserstein'], ['w2', 'wasserstein'], ['kl', 'relative entropy', 'kullback'], ['tv', 'total variation'], ['rkhs', 'reproducing kernel'], ['svd', 'singular value'], ['psd', 'semidefinite'], ['sgd', 'stochastic gradient'], ['clt', 'central limit'], ['lln', 'law of large numbers'], ['mle', 'maximum likelihood'], ['lan', 'local asymptotic normality'], ['dqm', 'quadratic mean'], ['gc', 'glivenko'], ['ui', 'uniform integrability', 'uniformly integrable'], ['ep', 'empirical process'], ['score', 'denoising']];
  var SYM = { '\u2207': 'gradient', '\u2211': 'sum', '\u222b': 'integral', '\u03c3': 'sigma', '\u03bb': 'eigenvalue', '\u2297': 'kronecker', '\u211d': 'real', '\u2016': 'norm', '\u2202': 'derivative', '\\nabla': 'gradient', '\\mathfrak{r}': 'rademacher', '\\otimes': 'kronecker', '\\log': 'log', '\u221a': 'root' };
  function plain(s) { s = String(s).toLowerCase(); Object.keys(SYM).forEach(function (k) { s = s.split(k).join(' ' + SYM[k] + ' '); }); return s.normalize ? s.normalize('NFD').replace(/[\u0300-\u036f]/g, '') : s; }
  function filterBar() {
    var b = $('#sfilters'); if (!b || b._on) return; b._on = 1;
    var sel = function (k, name, opts) { return '<label>' + name + ' <select data-sf="' + k + '">' + opts.map(function (o) { return '<option value="' + esc(o[0]) + '">' + esc(o[1]) + '</option>'; }).join('') + '</select></label>'; };
    b.innerHTML = '<summary>More filters</summary><div class="labbar">' + sel('lv', 'Level', [['', 'any'], ['f', 'foundations'], ['g', 'graduate'], ['r', 'research']]) + sel('pf', 'Proof', [['', 'any'], ['f', 'full proof'], ['s', 'sketch or part'], ['c', 'cited']]) + sel('tq', 'Technique', [['', 'any']].concat((D.gr && D.gr.tq || []).map(function (t) { return [t, t]; }))) +
      sel('us', 'Builds on', [['', 'any module']].concat(CH.filter(function (c) { return c.k === 'm'; }).map(function (c) { return [c.id, c.l.replace('Module ', '') + ' ' + c.s]; }))) + sel('tm', 'Exercise time', [['', 'any'], ['5', 'up to 5 minutes'], ['10', 'up to 10 minutes'], ['20', 'up to 20 minutes']]) + sel('pr', 'My progress', [['', 'any'], ['0', 'not started'], ['a', 'attempted'], ['x', 'solved'], ['r', 'to review']]) + '</div>';
    b.addEventListener('change', function (e) { var s = e.target.closest('[data-sf]'); if (s) { SF[s.getAttribute('data-sf')] = s.value; runSearch(); } });
  }
  function runSearch() {
    filterBar();
    var q = plain(sIn.value.trim()).replace(/\s+/g, ' ').trim(), words = q ? q.split(' ') : [], anyF = Object.keys(SF).some(function (k) { return SF[k]; });
    $$('[data-kind]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-kind') === sKind)); });
    $$('[data-area-f]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-area-f') === sArea)); });
    if (!q && !sArea && sKind === 'all' && !anyF) { sOut.innerHTML = '<li class="hintline">Type a name, a topic or a number, for example "Rademacher", "Ito", "77.2" or "softmax". Pick an area to list every application in it.</li>'; $('#fulltext').hidden = true; return; }
    var num = /^((theorem|problem|drill|definition|proposition|lemma|corollary|example|module) )?([a-z]?\d*(\.[a-z0-9]+)*)$/.exec(q), one = num && /\d|^[a-g]$/.test(num[3]) ? num : null;
    var alts = words.length ? [q].concat(ALIAS.filter(function (a) { return a.some(function (x) { return plain(x) === q; }); }).reduce(function (r, a) { return r.concat(a.map(plain)); }, [])).filter(function (x, i, r) { return r.indexOf(x) === i; }) : [''];
    Promise.all([loadSearch(), SX ? SX : (SX = fetch('sx.json').then(function (r) { return r.json(); }).catch(function () { return {}; }))]).then(function (two) {
      var ix = two[0], sx = two[1], res = [], seen = {};
      for (var i = 0; i < ix.length; i++) {
        var e = ix[i], k = e[0], c = CH[e[1]]; if (!c) continue;
        if (sKind !== 'all') { if (sKind === 'T' ? 'TLCR'.indexOf(k) < 0 : k !== sKind) continue; }
        if (sArea && (e[5] || '').indexOf(sArea) < 0) continue;
        var x = sx[e[2]] || [];
        if (SF.lv) { var L = D.gr && D.gr.lv[c.id] || 'f'; if (L !== SF.lv) continue; }
        if (SF.pf && x[0] !== SF.pf) continue;
        if (SF.tq && (x[2] || '').split('|').indexOf(SF.tq) < 0) continue;
        if (SF.us && !(D.gr && D.gr.need[c.id] || []).some(function (m) { return m === SF.us; })) continue;
        if (SF.tm && !(x[1] && x[1] <= +SF.tm)) continue;
        if (SF.pr) { var a = GR.att(e[2]); if (k !== 'P' || (SF.pr === '0' ? a : SF.pr === 'x' ? 'his'.indexOf(a) < 0 || !a : a !== SF.pr)) continue; }
        var label = plain(e[3]), hay = label + ' ' + plain(e[4]) + ' ' + (k === 'M' ? plain(c.t) + ' ' + plain(c.s) : ''), score = -1;
        if (one) { var lm = /([a-z0-9]+(\.[a-z0-9]+)*)$/.exec(label); if (lm && lm[1] === one[3] && (!one[2] || label.indexOf(one[2]) === 0)) score = 100 + (k === 'M' ? 5 : 0); }
        if (score < 0 && q) alts.forEach(function (al, ai) { if (ai && !(' ' + hay).match(new RegExp('[^a-z0-9]' + al.replace(/[^a-z0-9 ]/g, '.')))) return; var ws = al.split(' '), s = ai ? -3 : 0; for (var w = 0; w < ws.length; w++) { var p = hay.indexOf(ws[w]); if (p < 0 || (ws[w].length < 3 && !/(^|[^a-z0-9])/.test(hay.charAt(p - 1) || ' '))) return; s += p === 0 ? 3 : hay.charAt(p - 1) === ' ' ? 2 : 1; } score = Math.max(score, s < 0 ? 0 : s + (k === 'M' ? 4 : k === 'S' ? 1 : 0)); });
        if (!q) score = 1; if (score < 0) continue;
        if (seen[e[2]]) continue; seen[e[2]] = 1; res.push([score, i, x]);
      }
      if (words.length) res.sort(function (a, b) { return b[0] - a[0] || a[1] - b[1]; });
      var total = res.length, dup = {}; res = res.slice(0, 80); res.forEach(function (r) { var l = ix[r[1]][3]; dup[l] = (dup[l] || 0) + 1; });
      var PN = { f: 'full proof', s: 'sketch or partial proof', c: 'cited' };
      sOut.innerHTML = res.map(function (r) {
        var e = ix[r[1]], c = CH[e[1]], areas = (e[5] || '').split(' ').filter(Boolean).map(function (a) { return '<span class="chip ' + a + '">' + D.areas[a] + '</span>'; }).join('');
        return '<li><a href="#' + e[2] + '"><span class="rk">' + esc(e[3]) + '</span>' + areas + (r[2][0] ? ' <span class="rw">' + PN[r[2][0]] + '</span>' : '') + (e[0] === 'P' && r[2][1] ? ' <span class="rw">about ' + r[2][1] + ' min</span>' : '') + '<br>' + (e[4] ? hl(e[4], words) : esc(c.t)) + '<br><span class="rw">' + (dup[e[3]] > 1 ? '<strong>' + (e[0] === 'P' ? 'Exercise' : KN[e[0]] || '') + '</strong> in ' : '') + esc(c.l + ': ' + c.s) + '</span></a></li>';
      }).join('') || '<li class="hintline">No title or name matches. Try the full text search below.</li>';
      if (total > 80) sOut.innerHTML += '<li class="hintline">Showing 80 of ' + total + ' matches. Add a word to narrow the list.</li>';
      $('#fulltext').hidden = !q || q.length < 3; $('#ft-status').textContent = '';
    });
  }
