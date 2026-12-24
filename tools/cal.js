  /* The planner of Appendix G. The rule in weeks() is the one of tools/studycal.py */
  var CAL = (function () {
    var data = null;
    function load() {
      if (!data) { data = fetch('cal.json').then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }); data.catch(function () { data = null; }); }
      return data;
    }
    function weeks(J, mins, h, core) {
      var R = J.rates[h], days = core ? R.d : R.d.slice(0, R.m), due = {}, out = [], k = 0, carry = 0, n = mins.length;
      while (k < n) {
        var w = out.length, used = (due[w] || 0) * J.rev, items = [], lim = R.b + Math.min(J.slack, carry);
        for (var s = 0; s < days.length && k < n; s++) {
          var d = 7 * w + days[s], own = 0;
          J.gaps.forEach(function (g) { if (Math.floor((d + g) / 7) === w) own += J.rev; });
          if (used + mins[k] + own > lim) break;
          used += mins[k] + own; items.push([k, days[s]]); k++;
          J.gaps.forEach(function (g) { var v = Math.floor((d + g) / 7); due[v] = (due[v] || 0) + 1; });
        }
        if (!items.length) { items.push([k, days[0]]); used += mins[k]; k++; }
        carry = Math.min(60, Math.max(0, carry + R.b - used));
        out.push({ items: items, rev: (due[w] || 0) * J.rev, used: used });
      }
      return out;
    }
    function links(t) { return t.replace(/\[\[([^|\]]+)\|(.*?)\]\]/g, '<a class="ref" href="#$1">$2</a>'); }
    function mount(host) {
      if (host._cal) return; host._cal = 1;
      load().then(function (J) {
        var o = store.get('cal', {}) || {}, shown = 4, nx0 = (host.closest('section') || host).nextElementSibling || host, y0 = nx0.getBoundingClientRect().top;
        host.innerHTML = '<div class="label">Planner</div><div class="calbar">' +
          '<label>Route <select data-c="r" aria-label="Route">' + J.routes.map(function (r, i) { return '<option value="' + i + '">' + r[0] + '</option>'; }).join('') + '</select></label>' +
          '<label>Hours a week <select data-c="h" aria-label="Hours a week">' + Object.keys(J.rates).map(function (h) { return '<option>' + h + '</option>'; }).join('') + '</select></label>' +
          '<label>Exercises <select data-c="c" aria-label="Exercises"><option value="0">all</option><option value="1">without three stars</option></select></label>' +
          '<label>Modules marked as done <select data-c="d" aria-label="Modules marked as done"><option value="0">keep</option><option value="1">leave out</option></select></label></div>' +
          '<p class="calsum" aria-live="polite"></p><div class="calweeks"></div><button class="btn small" type="button" data-c="more">Show more weeks</button>';
        var S = {}; $$('select', host).forEach(function (s) { S[s.getAttribute('data-c')] = s; });
        S.r.value = J.routes[o.r] ? o.r : 0; S.h.value = J.rates[o.h] ? o.h : '5'; S.c.value = o.c ? 1 : 0; S.d.value = o.d ? 1 : 0;
        var body = $('.calweeks', host), more = $('[data-c="more"]', host);
        function draw() {
          var core = S.c.value === '1', h = S.h.value, Q = [], mods = J.routes[S.r.value][1].filter(function (m) { return S.d.value === '0' || !done[m]; });
          mods.forEach(function (m) { J.mods[m].x.forEach(function (x, i) { var t = core ? x[1] : x[0]; if (t) Q.push({ m: m, i: i + 1, x: x, t: t }); }); });
          var W = weeks(J, Q.map(function (q) { return q.t; }), h, core), tot = Q.reduce(function (a, q) { return a + q.t; }, 0);
          $('.calsum', host).innerHTML = Q.length ? '<strong>' + W.length + ' week' + (W.length === 1 ? '' : 's') + '</strong> at ' + h + ' hours: ' + Q.length + ' sessions, ' + Math.round(tot / 60) + ' hours, reviews not included.' : 'All modules of this route are marked as done.';
          body.innerHTML = W.slice(0, shown).map(function (w, n) {
            var used = Math.round(w.used), left = J.rates[h].b - used;
            return '<div class="calw"><h4>Week ' + (n + 1) + '</h4><ul class="plan">' + w.items.map(function (it) {
              var q = Q[it[0]], M = J.mods[q.m], nx = Q[it[0] + 1], a = q.x[2], use = M.n.map(function (y) { return '<a class="ref" href="#' + y + '">' + J.mods[y].l + '</a>' + (mods.indexOf(y) < 0 && !done[y] ? ' (look up when needed)' : ''); }).join(', ');
              return '<li><strong>' + J.day[it[1]] + '. <a href="#' + q.m + '">' + M.l + '</a> ' + M.s + ', session ' + q.i + ' of ' + M.x.length + ', ' + q.t + ' minutes.</strong> ' + links(q.x[3]) +
                (core && q.x[4].length ? ' Leave out ' + links(q.x[4].join(', ')) + '.' : '') +
                '<span class="calact">' + (core ? '' : [[a[0], ' minutes of reading, examples and proofs'], [a[1], ' of drills'], [a[2], ' of problems'], [q.x[0] - a[0] - a[1] - a[2], ' of recall and correction']].filter(function (y) { return y[0] > 0; }).map(function (y) { return y[0] + y[1]; }).join(', ') + '. ') +
                (use ? 'Uses ' + use + '. ' : '') + (!core && q.x[5] ? 'Stop after ' + links(q.x[5]) + '. ' : '') + (nx ? 'Next: ' + J.mods[nx.m].l + ', session ' + nx.i + '.' : 'This is the last session of the route.') + '</span></li>';
            }).join('') + '<li><strong>Reviews.</strong> ' + Math.round(w.rev) + ' minutes.</li></ul><p>Planned: ' + used + ' of ' + J.rates[h].b + ' minutes.' + (left > 0 ? ' Free: ' + left + ' minutes.' : left < 0 ? ' The ' + (-left) + ' minutes above the budget come from a week that ended early.' : '') + '</p></div>';
          }).join('');
          more.hidden = shown >= W.length;
          if (window.katex) $$('a', body).forEach(function (x) { if (x.innerHTML.indexOf('\\(') >= 0) x.innerHTML = inlineMath(x.innerHTML); });
        }
        host.addEventListener('change', function () { shown = 4; store.set('cal', { r: Number(S.r.value), h: S.h.value, c: S.c.value === '1', d: S.d.value === '1' }); draw(); });
        more.addEventListener('click', function () { shown += 8; draw(); });
        draw();
        if (window.scrollY > 0 && y0 < window.innerHeight && nx0 !== host) window.scrollBy(0, nx0.getBoundingClientRect().top - y0);   // the planner grows above the reader: keep the reader's line in place
      }).catch(function () { host._cal = 0; host.innerHTML = '<p>The planner did not load. Check your connection and open the page again. The tables below work without it.</p>'; });
    }
    return { mount: mount, weeks: weeks };
  })();
