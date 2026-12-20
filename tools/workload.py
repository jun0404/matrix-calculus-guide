#!/usr/bin/env python3
"""Estimated study time of the rebuilt modules, session by session.

    python3 tools/workload.py            writes course/reports/workload-rebuilt.md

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


def main():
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
            ns += 1
            ok = SES[0] <= s['total'] <= SES[1]
            n_in += ok
            tot += s['total']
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
    lines += ['## Exceptions to review', ''] + (['- ' + f for f in flags] if flags else ['None.']) + ['']
    os.makedirs(os.path.join(C, 'reports'), exist_ok=True)
    open(os.path.join(C, 'reports', 'workload-rebuilt.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))
    print('\n'.join(lines[5:]))
    return 0


if __name__ == '__main__':
    sys.exit(main())
