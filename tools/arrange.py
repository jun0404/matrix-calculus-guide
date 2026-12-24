#!/usr/bin/env python3
"""The order of the course: parts, modules, contents, home page, search indexes, counts.

course/order.json lists the parts and the modules of each part in study order. The number of a module is a permanent
name (links, drills, notes and marks refer to it). The place in the list is what changed. This file also renames the
parts inside the text (relabel), so that "Part VII" in an old sentence names the same subject under its new numeral.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chsrc import ROOT, CH, to_text, to_tokens

ORDER = os.path.join(ROOT, 'course', 'order.json')
NEWNUM = {'found': 'II', 'deriv': 'III', 'curv': 'IV', 'opt': 'V', 'prog': 'VI', 'stat': 'VIII', 'prob': 'IX', 'learn': 'X', 'deep': 'XI', 'eff': 'XII',
          'mixed': 'VIII', 'stoch': 'XIII', 'front': 'XIV'}
# mentions of a part without a link, chapter by chapter
PLAIN = {
    'appE': [('behind Parts I and III.', 'behind Parts II and IV.'), ('go with Part XII.', 'go with Part XIII.')],
    'dl-ntk': [('the reason Part X exists', 'the reason Part XII exists')],
    'et-gauss': [('Part X follows one program', 'Part XII follows one program'), ('the plan of Part X in', 'the plan of Part XII in')],
    'fr-map': [('modules of Parts VI to X.', 'modules of Parts VIII to XII.'),
               # the last column of the table of core tools and three headings kept the section numbers of an older draft
               ('<td>All sections</td></tr>', '<td>All modules of this part</td></tr>'),
               ('<td>9, 11</td></tr>', '<td><a class="ref" href="#fr-diff">77</a>, <a class="ref" href="#fr-icl">79</a></td></tr>'),
               ('<td>5, 6, 9, 10</td></tr>', '<td><a class="ref" href="#fr-asym">73</a>, <a class="ref" href="#fr-gaps">74</a>, <a class="ref" href="#fr-diff">77</a>, <a class="ref" href="#fr-sample">78</a></td></tr>'),
               ('<td>13, 15</td></tr>', '<td><a class="ref" href="#fr-eval">81</a>, <a class="ref" href="#fr-calib">83</a></td></tr>'),
               ('<td>13</td></tr>', '<td><a class="ref" href="#fr-eval">81</a></td></tr>'),
               ('<td>9, 10</td></tr>', '<td><a class="ref" href="#fr-diff">77</a>, <a class="ref" href="#fr-sample">78</a></td></tr>'),
               ('<h4>3.1 Themes', '<h4>Themes'), ('<h4>3.2 arXiv', '<h4>arXiv'), ('<h4>3.3 Awards', '<h4>Awards')],
    # statements that now have a complete proof (course/proofs)
    'm6': [('<div class="label">Stated without proof</div>', '<div class="label">Source</div>')],
    'st-asym': [('<div class="label">Stated without proof</div>', '<div class="label">Source</div>')],
    'lt-margin': [('<div class="label">Stated without proof</div>', '<div class="label">Source</div>')],
    'lt-stab': [('<div class="label">Stated without proof</div>', '<div class="label">Source</div>')],
    'st-suff': [('<div class="label">Stated without proof</div>', '<div class="label">Source</div>'),
                ('For densities the same statement holds, and the proof needs conditional distributions in their measure-theoretic form. We use that case without proof (', 'For densities the same statement holds. That proof needs conditional distributions in their measure-theoretic form and follows below (see also ')],
    'lnm': [('Part (c) is stated without proof)', 'Part (c) is proved below)')],
    'dl-linear': [('<div class="label">Stated without proof</div>', '<div class="label">Source</div>')],
    'dl-approx': [('One direction proved, the other cited', 'One direction')],
    'rmt-mp': [('Derivation of the equation, and what is not proved', 'Derivation of the equation'), ('takes more work, which we do not reproduce (', 'takes more work. The complete proof follows below (see also '), ('<div class="label">Stated without proof</div>', '<div class="label">Source</div>')],
    'fr-gaps': [('Heuristic principle 66.3', 'Heuristic principle 74.3')],
    'fr-synth': [('<h4>22.1 What', '<h4>What'), ('<h4>22.2 Relative', '<h4>Relative'), ('<h4>22.3 Which', '<h4>Which')],
    'gen': [('all of Part VIII:', 'all of Part X:')],
    'intro': [
        ('start at Module 0 and continue.', 'start at <a class="ref" href="#br-proofs">Module B1</a> and follow the contents list.'),
        ('The rest of <a class="ref" href="#part-found">Part II</a> develops the matrix facts', '<a class="ref" href="#part-base">Part I</a> and <a class="ref" href="#part-found">Part II</a> build the matrix facts'),
        ('<tr><td>Mathematical statistics</td>', '<tr><td>Proofs and probability from the ground up</td><td><a class="ref" href="#br-proofs">B1</a>, <a class="ref" href="#br-rank">B2</a>, <a class="ref" href="#br-proj">B3</a>, <a class="ref" href="#br-seq">B4</a>, <a class="ref" href="#br-compact">B5</a>, <a class="ref" href="#la-sys">L1</a>, <a class="ref" href="#la-sym">L3</a>, <a class="ref" href="#mp-events">M1</a>, <a class="ref" href="#mp-measures">M2</a>, <a class="ref" href="#mp-integral">M3</a>, <a class="ref" href="#mp-limits">M4</a>, <a class="ref" href="#mp-joint">M5</a>, <a class="ref" href="#mp-modes">M6</a>, <a class="ref" href="#mp-change">M7</a>, <a class="ref" href="#mp-cond">M8</a>, <a class="ref" href="#mp-lln">M9</a></td></tr>\n<tr><td>Mathematical statistics</td>'),
        ('Research Frontiers (Part XIII)', 'Research Frontiers (Part XIV)'), ('Parts I to V need very little probability.', 'Parts I to VI need very little probability, and Part VII teaches it from the start.')],
    'mf': [('throughout Part VII.', 'throughout Part IX.')],
    'st-lik': [('in Part VI starts with it', 'in Part VIII starts with it')],
    'next': [('Part VIII</a> returned to statistics with models', 'Part VIII</a> also covered models')],
    'ov': [('inequalities of Part VII (Module 39)', 'inequalities of Part IX (Module 39)'), ('networks (Part IX).', 'networks (Part XI).'), ('Role in Part X.</strong> Part X describes', 'Role in Part XII.</strong> Part XII describes'),
           ('<p>Part XIII, Research', '<p>Part XIV, Research'), ('<strong>Part XIII was added', '<strong>Part XIV was added'), ('sections of Parts I to XI now', 'sections of Parts II to XII now')],
}


# sections of old Module 1 whose content is now in a lesson: links go to the lesson. The old addresses stay valid.
SECTION = {'lsp-map': ('la-sym-map', 'L3'), 'lsp-eig': ('la-schur-s2', 'L5'), 'lsp-normal': ('la-sym-s2', 'L3'), 'lsp-var': ('la-sym-s4', 'L3'), 'lsp-svd': ('la-svd-s1', 'L6'),
           'lsp-trace': ('la-svd-s4', 'L6'), 'lsp-dk': ('la-pert-s2', 'L7'), 'lsp-maj': ('la-pert-s3', 'L7'), 'lsp-graph': ('la-graph-s1', 'L8'), 'lsp-mc': ('la-graph-s3', 'L8')}


def graduate(page):
    """The graduate reader (tools/ui): start screen, routes, proof views, attempts, search. Every change of the page is listed here."""
    ui = lambda f: open(os.path.join(ROOT, 'tools', 'ui', f), encoding='utf-8').read()

    def r(a, b, n=1):
        nonlocal page
        assert page.count(a) == n, (page.count(a), a[:100]); page = page.replace(a, b)
    r("  function enhance(scope) {\n", ui('grad.js') + "  function enhance(scope) {\n")
    r("    requestAnimationFrame(function () { markWide(scope); });\n  }\n  function markWide", "    GR.enhance(scope);\n    requestAnimationFrame(function () { markWide(scope); });\n  }\n  function markWide")
    r("p.closest('.ptools, .ovw, .mpgen, button, script, style')", "p.closest('.ptools, .ovw, .mpgen, .gx, .lablive, .labwords > summary, .laberr, button, script, style')")
    r("store.set('spot', { ch: CH[cur].id, sec: sec || null }); }, 500)", "store.set('spot', GR.spot(sec)); }, 500)")
    i = page.index("  function paintResume() {"); j = page.index("  /* ---------- back pill ---------- */"); page = page[:i] + "  function paintResume() { GR.home(); }\n\n" + page[j:]
    r("    var pi = cur > 0 ? cur - 1 : -1, ni = cur < 0 ? 0 : (cur < CH.length - 1 ? cur + 1 : -1);\n", "    var pi = GR.near(cur, -1), ni = GR.near(cur, 1);\n")
    r("    paintDone();\n  }\n  function inlineMath", "    GR.openPart();\n    paintDone();\n  }\n  function inlineMath")
    i = page.index("    if (p) h += '<a class=\"pv\" href"); j = page.index("    return h + '</nav>';\n", i); page = page[:i] + "    h += GR.pager(i);\n" + page[j:]
    r("    h += '</div></div>';\n    return h;", "    h += '</div><div id=\"grhead\">' + GR.head(c) + '</div></div>';\n    return h;")
    r("      Pad.open(padB.getAttribute('data-pad'), padB.getAttribute('data-pad-title') || 'Notes', box || (gotoA ? document.getElementById(gotoA) : null));\n",
      "      Pad.open(padB.getAttribute('data-pad'), padB.getAttribute('data-pad-title') || 'Notes', box ? null : (gotoA ? document.getElementById(gotoA) : null));\n      if (box) GR.exOpen(box);\n")
    r("textContent = solved[id] ? 'Solved' : 'Mark solved';\n      paintDone(); return;", "textContent = solved[id] ? 'Solved' : 'Mark solved';\n      GR.toggled(id); paintDone(); return;")
    r("    function close() { el.classList.remove('open');", "    function close() { document.body.classList.remove('exview'); $('#exq').hidden = true; el.classList.remove('open');")
    r('<body>\n<header class="appbar">', '<body>\n<button class="skipl" type="button" data-gr="skip">Skip to the text</button>\n<header class="appbar">')
    # following a link on the same page: the browser scrolls before the address changes. The old place must not be overwritten in this moment
    r("    scrollMem[histKey] = window.scrollY;\n", "    if (Date.now() - held > 800) scrollMem[histKey] = window.scrollY;\n")
    r("scrollMem = {}, forceY = null;\n", "scrollMem = {}, forceY = null, held = 0;\n")
    r("    var st = null; try { st = history.state; } catch (e) { st = null; }\n", "    held = 0;\n    var st = null; try { st = history.state; } catch (e) { st = null; }\n")
    r("      if ('#' + target === location.hash) { e.preventDefault(); if (!goAnchor(target)) route(); return; }\n", "      if ('#' + target === location.hash) { e.preventDefault(); if (!goAnchor(target)) route(); return; }\n      scrollMem[histKey] = window.scrollY; held = Date.now();\n")
    # an address near the end of a page is reached before the rest of the page exists. Go there once more when the page is complete, unless the reader has moved
    r("          if (pendingAnchor && goAnchor(pendingAnchor)) pendingAnchor = null;\n", "          if (pendingAnchor && goAnchor(pendingAnchor)) { landed = pendingAnchor; landY = window.scrollY; pendingAnchor = null; }\n")
    r("      var data = r[0], blocks = data.blocks, next = 0;\n", "      var data = r[0], blocks = data.blocks, next = 0, landed = null, landY = 0;\n")
    r("        if (pendingAnchor) { goAnchor(pendingAnchor); pendingAnchor = null; }\n        if (pendingY)", "        if (landed && Math.abs(window.scrollY - landY) < 3) goAnchor(landed);\n        if (pendingAnchor) { goAnchor(pendingAnchor); pendingAnchor = null; }\n        if (pendingY)")
    r("  applySettings();\n  paintDone();\n  route();\n", "  GR.toc();\n  applySettings();\n  paintDone();\n  route();\n")
    r("var txt = b.c.map(function (t) { return typeof t === 'string' ? t.replace(/<[^>]+>/g, ' ') : ' ' + t[0] + (t[2] || '') + ' '; }).join('')",
      "var txt = b.c.map(function (t) { return typeof t === 'string' ? t : ' ' + t[0].replace(/</g, '&lt;') + (t[2] || '') + ' '; }).join('').replace(/<details class=\"(sol|ans|rubric|hint)[^>]*>[^]*?<\\/details>/g, ' [solution hidden] ').replace(/<[^>]+>/g, ' ')")
    i = page.index("  function runSearch() {"); j = page.index("  function fullText() {"); page = page[:i] + ui('search.js') + page[j:]
    r('<p><a class="btn small" id="peek-go" href="#start">Open it</a></p>', '<p><a class="btn small" id="peek-go" href="#start">Open it</a> <button class="btn small" type="button" data-gr="peekpin">Pin it beside the text</button></p>')
    r('  <div class="sheet-body">\n    <ul class="results" id="results"></ul>', '  <details class="filters sfilters" id="sfilters"></details>\n  <div class="sheet-body">\n    <ul class="results" id="results"></ul>')
    i = page.index('  <div class="cta">\n    <a class="btn primary" id="resume"'); j = page.index('</header>', i)
    k = page.index('  <p class="sub">'); lead = page[k:page.index('</p>', k) + 4]                     # the long lead stands below the entries, so that a phone shows them first
    page = page.replace(lead, '  <p class="sub">Proof-based mathematics for reading and writing machine learning theory. Three ways in:</p>');
    i = page.index('  <div class="cta">\n    <a class="btn primary" id="resume"'); j = page.index('</header>', i)
    page = page[:i] + '  <div id="entry"><p><a class="btn primary" href="#intro">Start here</a></p></div>\n  <div class="cta"><button class="btn" type="button" data-act="search">Search the guide</button></div>\n' + lead.replace('class="sub"', 'class="sub lead2"') + '\n' + page[j:]
    r('<button class="backpill" id="backpill"', '<aside id="pinbox" aria-label="Pinned statements" hidden></aside>\n<section id="exq" aria-label="Exercise" hidden></section>\n<section class="sheet" id="review" aria-label="Review list">\n  <div class="sheet-head"><span class="ttl">Review list</span><button class="ib" type="button" data-act="close" aria-label="Close"><svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>\n  <div class="sheet-body" id="review-body"></div>\n</section>\n<button class="backpill" id="backpill"')
    k = page.index('</style>'); page = page[:k] + ui('grad.css') + '.sfilters>summary{cursor:pointer;color:var(--accent);font-weight:600;font-size:.86rem;padding:.3rem 0}.filters.sfilters{display:block}\n' + page[k:]
    return page


def relink(text):
    def one(m):
        new, lab = SECTION[m.group(2)]
        return m.group(1) + new + m.group(3) + ('Module ' + lab if m.group(4) == 'Module 1' else m.group(4)) + '</a>'
    return re.sub(r'(<a class=\\?"ref\\?" href=\\?"#)(%s)(\\?">)([^<]*)</a>' % '|'.join(SECTION), one, text)


def relabel(text, cid):
    text = relink(text)
    text = re.sub(r'(<a class=\\?"ref\\?" href=\\?"#part-(\w+)\\?">)((?:Part )?)[IVX]+(</a>)', lambda m: m.group(1) + m.group(3) + NEWNUM[m.group(2)] + m.group(4) if m.group(2) in NEWNUM else m.group(0), text)
    for a, b in PLAIN.get(cid, []):
        text = text.replace(a, b)
    for a, b in fixes(cid):
        if a in text:
            FIXED[(cid, a)] = FIXED.get((cid, a), 0) + text.count(a); text = text.replace(a, b)
    return text


FIXED, _FIX = {}, {}


def fixes(cid):
    """course/fixes/<module>.txt: corrections of mathematical mistakes in original text, as pairs old and new."""
    if cid not in _FIX:
        p = os.path.join(ROOT, 'course', 'fixes', cid + '.txt'); src = open(p, encoding='utf-8').read() if os.path.exists(p) else ''
        _FIX[cid] = re.findall(r'<<<<\n(.*?)\n====\n(.*?)\n>>>>', src, re.S)
    return _FIX[cid]


def check_fixes():
    """Each correction must apply exactly once."""
    return ['fixes/%s.txt: applied %d times: %s' % (cid, FIXED.get((cid, a), 0), a[:70]) for cid in (f[:-4] for f in sorted(os.listdir(os.path.join(ROOT, 'course', 'fixes'))) if f.endswith('.txt'))
            for a, _ in fixes(cid) if FIXED.get((cid, a), 0) != 1]


def num(c):
    return '\u2022' if c['id'] == 'intro' else ('E' if c['id'] == 'next' else c['l'].split()[-1])


def boxes(cid):
    obj = json.load(open(os.path.join(CH, cid + '.json'), encoding='utf-8'))
    for b in obj['blocks']:
        t = to_text(b['c'])
        for m in re.finditer(r'<div class="box (thm|def|ex|exer)\b[^"]*"([^>]*)><div class="label">(.*?)</div>', t, re.S):
            i = re.search(r'\bid="([^"]+)"', m.group(2))
            nm = re.search(r'<span class="bname">\((.*?)\)</span>', m.group(3), re.S)
            lab = re.sub(r'\s+', ' ', re.sub(r'<span class="(?:chip[^"]*|stars|bname|mkpill)"[^>]*>.*?</span>|<[^>]+>', '', m.group(3), flags=re.S)).strip()
            yield {'kind': m.group(1), 'id': i.group(1) if i else '', 'label': lab, 'name': nm.group(1).strip() if nm else '', 'must': 'mkpill' in m.group(3), 'sec': b.get('i', ''), 'sect': b.get('t', '')}


def counts(ids):
    c = dict(results=0, examples=0, definitions=0, problems=0, drills=0, workbook=0)
    for cid in ids:
        for b in boxes(cid):
            k = b['label'].split(' ')[0]
            if k in ('Theorem', 'Proposition', 'Lemma', 'Corollary'): c['results'] += 1
            elif k in ('Definition', 'Axiom'): c['definitions'] += 1
            elif k == 'Example': c['examples'] += 1
            elif k == 'Drill': c['drills'] += 1
            elif cid == 'appE' and b['kind'] == 'exer': c['workbook'] += 1
            elif b['kind'] == 'exer': c['problems'] += 1
    c['numbered'] = c['results'] + c['definitions']
    return c


def spine(D, order):
    """Appendix F: every definition and every result of the course, in study order."""
    by = dict((c['id'], c) for c in D['ch'])
    out = ['@@id appF', '@@src Generated from the chapters by tools/arrange.py. It is rebuilt with every change of the course.', '@@block']
    head, body, nd, nr = [], [], 0, 0
    for p in order['parts']:
        sid = 'appF-' + p['id'][5:]
        body.append('@@block i=%s\n@@title Part %s. %s' % (sid, p['r'], p['s']))
        body.append('<h3 id="%s">Part %s. %s</h3>' % (sid, p['r'], p['t']))
        for m in p['modules']:
            its = [b for b in boxes(m) if b['kind'] in ('thm', 'def') and b['id']]
            if not its:
                continue
            body.append('<h4><a class="ref" href="#%s">%s</a>. %s</h4>\n<ul class="spine">' % (m, by[m]['l'], by[m]['s']))
            for b in its:
                d = b['label'].split(' ')[0] in ('Definition', 'Axiom'); nd += d; nr += not d
                a = '<a class="ref" href="#%s">%s</a>' % (b['id'], b['label'] or b['name'])
                body.append('<li%s>%s%s</li>' % (' class="d"' if d else '', a, ' ' + b['name'] if b['name'] and b['label'] else ''))
            body.append('</ul>')
    head.append('<p class="lead">This page is the skeleton of the course: %d definitions and axioms and %d lemmas, propositions, theorems and corollaries, in the order in which the course builds them. Definitions are printed in bold. Tap a label to read the statement in a panel.</p>' % (nd, nr))
    head.append('<p><strong>How to use it.</strong> Before a module, read its lines here and say what each defined word means. After the module, cover the names and rebuild the chain: which definition does each result need, and which result comes next? A gap in the chain is the place to read again.</p>')
    head.append('<style>.spine{list-style:none;padding-left:0;margin:0.2rem 0 1rem}.spine li{padding:0.12rem 0 0.12rem 0.9rem;border-left:2px solid var(--border)}.spine li.d{border-left-color:var(--accent);font-weight:600}</style>')
    return '\n'.join(out + head + body) + '\n'


def arrange(page, D, searches):
    """Reorder everything that depends on the position of a module. Returns the new page."""
    order = json.load(open(ORDER, encoding='utf-8'))
    old = [c['id'] for c in D['ch']]
    by = dict((c['id'], c) for c in D['ch'])
    placed = [m for p in order['parts'] for m in p['modules']]
    front, back = ['intro'], ['next', 'appA', 'appB', 'appC', 'appD', 'appE', 'appF', 'appG']
    new = front + placed + [b for b in back if b in by]
    assert len(set(new)) == len(new) and set(new) == set(old), ('order.json and the chapters differ', set(old) ^ set(new))
    pos = dict((m, i) for i, m in enumerate(new))
    D['parts'] = [{'id': p['id'], 'r': p['r'], 't': p['t'], 's': p['s']} for p in order['parts']]
    for pi, p in enumerate(order['parts']):
        for m in p['modules']:
            by[m]['p'] = pi
    D['ch'] = [by[m] for m in new]
    for m, (t, short) in order.get('titles', {}).items():             # modules whose content changed get a new name
        by[m]['t'], by[m]['s'] = t, short
        for e in (e for se in searches for e in se if e[0] == 'M' and e[2] == m):
            e[4] = t
    D['ids'] = dict((k, pos[old[v]]) for k, v in D['ids'].items())
    for s in searches:
        for e in s:
            e[1] = pos[old[e[1]]]
        s.sort(key=lambda e: e[1])                                   # stable: the order inside a module stays
    D['counts'] = dict(D['counts'], **counts(new))
    link = lambda c, t, pad: '<a %sdata-ch="%s" href="#%s"><span class="n">%s</span><span class="s">%s</span><span class="ok">\u2713</span></a>' % (pad, c['id'], c['id'], num(c), t)
    toc = [link(by['intro'], by['intro']['s'], 'class="ch" ')]
    cards = []
    for p in order['parts']:
        toc.append('<div class="toc-part"><span class="r">%s</span>%s</div>' % (p['r'], p['s']))
        toc += [link(by[m], by[m]['s'], 'class="ch" ') for m in p['modules']]
        alias = ''.join('<span id="%s"></span>' % a for a in p.get('alias', []))
        cards.append('<details class="partcard" open id="%s"><summary><span class="pn">Part %s</span><span class="pt">%s</span><span class="pc" data-n="%d"></span></summary><div class="pbody">%s%s<ol class="modlist">%s</ol></div></details>' % (
            p['id'], p['r'], p['t'], len(p['modules']), alias, ''.join('<p>%s</p>' % x for x in p['intro']), ''.join('<li>%s</li>' % link(by[m], by[m]['t'], '') for m in p['modules'])))
    ends = [m for m in new if m in back]
    toc.append('<div class="toc-part"><span class="r"></span>Epilogue and appendices</div>')
    toc += [link(by[m], by[m]['s'], 'class="ch" ') for m in ends]
    cards.append('<details class="partcard" open><summary><span class="pn">After</span><span class="pt">Epilogue and appendices</span><span class="pc"></span></summary><div class="pbody"><ol class="modlist">%s</ol></div></details>' % ''.join('<li>%s</li>' % link(by[m], by[m]['t'], '') for m in ends))
    a = page.index('<a class="ch" data-ch="intro"'); b = page.index('  </div>\n</nav>', a)
    page = page[:a] + '\n'.join(toc) + '\n' + page[b:]
    a = page.index('<details class="partcard"'); b = page.rindex('</details>', 0, page.index('<nav class="tabbar"')) + len('</details>')
    note = '<p class="keylegend">%s</p>\n' % order['note']
    page = page[:a] + note + '\n'.join(cards) + page[b:]
    page = page.replace('numbered modules in 13 parts', 'modules in %d parts' % len(order['parts']))
    # the badge next to a statement looks at every proof box that follows it, not only at the first
    old = """        if (/^Stated without proof/i.test(pl)) { kind = 'cited'; txt = 'Cited'; }"""
    new = """        for (var q = nx, best = ''; q && q.classList.contains('prf'); q = q.nextElementSibling) { var dk = q.getAttribute('data-kind'); if (dk === 'full') { best = 'full'; break; } if (dk) best = dk; }
        if (best) { kind = best === 'full' ? 'full' : 'sketch'; txt = best === 'full' ? 'Full proof' : 'Sketch or partial proof'; }
        else if (/^(Stated without proof|Source)/i.test(pl)) { kind = 'cited'; txt = 'Cited'; }"""
    assert page.count(old) == 1
    page = page.replace(old, new)
    old = "var nx = b.nextElementSibling, kind = 'cited', txt = 'Cited';"
    assert page.count(old) == 1                                       # a remark may stand between a statement and its proof
    page = page.replace(old, old + "\n      while (nx && !nx.classList.contains('box') && !/^H[1-6]$/.test(nx.tagName)) nx = nx.nextElementSibling;")
    n = len(placed)
    a = "  function enhance(scope) {\n    $$('.mpgen[data-gen]', scope).forEach(GEN.mount);\n"
    assert page.count(a) == 1                                         # the planner of Appendix G
    page = page.replace(a, open(os.path.join(ROOT, 'tools', 'cal.js'), encoding='utf-8').read() + a + "    $$('.calapp[data-cal]', scope).forEach(CAL.mount);\n")
    page = graduate(page)
    for a, b in (('The core modules develop the main proofs, and each result is labeled', 'Every module starts from its definitions, proves its first propositions and builds the theorems on them, and each result is labeled'),
                 ('and every section ends with study notes.', 'and most sections end with study notes.'),
                 ('</style>', '.box.prf{display:flow-root}\ndetails.moved{margin:1.1rem 0 .4rem;border-top:1px solid var(--border);padding-top:.5rem}\ndetails.moved>summary{font-weight:600;color:var(--text-muted)}\ndetails.moved p.uses{font-family:var(--font-sans);font-size:.8rem;color:var(--text-muted);margin:.25rem 0}\n.movedrest{font-size:.9rem;color:var(--text-muted);margin-bottom:.6rem}\n</style>')):               # the end sign of a proof stays inside its box
        assert a in page, a
        page = page.replace(a, b, 1)
    page = re.sub(r'(<b data-count="modules">)\d+', r'\g<1>%d' % n, page)
    for k, v in D['counts'].items():
        page = re.sub(r'(data-count="%s">)\d+' % k, r'\g<1>%d' % v, page)
    return page
