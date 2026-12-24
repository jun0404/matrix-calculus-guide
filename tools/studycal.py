#!/usr/bin/env python3
"""Study calendars: Appendix G, the file cal.json behind its planner, and the times named in the introduction.

Input: course/plans.json (sessions with minutes, written by tools/sessions.py), the routes in the table of the introduction and
the finished chapters. The rule that fills the weeks is written twice, here for the tables and in tools/cal.js for the planner on
the page. tools/numcheck/calendar.py runs both and compares them.

    python3 tools/studycal.py            prints the totals of every route
"""
import collections, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chsrc import ROOT, CH, to_text

C = os.path.join(ROOT, 'course')
REV, GAPS, SLACK = 2.5, (1, 3, 7, 30), 15                      # minutes per review, days after the session, how much a week may take over from an earlier one
RATES = {3: (180, [1, 5, 5]), 5: (300, [0, 1, 3, 5, 6, 6]), 10: (600, [0, 0, 1, 2, 2, 3, 4, 4, 5, 6, 6])}   # hours a week: minutes, study days (0 is Monday)
MOST = {3: 2, 5: 5, 10: 9}
DAY = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def fill(minutes, hours, core=False):
    """Weeks of a calendar. minutes: the session lengths in order. Returns [(items, reviews, used)], items are (index, day)."""
    B, days = RATES[hours]; days = days if core else days[:MOST[hours]]
    due, weeks, k, carry, n = collections.Counter(), [], 0, 0.0, len(minutes)
    while k < n:
        w = len(weeks); used = due[w] * REV; items = []; lim = B + min(SLACK, carry)
        for day in days:
            if k >= n:
                break
            d = 7 * w + day; own = sum(REV for g in GAPS if (d + g) // 7 == w)
            if used + minutes[k] + own > lim:
                break
            used += minutes[k] + own; items.append((k, day)); k += 1
            for g in GAPS:
                due[(d + g) // 7] += 1
        assert items, (hours, w, k, minutes[k])
        carry = min(60.0, max(0.0, carry + B - used))
        weeks.append((items, due[w] * REV, used))
    return weeks


def owners(chapters):
    own = {}
    for cid, h in chapters.items():
        for i in re.findall(r'\bid="([^"]+)"', h):
            own.setdefault(i, cid)
    return own


def needs(chapters, seq):
    """For each module the earlier modules that its text uses most, by the number of links."""
    own, pos, out = owners(chapters), dict((m, i) for i, m in enumerate(seq)), {}
    for m in seq:
        h = re.sub(r'<div class="box note studyplan".*?</details>\s*</div>', '', chapters[m], flags=re.S)
        h = re.sub(r'<details class="moved".*?</details>', '', h, flags=re.S)
        c = collections.Counter(own.get(a, a if a in pos else None) for a in re.findall(r'href="#([^"]+)"', h))
        best = [(n, x) for x, n in c.items() if x in pos and pos[x] < pos[m] and n >= 2]
        out[m] = sorted([x for n, x in sorted(best, key=lambda t: (-t[0], pos[t[1]]))[:5]], key=pos.get)
    return out


def routes(intro, order):
    rows = re.findall(r'<tr><td>(.*?)</td><td>(.*?)</td></tr>', intro[intro.index('id="paths"'):], re.S)
    out = [('The whole course, in order', [m for p in order['parts'] for m in p['modules']])]
    for name, cells in rows:
        ms = re.findall(r'href="#([\w-]+)"', cells)
        out.append((re.sub(r', \{\{.*', '', re.sub(r'<[^>]+>', '', name)), ms))
    return out


def seq_of(plans, mods, core=False):
    """The sessions of a list of modules: (module, number, session, minutes)."""
    return [(m, i, s, s['core'] if core else s['min']) for m in mods for i, s in enumerate(plans[m]['sessions'], 1) if not core or s['core']]


def hrs(m):
    return '%d' % round(m / 60.0)


def act(s, core=False):
    a, d, p = s['act']; r = s['min'] - a - d - p
    parts = ['%d minutes of reading, examples and proofs' % a] * (a > 0) + ['%d of drills' % d] * (d > 0) + ['%d of problems' % p] * (p > 0) + ['%d of recall and correction' % r] * (r > 0)
    return ', '.join(parts)


def reach(Q, hours, weeks, A):
    """How far a route gets in the first weeks, in words."""
    k = sum(len(w[0]) for w in fill([q[3] for q in Q], hours)[:weeks]); mods = []
    for m, i, _, _ in Q[:k]:
        if m not in mods:
            mods.append(m)
    total = lambda m: sum(q[0] == m for q in Q); i = Q[k - 1][1]
    full = mods if i == total(mods[-1]) else mods[:-1]
    return '%d sessions: %s' % (k, ' and '.join(['Module %s' % A(m) for m in full] + ([] if full == mods else ['the first %d of %d sessions of Module %s' % (i, total(mods[-1]), A(mods[-1]))])))


def last_task(s):
    """Where to stop: the last exercise, or the last text."""
    t = re.findall(r'<a class="ref" href="#[^"]+">[^<]+</a>', s['text'])
    x = t[-1] if t else ''
    k = s['text'].rfind('Problems ')
    if x and k >= 0 and s['text'].find(x) > k:
        x = re.sub(r'">([\w.]+)</a>', r'">Problem \1</a>', x)
    d = re.search(r'Drills <a.*? to <a[^>]+>([^<]+)</a>', s['text'])
    if x and d and d.group(1) in x and 'Problem' not in x and 'Drill' not in x:
        x = re.sub(r'">([\w.]+)</a>', r'">Drill \1</a>', x)
    return x


def week_html(name, w, items, rev, used, B, Q, lab, need, nxt):
    out = ['<h4>%s</h4>' % name, '<ul class="plan">']
    for k, day in items:
        m, i, s, mn = Q[k]
        nd = ', '.join('<a class="ref" href="#%s">%s</a>' % (x, lab[x]) for x in need[m]) or 'nothing before it'
        n2 = Q[k + 1] if k + 1 < len(Q) else None
        out.append('<li><strong>%s. <a class="ref" href="#%s">%s</a>, session %d, %d minutes.</strong> %s <span class="calact">%s. Uses %s. Stop after %s.%s</span></li>' % (
            DAY[day], m, lab[m], i, mn, s['text'], act(s), nd, last_task(s), ' Next: %s, session %d.' % (lab[n2[0]], n2[1]) if n2 else ''))
    used = int(used + 0.5); left = B - used
    out.append('<li><strong>Reviews.</strong> %d minutes in this week: for each session the Memorize list and one exercise again after 1, 3, 7 and 30 days.</li>' % round(rev))
    out.append('</ul>\n<p>Planned: %d of %d minutes. %s</p>' % (used, B, 'Free: %d minutes. Use them for an exercise that did not work.' % left if left > 0 else 'The week is full.' if left == 0 else 'The %d minutes above the budget come from a week that ended early.' % -left))
    return '\n'.join(out)


def semester_data():
    return json.load(open(os.path.join(C, 'semesters.json'), encoding='utf-8'))


def sessions_of(x):
    """'gen:1-4' as [('gen', 1), ...]."""
    m, r = x.split(':'); a, b = (r.split('-') * 2)[:2]
    return [(m, i) for i in range(int(a), int(b) + 1)]


def semester_modules():
    """The modules of the two plans in the order of their first use. Sets, examinations and seminars stand at the end."""
    out = ['g-place']
    for sem in semester_data()['semesters']:
        for w in sem['weeks']:
            out += [m for x in w['req'] for m, _ in sessions_of(x) if m not in out]
    last = ['g-cum', 'g-exam', 'g-sem']
    return [m for m in dict.fromkeys(out) if m not in last] + last


def semesters(plans, lab, chapters):
    """The two linked semester plans: one section each, and one with slower versions. Every week is checked."""
    S = semester_data(); PM = S['proof_minutes']; A = lambda m: '<a class="ref" href="#%s">%s</a>' % (m, lab[m]); own = owners(chapters); names = {}
    for h in chapters.values():
        for i, l in re.findall(r'<div class="box thm\b[^"]*"[^>]*\bid="([^"]+)"[^>]*><div class="label">(.*?)</div>', h, re.S):
            n = re.match(r'\s*([A-Z][a-z]+ [\w.]+)', re.sub(r'<[^>]+>', '', l)); b = re.search(r'<span class="bname">\((.*?)\)</span>', l, re.S)
            if n:
                names[i] = (n.group(1), b.group(1) if b else '')
    T = lambda i: '<a class="ref" href="#%s">%s</a>%s' % (i, names[i][0], ' (%s)' % names[i][1] if names[i][1] else '')
    ses = lambda m, i: plans[m]['sessions'][i - 1]
    row = lambda m, i: '<li><strong>%s, session %d, %d minutes.</strong> %s</li>' % (A(m), i, ses(m, i)['min'], ses(m, i)['text'])
    h1 = lambda m: '%.1f' % (m / 60.0)
    seen, readsecs, out, slow, stat = set(), set(), [], [], {}
    for sem in S['semesters']:
        o, items, ov = [], [], []
        for w, wk in enumerate(sem['weeks'], 1):
            q = [y for x in wk['req'] for y in sessions_of(x)]; e = [(y, t) for x, t in wk['el'] for y in [sessions_of(x)]]
            for m, i in q:
                assert (m, i) not in seen and (i == 1 or (m, i - 1) in seen or m in ('conc', 'rmat', 'dopt', 'sgd', 'nsm', 'mp-modes', 'mp-lln', 'mp-cond', 'mp-change', 'kern', 'sp-proc', 'dl-ntk', 'sc-integral', 'sp-anal', 'st-asym', 'gen')), ('semester plan', sem['id'], w, m, i)
                seen.add((m, i)); readsecs |= set(ses(m, i)['read'])
            head = chapters[own[wk['thm']]]; sec = re.findall(r'<h3 id="([^"]+)"', head[:head.index('id="%s"' % wk['thm'])])[-1]
            assert sec in readsecs, ('the theorem of the week is not read yet', sem['id'], w, wk['thm'], sec)
            mn = sum(ses(m, i)['min'] for m, i in q); rev = 10 * len(q); tot = mn + PM + rev; el = sum(ses(m, i)['min'] for y, _ in e for m, i in y)
            assert 350 <= tot <= 500, ('week outside of 6 to 8 hours', sem['id'], w, tot)
            stat[(sem['id'], w)] = tot
            items += [(w, ses(m, i)['min'], m, i) for m, i in q] + [(w, PM, None, 0)]
            o.append('<h4 id="appG-%s-w%d">Week %d. %s</h4>\n<ul class="plan">' % (sem['id'], w, w, wk['t']))
            o.append('<li><strong>Theorem of the week:</strong> %s.</li>' % T(wk['thm']))
            o.append('<li><strong>Proof assignment, %d minutes, from a blank page:</strong> %s Start at %s.</li>' % (PM, wk['proof'][1], '<a class="ref" href="#%s">%s</a>' % (wk['proof'][0], names[wk['proof'][0]][0])))
            o += [row(m, i) for m, i in q]
            for y, t in e:
                o.append('<li><strong>Elective.</strong> %s: %s, %d minutes.%s</li>' % (t, ' and '.join(filter(None, [A(y[0][0]) + ', session%s %s' % ('' if len(y) == 1 else 's', '%d' % y[0][1] if len(y) == 1 else '%d to %d' % (y[0][1], y[-1][1]))])), sum(ses(m, i)['min'] for m, i in y), ' Reading the papers themselves takes longer.' if y[0][0] == 'g-sem' else ''))
            o.append('</ul>\n<p>Required: about %s hours (%d minutes of sessions, %d for the proof, %d of reviews).%s</p>' % (h1(tot), mn, PM, rev, ' With all electives: %s hours.' % h1(tot + el) if el else ''))
            ov.append('<tr><td><a class="ref" href="#appG-%s-w%d">%d</a></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (sem['id'], w, w, wk['t'], T(wk['thm']), ', '.join(dict.fromkeys(A(m) for m, _ in q)), h1(tot)))
        for x in sem['after']:
            q = [y for z in x['req'] for y in sessions_of(z)]
            for m, i in q:
                assert (m, i) not in seen; seen.add((m, i))
            o.append('<h4>%s</h4>\n<p>%s</p>\n<ul class="plan">%s</ul>' % (x['t'], x['text'], ''.join(row(m, i) for m, i in q)))
        out.append('@@block i=appG-%s\n@@title %s\n<h3 id="appG-%s">%s</h3>\n<div class="tablewrap"><table>\n<tr><th>Week</th><th>Topic</th><th>Theorem of the week</th><th>Modules</th><th>Hours</th></tr>\n%s\n</table></div>\n%s' % (sem['id'], sem['title'], sem['id'], sem['title'], '\n'.join(ov), '\n'.join(o)))
        for hrs_ in (3, 5, 10):
            W = fill([x[1] for x in items], hrs_); at = {}
            for k, x in enumerate(W, 1):
                for j, _ in x[0]:
                    at.setdefault(items[j][0], [k, k])[1] = k
            slow.append((sem, hrs_, len(W), at))
    tab = ['@@block i=appG-slow\n@@title The two semesters at a slower pace\n<h3 id="appG-slow">The two semesters at a slower pace</h3>\n<p>The same required sessions, proof assignments and reviews, filled into weeks of 3, 5 or 10 hours by the rule above. The numbers say in which weeks of the slower calendar the work of one week of the plan falls. Examinations, capstone and electives come on top.</p>']
    for sem in S['semesters']:
        r3 = dict((h, (n, at)) for s_, h, n, at in slow if s_ is sem)
        f = lambda t: '%d' % t[0] if t[0] == t[1] else '%d to %d' % tuple(t)
        tab.append('<h4>%s</h4>\n<div class="tablewrap"><table>\n<tr><th>Week of the plan</th><th>At 3 hours: weeks 1 to %d</th><th>At 5 hours: weeks 1 to %d</th><th>At 10 hours: weeks 1 to %d</th></tr>\n%s\n</table></div>' % (
            sem['title'], r3[3][0], r3[5][0], r3[10][0], '\n'.join('<tr><td><a class="ref" href="#appG-%s-w%d">%d. %s</a></td>%s</tr>' % (sem['id'], w, w, wk['t'], ''.join('<td>%s</td>' % f(r3[h][1][w]) for h in (3, 5, 10))) for w, wk in enumerate(sem['weeks'], 1))))
    lo, hi = min(stat.values()), max(stat.values())
    intro = ('@@block i=appG-sem\n@@title Two semesters for the graduate core\n<h3 id="appG-sem">Two semesters for the graduate core</h3>\n'
             '<p>The <a class="ref" href="#appG-sem1">first semester</a> develops analysis, probability, inference and learning theory. The <a class="ref" href="#appG-sem2">second</a> uses these tools for high-dimensional statistics, optimization, networks and diffusion models. Each has 12 teaching weeks of %s to %s hours, and one week for an examination. Slower versions are <a class="ref" href="#appG-slow">below</a>.</p>\n'
             '<ul>\n<li><strong>Required</strong> are the sessions with a module and a number, and one proof assignment. The sessions are those of the study plans at the top of each module, with their problems.</li>\n<li><strong>Elective</strong> are the five <a class="ref" href="#g-sem">research seminars</a> and some repair lessons.</li>\n<li><strong>Before week 1:</strong> proofs in linear algebra, multivariable calculus, real analysis and elementary probability. The <a class="ref" href="#g-place">placement set</a> shows in two hours what is missing.</li>\n<li><strong>The hours are estimates.</strong> Each session counts 10 more minutes for its four reviews. Hard proofs may take twice as long.</li>\n</ul>' % (h1(lo), h1(hi)))
    return '\n'.join([intro] + out + tab)


def page(D, order, plans, chapters, load):
    """The chapter source of Appendix G, and the data for the planner."""
    lab = dict((c['id'], c['l'].replace('Module ', '')) for c in D['ch']); short = dict((c['id'], c['s']) for c in D['ch'])
    allm = [m for p in order['parts'] for m in p['modules']]
    need, R = needs(chapters, allm), routes(chapters['intro'], order)
    for n, ms in R:
        assert all(m in plans for m in ms), (n, [m for m in ms if m not in plans])
    A = lambda m: '<a class="ref" href="#%s">%s</a>' % (m, lab[m])
    wk = {}
    for n, ms in R:
        full, core = [q[3] for q in seq_of(plans, ms)], [q[3] for q in seq_of(plans, ms, True)]
        wk[n] = {'n': len(full), 'min': sum(full), 'core': sum(core), 'w': dict((h, len(fill(full, h))) for h in RATES), 'wc': dict((h, len(fill(core, h, True))) for h in RATES)}
    T = wk[R[0][0]]
    o = ['@@id appG', '@@src Generated from the study plans of the modules by tools/studycal.py. It is rebuilt with every change of the course.', '@@block']
    o.append('<p class="lead">This page turns the course, or one route through it, into a weekly plan for 3, 5 or 10 hours. For the graduate core there are two <a class="ref" href="#appG-sem">semester plans</a>. Every session has its own time and its own exercises, taken from the study plan at the top of each module.</p>')
    o.append('<div class="box note"><div class="label">What the numbers are</div>\n<p>The times are estimates from the length of the text, the number of formulas and the kind of each exercise. Nobody has measured them with students. If you need twice as long for the first three sessions, double all numbers of this page. That is normal and says nothing about your talent.</p>\n<p><strong>Complete</strong> means every exercise. <strong>Core</strong> leaves out the problems with three stars.</p></div>')
    o.append('<style>.calact{display:block;font-family:var(--font-sans);font-size:.8rem;color:var(--text-muted);margin-top:.15rem}.calbar{display:flex;flex-wrap:wrap;gap:.6rem;align-items:end;margin:.6rem 0}.calbar label{display:flex;flex-direction:column;font-family:var(--font-sans);font-size:.8rem;gap:.2rem;max-width:100%}.calbar select{font:inherit;font-size:.95rem;max-width:min(100%,24rem);padding:.35rem .4rem;border:1px solid var(--border);border-radius:6px;background:var(--surface);color:inherit}.calw{border-top:1px solid var(--border);padding-top:.5rem;margin-top:.8rem}.calw h4{margin:.2rem 0}</style>')
    o.append('@@block i=appG-how\n@@title How the weeks are filled\n<h3 id="appG-how">How the weeks are filled</h3>')
    o.append('<ul>\n<li><strong>Sessions stay whole.</strong> A session takes 60 to 75 minutes, with 5 minutes of recall at the start and 5 minutes of correction at the end. A few are longer or shorter. A session that no longer fits into the week moves to the next one.</li>\n'
             '<li><strong>Reviews are part of the budget.</strong> After each session you come back four times: after 1, 3, 7 and 30 days, for about two and a half minutes. Write the Memorize list from memory and redo one exercise. With four sessions a week these reviews take 40 minutes a week.</li>\n'
             '<li><strong>5 hours</strong> hold three or four sessions, on Monday, Tuesday, Thursday and Saturday. Four sessions of 65 minutes and 40 minutes of reviews fill the 300 minutes exactly.</li>\n'
             '<li><strong>3 hours</strong> hold two sessions, on Tuesday and Saturday. The other sessions of a module are carried forward.</li>\n'
             '<li><strong>10 hours</strong> hold about eight sessions, two on some days with a long break between them.</li>\n'
             '<li><strong>A week that ends early</strong> gives up to 15 minutes to a later week.</li>\n</ul>')
    o.append('@@block i=appG-make\n@@title Make your own calendar\n<h3 id="appG-make">Make your own calendar</h3>\n<p>Choose a route and your hours. The calendar lists the sessions with their exercises, the point where to stop, what comes next and the time that is left. Modules that you have marked as done can be left out.</p>')
    o.append('<div class="box note calapp" data-cal="1"><p>The planner needs JavaScript and the file cal.json. The tables below work without it.</p></div>')
    o.append(semesters(plans, lab, chapters))
    o.append('@@block i=appG-routes\n@@title The routes in hours and weeks\n<h3 id="appG-routes">The routes in hours and weeks</h3>')
    o.append('<p>The routes are those of <a class="ref" href="#paths">Suggested routes</a>. Weeks are counted with the rule above, for the complete modules and, in brackets, for the core.</p>\n<div class="tablewrap"><table>\n<tr><th>Route</th><th>Modules</th><th>Sessions</th><th>Hours</th><th>Weeks at 3 h</th><th>Weeks at 5 h</th><th>Weeks at 10 h</th></tr>')
    for n, ms in R:
        x = wk[n]; o.append('<tr><td>%s</td><td>%d</td><td>%d</td><td>%s (%s)</td>%s</tr>' % (n, len(ms), x['n'], hrs(x['min']), hrs(x['core']), ''.join('<td>%d (%d)</td>' % (x['w'][h], x['wc'][h]) for h in (3, 5, 10))))
    o.append('</table></div>')
    mc = next(n for n, _ in R if n.startswith('A minimal core')); x = wk[mc]
    o.append('<p><strong>About the minimal core.</strong> An earlier version of this course said that the minimal core takes about two weeks. That was wrong. Its %d modules have %d sessions and take about %s hours, or %s hours without the three-star problems. At 10 hours a week that is %d weeks (core: %d), at 5 hours %d weeks (core: %d). Two weeks at 10 hours are enough for %s.</p>' % (
        len(dict(R)[mc]), x['n'], hrs(x['min']), hrs(x['core']), x['w'][10], x['wc'][10], x['w'][5], x['wc'][5], reach(seq_of(plans, dict(R)[mc]), 10, 2, A)))
    o.append('<p><strong>The whole course is a program of study, not one course.</strong> It has %d sessions and about %s hours, which is comparable to the work for about %d university courses of 150 hours. Most readers should choose a route.</p>' % (T['n'], hrs(T['min']), round(T['min'] / 60 / 150)))
    # by part
    o.append('@@block i=appG-parts\n@@title The parts in hours\n<h3 id="appG-parts">The parts in hours</h3>\n<div class="tablewrap"><table>\n<tr><th>Part</th><th>Modules</th><th>Sessions</th><th>Hours</th><th>Longest and shortest session</th></tr>')
    for p in order['parts']:
        q = seq_of(plans, p['modules']); c = seq_of(plans, p['modules'], True); mm = [y[3] for y in q]
        o.append('<tr><td><a class="ref" href="#%s">%s</a>. %s</td><td>%d</td><td>%d</td><td>%s (%s)</td><td>%d and %d minutes</td></tr>' % (p['id'], p['r'], p['s'], len(p['modules']), len(q), hrs(sum(mm)), hrs(sum(y[3] for y in c)), max(mm), min(mm)))
    o.append('</table></div>')
    if load:
        o.append('<p><strong>Before and after the revision.</strong> Before, a module had sections without a plan. After, it has sessions. Times in minutes, with the same rules for both.</p>\n<div class="tablewrap"><table>\n<tr><th>Part</th><th>Sections before: median, 10th and 90th percentile, longest</th><th>Sessions now: median, 10th and 90th percentile, longest</th><th>Sessions in the range 60 to 75</th></tr>')
        for r in load['parts']:
            o.append('<tr><td>%s</td><td>%s</td><td>%d, %d, %d, %d</td><td>%d of %d</td></tr>' % (r['part'], '%d, %d, %d, %d' % tuple(r['before']) if r['before'] else 'new', *r['after'], r['ok'], r['n']))
        o.append('</table></div>\n<p>%s</p>' % load['text'])
    # the first two weeks
    o.append('@@block i=appG-first\n@@title The first two weeks at five hours\n<h3 id="appG-first">The first two weeks at five hours</h3>\n<p>This is the beginning of the whole course, for a reader who starts with the language of proofs.</p>')
    Q = seq_of(plans, allm); W = fill([q[3] for q in Q], 5)
    for w in (0, 1):
        o.append(week_html('Week %d' % (w + 1), w, *W[w], 300, Q, lab, need, None))
    # one week of Ito calculus on the stochastic route
    sr = next(n for n, _ in R if n.startswith('Stochastic calculus from')); Q = seq_of(plans, dict(R)[sr]); W = fill([q[3] for q in Q], 5)
    w = next(i for i, x in enumerate(W) if any(Q[k][0] == 'sc-integral' and Q[k][1] == 1 for k, _ in x[0])); w = next(i for i in range(w, len(W)) if all(Q[k][0] in ('sc-integral', 'sp-ito') for k, _ in W[i][0]))
    o.append('@@block i=appG-ito\n@@title One week of Itô calculus\n<h3 id="appG-ito">One week of Itô calculus</h3>\n<p>Week %d of the route "%s" at five hours. By now the reader knows conditional expectation (%s), martingales (%s) and Brownian motion (%s).</p>' % (w + 1, sr, A('mp-cond'), A('sp-mart'), A('sp-proc')))
    o.append(week_html('Week %d' % (w + 1), w, *W[w], 300, Q, lab, need, None))
    # from a finite average to a paper
    pr = next(n for n, _ in R if n.startswith('From a finite average')); ms = dict(R)[pr]; Q = seq_of(plans, ms); W = fill([q[3] for q in Q], 5); at = {}
    for i, x in enumerate(W):
        for k, _ in x[0]:
            at.setdefault(Q[k][0], [i + 1, i + 1])[1] = i + 1
    L = lambda a, t: '<a class="ref" href="#%s">%s</a>' % (a, t)
    steps = [('mp-cond', 'The average over the cells of a finite table is the best prediction. The same definition works for every kind of information. First exercise: %s.' % L('mp-cond-d1', 'average on cells')),
             ('sp-mart', 'Predictions that are updated step by step form a martingale. A fair game stays fair when it is stopped at a bounded time.'),
             ('sp-proc', 'The steps become small: random walks, Brownian motion and its quadratic variation.'),
             ('sc-integral', 'Sums with the left endpoint have a limit, the Itô integral, and an isometry gives its size.'),
             ('sp-ito', 'The chain rule gets a second-order term. The Ornstein-Uhlenbeck process is solved exactly.'),
             ('sp-anal', 'From single paths to densities: the Fokker-Planck equation, and the drift of the reversed process.'),
             ('sp-ml', 'The reversed drift contains the score, and the score is a conditional average again: %s.' % L('sp-ml-dsm', 'denoising score matching')),
             ('fr-diff', 'The paper: E. Pierret and B. Galerne on diffusion models for Gaussian data (ICML 2025). %s derives the exact error of a wrong start by hand, with the tools of the steps before.' % L('fr-diff-set1', 'The first problem of the module'))]
    assert [m for m, _ in steps] == [m for m in ms if m in dict(steps)], (ms, steps)
    o.append('@@block i=appG-paper\n@@title From a finite average to a research paper\n<h3 id="appG-paper">From a finite average to a research paper</h3>\n<p>The route "%s" has %d sessions. At five hours a week it takes %d weeks. It assumes ordinary probability with densities. Each step uses the one before it.</p>\n<ol>' % (pr, len(Q), len(W)))
    for m, t in steps:
        a, b = at[m]; o.append('<li><strong>%s, %s.</strong> %s</li>' % (A(m), 'week %d' % a if a == b else 'weeks %d to %d' % (a, b), t))
    o.append('</ol>')
    cal = {'rev': REV, 'gaps': GAPS, 'slack': SLACK, 'rates': dict((str(h), {'b': b, 'd': d, 'm': MOST[h]}) for h, (b, d) in RATES.items()), 'day': DAY,
           'mods': dict((m, {'l': lab[m], 's': short[m], 'n': need[m], 'x': [[s['min'], s['core'], s['act'], re.sub(r'<a class="ref" href="#([^"]+)">(.*?)</a>', r'[[\1|\2]]', s['text']), [re.sub(r'<a class="ref" href="#([^"]+)">(.*?)</a>', r'[[\1|\2]]', y) for y in s['hard']], re.sub(r'<a class="ref" href="#([^"]+)">(.*?)</a>', r'[[\1|\2]]', last_task(s))] for s in plans[m]['sessions']]}) for m in allm),
           'routes': [[n, ms] for n, ms in R]}
    return '\n'.join(o) + '\n', cal, wk


if __name__ == '__main__':
    plans = json.load(open(os.path.join(C, 'plans.json'), encoding='utf-8')); cal = json.load(open(os.path.join(ROOT, 'cal.json'), encoding='utf-8'))
    for n, ms in cal['routes']:
        f = [q[3] for q in seq_of(plans, ms)]; c = [q[3] for q in seq_of(plans, ms, True)]
        print('%-62s %3d modules %4d sessions %5.0f h (%4.0f h)  weeks %s  core %s' % (n[:62], len(ms), len(f), sum(f) / 60, sum(c) / 60, [len(fill(f, h)) for h in RATES], [len(fill(c, h, True)) for h in RATES]))
