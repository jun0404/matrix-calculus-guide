#!/usr/bin/env python3
"""Estimated study time of the rebuilt modules, session by session.

    python3 tools/workload.py            writes course/reports/workload-rebuilt.md
    python3 tools/workload.py --parts    writes course/reports/workload-parts.md and .json, before and after by part
    python3 tools/workload.py --sync tk-products tk-trace      writes the computed times into those lesson sources
                                         (plan line and practice heading of each session, plan table). Build, sync, build.

Uses the rules of tools/inventory.py on the chapters in the working tree: reading at 150 words a minute plus time
for each formula, a worked example or proof at twice its reading time and at least 3 minutes, a drill at 2 to 5
minutes, a retrieval question at 2 minutes. A new problem that states its own time ("About 8 minutes.") is counted
with that time. A task inside the text that asks for a prediction before reading on ("A question to answer first",
"A second question", "Predict") counts 3 minutes. Each session also gets 5 minutes of correction, and 5 minutes of
recall when it opens with a recall task. These are editorial estimates. Nothing here is a measurement of students.

Ranges checked, from section 4 of the brief: a session 60 to 75 minutes, a module 240 to 300 minutes.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chsrc import ROOT, CH, to_text
import inventory

C = os.path.join(ROOT, 'course')
SES = (60, 75)
MOD = (240, 300)


def session_minutes(text, cid, sec):
    out = {'reading': 0.0, 'derivation': 0.0, 'drills': 0.0, 'problems': 0.0, 'retrieval': 0.0, 'n_drills': 0, 'n_problems': 0, 'words': 0}
    for u in inventory.units_of_block(text, cid, sec):
        k = u['type']
        m = inventory.measure(u['raw'])
        out['words'] += m['words']
        if k == 'exer':
            sm = inventory.measure(u['solution'])
            stated = re.search(r'About (\d+) minutes', inventory.plain(u['statement']))
            if u.get('label', '').startswith('Drill'):
                out['drills'] += min(5.0, 2.0 + sm['words'] / 60.0); out['n_drills'] += 1
            else:
                out['n_problems'] += 1
                if stated:
                    out['problems'] += float(stated.group(1))
                elif u.get('stars'):
                    subparts = len(set(re.findall(r'\(([a-h])\)', inventory.plain(u['statement']))))
                    out['problems'] += min(60.0, {1: 10, 2: 20, 3: 35}[u['stars']] + 4 * max(0, subparts - 1))
                else:
                    out['problems'] += min(40.0, 8.0 + sm['words'] / 25.0)
        elif k == 'qc':
            out['retrieval'] += 2.0
        elif k in ('ex', 'prf'):
            out['derivation'] += max(3.0, 2 * inventory.read_min(m))
        else:
            out['reading'] += inventory.read_min(m)
    plain = inventory.plain(text)
    out['predict'] = 3.0 * len(re.findall(r'<strong>(?:A question to answer first|A second question|Predict)\.', text))
    out['recall'] = 5.0 if re.search(r'Recall, 5 minutes', plain) else 0.0
    out['correction'] = 5.0
    stated = re.search(r'Session plan, (\d+) minutes', plain)
    out['stated'] = int(stated.group(1)) if stated else None
    out['total'] = sum(out[k] for k in ('reading', 'derivation', 'drills', 'problems', 'retrieval', 'predict', 'recall', 'correction'))
    return out


def plan_line(s):
    """The printed plan of a session, from the same numbers as the report."""
    n = int(round(s['total']))
    parts = []
    if s['recall']: parts.append(['recall', 5])
    k = int(round(s['predict'] / 3.0))
    if k: parts.append(['one prediction' if k == 1 else '%s predictions' % {2: 'two', 3: 'three', 4: 'four'}.get(k, str(k)), 3 * k])
    parts.append(['reading', int(round(s['reading']))])
    parts.append(['worked examples and proofs', int(round(s['derivation']))])
    parts.append(['practice', 0])
    parts.append(['correction', 5])
    parts[-2][1] = n - sum(v for _, v in parts)                     # practice takes the rounding, so the parts add up
    return 'Session plan, %d minutes: %s.' % (n, ', '.join('%s %d' % (a, v) for a, v in parts if v))


def sync(ids):
    """Write the computed times into the lesson sources: the plan line and practice heading of each session, the plan table."""
    for mid in ids:
        obj = json.load(open(os.path.join(CH, mid + '.json'), encoding='utf-8'))
        ses = [session_minutes(to_text(b['c']), mid, b['i']) for b in obj['blocks'] if 'i' in b]
        titles = [b['t'] for b in obj['blocks'] if 'i' in b]
        p = os.path.join(C, 'lessons', mid + '.src.html')
        blocks = re.split(r'(?m)^(?=@@block)', open(p, encoding='utf-8').read())
        k = 0
        for bi, blk in enumerate(blocks):
            if not blk.startswith('@@block i='):
                continue
            s = ses[k]; k += 1
            blk = re.sub(r'<p class="uses">Session plan, [^<]*</p>', '<p class="uses">%s</p>' % plan_line(s), blk, count=1)
            blk = re.sub(r'Independent practice, about \d+ minutes', 'Independent practice, about %d minutes' % round(s['drills'] + s['problems']), blk, count=1)
            blocks[bi] = blk
        it = iter([x for x, t in zip(ses, titles) if not t.startswith(('Diagnostic', 'Orientation'))])
        head = [i for i, blk in enumerate(blocks) if blk.startswith('@@block') and not blk.startswith('@@block i=')][0]
        blocks[head] = re.sub(r'<td>\d+ minutes</td>', lambda m: '<td>%d minutes</td>' % round(next(it)['total']), blocks[head])
        open(p, 'w', encoding='utf-8', newline='\n').write(''.join(blocks))
        print('synced', mid, [int(round(x['total'])) for x in ses])


def core_table():
    """Modules M1 to M9 written as one text (course/core): minutes by section, and how many sessions of 60 to 75 minutes that is."""
    out = ['## Probability modules in one text (`course/core`)', '',
           'These modules are divided into sections and not yet into timed sessions. The last column says how many sessions of about 68 minutes the estimate fills.', '',
           '| Module | Section | Reading | Examples and proofs | Drills | Problems | Total |', '|---|---|---|---|---|---|---|']
    D = json.loads(re.search(r'<script id="guide-data" type="application/json">(.*?)</script>', open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read(), re.S).group(1))
    tot = []
    for c in D['ch']:
        if not os.path.exists(os.path.join(C, 'core', c['id'] + '.txt')):
            continue
        t = 0.0
        for b in json.load(open(os.path.join(CH, c['id'] + '.json'), encoding='utf-8'))['blocks']:
            if 'i' not in b:
                continue
            s = session_minutes(to_text(b['c']), c['id'], b['i']); m = s['total'] - s['correction']; t += m
            out.append('| %s | %s | %.0f | %.0f | %.0f (%d) | %.0f (%d) | %.0f |' % (c['l'], b['t'], s['reading'], s['derivation'], s['drills'], s['n_drills'], s['problems'], s['n_problems'], m))
        tot.append((c['l'], c['t'], t))
    return out + ['', '| Module | Title | Total minutes | Sessions |', '|---|---|---|---|'] + ['| %s | %s | **%.0f** | %.1f |' % (a, b, t, t / 68) for a, b, t in tot] + ['']


def dist(xs):
    """Median, 10th and 90th percentile, maximum (nearest rank)."""
    xs = sorted(xs); q = lambda p: xs[min(len(xs) - 1, max(0, int(-(-p * len(xs) // 1)) - 1))]
    return [round(q(0.5)), round(q(0.1)), round(q(0.9)), round(xs[-1])]


def parts_report():
    """Before and after by part: the sections of the course before the revision, and the sessions now. Same rules for both."""
    import sessions, studycal
    from course import BASE
    order = json.load(open(os.path.join(C, 'order.json'), encoding='utf-8')); plans = json.load(open(os.path.join(C, 'plans.json'), encoding='utf-8'))
    lab = dict((c['id'], c['l']) for c in json.loads(re.search(r'<script id="guide-data" type="application/json">(.*?)</script>', open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read(), re.S).group(1))['ch'])
    out, rows, exc, B, A = [], [], [], [], []
    md = ['# Workload before and after, by part', '', 'Editorial estimates with the rules of `tools/inventory.py` and `tools/sessions.py`, the same for both columns. They are not measurements of students.',
          'Before: the sections of the modules at the base commit, with the exercises that stand in them. The exercise sections at the end of a module count as sections. After: the timed sessions.', '',
          '| Part | Sections before | Median | P10 | P90 | Maximum | Sessions now | Median | P10 | P90 | Maximum | In range 60 to 75 | Core hours | Complete hours |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|---|']
    for p in order['parts']:
        before = []
        for m in p['modules']:
            try:
                obj = json.loads(inventory.git_show(BASE, 'ch/%s.json' % m))
            except Exception:
                continue
            for i, b in enumerate(obj['blocks']):
                if 'i' in b:
                    t = sum(sessions.unit_minutes(u) for u in inventory.units_of_block(to_text(b['c']), m, i))
                    if t >= 1: before.append(t)
        ses = [(m, i, s['min']) for m in p['modules'] for i, s in enumerate(plans[m]['sessions'], 1)]
        after = [x[2] for x in ses]; ok = sum(SES[0] <= t <= SES[1] for t in after); exc += [x for x in ses if not SES[0] <= x[2] <= SES[1]]
        B += before; A += after
        d0, d1 = dist(before) if before else None, dist(after); core = sum(plans[m]['core'] for m in p['modules']) / 60
        rows.append({'part': '%s. %s' % (p['r'], p['s']), 'before': d0, 'after': d1, 'ok': ok, 'n': len(after)})
        md.append('| %s. %s | %d | %s | %d | %s | %d%% | %.0f | %.0f |' % (p['r'], p['s'], len(before), ' | '.join(map(str, d0)) if d0 else 'new | | |', len(after), ' | '.join(map(str, d1)), round(100.0 * ok / len(after)), core, sum(after) / 60))
    d0, d1, ok = dist(B), dist(A), sum(SES[0] <= t <= SES[1] for t in A)
    md.append('| **All** | %d | %s | %d | %s | %.1f%% | %.0f | %.0f |' % (len(B), ' | '.join(map(str, d0)), len(A), ' | '.join(map(str, d1)), 100.0 * ok / len(A), sum(plans[m]['core'] for p in order['parts'] for m in p['modules']) / 60, sum(A) / 60))
    md += ['', '## Sessions outside the range', ''] + ['- %s, session %d: %d minutes' % (lab[m], i, t) for m, i, t in exc] + ['']
    text = '%d of %d sessions are in the range. The exceptions: %s.' % (ok, len(A), ', '.join('<a class="ref" href="#%s">%s</a>, session %d (%d minutes)' % (m, lab[m], i, t) for m, i, t in exc))
    json.dump({'parts': rows, 'text': text}, open(os.path.join(C, 'reports', 'workload-parts.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    open(os.path.join(C, 'reports', 'workload-parts.md'), 'w', encoding='utf-8').write('\n'.join(md))
    print('\n'.join(md))


def main():
    if len(sys.argv) > 2 and sys.argv[1] == '--sync':
        sync(sys.argv[2:]); return 0
    if sys.argv[1:] == ['--parts']:
        parts_report(); return 0
    cfg = json.load(open(os.path.join(C, 'modules.json'), encoding='utf-8'))
    lines = ['# Estimated study time of the rebuilt modules', '',
             'Editorial estimates computed by `tools/workload.py` with the rules of the inventory. They are not measurements of students.',
             'Target ranges: a session %d to %d minutes, a module %d to %d minutes.' % (SES + MOD), '',
             '| Module | Session | Words | Reading | Examples and proofs | Drills | Problems | Predictions, retrieval, recall, correction | Total | Stated in the lesson | In range |',
             '|---|---|---|---|---|---|---|---|---|---|---|']
    summary, flags, ns, n_in = [], [], 0, 0
    for mod in cfg['modules']:
        obj = json.load(open(os.path.join(CH, mod['id'] + '.json'), encoding='utf-8'))
        tot, lead = 0.0, 0.0
        for b in obj['blocks']:
            text = to_text(b['c'])
            s = session_minutes(text, mod['id'], b.get('i'))
            if 'i' not in b:                                         # the opening block: lead, goals and plan
                lead = s['reading'] + s['derivation']
                tot += lead
                continue
            tot += s['total']
            if b['t'].startswith(('Diagnostic', 'Orientation')):      # orientation, not a teaching session
                lines.append('| %s | %s | %d | %.0f | %.0f | %.0f (%d) | %.0f (%d) | %.0f | **%.0f** | | orientation |' % (
                    mod['label'], b['t'], s['words'], s['reading'], s['derivation'], s['drills'], s['n_drills'], s['problems'], s['n_problems'],
                    s['predict'] + s['retrieval'] + s['recall'], s['total'] - s['correction']))
                tot -= s['correction']
                continue
            ns += 1
            ok = SES[0] <= s['total'] <= SES[1]
            n_in += ok
            lines.append('| %s | %s | %d | %.0f | %.0f | %.0f (%d) | %.0f (%d) | %.0f | **%.0f** | %s | %s |' % (
                mod['label'], b['t'], s['words'], s['reading'], s['derivation'], s['drills'], s['n_drills'], s['problems'], s['n_problems'],
                s['predict'] + s['retrieval'] + s['recall'] + s['correction'], s['total'], s['stated'] if s['stated'] else '', 'yes' if ok else 'no'))
            if not ok:
                flags.append('%s, %s: %.0f minutes' % (mod['label'], b['t'], s['total']))
            if s['stated'] and abs(s['stated'] - s['total']) > 8:
                flags.append('%s, %s: the lesson states %d minutes, the estimate is %.0f' % (mod['label'], b['t'], s['stated'], s['total']))
        summary.append((mod['label'], mod['short'], lead, tot, MOD[0] <= tot <= MOD[1]))
    lines += ['', '## Modules', '', '| Module | Title | Opening page | Total minutes | In range |', '|---|---|---|---|---|']
    lines += ['| %s | %s | %.0f | **%.0f** | %s |' % (a, b, c, d, 'yes' if e else 'no') for a, b, c, d, e in summary]
    lines += ['', 'Sessions in range: %d of %d. Modules in range: %d of %d.' % (n_in, ns, sum(1 for x in summary if x[4]), len(summary)), '']
    lines += core_table()
    lines += ['## Exceptions to review', ''] + (['- ' + f for f in flags] if flags else ['None.']) + ['']
    os.makedirs(os.path.join(C, 'reports'), exist_ok=True)
    open(os.path.join(C, 'reports', 'workload-rebuilt.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
    print('\n'.join(lines[5:]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
