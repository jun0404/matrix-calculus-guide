  /* Graduate reader: routes, proof views, pinned statements, attempts, review list, experiments. Built into the page by
     tools/arrange.py from tools/ui/grad.js. New state is stored by stable content ids under mcg:route, mcg:att, mcg:rev, mcg:known. */
  var GR = (function () {
    var G = D.gr || { routes: [], need: {}, lv: {} }, att = store.get('att', {}), rev = store.get('rev', []), known = store.get('known', {}), later = null;
    var ATT = [['', 'My result'], ['a', 'Attempted'], ['h', 'Solved with help'], ['i', 'Solved independently'], ['r', 'Review later']];
    function rt() { var id = store.get('route', ''); return G.routes.filter(function (r) { return r.id === id; })[0] || null; }
    function lab(c) { return c.l + ': ' + c.s; }
    function say(msg) { toast(msg); }

    /* ----- route order for previous and next ----- */
    function near(i, step) {
      var r = rt();
      if (i < 0) { if (step < 0) return -1; return r ? IDX[r.m[0]] : 0; }
      if (r) { var k = r.m.indexOf(CH[i].id); if (k >= 0) { var m = r.m[k + step]; return m ? IDX[m] : -1; } }
      var j = i + step; return j >= 0 && j < CH.length ? j : -1;
    }
    function pager(i) {
      var r = rt(), on = r && r.m.indexOf(CH[i].id) >= 0, p = near(i, -1), n = near(i, 1), h = '';
      if (p >= 0) h += '<a class="pv" href="#' + CH[p].id + '"><span class="d">Previous' + (on ? ' on your route' : '') + '</span>' + esc(lab(CH[p])) + '</a>';
      if (n >= 0) h += '<a class="nx" href="#' + CH[n].id + '"><span class="d">Next' + (on ? ' on your route' : '') + '</span>' + esc(lab(CH[n])) + '</a>';
      return h;
    }
    function setRoute(id) {
      store.set('route', id); paintRoutes(); paintToc();
      if (cur >= 0 && $('.pager')) $('.pager').innerHTML = pager(cur);
      if (cur >= 0) paintHead(); else home();
      say(id ? 'Route: ' + rt().n + '. You stay where you are.' : 'No route. The contents list is in order.');
    }

    /* ----- contents: route on top, parts folded ----- */
    var tocReady = false;
    function toc() {
      var box = $('.toc'); if (!box || tocReady) return; tocReady = true;
      var sel = document.createElement('div'); sel.className = 'tocroute';
      sel.innerHTML = '<label for="tocr">Your route</label><select id="tocr"><option value="">None, all modules in order</option>' + G.routes.map(function (r) { return '<option value="' + r.id + '">' + esc(r.n) + '</option>'; }).join('') + '</select><details class="tocp" id="tocrd"><summary><span class="s"></span></summary><ol class="tocl"></ol></details><button type="button" class="tocrev" data-gr="review">Review list <span id="revn"></span></button>';
      box.insertBefore(sel, $('.toc-part', box) || null);
      $$('.toc-part', box).forEach(function (p) {
        var d = document.createElement('details'), s = document.createElement('summary'); d.className = 'tocp part'; s.className = 'toc-part'; s.innerHTML = p.innerHTML;
        var n = p.nextElementSibling; p.parentNode.insertBefore(d, p); p.remove(); d.appendChild(s);
        while (n && !n.classList.contains('toc-part')) { var x = n.nextElementSibling; d.appendChild(n); n = x; }
      });
      $('#tocr').addEventListener('change', function () { setRoute(this.value); });
      paintRoutes();
    }
    function paintRoutes() {
      var r = rt(), s = $('#tocr'); if (!s) return; s.value = r ? r.id : ''; var d = $('#tocrd'); d.hidden = !r;
      if (r) {
        var f = r.m.filter(function (m) { return done[m]; }).length, k = r.m.filter(function (m) { return known[m] && !done[m]; }).length;
        $('.s', d).textContent = r.m.length + ' modules, ' + f + ' finished' + (k ? ', ' + k + ' known before' : '');
        $('ol', d).innerHTML = r.m.map(function (m) { var c = CH[IDX[m]]; return '<li><a href="#' + m + '"' + (cur >= 0 && CH[cur].id === m ? ' class="cur" aria-current="page"' : '') + '><span class="n">' + esc(c.l.replace('Module ', '')) + '</span> ' + esc(c.s) + (done[m] ? ' <span class="okk">finished</span>' : known[m] ? ' <span class="okk">known</span>' : '') + '</a></li>'; }).join('');
      }
      paintRev();
    }
    function openPart() {
      if (!tocReady) return; paintRoutes(); var a = $('.toc a.ch.cur'); if (!a) return;
      var p = a.closest('details'); $$('.toc details.part').forEach(function (d) { d.open = d === p; });
      var r = rt(); $('#tocrd').open = !!r && cur >= 0 && r.m.indexOf(CH[cur].id) >= 0;
    }

    /* ----- start screen ----- */
    function home() {
      var b = $('#entry'); if (!b) return; var r = rt(), sp = store.get('spot', null), h = '';
      if (sp && sp.ch in IDX) {
        var c = CH[IDX[sp.ch]], to = sp.el || sp.sec || sp.ch, nx = r ? r.m.filter(function (m) { return !done[m]; })[0] : null;
        h += '<div class="resume"><a class="btn primary" href="#' + to + '">Resume</a><p><strong>' + esc(sp.lab || lab(c)) + '</strong><br><span>' + esc(sp.lab ? lab(c) : 'where you stopped reading') + '</span>' + (nx && nx !== sp.ch ? '<br><span>Next unfinished module of your route: <a href="#' + nx + '">' + esc(lab(CH[IDX[nx]])) + '</a></span>' : '') + '</p></div>';
      }
      h += '<div class="routes3">' + G.routes.slice(0, 3).map(function (x) {
        return '<section class="rcard' + (r && r.id === x.id ? ' on' : '') + '"><h2>' + esc(x.v) + '</h2><p class="q">' + esc(x.q) + '</p><dl><dt>Before you start</dt><dd>' + esc(x.pre) + '</dd><dt>Weekly effort</dt><dd>' + esc(x.w) + '</dd></dl><p><a class="btn' + (sp ? '' : ' primary') + '" href="#' + x.first + '" data-setroute="' + x.id + '">' + esc(x.v) + '</a></p></section>';
      }).join('') + '</div><p class="routes3f"><a href="#g-place">Short placement set for the graduate core</a> (optional) · <a href="#appG-sem">Two semesters, week by week</a> · <a href="#g-sem">Five seminars and a capstone</a> · <a href="#intro">How the guide works</a></p>';
      b.innerHTML = h;
    }
    function head(c) {                                       // under the title: place on the route, what is needed, assumed known
      var r = rt(), k = r ? r.m.indexOf(c.id) : -1, need = G.need[c.id] || [];
      if (!later) { later = {}; Object.keys(G.need).forEach(function (m) { G.need[m].forEach(function (x) { (later[x] = later[x] || []).push(m); }); }); }
      var L = later[c.id] || [], li = function (a) { return a.length ? a.map(function (m) { var x = CH[IDX[m]]; return '<a href="#' + m + '">' + esc(x.l.replace('Module ', '')) + ' ' + esc(x.s) + '</a>'; }).join(', ') : 'nothing in this guide'; };
      return (k >= 0 ? '<p class="rpos">Position ' + (k + 1) + ' of ' + r.m.length + ' on your route, ' + esc(r.n) + '</p>' : '') +
        (c.k === 'm' ? '<details class="deps"><summary>Needed here, used later</summary><p><strong>Needed here:</strong> ' + li(need) + '.</p><p><strong>Used later:</strong> ' + li(L) + '.</p></details>' : '') +
        (c.k === 'm' ? '<button class="btn small" type="button" data-gr="known" aria-pressed="' + (known[c.id] ? 'true' : 'false') + '">' + (known[c.id] ? 'Assumed known' : 'I knew this before') + '</button>' : '');
    }
    function paintHead() { var b = $('#grhead'); if (b && cur >= 0) b.innerHTML = head(CH[cur]); }

    /* ----- place of reading, exact to a problem or a proof step ----- */
    function spot(sec) {
      var best = null, y = 110, list = $$('#content .box[id], #content .pst[id]');
      for (var i = 0; i < list.length; i++) { var t = list[i].getBoundingClientRect(); if (t.height && t.top <= y) best = list[i]; else if (t.top > y) break; }
      var o = { ch: CH[cur].id, sec: sec || null };
      if (best && (!sec || best.compareDocumentPosition(document.getElementById(sec) || best) & 2 || document.getElementById(sec) === best)) { o.el = best.id; o.lab = nameOf(best); }
      return o;
    }
    function nameOf(b) {
      if (b.classList.contains('pst')) { var pr = b.closest('.prf'), th = pr && pr.id ? document.getElementById(pr.id.replace(/-proof$/, '')) : null; return (th ? nameOf(th) + ', ' : '') + b.textContent.replace(/\.$/, '').replace(/\. .*/, ' of the proof'); }
      var l = $('.label', b); if (!l) return b.id; var c = l.cloneNode(true); $$('.ptype, .stars, .gx, button', c).forEach(function (x) { x.remove(); });
      $$('.katex', c).forEach(function (k) { k.textContent = tex2txt(k.getAttribute('aria-label')); });
      return c.textContent.replace(/\s+/g, ' ').trim();
    }
    function tex2txt(t) { return String(t || '').replace(/\\(sqrt|mathfrak|mathcal|widehat|log|sup|max|eps|theta|lambda|sigma|mu)/g, '$1').replace(/[{}\\]/g, ''); }

    /* ----- statements: more menu, pin, assumptions ----- */
    function latex(b) { var c = b.cloneNode(true); $$('.gx, .ptype, .ptools, button', c).forEach(function (x) { x.remove(); }); $$('.md', c).forEach(function (m) { var k = $('.katex', m); m.textContent = '\n\\[' + (k ? k.getAttribute('aria-label') : '') + '\\]\n'; }); $$('.katex', c).forEach(function (k) { k.textContent = '$' + k.getAttribute('aria-label') + '$'; }); return c.textContent.replace(/[ \t]+/g, ' ').replace(/\n\s*\n+/g, '\n').trim(); }
    function copy(txt, msg) { if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(txt).then(function () { say(msg); }, function () { window.prompt('Copy', txt); }); else window.prompt('Copy', txt); }
    var pins = [];
    function pin(b, from) {
      var id = b.id || b.getAttribute('data-id'), i = pins.findIndex(function (p) { return p.id === id; }); if (i >= 0) { unpin(id); return; }
      var c = b.cloneNode(true); $$('.gx, .ptype', c).forEach(function (x) { x.remove(); }); $$('[id]', c).forEach(function (x) { x.removeAttribute('id'); }); c.removeAttribute('id'); c.setAttribute('data-id', id);
      pins.push({ id: id, el: c, y: window.scrollY, from: from || null, n: nameOf(b) }); if (pins.length > 2) pins.shift(); paintPins(); say('Pinned: ' + pins[pins.length - 1].n);
    }
    function unpin(id) {
      var p = pins.filter(function (x) { return x.id === id; })[0]; pins = pins.filter(function (x) { return x.id !== id; }); paintPins();
      if (p && window.innerWidth < 1400 && p.from && document.contains(p.from)) p.from.focus({ preventScroll: true });
    }
    function paintPins() {
      var b = $('#pinbox'); document.body.classList.toggle('pinned', pins.length > 0); b.hidden = !pins.length; b.innerHTML = '';
      pins.forEach(function (p) { var d = document.createElement('details'); d.open = true; d.className = 'pin'; d.innerHTML = '<summary>' + esc(p.n) + '</summary>'; var x = document.createElement('button'); x.type = 'button'; x.className = 'ib'; x.setAttribute('aria-label', 'Close the pinned ' + p.n); x.innerHTML = '\u00d7'; x.addEventListener('click', function (e) { e.preventDefault(); unpin(p.id); }); d.firstChild.appendChild(x); var c = document.createElement('div'); c.className = 'content'; c.appendChild(p.el); d.appendChild(c); b.appendChild(d); });
    }
    function moreBar(b) {
      var o = $('.gxbar', b); if (o) { o.remove(); return; }
      var d = document.createElement('div'); d.className = 'gx gxbar'; var pn = pins.some(function (p) { return p.id === b.id; });
      d.innerHTML = (b.classList.contains('exer') ? '' : '<button class="btn small" type="button" data-gr="pin">' + (pn ? 'Unpin' : 'Pin statement') + '</button>') + '<button class="btn small" type="button" data-gr="link">Copy link</button><button class="btn small" type="button" data-gr="latex">Copy as LaTeX</button>';
      $('.label', b).insertAdjacentElement('afterend', d); $('button', d).focus();
    }
    function proofOf(b) { for (var n = b.nextElementSibling; n && !n.classList.contains('thm') && !/^H\d/.test(n.tagName); n = n.nextElementSibling) if (n.classList.contains('prf')) return n; return null; }
    function hyp(h) {
      var b = h.closest('.box'), k = h.getAttribute('data-h'), on = h.getAttribute('aria-pressed') !== 'true', p = proofOf(b);
      $$('.hyp', b).forEach(function (x) { x.setAttribute('aria-pressed', 'false'); }); if (p) $$('.pl', p).forEach(function (x) { x.classList.remove('huse'); }); var old = $('.hypinfo', b); if (old) old.remove(); if (!on) return;
      h.setAttribute('aria-pressed', 'true'); var u = p ? $$('.pl', p).filter(function (x) { return (' ' + x.getAttribute('data-h') + ' ').indexOf(' ' + k + ' ') >= 0; }) : []; u.forEach(function (x) { x.classList.add('huse'); });
      var li = null; for (var n = b.nextElementSibling; n && !n.classList.contains('thm'); n = n.nextElementSibling) if (n.classList.contains('hyps')) { li = $('li[data-h="' + k + '"]', n); break; }
      var d = document.createElement('div'); d.className = 'gx hypinfo'; d.setAttribute('role', 'status'); d.innerHTML = '<p>' + (u.length ? 'Used in ' + u.length + ' place' + (u.length > 1 ? 's' : '') + ' of the proof, marked at the side. ' : 'No line of the proof is marked for this assumption. ') + '</p>' + (li ? '<p>' + li.innerHTML + '</p>' : '') + (u.length ? '<button class="btn small" type="button" data-gr="huse">Go to the first place</button>' : '');
      b.appendChild(d); d._u = u;
    }

    /* ----- proof views ----- */
    var VIEWS = [['read', 'Read'], ['why', 'Why this step?'], ['rec', 'Reconstruct']];
    function setView(p, v) { p.setAttribute('data-view', v); $$('.gap', p).forEach(function (g) { g.classList.remove('open'); }); $$('.pnavbar [data-view-set]', p).forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-view-set') === v)); }); requestAnimationFrame(function () { markWide(p); }); }
    function proofNav(p) {
      var d = document.createElement('div'); d.className = 'gx pnavbar'; d.setAttribute('role', 'group'); d.setAttribute('aria-label', 'How to show this proof');
      var has = { read: 1, why: !!$('.why', p), rec: !!$('.gap', p) };
      if (!has.why && !has.rec) return;                       // one view only: no choice to offer
      d.innerHTML = VIEWS.filter(function (v) { return has[v[0]]; }).map(function (v) { return '<button class="btn small" type="button" data-view-set="' + v[0] + '">' + v[1] + '</button>'; }).join('');
      $('.label', p).insertAdjacentElement('afterend', d);
      $$('.gap', p).forEach(function (g) { var b = document.createElement('p'); b.className = 'gx gapbtn'; b.innerHTML = '<button class="btn small" type="button" data-gr="gapshow">Show the missing argument</button> <button class="btn small" type="button" data-gr="gapflag">Review later</button>'; $('.gapq', g).appendChild(b); });
      setView(p, 'read');
    }

    /* ----- attempts ----- */
    function attSel(id) { var s = att[id] ? att[id].s : ''; return '<select class="attsel" data-att="' + id + '" aria-label="My result">' + ATT.map(function (a) { return '<option value="' + a[0] + '"' + (a[0] === s ? ' selected' : '') + '>' + (a[0] || !solved[id] ? a[1] : 'Solved, no detail') + '</option>'; }).join('') + '</select>'; }
    function setAtt(id, v) {
      if (v) att[id] = { s: v, t: Date.now() }; else delete att[id]; store.set('att', att);
      if (v === 'h' || v === 'i') { if (!solved[id]) { solved[id] = 1; store.set('solved', solved); } }
      if (v === 'r') addRev('ex', id); paintAtt(id); paintDone();
    }
    function paintAtt(id) {
      $$('[data-solved="' + id + '"]').forEach(function (b) { b.classList.toggle('done', !!solved[id]); b.setAttribute('aria-pressed', String(!!solved[id])); b.textContent = solved[id] ? 'Solved' : 'Mark solved'; });
      $$('[data-att="' + id + '"]').forEach(function (s) { var t = document.createElement('div'); t.innerHTML = attSel(id); s.innerHTML = t.firstChild.innerHTML; s.value = att[id] ? att[id].s : ''; });
    }
    function toggled(id) { if (!solved[id] && att[id] && /[hi]/.test(att[id].s)) { delete att[id]; store.set('att', att); } paintAtt(id); }

    /* ----- review list ----- */
    function addRev(k, a) { var b = document.getElementById(a), n = b ? nameOf(b) : a; rev = rev.filter(function (r) { return r.a !== a; }); rev.unshift({ k: k, a: a, l: n, c: cur >= 0 ? CH[cur].id : '', t: Date.now() }); store.set('rev', rev); paintRev(); say('On your review list: ' + n); }
    function paintRev() { var n = $('#revn'); if (n) n.textContent = rev.length ? '(' + rev.length + ')' : ''; }
    var relP = null;
    function openRev() {
      var o = $('#review-body'); openSheet('#review');
      if (!rev.length) { o.innerHTML = '<p>The list is empty. Choose "Review later" at an exercise or at a step of a proof in the view Reconstruct, and it appears here.</p>'; return; }
      (relP = relP || fetch('rel.json').then(function (r) { return r.json(); }).catch(function () { return {}; })).then(function (R) {
        o.innerHTML = '<p class="hintline">For each entry first try the related question. If it works, the skill is back, and you can take the entry off the list.</p><ul class="revl">' + rev.map(function (r) {
          var q = R[r.a] || (r.k === 'step' ? R[r.a.replace(/-s\d+$/, '')] : null), c = r.c in IDX ? CH[IDX[r.c]] : null;
          return '<li><strong>' + esc(r.l) + '</strong>' + (c ? ' <span class="rw">' + esc(lab(c)) + '</span>' : '') + '<br>' + (q ? 'First: <a href="#' + q[0] + '">' + esc(q[1]) + '</a>. ' : '') + '<a href="#' + r.a + '">' + (r.k === 'step' ? 'The step itself' : 'The exercise itself') + '</a> <button class="btn small" type="button" data-revdone="' + r.a + '">Take off the list</button></li>';
        }).join('') + '</ul>';
      });
    }

    /* ----- focused view of an exercise, beside the memo pad ----- */
    function exOpen(b) {
      var x = $('#exq'), c = b.cloneNode(true); $$('.ptools, .gx', c).forEach(function (e) { e.remove(); }); $$('[id]', c).forEach(function (e) { e.removeAttribute('id'); }); c.removeAttribute('id');
      $$('details', c).forEach(function (d) { d.open = false; });
      x.innerHTML = '<div class="exqh"><span class="ttl">' + esc(nameOf(b)) + '</span><button class="btn small" type="button" data-gr="exclose">Leave the exercise</button></div><div class="content"></div><div class="exqf">' + attSel(b.id) + '<span class="hintline">Your notes are saved with this exercise. Open one hint at a time. The solution opens next to your work.</span></div>';
      $('.content', x).appendChild(c); x._from = b.id; x.hidden = false; document.body.classList.add('exview'); requestAnimationFrame(function () { markWide(x); });
    }
    function exClose() { var x = $('#exq'); if (x.hidden) return; x.hidden = true; document.body.classList.remove('exview'); Pad.close(); var b = document.getElementById(x._from), p = b && $('[data-pad]', b); if (p) { b.scrollIntoView({ block: 'nearest' }); p.focus({ preventScroll: true }); } }

    /* ----- experiments ----- */
    var labP = null;
    function lab1(host) {
      labP = labP || new Promise(function (res, rej) { var s = document.createElement('script'); s.src = 'lab.js'; s.onload = function () { res(window.LAB); }; s.onerror = function () { labP = null; rej(new Error('lab')); }; document.head.appendChild(s); });
      labP.then(function (L) { L.mount(host, { store: store, toast: toast, esc: esc, ktx: function (t, d) { return mathHTML([t, d ? 1 : 0]); } }); }).catch(function () { if ($('.laberr', host)) return; var p = document.createElement('p'); p.className = 'laberr'; p.textContent = 'The experiment did not load. The text below gives the calculation.'; host.insertBefore(p, $('.labstatic', host)); });
    }

    function enhanceG(scope) {
      $$('.box.thm[id], .box.def[id], .box.exer[id]', scope).forEach(function (b) { var l = $('.label', b); if (!l || $('.gxm', l)) return; var m = document.createElement('button'); m.type = 'button'; m.className = 'gx gxm'; m.setAttribute('data-gr', 'more'); m.setAttribute('aria-label', 'Pin, link or copy'); m.textContent = '\u22ef'; l.appendChild(m); });
      $$('.box.thm .hyp', scope).forEach(function (h) { h.setAttribute('role', 'button'); h.setAttribute('tabindex', '0'); h.setAttribute('aria-pressed', 'false'); h.title = 'Show where the proof uses this assumption'; });
      $$('.box.prf.pnav', scope).forEach(proofNav);
      $$('.ptools', scope).forEach(function (p) { var s = $('[data-solved]', p); if (s && !$('.attsel', p)) p.insertAdjacentHTML('beforeend', attSel(s.getAttribute('data-solved'))); });
      $$('.box.lab[data-lab]', scope).forEach(lab1);
    }

    document.addEventListener('change', function (e) { var s = e.target.closest && e.target.closest('[data-att]'); if (s) setAtt(s.getAttribute('data-att'), s.value); });
    document.addEventListener('keydown', function (e) { if ((e.key === 'Enter' || e.key === ' ') && e.target.classList && e.target.classList.contains('hyp')) { e.preventDefault(); hyp(e.target); } if (e.key === 'Escape' && !$('#exq').hidden) exClose(); });
    document.addEventListener('click', function (e) {
      var t = e.target, h = t.closest('.box.thm .hyp'); if (h && !String(window.getSelection())) { hyp(h); return; }
      var sr = t.closest('[data-setroute]'); if (sr) { store.set('route', sr.getAttribute('data-setroute')); paintRoutes(); return; }
      var vs = t.closest('[data-view-set]'); if (vs) { setView(vs.closest('.prf'), vs.getAttribute('data-view-set')); return; }
      var rd = t.closest('[data-revdone]'); if (rd) { var a = rd.getAttribute('data-revdone'); rev = rev.filter(function (r) { return r.a !== a; }); store.set('rev', rev); if (att[a] && att[a].s === 'r') { att[a].s = 'a'; store.set('att', att); paintAtt(a); } paintRev(); openRev(); return; }
      var g = t.closest('[data-gr]'); if (!g) return; var k = g.getAttribute('data-gr'), b = g.closest('.box');
      if (k === 'skip') { var vw = $('#view'); vw.tabIndex = -1; vw.focus(); }
      else if (k === 'more') moreBar(b);
      else if (k === 'pin') { var bar = g.closest('.gxbar'), m = $('.gxm', b); bar.remove(); pin(b, m); }
      else if (k === 'link') copy(location.origin + location.pathname + '#' + b.id, 'Link copied');
      else if (k === 'latex') copy(latex(b), 'Copied as LaTeX');
      else if (k === 'huse') { var u = g.closest('.hypinfo')._u; if (u && u[0]) { offerBack(true); u[0].scrollIntoView({ block: 'center' }); } }
      else if (k === 'gapshow') { var gp = g.closest('.gap'), o = gp.classList.toggle('open'); g.textContent = o ? 'Hide it again' : 'Show the missing argument'; markWide(gp); }
      else if (k === 'gapflag') { var s = null, w = g.closest('.prf'); $$('.pst[id]', w).forEach(function (x) { if (x.compareDocumentPosition(g) & 4) s = x; }); addRev('step', s ? s.id : w.id); }
      else if (k === 'review') openRev();
      else if (k === 'known' && cur >= 0) { var id = CH[cur].id; if (known[id]) delete known[id]; else known[id] = 1; store.set('known', known); g.setAttribute('aria-pressed', String(!!known[id])); g.textContent = known[id] ? 'Assumed known' : 'I knew this before'; paintRoutes(); }
      else if (k === 'exclose') exClose();
      else if (k === 'peekpin') { var bx = $('#peek-body .box'); if (bx) { closeOverlays(); pin(bx, null); } }
    });
    return { enhance: enhanceG, near: near, pager: pager, toc: toc, openPart: openPart, home: home, head: head, spot: spot, toggled: toggled, exOpen: exOpen, exClose: exClose, level: function (id) { return G.lv[id] || ''; }, att: function (id) { return att[id] ? att[id].s : solved[id] ? 's' : ''; } };
  })();
