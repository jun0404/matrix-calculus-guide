#!/usr/bin/env python3
"""Timed study sessions for the modules that are written as sections (not as session lessons).

Called by tools/course.py after the chapters are written.  python3 tools/sessions.py  prints the plan of every module.

Every section and every exercise of a module gets exactly one place in a session of 60 to 75 minutes:
  1. A practice problem goes to the latest section of its module that it needs. The section is read off the references of its
     statement and solution, and where there are none, off the words and symbols it shares with the sections.
  2. Inside a section the order is theory, drills, then problems with one, two and three stars, a problem after those it builds on.
     Cumulative problems come after all sections.
  3. The list is cut into sessions by dynamic programming. Each session has 5 minutes of recall and 5 of correction.
The minutes come from the rules of tools/workload.py. They are editorial estimates, not measurements of students.
A placement that a person has decided is in course/plan-fixes.json ({"<exercise id>": "<section id>"}).
"""
import collections, json, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chsrc import ROOT, CH, to_text, to_tokens
import inventory

C = os.path.join(ROOT, 'course')
BYSEC = ('g-cum', 'g-sem')
LO, HI, FIXED = 60, 75, 10                                     # a session, and its recall and correction
TAIL = re.compile(r'-(practice|cumulative|books|moved)$')
STOP = set('the a an of and or to in is are for with that this it as by on at be from show solution hint let if then so we you its which where why what how does do not one two all any each'.split())


def words(t):
    t = re.sub(r'\\(?:begin|end|tfrac|frac|left|right|big|Big|quad|qquad|text|mathrm|operatorname)\b', ' ', re.sub(r'<[^>]+>', ' ', t))
    return [w for w in re.findall(r'\\[a-zA-Z]+|[A-Za-z]{3,}', t) if w.lower() not in STOP]


def exer_minutes(u):
    sm = inventory.measure(u['solution'])
    if (u.get('label') or '').startswith('Drill'):
        return min(5.0, 2.0 + sm['words'] / 60.0)
    st = re.search(r'About (\d+) minutes', inventory.plain(u['statement']))
    if st:
        return float(st.group(1))
    if u.get('stars'):
        sub = len(set(re.findall(r'\(([a-h])\)', inventory.plain(u['statement']))))
        return min(60.0, {1: 10, 2: 20, 3: 35}[u['stars']] + 4 * max(0, sub - 1))
    return min(40.0, 8.0 + sm['words'] / 25.0)


def unit_minutes(u):
    m = inventory.measure(u['raw'])
    if u['type'] == 'exer':
        return exer_minutes(u)
    if u['type'] == 'qc':
        return 2.0
    if u['type'] in ('ex', 'prf'):
        return max(3.0, 2 * inventory.read_min(m))
    if 'box note ask' in u['raw'][:60]:
        return 3.0
    if 'box unit paper' in u['raw'][:60]:                      # a paper view: compare the statement with the original
        return 20.0
    if 'box note prove' in u['raw'][:60]:                      # the task at the end of a research module
        return 15.0
    t = inventory.read_min(m)
    return t + 3.0 * len(re.findall(r'<strong>(?:A question to answer first|A second question|Predict)\.', u['raw']))


def atoms(cid, obj, fixes):
    """The ordered list of pieces of a module: (kind, section index, minutes, unit)."""
    secs, probs = [], []
    for b in obj['blocks']:
        i = b.get('i')
        us = [u for u in inventory.units_of_block(to_text(b['c']), cid, i) if 'studyplan' not in u['raw'][:200]]
        if i is None:
            continue
        if TAIL.search(i):
            for u in us:
                if u['type'] == 'exer':
                    probs.append((i, u))
                elif u['type'] in ('ex', 'thm', 'def', 'prf') and not i.endswith('-moved'):
                    probs.append((i, u))
            continue
        secs.append({'i': i, 't': b['t'], 'theory': [u for u in us if u['type'] != 'exer'], 'ex': [u for u in us if u['type'] == 'exer'], 'probs': []})
    if not secs:                                               # a pure practice module
        secs = [{'i': None, 't': obj.get('t', ''), 'theory': [], 'ex': [], 'probs': []}]
    where = {}
    for k, s in enumerate(secs):
        if s['i']:
            where[s['i']] = k
        for u in s['theory'] + s['ex']:
            for x in u['ids']:
                where[x] = k
    df = collections.Counter(); vec = []
    for s in secs:
        c = collections.Counter(w for u in s['theory'] + s['ex'] for w in words(u['raw'] + ' ' + (u.get('title') or '') * 3)); vec.append(c); df.update(c.keys())
    idf = {w: math.log((1 + len(secs)) / (0.5 + df[w])) for w in df}
    norm = [math.sqrt(sum((1 + math.log(v)) ** 2 * idf[w] ** 2 for w, v in c.items())) or 1 for c in vec]
    placed = {}
    for tail, u in probs:
        pid = u.get('el_id') or (u['ids'] or [None])[0]
        rs = [r for r in re.findall(r'href="#([\w-]+)"', u['raw'])]
        hit = [where[r] for r in rs if r in where]
        chain = [placed[r] for r in rs if r in placed]
        c = collections.Counter(words(u['raw'] + ' ' + (u.get('title') or '') * 3))
        sim = [sum((1 + math.log(v)) * (1 + math.log(vec[k][w])) * idf[w] ** 2 for w, v in c.items() if w in vec[k]) / norm[k] for k in range(len(secs))]
        best = max(range(len(secs)), key=lambda k: sim[k])
        if pid in fixes and fixes[pid] in where:
            k = where[fixes[pid]]
        elif tail.endswith('-cumulative'):
            k = len(secs) - 1
        elif hit:
            k = max(hit)
        else:
            k = max([best] + chain)
        k = max([k] + chain)
        for x in u['ids'] + [pid]:
            placed[x] = k
        secs[k]['probs'].append((tail, u, rs, 'given' if pid in fixes else ('cumulative' if tail.endswith('-cumulative') else ('reference' if hit else 'words'))))
    out = []
    for k, s in enumerate(secs):
        group = []
        for u in s['theory']:                                  # a statement stays with its proof
            if u['type'] == 'prf' and group and group[-1][0]['type'] in ('thm', 'prf'):
                group[-1].append(u)
            else:
                group.append([u])
        for g in group:
            out.append(('read', k, sum(unit_minutes(u) for u in g), g))
        for u in s['ex']:
            out.append(('drill' if (u.get('label') or '').startswith('Drill') else 'problem', k, exer_minutes(u), [u]))
        rest = sorted(s['probs'], key=lambda p: (p[0].endswith('-cumulative'), p[1].get('stars') or 0))
        done = []
        while rest:                                            # a problem comes after the problems of the same section that it cites
            ids = {x for p in rest for x in p[1]['ids']}
            j = next((j for j, p in enumerate(rest) if not any(r in ids and r not in p[1]['ids'] for r in p[2])), 0)
            done.append(rest.pop(j))
        for tail, u, rs, how in done:
            out.append(('problem' if u['type'] == 'exer' else 'read2', k, unit_minutes(u), [u]))
    return secs, out


def cut(a):
    """Cut the list into sessions. Returns the list of (start, end)."""
    n = len(a); m = [x[2] for x in a]; S = [0.0]
    for x in m:
        S.append(S[-1] + x)
    def cost(i, j):
        t = S[j] - S[i] + FIXED
        c = 0.002 * (t - 67) ** 2
        if t < LO: c += 3 + 0.6 * (LO - t)
        if t > HI: c += 3 + 1.0 * (t - HI)
        if j < n:                                              # where the cut falls
            x, y = a[j - 1], a[j]
            if x[1] == y[1]:
                c += {('read', 'read'): 0.9, ('drill', 'drill'): 0.7, ('read', 'drill'): 0.5}.get((x[0], y[0]), 0.15)
        return c
    best = [0.0] + [1e18] * n; prev = [0] * (n + 1)
    for j in range(1, n + 1):
        for i in range(j - 1, -1, -1):
            if S[j] - S[i] > 140 and i < j - 1:
                break
            c = best[i] + cost(i, j)
            if c < best[j] - 1e-12:
                best[j] = c; prev[j] = i
    out, j = [], n
    while j > 0:
        out.append((prev[j], j)); j = prev[j]
    return out[::-1]


def spans(a):
    return [(i, j, sum(x[2] for x in a[i:j]) + FIXED) for i, j in cut(a)]


def badness(sp):
    return sum(max(0, LO - t) + max(0, t - HI) + (4 if not LO <= t <= HI else 0) for _, _, t in sp)


def improve(a):
    """A problem may be postponed inside its module (it is then spaced practice), never moved forward, and never past a problem that cites it."""
    sp = spans(a); b = badness(sp)
    for _ in range(6):
        if b < 1e-9:
            break
        found = None
        for p in range(len(a) - 1):
            if a[p][0] != 'problem' or (a[p][3][0].get('label') or '').startswith('Drill'):
                continue
            ids = set(a[p][3][0]['ids'])
            for q in range(p + 1, min(len(a), p + 26)):
                if any(('#' + i + '"') in u['raw'] for i in ids for u in a[q][3]):
                    break
                if q + 1 < len(a) and a[q + 1][0] == 'read' and a[q][0] == 'read' and a[q][1] == a[q + 1][1]:
                    continue                                   # not into the middle of a text
                if q + 1 < len(a) and a[q + 1][0] == 'drill':
                    continue
                c = a[:p] + a[p + 1:q + 1] + [a[p]] + a[q + 1:]
                sq = spans(c); bq = badness(sq) + 0.02 * (q - p)
                if bq < b - 0.5 and (found is None or bq < found[0]):
                    found = (bq, c, sq)
        if not found:
            break
        a, sp = found[1], found[2]; b = badness(sp)
    return a, sp


def plan(cid, obj, fixes=None):
    secs, a = atoms(cid, obj, fixes or {})
    if not a:
        return None
    if cid == 'g-exam':                                        # one half of a paper: 90 minutes of writing and 30 of marking
        return secs, [{'items': [(x[0], x[1], 55.0, x[3]) for x in a[i:i + 2]], 'minutes': 120} for i in range(0, len(a), 2)]
    if cid in BYSEC:                                           # sets and seminars: a session never mixes two of them
        out = []
        for k in range(len(secs)):
            b, sp = improve([x for x in a if x[1] == k]); out += [{'items': b[i:j], 'minutes': round(t)} for i, j, t in sp]
        return secs, out
    a, sp = improve(a)
    return secs, [{'items': a[i:j], 'minutes': round(t)} for i, j, t in sp]


# ---- questions before the sections ----

def load_questions():
    """course/questions/*.txt:  "# chapter id" starts a chapter, "=== section id" a question, ":a" its answer."""
    out, d = {}, os.path.join(C, 'questions')
    for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
        cid = None
        for part in re.split(r'(?m)^(?=# |=== )', open(os.path.join(d, f), encoding='utf-8').read()):
            if part.startswith('# '):
                cid = part[2:].split('\n')[0].strip()
            elif part.startswith('=== '):
                head, body = part[4:].split('\n', 1)
                body = re.sub(r'(?m)^:c .*$', '', body)                    # numerical checks, run by tools/numcheck/questions.py
                q, a = re.split(r'(?m)^:a[ \n]', body, maxsplit=1)
                assert (cid, head.strip()) not in out, (f, head)
                out[(cid, head.strip())] = (q.strip(), a.strip())
    return out


def add_questions(cid, blocks, Q, compile_body):
    """The question stands directly under the heading of its section."""
    used = []
    for b in blocks:
        key = (cid, b.get('i'))
        if key in Q:
            q, a = Q[key]
            box = '<div class="box note ask"><div class="label">A question to answer first</div>\n%s\n<details class="ans"><summary>Answer</summary><div>%s</div></details>\n</div>\n' % (compile_body(cid, q), compile_body(cid, a))
            t = to_text(b['c']); m = re.match(r'\s*<h3\b[^>]*>.*?</h3>\s*', t, re.S)
            assert m, key
            b['c'] = to_tokens(t[:m.end()] + box + t[m.end():]); used.append((key, box))
    return used


# ---- the plan on the page ----

def link(u, sec):
    i = u.get('el_id') or (u['ids'] or [None])[0]
    lab = (u.get('label') or '').strip() or (u.get('title') or 'the text').strip()
    return '<a class="ref" href="#%s">%s</a>' % (i or sec, lab)


def numbered(u):
    return re.match(r'(Theorem|Proposition|Lemma|Corollary|Definition|Example|Axiom)\s+\S+', u.get('label') or '')


def join(xs):
    return xs[0] if len(xs) == 1 else ', '.join(xs[:-1]) + ' and ' + xs[-1]


def describe(secs, items):
    """What one session contains: (reading, drills, problems, last item) as text with links."""
    read, k = [], 0
    for k in sorted({x[1] for x in items if x[0] == 'read'}):
        mine = [u for x in items if x[0] == 'read' and x[1] == k for u in x[3]]
        every = secs[k]['theory']; t = '<a class="ref" href="#%s">%s</a>' % (secs[k]['i'], secs[k]['t'])
        first, last = mine[0]['raw'] == every[0]['raw'], mine[-1]['raw'] == every[-1]['raw']
        nl = next((u for u in reversed(mine) if numbered(u)), None); nf = next((u for u in mine if numbered(u)), None)
        if first and last or not (nl if first else nf):
            read.append(t if first else 'the rest of ' + t)
        elif first:
            read.append('%s up to %s' % (t, link(nl, secs[k]['i'])))
        else:
            read.append('%s from %s on' % (t, link(nf, secs[k]['i'])) + ('' if last or not nl or nl is nf else ' to ' + link(nl, secs[k]['i'])))
    dr = [(x[3][0], x[1]) for x in items if x[0] == 'drill' or (x[3][0].get('label') or '').startswith('Exercise ')]; runs = []
    for u, k in dr:
        m = re.match(r'((?:Drill|Exercise)\s+[\w.]*?)(\d+)$', u['label'])
        if m and runs and runs[-1][0] == m.group(1) and runs[-1][2] + 1 == int(m.group(2)):
            runs[-1][2] = int(m.group(2)); runs[-1][4] = u
        else:
            runs.append([m.group(1) if m else u['label'], int(m.group(2)) if m else 0, int(m.group(2)) if m else 0, u, u, k])
    drills = []
    for _, _, _, a, b, k in runs:
        x, y = link(a, secs[k]['i']), link(b, secs[k]['i'])
        drills.append(x if a is b else '%s to %s' % (x.replace('>Drill ', '>Drills ').replace('>Exercise ', '>Exercises '), re.sub('>(?:Drill|Exercise) ', '>', y)))
    items_ = [(x[3][0], secs[x[1]]['i']) for x in items if x[0] in ('problem', 'read2') and not (x[3][0].get('label') or '').startswith('Exercise ')]
    probs = [link(u, i) for u, i in items_ if not re.match(r'Problem ', u.get('label') or '')]
    ps = [link(u, i) for u, i in items_ if re.match(r'Problem ', u.get('label') or '')]
    if ps:
        probs.append(ps[0] if len(ps) == 1 else 'Problems ' + join([x.replace('>Problem ', '>') for x in ps]))
    return read, drills, probs


class Recall:
    """Which statement a session asks for from memory: the newest one that was not asked yet, then the one asked longest ago."""
    def __init__(self):
        self.pool, self.asked = [], {}

    def read(self, items):
        self.pool += [u for x in items if x[0] == 'read' for u in x[3] if u.get('el_id') and re.match('Theorem|Prop|Coro|Lem|Def', u.get('label') or '')]

    def ask(self, n):
        if not self.pool:
            return None
        rank = lambda k: (self.asked.get(self.pool[k]['el_id'], -1), 0 if self.pool[k]['label'].startswith('Theorem') else 1 if not self.pool[k]['label'].startswith('Def') else 2, -k)
        k = min(range(len(self.pool)), key=rank)
        self.asked[self.pool[k]['el_id']] = n
        return self.pool[k]


def apply(cid, obj, fixes):
    """Write the plan into the module. Returns the data for the calendars."""
    r = plan(cid, obj, fixes)
    if not r:
        return None
    secs, ses = r; rows, data, rec = [], [], Recall()
    core = 0.0
    for n, s in enumerate(ses, 1):
        read, drills, probs = describe(secs, s['items'])
        txt = []
        old = rec.ask(n)
        if old:
            txt.append('Recall %s%s from memory.' % (link(old, None), ' (%s)' % old['title'] if old.get('title') else ''))
        if read:
            txt.append('Read ' + join(read) + '.')
        if drills:
            txt.append('Practice: ' + join(drills) + '.')
        if probs:
            txt.append(('Then ' if drills else 'Solve ') + join(probs) + '.')
        rows.append('<li><strong>Session %d, %d minutes.</strong> %s</li>' % (n, s['minutes'], ' '.join(txt)))
        rec.read(s['items'])
        easy = lambda x: x[0] in ('read', 'drill') or (x[3][0].get('stars') or 1) < 3
        c = sum(x[2] for x in s['items'] if easy(x)); c = round(c + FIXED) if c >= 3 else 0      # the core leaves out the three-star problems
        core += c
        act = [round(sum(x[2] for x in s['items'] if x[0] in k)) for k in (('read', 'read2'), ('drill',), ('problem',))]
        data.append({'min': s['minutes'], 'core': c, 'act': act, 'hard': [link(x[3][0], secs[x[1]]['i']) for x in s['items'] if not easy(x)], 'do': [u.get('el_id') or (u['ids'] or [''])[0] for x in s['items'] if x[0] in ('drill', 'problem', 'read2') for u in x[3]],
                     'read': sorted({secs[x[1]]['i'] for x in s['items'] if x[0] == 'read'}, key=[q['i'] for q in secs].index), 'text': ' '.join(txt)})
    tot = sum(s['minutes'] for s in ses)
    box = ('<div class="box note studyplan" id="%s-plan"><div class="label">Study plan: %d session%s, about %s</div>\n'
           '<p>%s The times are estimates.</p>\n'
           '<details class="ans"><summary>Show the sessions</summary><div><ul class="plan">\n%s\n</ul></div></details>\n</div>\n') % (
        cid, len(ses), '' if len(ses) == 1 else 's', hours(tot), 'A paper takes 180 minutes, and its marking 60. Write it in one sitting if you can. Each session here is one half of a paper with its marking.' if cid == 'g-exam' else
        'Each session takes about an hour, with 5 minutes of recall at the start and 5 minutes to correct your work at the end. A practice problem has its place right after the last section it needs.', '\n'.join(rows))
    head = next((b for b in obj['blocks'] if 'i' not in b), None)
    if head is None:
        return None
    head['c'] = to_tokens(to_text(head['c']).rstrip() + '\n' + box)
    # under each section: the problems that use it
    by = {}
    for k, s in enumerate(secs):
        ps = [p for p in s['probs'] if p[1]['type'] == 'exer' and not p[0].endswith('-cumulative')]
        if ps:
            ps.sort(key=lambda p: p[1].get('stars') or 0)
            by[s['i']] = '<p class="uses">Problems that use this section: %s.</p>\n' % join([link(p[1], s['i']) + ' (%s)' % re.sub(r'<[^>]+>', '', p[1].get('title') or '') if p[1].get('title') else link(p[1], s['i']) for p in ps])
    for b in obj['blocks']:
        if by.get(b.get('i')):
            b['c'] = to_tokens(to_text(b['c']).rstrip() + '\n' + by[b['i']])
    return {'minutes': tot, 'core': round(core), 'sessions': data}


def lesson_plan(cid, obj):
    """The modules that are written as sessions already: their times for the calendars."""
    from workload import session_minutes
    data = []
    for b in obj['blocks']:
        if 'i' not in b or b['t'].startswith(('Diagnostic', 'Orientation')):
            continue
        t = to_text(b['c']); m = session_minutes(t, cid, b['i'])
        ex = [u for u in inventory.units_of_block(t, cid, b['i']) if u['type'] == 'exer']
        dr = [u for u in ex if (u.get('label') or '').startswith('Drill')]; pr = [u for u in ex if u not in dr]
        act = [round(m['reading'] + m['derivation'] + m['retrieval'] + m['predict']), round(m['drills']), round(m['problems'])]
        _, d, p = describe([{'i': b['i'], 't': b['t']}], [('drill', 0, 0, [u]) for u in dr] + [('problem', 0, 0, [u]) for u in pr])
        txt = 'Work through <a class="ref" href="#%s">%s</a>.' % (b['i'], re.sub(r'^(Session \d+|Extra session)\. ', '', b['t'])) + (' Practice: %s.' % join(d) if d else '') + (' %s %s.' % ('Then' if d else 'Solve', join(p)) if p else '')
        tot = round(m['total'])
        data.append({'min': tot, 'core': tot, 'act': act, 'hard': [], 'read': [b['i']], 'title': b['t'], 'text': txt, 'do': [u.get('el_id') or (u['ids'] or [''])[0] for u in ex]})
    return {'minutes': sum(x['min'] for x in data), 'core': sum(x['core'] for x in data), 'sessions': data, 'lesson': True}


def hours(m):
    h = round(m / 30) / 2
    return '%d minutes' % m if m < 100 else ('%d hours' % h if h == int(h) else '%s hours' % h)


if __name__ == '__main__':
    p = os.path.join(C, 'plan-fixes.json')
    fixes = json.load(open(p, encoding='utf-8')) if os.path.exists(p) else {}
    D = json.loads(re.search(r'<script id="guide-data" type="application/json">(.*?)</script>', open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read(), re.S).group(1))
    bad = tot = 0; verbose = sys.argv[1:]
    for c in D['ch']:
        if c['k'] not in ('m',) and c['id'] not in ('appE', 'next') or os.path.exists(os.path.join(C, 'lessons', c['id'] + '.src.html')):
            continue
        r = plan(c['id'], json.load(open(os.path.join(CH, c['id'] + '.json'), encoding='utf-8')), fixes)
        if not r:
            print(c['id'], 'nothing to schedule'); continue
        secs, ses = r; ok = [LO <= s['minutes'] <= HI for s in ses]; bad += ok.count(False); tot += len(ok)
        how = collections.Counter(p[3] for s in secs for p in s['probs'])
        print(c['l'], c['id'], [s['minutes'] for s in ses], dict(how))
        if c['id'] in verbose:
            for s in secs:
                print('   ', s['i'], s['t'][:60], [(p[1]['label'], p[1]['title'][:40], p[3]) for p in s['probs']])
    print('sessions %d, out of range %d' % (tot, bad))
