#!/usr/bin/env python3
"""Audit, destination map and lookup built from course/inventory.json.

    python3 tools/audit.py

Writes course/map.json (one destination per original unit), course/prereq-graph.json, course/reports/audit.md
(counts, workload before the revision, references that point forward) and course/where-did-it-go.md.
Destinations come from three sources, in rising priority: the order table of the brief (module level), the item rules
of the brief for the Toolkit, and course/placements.json, which lists units that already sit in a rebuilt module.
"""
import json, os, re, statistics, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = os.path.join(ROOT, 'course')
GROUPS = {'01': 'Start, proof skills, matrix arithmetic, real analysis bridges', '02': 'Linear systems, least squares, spectra, norms, PSD',
          '03': 'Limits, derivatives as linear maps, matrix calculus, automatic differentiation, Hessians',
          '04': 'Optimization, implicit differentiation, ODEs, spectral derivatives', '05': 'Measure, probability, exchanging limits',
          '06': 'Statistics and mixed models', '07': 'Concentration, learning theory, random matrices, kernels',
          '08': 'Deep learning theory', '09': 'Stochastic processes and calculus', '10': 'Research lessons, epilogue, appendices'}


def group_of_module(n, cid):
    """Module-level destination from the order table of the brief. Returns (group, note)."""
    if cid == 'intro': return '01', ''
    if n is None: return '10', ''
    if n == 0: return '01', 'split by item across 01, 02, 03'
    if 1 <= n <= 3: return '02', ''
    if n in (4, 5, 6, 7, 8, 10): return '03', ''
    if n == 11: return '03', 'early part in 03, remainder with programs in 04'
    if n == 12: return '03', 'Hessians in 03, later sections in 04'
    if n == 13: return '04', 'Fisher information to 06, randomized estimators to 05'
    if n == 9 or 14 <= n <= 18 or n in (20, 21, 22, 24, 25): return '04', ''
    if n in (19, 23): return '05', ''
    if 26 <= n <= 33 or n in (63, 64): return '06', ''
    if n == 40: return '07', 'early algebra to 02, deterministic part to 04, statistics to 06'
    if 34 <= n <= 46: return '07', ''
    if n == 47: return '07', 'Gram-matrix kernels in 07, tangent kernels in 08'
    if n == 55: return '08', 'deterministic and latent-variable sections in 08, stochastic sections in 09'
    if 48 <= n <= 62: return '08', ''
    if 65 <= n <= 71: return '09', ''
    return '10', ''


WORKSHOP = ('01', 'Toolkit index and ordered workshop view: round captions, question generator, study notes of the workshop')
GRAM = ('01', 'Gram matrices and data sums: Rule 8 and the remark on three consequences (after the trace module, rank statement as a preview)')
TOOLKIT_IDS = dict([(i, WORKSHOP) for i in ['m0-product~prose3', 'm0-colrow~prose1', 'm0-colrow~note1', 'm0-colrow~study1'] + ['m0-colrow~prose%d' % k for k in range(4, 13)]]
                   + [(i, GRAM) for i in ['m0-product~rmk3', 'm0-product~ex3', 'm0-colrow~prose3', 'm0-colrow~table1', 'm0-colrow~ex8', 'm0-colrow~rmk2']])


def toolkit_rule(u):
    """Item-level destination for Toolkit units, from section 5 of the brief."""
    lab, sec = u['label'], u['section'] or ''
    if u['id'] in TOOLKIT_IDS:
        return TOOLKIT_IDS[u['id']]
    m = re.match(r'Drill 0\.(\d+)', lab)
    if m:
        d = int(m.group(1))
        if d == 93: return '03', 'gradient lesson (gradient-dependent step)'
        if d == 40: return '02', 'matrix products, placed after rank'
        if d == 104: return '02', 'with linear dependence, in the module on rank'
        if d in (39, 41): return '01', 'Gram matrices and data sums: Drill 0.39 with the remark on three consequences, Drill 0.41 after centering'
        if d == 42: return '01', 'trace and data algebra, session 1, after the cyclic rule that its solution uses'
        if 1 <= d <= 20: return '03', 'symbols introduced at first use (finite change, linear map, action, gradient)'
        if 21 <= d <= 31: return '01', 'trace, Frobenius and Hadamard identities with the operations they justify'
        if 32 <= d <= 76: return '01', 'matrix products by hand: columns, rows, outer and triple products, scaling, transposes'
        if 77 <= d <= 106: return '01', 'Gram matrices, data sums, weighted products, sums as products (ten workshop rounds)'
        if d == 128: return '03', 'determinant derivative, before the general statement'
        if d == 127: return '03', 'derivative of the inverse'
        if d == 114: return '03', 'after softmax and the chain rule'
        if 107 <= d <= 130: return '03', 'reference sheet rows paired with their lessons'
        if 131 <= d <= 139: return '03', 'exact scalar errors, ratios, norm bounds, then linear approximation'
        if 140 <= d <= 205: return '03', 'gradient, Jacobian and Hessian workshop: rounds 1 to 3 and 6 in 03, 4 with Hessians, 5 with backpropagation (08), 7 cumulative'
    m = re.match(r'Problem 0\.(\d+)', lab)
    if m:
        p = int(m.group(1))
        if p in (2, 3, 12, 13, 9): return '01', 'trace and data algebra, order P0.2, P0.3, P0.12, P0.13, P0.9'
        if p in (15, 11): return '01', 'orthogonal decomposition, P0.15 before P0.11'
        if p in (14, 10): return '03', 'remainders, P0.14 before P0.10'
        if p in (1, 6, 5, 7): return '03', 'differentiation, order P0.1, P0.6, P0.5, P0.7'
        if p == 4: return '04', 'after descent directions'
        if p == 8: return '02', 'parts (a) to (c) in the first regression lesson, intact with (d) after finite second moments (05)'
    if sec in ('m0-product', 'm0-colrow'): return '01', 'matrix products by hand'
    if sec == 'm0-algebra': return '01', 'trace, Frobenius and Hadamard identities (expected quadratic form after expectation, 05)'
    if sec in ('m0-littleo', 'm0-notation', 'm0-shapes', 'm0-cheat', 'm0-proofs', 'm0-gjh'): return '03', 'with the matching derivative lessons, reference sheet kept whole'
    return '01', 'Toolkit index and ordered workshop view'


# Items that the brief places by name (sections 6 to 8).
NAMED = {
    'Theorem 19.6': ('05', 'M4, session 4, differentiation under an integral, after the moving-interval example'),
    'Problem 19.6': ('05', 'M4, session 4, after Theorem 19.6'), 'Problem 19.8': ('05', 'M4, session 4, after Problem 19.6'),
    'Problem 29.7': ('06', 'binary signal with alpha = 1, after the projection identity of M8'),
    'Problem 55.4': ('09', 'S12, noise predictor and score of the binary signal'),
    'Problem 55.5': ('09', 'S12, after Problems 71.1 to 71.3, in its own noise-scale convention'),
    'Problem 71.1': ('09', 'S12, time-dependent parameters'), 'Problem 71.2': ('09', 'S12, time-dependent parameters'), 'Problem 71.3': ('09', 'S12, time-dependent parameters'),
    'Problem 71.5': ('09', 'S7, stationary bias of the Euler recursion'),
    'Problem 65.1': ('09', 'S1 to S3, before Problem 65.5'), 'Problem 65.5': ('09', 'S1 to S3, after Problem 65.1'),
    'Problem 65.6': ('09', 'S3, after Gaussian conditioning'), 'Problem 65.8': ('09', 'S1, after bounded stopping with a justified limit'),
    'Problem 66.11': ('09', 'S5, after its integrability tools'), 'Problem 66.2': ('09', 'S5, before Problem 66.9'), 'Problem 66.3': ('09', 'S5, before Problem 66.9'),
    'Problem 66.9': ('09', 'S5, after Problems 66.2 and 66.3'), 'Problem 66.4': ('09', 'S6, after explicit solutions'), 'Problem 66.5': ('09', 'S6, after explicit solutions'),
    'Problem 66.7': ('09', 'S7, first numerical lesson'),
    'Problem 67.1': ('09', 'S9, order 67.1, 67.2, 67.3, before the path-law tasks'), 'Problem 67.2': ('09', 'S9, after Problem 67.1'), 'Problem 67.3': ('09', 'S9, after Problem 67.2'),
    'Problem 67.8': ('09', 'S14, advanced stochastic analysis'),
}


def pct(xs, q):
    xs = sorted(xs)
    if not xs: return 0.0
    k = (len(xs) - 1) * q
    lo = int(k); hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)


def main():
    inv = json.load(open(os.path.join(C, 'inventory.json'), encoding='utf-8'))
    U = inv['units']
    placed = {}
    pf = os.path.join(C, 'placements.json')
    if os.path.exists(pf):
        placed = json.load(open(pf, encoding='utf-8'))
    dest = {}
    for u in U:
        m = re.match(r'Module (\d+)', u['chapter_label'])
        n = int(m.group(1)) if m else None
        g, note = group_of_module(n, u['chapter'])
        prec = 'module'
        if u['chapter'] == 'm0':
            g, note = toolkit_rule(u); prec = 'item'
        if u['label'] in NAMED and u['type'] in ('exer', 'thm'):
            g, note = NAMED[u['label']]; prec = 'item'
        d = {'group': g, 'note': note, 'precision': prec, 'status': 'planned'}
        if u['id'] in placed:
            d.update(placed[u['id']]); d['precision'] = 'item'; d['status'] = 'placed'
        dest[u['id']] = d
    json.dump({'inventory_ref': inv['ref'], 'groups': GROUPS, 'destinations': dest}, open(os.path.join(C, 'map.json'), 'w', encoding='utf-8'),
              ensure_ascii=False, separators=(',', ':'))
    edges = [{'from': u['id'], 'to': e['to'], 'in': e['in'], 'relation': e['relation']} for u in U for e in u['edges']]
    json.dump(edges, open(os.path.join(C, 'prereq-graph.json'), 'w', encoding='utf-8'), separators=(',', ':'))

    os.makedirs(os.path.join(C, 'reports'), exist_ok=True)
    L = ['# Audit of the course before the revision', '', 'Source: commit `%s`. Generated by `tools/audit.py`. Times are first editorial estimates from length and type, not measurements of students.' % inv['ref'][:7], '']
    kinds = {}
    for u in U:
        k = u['subtype'] or u['type']
        kinds[k] = kinds.get(k, 0) + 1
    L += ['## Counts', '', '| Kind | Units |', '|---|---:|'] + ['| %s | %d |' % kv for kv in sorted(kinds.items(), key=lambda x: -x[1])] + ['| **all** | %d |' % len(U), '']
    # workload per section and per module
    sec, mod, secname = {}, {}, {}
    for u in U:
        key = (u['chapter'], u['section'] or '(opening)')
        s = sec.setdefault(key, {'reading': 0.0, 'derivation': 0.0, 'exercise': 0.0, 'words': 0, 'part': u['part'], 'label': u['chapter_label']})
        for k in ('reading', 'derivation', 'exercise'):
            s[k] += u['minutes'][k]
        if u['type'] != 'exer': s['words'] += u['words']
        secname[key] = u['section_title'] or '(opening)'
    for key, s in sec.items():
        m = mod.setdefault(key[0], {'min': 0.0, 'part': s['part'], 'label': s['label'], 'secs': 0})
        m['min'] += s['reading'] + s['derivation'] + s['exercise']; m['secs'] += 1
    tot = lambda s: s['reading'] + s['derivation'] + s['exercise']
    L += ['## Workload before, by part', '', 'Targets of the brief: a section is one session of 60 to 75 minutes, a module is 240 to 300 minutes.', '',
          '| Part | Modules | Sections | Section minutes: p10 / median / p90 / max | Sections in 60 to 75 | Module minutes: p10 / median / p90 / max | Modules in 240 to 300 |', '|---|---:|---:|---|---:|---|---:|']
    parts = []
    for u in U:
        if u['part'] not in parts: parts.append(u['part'])
    allsec = []
    for p in parts:
        ss = [tot(s) for k, s in sec.items() if s['part'] == p and k[1] != '(opening)']
        mm = [m['min'] for m in mod.values() if m['part'] == p]
        allsec += ss
        L.append('| %s | %d | %d | %.0f / %.0f / %.0f / %.0f | %d | %.0f / %.0f / %.0f / %.0f | %d |' % (
            p or 'front and back matter', len(mm), len(ss), pct(ss, .1), pct(ss, .5), pct(ss, .9), max(ss or [0]), sum(60 <= x <= 75 for x in ss),
            pct(mm, .1), pct(mm, .5), pct(mm, .9), max(mm or [0]), sum(240 <= x <= 300 for x in mm)))
    allmod = [m['min'] for m in mod.values()]
    L += ['', 'Whole course: %d sections, %.0f%% within 60 to 75 minutes. %d modules, %.0f%% within 240 to 300 minutes. Total estimated time %.0f hours (reading %.0f, derivation %.0f, exercises %.0f).' % (
        len(allsec), 100.0 * sum(60 <= x <= 75 for x in allsec) / len(allsec), len(allmod), 100.0 * sum(240 <= x <= 300 for x in allmod) / len(allmod),
        sum(allmod) / 60, sum(s['reading'] for s in sec.values()) / 60, sum(s['derivation'] for s in sec.values()) / 60, sum(s['exercise'] for s in sec.values()) / 60), '']
    big = sorted(sec.items(), key=lambda kv: -tot(kv[1]))[:15]
    L += ['## Longest sections', '', '| Module | Section | Minutes | Of which exercises |', '|---|---|---:|---:|'] + [
        '| %s | %s | %.0f | %.0f |' % (s['label'], secname[k], tot(s), s['exercise']) for k, s in big] + ['']
    small = sorted([kv for kv in sec.items() if kv[0][1] != '(opening)'], key=lambda kv: tot(kv[1]))[:10]
    L += ['## Shortest sections', '', '| Module | Section | Minutes |', '|---|---|---:|'] + ['| %s | %s | %.0f |' % (s['label'], secname[k], tot(s)) for k, s in small] + ['']
    bigm = sorted(mod.items(), key=lambda kv: -kv[1]['min'])
    L += ['## Longest and shortest modules', '', '| Module | Minutes | Sections |', '|---|---:|---:|'] + ['| %s | %.0f | %d |' % (m['label'], m['min'], m['secs']) for k, m in bigm[:10]] + ['| ... | | |'] + [
        '| %s | %.0f | %d |' % (m['label'], m['min'], m['secs']) for k, m in bigm[-8:]] + ['']
    med = {}
    for p in parts:
        ws = [s['words'] for k, s in sec.items() if s['part'] == p and k[1] != '(opening)']
        med[p] = statistics.median(ws) if ws else 0
    flag = [(k, s) for k, s in sec.items() if k[1] != '(opening)' and med[s['part']] and s['words'] > 2 * med[s['part']]]
    L += ['## Sections with more than twice the median reading length of their part', '', '%d sections. The twenty longest:' % len(flag), '', '| Module | Section | Words | Part median |', '|---|---|---:|---:|'] + [
        '| %s | %s | %d | %d |' % (s['label'], secname[k], s['words'], med[s['part']]) for k, s in sorted(flag, key=lambda kv: -kv[1]['words'])[:20]] + ['']
    # stretches of reading without practice
    run, worst, cur = 0.0, [], None
    for u in U:
        if u['type'] in ('exer', 'qc'):
            if run > 0: worst.append((run, cur)); run = 0.0
        else:
            if run == 0: cur = (u['chapter_label'], u['section_title'] or '(opening)')
            run += u['minutes']['reading'] + u['minutes']['derivation']
    L += ['## Longest stretches without a question or exercise', '', '| Starts in | Section | Minutes of reading and derivation |', '|---|---|---:|'] + [
        '| %s | %s | %.0f |' % (c[0], c[1], r) for r, c in sorted(worst, key=lambda x: -x[0])[:12]] + ['']
    fwd = [(u, e) for u in U for e in u['edges'] if e['relation'] in ('later-module', 'same-module-later')]
    assigned = [(u, e) for u, e in fwd if u['type'] == 'exer']
    L += ['## References that point forward', '', 'A link to a later result is acceptable only as a preview that no current task depends on. Every one must be reviewed when its unit is placed.', '',
          '- %d forward references in all, %d inside exercises (%d in statements, %d in hints or solutions).' % (len(fwd), len(assigned), sum(e['in'] == 'statement' for u, e in assigned), sum(e['in'] == 'solution' for u, e in assigned)),
          '- %d references could not be resolved to any anchor.' % sum(e['relation'] == 'unresolved' for u in U for e in u['edges']), '',
          'Forward references inside exercise statements:', '', '| Exercise | Points to |', '|---|---|'] + [
        '| %s %s | `#%s` |' % (u['chapter_label'].replace('Module ', 'M'), u['label'], e['to']) for u, e in assigned if e['in'] == 'statement'][:40] + ['']
    st = {}
    for d in dest.values():
        k = (d['group'], d['status'], d['precision']); st[k] = st.get(k, 0) + 1
    L += ['## Destination checklist', '', '| Group | Destination | Units | Placed | Planned at item level | Planned at module level |', '|---|---|---:|---:|---:|---:|']
    for g in sorted(GROUPS):
        n = sum(v for k, v in st.items() if k[0] == g)
        L.append('| %s | %s | %d | %d | %d | %d |' % (g, GROUPS[g], n, sum(v for k, v in st.items() if k[0] == g and k[1] == 'placed'),
                 st.get((g, 'planned', 'item'), 0), st.get((g, 'planned', 'module'), 0)))
    L += ['', 'Every one of the %d original units has exactly one destination record in `course/map.json`.' % len(dest), '']
    open(os.path.join(C, 'reports', 'audit.md'), 'w', encoding='utf-8').write('\n'.join(L))
    # lookup
    W = ['# Where did it go?', '', 'Old label, old address and the destination of every exercise and every numbered result. Legacy addresses keep working: the old anchor opens the item in its new place.', '',
         '| Old label | Old address | Destination | Status |', '|---|---|---|---|']
    for u in U:
        if u['type'] in ('exer', 'thm', 'def', 'ex') and u['label']:
            d = dest[u['id']]
            where = ('%s, %s' % (d['module_label'], d.get('session', ''))).strip(', ') if d['status'] == 'placed' else 'Group %s: %s' % (d['group'], d['note'] or GROUPS[d['group']])
            W.append('| %s | `%s` | %s | %s |' % (u['label'], u['old_url'], where, d['status']))
    open(os.path.join(C, 'where-did-it-go.md'), 'w', encoding='utf-8').write('\n'.join(W) + '\n')
    print('map: %d units, %d placed. audit.md and where-did-it-go.md written.' % (len(dest), sum(d['status'] == 'placed' for d in dest.values())))


if __name__ == '__main__':
    sys.exit(main())
