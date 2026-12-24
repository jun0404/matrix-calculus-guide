#!/usr/bin/env python3
"""Checks of the study plans and calendars. Every exercise of the course is in exactly one session, every session is in the
calendar of a route once and in order, no week exceeds its budget by more than the allowed minutes, the reviews are counted on
the right days, and the planner on the page (tools/cal.js, run in node) gives the same weeks as tools/studycal.py."""
import collections, json, os, re, subprocess, sys, tempfile
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.join(ROOT, 'tools'))
import studycal as S
from chsrc import to_text
plans = json.load(open(os.path.join(ROOT, 'course', 'plans.json'), encoding='utf-8')); cal = json.load(open(os.path.join(ROOT, 'cal.json'), encoding='utf-8'))
order = json.load(open(os.path.join(ROOT, 'course', 'order.json'), encoding='utf-8')); allm = [m for p in order['parts'] for m in p['modules']]
bad = []; n = 0
def ok(c, t):
    global n; n += 1
    if not c: bad.append(t)
html = dict((m, ''.join(to_text(b['c']) for b in json.load(open(os.path.join(ROOT, 'ch', m + '.json'), encoding='utf-8'))['blocks'])) for m in allm + ['appE', 'next'])
ex = 0
for m in allm + ['appE', 'next']:
    body = re.sub(r'<div class="box note studyplan".*?</details>\s*</div>', '', html[m], flags=re.S)
    want = re.findall(r'<div class="box exer[^>]*id="([^"]+)"', body); do = [i for s in plans[m]['sessions'] for i in s['do']] if plans.get(m) else []
    c = collections.Counter(do); ex += len(want)
    miss = [i for i in want if c[i] != 1]
    ok(not miss, '%s: %d exercises are not in exactly one session: %s' % (m, len(miss), miss[:5]))
    ids = set(re.findall(r'\bid="([^"]+)"', html[m])); ok(all(i in ids for i in do), '%s: a session names an exercise that is not there: %s' % (m, [i for i in do if i not in ids][:5]))
    for s in plans[m]['sessions'] if plans.get(m) else []:
        ok(0 <= s['core'] <= s['min'] and abs(s['min'] - sum(s['act']) - 10) <= 6, '%s: minutes %s' % (m, (s['min'], s['core'], s['act'])))
Q = []
for name, ms in cal['routes']:
    ok(len(set(ms)) == len(ms) and all(m in allm for m in ms), name)
    for core in (False, True):
        q = [x[3] for x in S.seq_of(plans, ms, core)]
        for h, (B, days) in S.RATES.items():
            W = S.fill(q, h, core); Q.append((q, h, core, [[[list(i) for i in w[0]], w[1], w[2]] for w in W]))
            ok([k for w in W for k, _ in w[0]] == list(range(len(q))), '%s %s: order' % (name, h))
            ok(all(w[2] <= B + S.SLACK + 1e-9 for w in W), '%s %s: budget' % (name, h)); ok(core or all(len(w[0]) <= S.MOST[h] for w in W), '%s: too many sessions' % name)
            day = [7 * i + d for i, w in enumerate(W) for _, d in w[0]]; rev = collections.Counter((d + g) // 7 for d in day for g in S.GAPS)
            ok(all(abs(w[1] - rev[i] * S.REV) < 1e-9 and abs(w[2] - w[1] - sum(q[k] for k, _ in w[0])) < 1e-9 for i, w in enumerate(W)), '%s %s: reviews' % (name, h))
            ok(B * len(W) - sum(w[2] for w in W) >= -S.SLACK, '%s %s: total time' % (name, h))
js = open(os.path.join(ROOT, 'tools', 'cal.js'), encoding='utf-8').read()
with tempfile.TemporaryDirectory() as d:
    json.dump({'cal': dict((k, v) for k, v in cal.items() if k not in ('mods', 'routes')), 'q': [(q, h, c) for q, h, c, _ in Q]}, open(os.path.join(d, 'in.json'), 'w'))
    open(os.path.join(d, 'run.js'), 'w').write(js + "\nconst I = JSON.parse(require('fs').readFileSync(process.argv[2]));\nconsole.log(JSON.stringify(I.q.map(x => CAL.weeks(I.cal, x[0], String(x[1]), x[2]).map(w => [w.items, w.rev, w.used]))));\n")
    out = json.loads(subprocess.run(['node', os.path.join(d, 'run.js'), os.path.join(d, 'in.json')], capture_output=True, text=True, check=True).stdout)
for (q, h, c, W), J in zip(Q, out):
    ok(len(W) == len(J) and all(a[0] == b[0] and abs(a[1] - b[1]) < 1e-9 and abs(a[2] - b[2]) < 1e-9 for a, b in zip(W, J)), 'planner differs from the tables at %s hours' % h)
print('%d checks, %d exercises in sessions, %d calendars compared, %s' % (n, ex, len(Q), 'ALL OK' if not bad else '%d FAILED\n  ' % len(bad) + '\n  '.join(bad[:20]))); raise SystemExit(bool(bad))
