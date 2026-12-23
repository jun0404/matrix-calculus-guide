#!/usr/bin/env python3
"""Every link that prints a label ("Theorem 22.2") must point at the item with that label, and every link needs a target."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chsrc import ROOT, CH, to_text
page = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
D = json.loads(re.search(r'<script id="guide-data" type="application/json">(.*?)</script>', page, re.S).group(1))
lab, T, ids = {}, {}, set(re.findall(r'\bid="([^"]+)"', page)) | set(p['id'] for p in D['parts'])
dup = []
for c in D['ch']:
    lab[c['id']] = c['l']; ids.add(c['id'])
    T[c['id']] = t = '\n'.join(to_text(b['c']) for b in json.load(open(os.path.join(CH, c['id'] + '.json'), encoding='utf-8'))['blocks'])
    ids |= set(re.findall(r'\bid="([^"]+)"', t)) | set(s[0] for s in c['secs'])
    for m in re.finditer(r'<div class="box (?:thm|def|ex|exer)\b[^"]*"([^>]*)><div class="label">(.*?)</div>', t, re.S):
        i = re.search(r'\bid="([^"]+)"', m.group(1))
        if i:
            lab[i.group(1)] = re.sub(r'\s+', ' ', re.sub(r'<span class="(?:chip[^"]*|stars|bname|mkpill)"[^>]*>.*?</span>|<[^>]+>', '', m.group(2), flags=re.S)).strip()
n = bad = dead = 0
for c, t in T.items():
    t = re.sub(r'<p class="uses" data-moved.*?</p>', '', t, flags=re.S)
    for m in re.finditer(r'<a class="ref" href="#([^"]+)">(.*?)</a>', t, re.S):
        i, s = m.groups(); n += 1
        if i not in ids:
            dead += 1; print('  NO TARGET', c, i)
        k = re.match(r'((?:Definition|Theorem|Lemma|Proposition|Corollary|Example|Problem|Drill|Axiom|Module) [\w.]*\d)', s)
        if k and lab.get(i) and re.match(r'\w+ [\w.]*\d', lab[i]) and not lab[i].startswith(k.group(1)):
            bad += 1; print('  WRONG LABEL', c, i, 'prints', s, 'is', lab[i])
print('labels: %d links checked, %d wrong labels, %d without a target' % (n, bad, dead))
sys.exit(1 if bad or dead else 0)
