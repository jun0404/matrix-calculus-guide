#!/usr/bin/env python3
"""Data of the graduate reader, generated from the finished chapters: the routes and the needs of each module (inside index.html),
sx.json (proof status, minutes and techniques for the search filters) and rel.json (a related exercise for the review list)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chsrc import ROOT
import inventory, sessions, studycal
from fnd import box_end

C = os.path.join(ROOT, 'course')
TECH = [('union bound', r'union bound|Massart'), ('chaining', r'chaining|Dudley|entropy integral'), ('symmetrization', r'symmetriz|ghost sample'), ('reflection', r'reflect(?:ion|ed path)'),
        ('martingale', r'martingale|Doob|optional stopping'), ('truncation', r'truncat|dominated convergence|uniform(?:ly)? integrab'), ('coupling', r'\bcoupl|same Brownian path|optimal transport'), ('duality', r'Fenchel|\bdual|KKT|Lagrang'),
        ('contraction', r'contraction|Banach'), ('Taylor expansion', r'Taylor|second-order expansion|delta method'), ('moment generating function', r'Chernoff|sub-Gaussian|moment generating'), ('change of measure', r'Girsanov|likelihood ratio|Radon|change of measure'),
        ('testing reduction', r'Le Cam|Fano|minimax'), ('perturbation', r'perturbation|Weyl|Davis'), ('compactness', r'compact|Bolzano'), ('projection', r'orthogonal(?:ity)? (?:projection|complement)|projection'), ('integration by parts', r'integrat\w+ by parts|Stein'),
        ('Itô formula', r'Itô'), ('Grönwall', r'Grönwall'), ('spectral decomposition', r'eigenbasis|spectral theorem|diagonaliz|eigenvalue'), ('chain rule', r'chain rule|backprop'), ('Cauchy-Schwarz', r'Cauchy')]


def status(h, end):
    """f: full proof, s: sketch or partial proof, c: cited. The same rule as the badge on the page."""
    nx = re.search(r'<h[1-6][ >]|<div class="box ([\w -]*)"[^>]*>', h[end:])
    if not nx or not nx.group(1) or 'prf' not in nx.group(1).split():
        return 'c'
    i, best, first = end + nx.start(), '', re.sub(r'<[^>]+>', '', re.search(r'<div class="label">(.*?)</div>', h[end + nx.start():], re.S).group(1)).strip()
    while True:
        m = re.match(r'\s*<div class="box prf[^>]*>', h[i:])
        if not m:
            break
        k = re.search(r'data-kind="(\w+)"', m.group(0))
        if k and k.group(1) == 'full':
            return 'f'
        best = k.group(1) if k else best; i = box_end(h, i + m.group(0).index('<div'))
    if best:
        return 's'
    return 'c' if re.match(r'Stated without proof|Source', first, re.I) else 'f' if first == 'Proof' or re.match(r'Proof \d+:', first) else 's'


def build(D, order, chapters):
    allm = [m for p in order['parts'] for m in p['modules']]; front = next(p['modules'] for p in order['parts'] if p['id'] == 'part-front')
    G = json.load(open(os.path.join(C, 'grad.json'), encoding='utf-8')); lv = {}
    for m in allm:
        lv[m] = 'r' if m in front else 'g' if m.startswith('g-') else 'f'
    R = []
    for r in G['routes']:
        ms = [m for m in allm if lv[m] == 'f'] if r['modules'] == 'foundations' else front if r['modules'] == 'part-front' else studycal.semester_modules() if r['modules'] == 'semesters' else r['modules']
        assert len(set(ms)) == len(ms) and all(m in allm for m in ms), (r['id'], [m for m in ms if m not in allm])
        R.append({'id': r['id'], 'n': r['name'], 'v': r['verb'], 'q': r['question'], 'pre': r['prerequisites'], 'w': r['weekly'], 'first': r['first'], 'm': ms})
    for i, (n, ms) in enumerate(studycal.routes(chapters['intro'], order)[1:]):
        R.append({'id': 'x-' + re.sub(r'\W+', '-', n.lower())[:28].strip('-'), 'n': n, 'm': ms})
    sx, rel, lab = {}, {}, dict((c['id'], c['l']) for c in D['ch'])
    for cid, h in chapters.items():
        ex = []
        for m in re.finditer(r'<div class="box (thm|def|ex|exer)\b[^"]*"[^>]*\bid="([^"]+)"[^>]*>', h):
            e = box_end(h, m.start()); body = h[m.start():e]
            tail = h[e:e + 6000] if m.group(1) == 'thm' else ''
            tail = tail[:re.search(r'<div class="box (?:thm|def|ex|exer)|<h[34]|$', tail).start()]
            tags = [t for t, p in TECH if re.search(p, body + tail)]
            row = [status(h, e) if m.group(1) == 'thm' else '', 0, '|'.join(tags[:5])]
            if m.group(1) == 'exer':
                u = inventory.units_of_block(body, cid, 0); row[1] = round(sessions.unit_minutes(u[0])) if u else 0
                l = re.sub(r'\s+', ' ', re.sub(r'<span class="stars".*?</span>|<[^>]+>|[\u27e6\u27e7]', '', re.search(r'<div class="label">(.*?)</div>', body, re.S).group(1))).strip()
                sec = [x for x in re.finditer(r'<h3 id="([^"]+)"', h[:m.start()])]; ex.append((m.group(2), l, sec[-1].group(1) if sec else '', set(tags)))
            if any(row):
                sx[m.group(2)] = row
        for k, (i, l, s, tg) in enumerate(ex):                              # the nearest other exercise: same techniques first, then the same section
            best = max((x for x in ex if x[0] != i), key=lambda x: (2 * len(tg & x[3]) + (x[2] == s) * 2, -abs([y[0] for y in ex].index(x[0]) - k)), default=None)
            if best:
                rel[i] = [best[0], best[1]]
        for m in re.finditer(r'<div class="box thm\b[^>]*\bid="([^"]+)"', h):      # a flagged proof step leads to an exercise of the module that needs the statement
            q = next((x for x in ex if '#%s"' % m.group(1) in h[h.index('id="%s"' % x[0]):h.index('id="%s"' % x[0]) + 9000]), None) or (ex[-1] if ex else None)
            if q:
                rel[m.group(1)] = [q[0], q[1]]
    w = lambda f, x: open(os.path.join(ROOT, f), 'w', encoding='utf-8', newline='\n').write(json.dumps(x, ensure_ascii=False, separators=(',', ':')))
    w('sx.json', sx); w('rel.json', rel)
    D['gr'] = {'routes': R, 'need': studycal.needs(chapters, allm), 'lv': lv, 'tq': [t for t, _ in TECH]}
