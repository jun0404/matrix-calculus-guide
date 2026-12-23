#!/usr/bin/env python3
"""Inventory of the course: one record for every unit of every chapter, read from ch/*.json at a git ref.

    python3 tools/inventory.py [--ref REF] [--out course/inventory.json]

A unit is the smallest piece that can be moved on its own: a definition, a result with its proof, a worked example,
a drill, a numbered problem, a book problem, a workbook exercise, a quick check, a figure, a table, a study-notes box,
or a run of prose between such items. Content inside closed hint and solution panels is included. Every unit has a
stable id, its old address and label, an exact fingerprint of its content, the references it makes (split into
statement and solution), and first editorial estimates of the time it takes. The estimates are editorial starting
points computed from length and type. They are not measurements of students.
"""
import hashlib
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chsrc import ROOT, to_text  # noqa: E402
from check import parse, MATH, kind  # noqa: E402

BOXK = ('thm', 'def', 'prf', 'exer', 'ex', 'study', 'rmk', 'goal', 'take', 'warn', 'note')


def git_show(ref, path):
    return subprocess.check_output(['git', '-C', ROOT, 'show', '%s:%s' % (ref, path)]).decode('utf-8')


def norm(s):
    return re.sub(r'\s+', ' ', s).strip()


def fp(s):
    return hashlib.sha256(norm(s).encode('utf-8')).hexdigest()[:20]


def plain(s):
    t = re.sub(r'<(svg|style)\b.*?</\1>', ' ', s, flags=re.S)
    t = MATH.sub(' ', t)
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'&[a-zA-Z#0-9]+;', ' ', t)


def measure(s):
    return {'words': len(plain(s).split()), 'inline': s.count('\u27e6'), 'display': s.count('\u27ea')}


def read_min(m):
    """Minutes to read: dense mathematical prose at 150 words a minute, plus time for each formula."""
    return m['words'] / 150.0 + 0.25 * m['display'] + 0.02 * m['inline']


def refs(s):
    return sorted(set(re.findall(r'href="#([^"]+)"', MATH.sub('', s))))


def label_text(text, node):
    for c in node.children:
        if c.tag == 'div' and 'label' in c.cls():
            raw = text[c.open_end:c.close_start]
            name = re.search(r'<span class="bname">\((.*?)\)</span>', raw, re.S)
            stars = raw.count('\u2605')
            lab = norm(re.sub(r'<span class="(bname|chip[^"]*|stars|mkpill)"[^>]*>.*?</span>', '', raw, flags=re.S))
            lab = norm(re.sub(r'<[^>]+>', '', lab))
            return lab, (norm(re.sub(r'<[^>]+>', '', name.group(1))) if name else ''), stars
    return '', '', 0


def units_of_block(text, cid, sec):
    root = parse(text, [], cid)
    out, run, sub = [], [], None

    def flush():
        if run:
            raw = text[run[0].start:run[-1].end]
            if plain(raw).strip() or MATH.search(raw):
                out.append({'type': 'prose', 'raw': raw, 'sub': sub, 'ids': re.findall(r'\bid="([^"]+)"', MATH.sub('', raw))})
            del run[:]

    for n in root.children:
        cls = n.cls()
        if n.tag == 'h3':
            continue
        if n.tag == 'h4':
            flush()
            sub = n.attrs.get('id') or norm(plain(text[n.start:n.end]))
            continue
        raw = text[n.start:n.end]
        if n.tag == 'div' and 'box' in cls:
            flush()
            k = kind(n)
            lab, name, stars = label_text(text, n)
            u = {'type': k, 'raw': raw, 'sub': sub, 'label': lab, 'title': name, 'stars': stars, 'el_id': n.attrs.get('id'),
                 'areas': n.attrs.get('data-area', '').split(), 'ids': re.findall(r'\bid="([^"]+)"', MATH.sub('', raw))}
            if k == 'exer':
                det = [c for c in n.children if c.tag == 'details']
                st_end = det[0].start if det else n.close_start
                u['statement'] = text[n.open_end:st_end]
                u['hints'] = [text[c.start:c.end] for c in det if 'hint' in c.cls()]
                u['solution'] = ''.join(text[c.start:c.end] for c in det if 'sol' in c.cls())
                u['uses'] = refs(''.join(re.findall(r'<p class="uses">.*?</p>', u['statement'], re.S)))
            out.append(u)
        elif n.tag == 'div' and 'qc' in cls:
            flush()
            out.append({'type': 'qc', 'raw': raw, 'sub': sub, 'ids': re.findall(r'\bid="([^"]+)"', MATH.sub('', raw))})
        elif n.tag == 'figure' or (n.tag == 'div' and 'tablewrap' in cls):
            flush()
            out.append({'type': 'figure' if n.tag == 'figure' else 'table', 'raw': raw, 'sub': sub,
                        'ids': re.findall(r'\bid="([^"]+)"', MATH.sub('', raw))})
        else:
            run.append(n)
    flush()
    return out


def build(ref, keep_raw=False):
    page = git_show(ref, 'index.html')
    data = json.loads(re.search(r'<script id="guide-data" type="application/json">(.*?)</script>', page, re.S).group(1))
    units, order, id2unit = [], 0, {}
    for ci, c in enumerate(data['ch']):
        obj = json.loads(git_show(ref, 'ch/%s.json' % c['id']))
        part = data['parts'][c['p']] if c['p'] >= 0 else None
        cnt = {}
        last_thm = None
        for bi, b in enumerate(obj['blocks']):
            sec = b.get('i')
            text = to_text(b['c'])
            for u in units_of_block(text, c['id'], sec):
                k = u['type']
                home = sec or c['id']
                cnt[(home, k)] = cnt.get((home, k), 0) + 1
                uid = u.get('el_id') or '%s~%s%d' % (home, k, cnt[(home, k)])
                if k == 'prf' and last_thm and not u.get('el_id'):
                    cnt[(last_thm, 'proof')] = cnt.get((last_thm, 'proof'), 0) + 1       # a result can have two proofs
                    uid = last_thm + '~proof' + (str(cnt[(last_thm, 'proof')]) if cnt[(last_thm, 'proof')] > 1 else '')
                sub = 'drill' if u.get('label', '').startswith('Drill') else None
                if k == 'exer' and not sub:
                    sub = 'workbook' if c['id'] == 'appE' else ('book-problem' if (sec or '').endswith('-books') else 'problem')
                m = measure(u['raw'])
                rec = {
                    'id': uid, 'order': order, 'type': k, 'subtype': sub,
                    'old_url': '#' + (u.get('el_id') or (u['ids'][0] if u['ids'] else home)),
                    'label': u.get('label', ''), 'title': u.get('title', ''),
                    'chapter': c['id'], 'chapter_label': c['l'], 'chapter_index': ci,
                    'part': part['r'] if part else '', 'section': sec, 'section_title': b.get('t'), 'subsection': u['sub'], 'block': bi,
                    'source': obj.get('src', ''), 'fingerprint': fp(u['raw']), 'ids': u['ids'],
                    'words': m['words'], 'inline_formulas': m['inline'], 'display_formulas': m['display'],
                    'stars': u.get('stars', 0), 'areas': u.get('areas', []),
                }
                if k == 'exer':
                    sm = measure(u['solution'])
                    subparts = len(set(re.findall(r'\(([a-h])\)', plain(u['statement']))))
                    rec.update({'fp_statement': fp(u['statement']), 'fp_hints': [fp(h) for h in u['hints']], 'fp_solution': fp(u['solution']),
                                'hints': len(u['hints']), 'has_solution': bool(u['solution']), 'subparts': subparts, 'builds_on': u['uses'],
                                'refs_statement': refs(u['statement']), 'refs_solution': refs(''.join(u['hints']) + u['solution'])})
                    if sub == 'drill':
                        ex = min(5.0, 2.0 + sm['words'] / 60.0)
                    elif u.get('stars'):
                        ex = min(60.0, {1: 10, 2: 20, 3: 35}[u['stars']] + 4 * max(0, subparts - 1))
                    else:
                        ex = min(40.0, 8.0 + sm['words'] / 25.0)
                    rec['minutes'] = {'reading': 0.0, 'derivation': 0.0, 'exercise': round(ex, 1)}
                    rec['difficulty'] = u.get('stars') or (1 if sub == 'drill' else 2)
                else:
                    rec['refs_body'] = refs(u['raw'])
                    r = read_min(m)
                    if k in ('ex', 'prf'):
                        rec['minutes'] = {'reading': 0.0, 'derivation': round(max(3.0, 2 * r), 1), 'exercise': 0.0}
                    elif k == 'qc':
                        rec['minutes'] = {'reading': 0.0, 'derivation': 0.0, 'exercise': 2.0}
                    else:
                        rec['minutes'] = {'reading': round(r, 1), 'derivation': 0.0, 'exercise': 0.0}
                if k == 'prf':
                    rec['proves'] = last_thm
                if keep_raw:
                    rec['_raw'] = u['raw']
                    for piece in ('statement', 'hints', 'solution'):
                        if piece in u:
                            rec['_' + piece] = u[piece]
                last_thm = uid if k == 'thm' else (last_thm if k == 'prf' else None)
                units.append(rec)
                for i in u['ids']:
                    id2unit.setdefault(i, uid)
                order += 1
        for b in obj['blocks']:
            if 'i' in b:
                id2unit.setdefault(b['i'], '@' + b['i'])
        id2unit.setdefault(c['id'], '@' + c['id'])
    pos = dict((u['id'], u) for u in units)
    chap_of_anchor = {}
    for u in units:
        for i in u['ids']:
            chap_of_anchor.setdefault(i, u['chapter_index'])
    for ci, c in enumerate(data['ch']):
        chap_of_anchor.setdefault(c['id'], ci)
        for s in c.get('secs', []):
            chap_of_anchor.setdefault(s[0], ci)
    for p in data['parts']:
        chap_of_anchor.setdefault(p['id'], -1)
    for u in units:                                   # classify every reference by where it points
        edges = []
        for where in ('refs_statement', 'refs_solution', 'refs_body'):
            for t in u.get(where, []):
                ti = chap_of_anchor.get(t)
                tu = pos.get(id2unit.get(t, ''))
                if ti is None:
                    rel = 'unresolved'
                elif ti < 0:
                    rel = 'part'
                elif ti < u['chapter_index']:
                    rel = 'earlier-module'
                elif ti > u['chapter_index']:
                    rel = 'later-module'
                else:
                    rel = 'same-module-later' if (tu and tu['order'] > u['order']) else 'same-module-earlier'
                edges.append({'to': t, 'in': where[5:], 'relation': rel})
        u['edges'] = edges
    return data, units


def main(argv):
    ref, out = 'HEAD', os.path.join(ROOT, 'course', 'inventory.json')
    a = argv[1:]
    while a:
        if a[0] == '--ref':
            ref, a = a[1], a[2:]
        elif a[0] == '--out':
            out, a = a[1], a[2:]
        else:
            raise SystemExit(__doc__)
    data, units = build(ref)
    sha = subprocess.check_output(['git', '-C', ROOT, 'rev-parse', ref]).decode().strip()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, 'w', encoding='utf-8') as f:
        json.dump({'ref': sha, 'chapters': [{'id': c['id'], 'label': c['l'], 'title': c['t'], 'part': c['p']} for c in data['ch']],
                   'units': units}, f, ensure_ascii=False, separators=(',', ':'))
    ids = [u['id'] for u in units]
    print('inventory of %s: %d units in %d chapters, %d duplicate unit ids' % (sha[:7], len(units), len(data['ch']), len(ids) - len(set(ids))))
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
