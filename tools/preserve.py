#!/usr/bin/env python3
"""Preservation check: every unit of the baseline (main) must still be present in the working tree.

    python3 tools/preserve.py

For each of the original units the check looks for its exact text, first in its old chapter, then in the rebuilt
module that course/placements.json names. A unit that was restructured (a split, a folded table) must still have
every formula and every text fragment present across its old chapter and its new module. Anything else is lost.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chsrc import ROOT, CH, to_text
from check import MATH
import inventory
from course import atoms
import arrange

norm = lambda s: re.sub(r'\s+', ' ', s).strip()
_, units = inventory.build('c41a604d52b45d4794bc3262bc7c21df94cd8e14', keep_raw=True)
pl = json.load(open(os.path.join(ROOT, 'course', 'placements.json'), encoding='utf-8'))
cache = {}


def chapter(cid):
    if cid not in cache:
        obj = json.load(open(os.path.join(CH, cid + '.json'), encoding='utf-8'))
        full = '\n'.join(to_text(b['c']) for b in obj['blocks'])
        cache[cid] = (norm(full), set(re.sub(r'\s+', '', m.group(0)[1:-1]) for m in MATH.finditer(full)),
                      re.sub(r'\s+', ' ', re.sub(r'<[^>]+>|[\u27e6\u27ea][^\u27e7\u27eb]*[\u27e7\u27eb][.,:?)]*', ' ', full)))
    return cache[cid]


count = {'in place, unchanged': 0, 'moved, unchanged': 0, 'restructured, every piece present': 0, 'LOST': 0}
lost = []
REPLACED = {'parts-overview': 'rewritten for the new order of the parts (course/intro-parts.src.html)'}
for u in units:
    if u['section'] in REPLACED:
        count['replaced on purpose'] = count.get('replaced on purpose', 0) + 1; continue
    u['_raw'] = arrange.relabel(u['_raw'], u['chapter'])          # part numerals follow the new order
    if '{{mincore}}' in u['_raw']:                                # the corrected duration of the minimal core, computed by tools/studycal.py
        u['_raw'] = u['_raw'].replace('{{mincore}}', re.search(r'A minimal core, (\d+ sessions: \d+ weeks at 5 hours, \d+ weeks at 10 hours)</td>', chapter('intro')[0]).group(1))
    raw = norm(u['_raw'])
    if raw in chapter(u['chapter'])[0]:
        count['in place, unchanged'] += 1
    elif u['id'] in pl and raw in chapter(pl[u['id']]['module'])[0]:
        count['moved, unchanged'] += 1
    else:
        places = [chapter(u['chapter'])] + ([chapter(pl[u['id']]['module'])] if u['id'] in pl else [])
        f, t = atoms(u['_raw'])
        miss = [x for x in f if not any(x in p[1] for p in places)] + [x for x in t if not any(x in p[2] for p in places)]
        if miss:
            count['LOST'] += 1; lost.append((u['id'], u['label'], miss[0][:70]))
        else:
            count['restructured, every piece present'] += 1
for k, v in count.items():
    print('%-36s %d' % (k, v))
for x in lost[:20]:
    print('  LOST', x)
print('preservation: %d original units checked, %d lost' % (len(units), count['LOST']))
sys.exit(1 if count['LOST'] else 0)
