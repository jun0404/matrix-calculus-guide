#!/usr/bin/env python3
"""Check a revised chapter against the version in git, so a rewrite cannot break the site or change the mathematics
that is meant to stay fixed.

    python3 tools/check.py [--base REF] ID [ID...]      (REF defaults to HEAD)

What must hold for every revised chapter:
  1. Same blocks in the same order, with the same section ids and titles.
  2. Every id="..." of the old version still exists, no id is duplicated, and new ids are unused elsewhere.
  3. The numbered labels (Definition, Theorem, Example, Drill, Problem ...) are the same, in the same order.
  4. Theorem and definition boxes are unchanged, character for character.
  5. Every drill and problem keeps its statement (the text before the first hint or solution).
  6. A proof box still follows each theorem it followed before, with the same label (the page reads this to
     show "Full proof", "Sketch" or "Cited").
  7. Every link "#target" points at an id that exists in the guide.
  8. The HTML is well nested.
  9. Prose has no semicolons, en dashes or em dashes (the house style of the guide).
 10. Every drill and problem still has a solution, and every hint and solution has content.
The formulas themselves are checked by tools/katex-check.js.
"""
import json
import os
import re
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chsrc import ROOT, CH, to_text, IL, IR, DL, DR  # noqa: E402

VOID = {'br', 'hr', 'img', 'input', 'meta', 'link', 'wbr', 'col', 'source'}
TAG = re.compile(r'<!--.*?-->|<(/?)([a-zA-Z][\w:-]*)((?:[^<>"\']|"[^"]*"|\'[^\']*\')*)>', re.S)
MATH = re.compile('[%s%s][^%s%s]*[%s%s]' % (IL, DL, IR, DR, IR, DR))
ATTR = re.compile(r'([\w:-]+)\s*=\s*"([^"]*)"')


class Node(object):
    def __init__(self, tag, attrs, start, open_end):
        self.tag, self.attrs, self.start, self.open_end = tag, attrs, start, open_end
        self.close_start = self.end = None
        self.children, self.parent = [], None

    def cls(self):
        return self.attrs.get('class', '').split()

    def walk(self):
        yield self
        for c in self.children:
            for n in c.walk():
                yield n


def parse(text, errors, where):
    """A small tree of the HTML in text. Formulas are masked first so that their content is never read as tags."""
    masked = MATH.sub(lambda m: m.group(0)[0] + 'x' * (len(m.group(0)) - 2) + m.group(0)[-1], text)
    root = Node('#root', {}, 0, 0)
    stack = [root]
    for m in TAG.finditer(masked):
        if m.group(0).startswith('<!--'):
            continue
        closing, tag, rest = m.group(1), m.group(2).lower(), m.group(3)
        if closing:
            if stack[-1].tag != tag:
                errors.append('%s: </%s> closes <%s> near %r' % (where, tag, stack[-1].tag, text[max(0, m.start() - 70):m.start() + 20]))
                if any(n.tag == tag for n in stack[1:]):
                    while stack[-1].tag != tag:
                        stack.pop()
                else:
                    continue
            node = stack.pop()
            node.close_start, node.end = m.start(), m.end()
        else:
            node = Node(tag, dict(ATTR.findall(rest)), m.start(), m.end())
            node.parent = stack[-1]
            stack[-1].children.append(node)
            if tag in VOID or rest.rstrip().endswith('/'):
                node.close_start = node.end = m.end()
            else:
                stack.append(node)
    for n in stack[1:]:
        errors.append('%s: <%s> is never closed (opened near %r)' % (where, n.tag, text[n.start:n.start + 70]))
    stray = re.sub(TAG, '', masked)
    if '<' in stray or '>' in stray:
        k = stray.find('<') if '<' in stray else stray.find('>')
        errors.append('%s: a bare < or > in text near %r (write &lt; &gt;, or \\lt \\gt inside a formula)' % (where, stray[max(0, k - 50):k + 30]))
    return root


def inner(text, node):
    return text[node.open_end:node.close_start]


def label_of(text, box):
    for c in box.children:
        if c.tag == 'div' and 'label' in c.cls():
            return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', inner(text, c))).strip()
    return None


def boxes(text, root):
    return [n for n in root.walk() if n.tag == 'div' and 'box' in n.cls() and n.close_start is not None]


def kind(box):
    for k in ('thm', 'def', 'prf', 'exer', 'ex', 'study', 'rmk', 'goal', 'take', 'warn', 'note'):
        if k in box.cls():
            return k
    return '?'


def statement(text, box):
    """The part of a drill or problem before its first hint, answer or solution."""
    for c in box.children:
        if c.tag == 'details':
            return text[box.open_end:c.start]
    return inner(text, box)


def next_sibling(node):
    sib = node.parent.children
    k = sib.index(node)
    return sib[k + 1] if k + 1 < len(sib) else None


def prose(text):
    t = re.sub(r'<(pre|code|svg|style)\b.*?</\1>', ' ', text, flags=re.S)
    t = MATH.sub(' ', t)
    t = re.sub(r'<[^>]+>', ' ', t)
    return re.sub(r'&[a-zA-Z#0-9]+;', ' ', t)


def words(text):
    return len(prose(text).split())


def chapter_text(obj):
    return [to_text(b['c']) for b in obj['blocks']]


def load_base(cid, ref):
    raw = subprocess.check_output(['git', '-C', ROOT, 'show', '%s:ch/%s.json' % (ref, cid)])
    return json.loads(raw.decode('utf-8'))


def global_ids(skip):
    """Every anchor that exists in the guide: ids in chapters other than `skip`, chapter ids, part ids."""
    ids = {}
    for f in os.listdir(CH):
        cid = f[:-5]
        obj = json.load(open(os.path.join(CH, f), encoding='utf-8'))
        ids.setdefault(cid, cid)
        if cid in skip:
            continue
        for b in obj['blocks']:
            if 'i' in b:
                ids.setdefault(b['i'], cid)
            for tok in b['c']:
                if isinstance(tok, str):
                    for m in re.finditer(r'\bid="([^"]+)"', tok):
                        ids.setdefault(m.group(1), cid)
    page = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    m = re.search(r'<script id="guide-data" type="application/json">(.*?)</script>', page, re.S)
    data = json.loads(m.group(1))
    for p in data.get('parts', []):
        ids.setdefault(p['id'], '#part')
    for k in data.get('ids', {}):
        ids.setdefault(k, '#index')
    return ids


def check(cid, ref):
    errors, notes = [], []
    new = json.load(open(os.path.join(CH, cid + '.json'), encoding='utf-8'))
    old = load_base(cid, ref)
    if [(b.get('i'), b.get('t')) for b in new['blocks']] != [(b.get('i'), b.get('t')) for b in old['blocks']]:
        errors.append('%s: the list of blocks (section ids and titles) changed' % cid)
        return errors, notes
    if new['id'] != old['id'] or new['src'] != old['src']:
        errors.append('%s: chapter id or source line changed' % cid)
    others = global_ids({cid})
    seen = {}
    w_old = w_new = 0
    for bi, (tn, to) in enumerate(zip(chapter_text(new), chapter_text(old))):
        where = '%s block %d' % (cid, bi)
        rn, ro = parse(tn, errors, where), parse(to, [], where)
        w_old += words(to)
        w_new += words(tn)
        # 2. ids
        ids_new = re.findall(r'\bid="([^"]+)"', MATH.sub('', tn))
        ids_old = re.findall(r'\bid="([^"]+)"', MATH.sub('', to))
        for i in ids_new:
            if (i in seen and seen[i] != bi) or ids_new.count(i) > max(1, ids_old.count(i)):
                msg = '%s: id "%s" is used twice' % (where, i)
                if msg not in errors:
                    errors.append(msg)             # duplicates already in the old version are left alone
            seen[i] = bi
            if i not in ids_old and i in others:
                errors.append('%s: new id "%s" already exists in chapter %s' % (where, i, others[i]))
        for i in ids_old:
            if i not in ids_new:
                errors.append('%s: id "%s" was removed' % (where, i))
        # 3 to 6. boxes
        bn, bo = boxes(tn, rn), boxes(to, ro)
        ln = [(kind(b), label_of(tn, b)) for b in bn if kind(b) in ('thm', 'def', 'ex', 'exer', 'prf')]
        lo = [(kind(b), label_of(to, b)) for b in bo if kind(b) in ('thm', 'def', 'ex', 'exer', 'prf')]
        numbered = lambda seq: [x for x in seq if x[1] and re.match(r'^(Definition|Theorem|Proposition|Lemma|Corollary|Example|Drill|Problem|Exercise|Proof|Stated)', x[1])]
        if numbered(ln) != numbered(lo):
            a, b = numbered(lo), numbered(ln)
            k = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), min(len(a), len(b)))
            errors.append('%s: numbered boxes differ from position %d: was %r, now %r' % (where, k, a[k:k + 2], b[k:k + 2]))
        by_id_new = dict((b.attrs.get('id'), b) for b in bn if b.attrs.get('id'))
        for b in bo:
            k, bid = kind(b), b.attrs.get('id')
            if k in ('thm', 'def'):
                match = by_id_new.get(bid) if bid else next((x for x in bn if kind(x) == k and label_of(tn, x) == label_of(to, b)), None)
                if match is None:
                    errors.append('%s: %s box %r is missing' % (where, k, bid or label_of(to, b)))
                    continue
                if inner(tn, match) != inner(to, b):
                    errors.append('%s: the statement of %r changed (theorem and definition boxes are frozen)' % (where, label_of(to, b)))
                if k == 'thm':
                    po, pn = next_sibling(b), next_sibling(match)
                    if po is not None and 'prf' in po.cls():
                        if pn is None or 'prf' not in pn.cls():
                            errors.append('%s: the proof no longer follows %r directly' % (where, label_of(to, b)))
                        elif label_of(tn, pn) != label_of(to, po):
                            errors.append('%s: the proof label after %r changed' % (where, label_of(to, b)))
                    elif pn is not None and 'prf' in pn.cls():
                        errors.append('%s: %r gained a proof box, which changes its "Cited" tag' % (where, label_of(to, b)))
            elif k == 'exer':
                match = by_id_new.get(bid)
                if match is None:
                    errors.append('%s: problem %r is missing' % (where, bid or label_of(to, b)))
                    continue
                if statement(tn, match) != statement(to, b):
                    errors.append('%s: the statement of %r changed (problem statements are frozen)' % (where, label_of(to, b)))
                kinds_old = [c.attrs.get('class') for c in b.children if c.tag == 'details']
                kinds_new = [c.attrs.get('class') for c in match.children if c.tag == 'details']
                if 'sol' in kinds_old and 'sol' not in kinds_new:
                    errors.append('%s: %r lost its solution' % (where, label_of(to, b)))
        for n in rn.walk():
            if n.tag == 'details':
                if not n.children or n.children[0].tag != 'summary':
                    errors.append('%s: a <details> without a <summary> first' % where)
                body = prose(tn[n.children[0].end:n.close_start]) if n.children else ''
                has_math = bool(MATH.search(tn[n.open_end:n.close_start])) or '<pre' in tn[n.open_end:n.close_start]
                if not body.strip() and not has_math:
                    errors.append('%s: an empty hint, answer or solution' % where)
        # 7. links
        for m in re.finditer(r'href="#([^"]+)"', MATH.sub('', tn)):
            t = m.group(1)
            if t not in PAGE and t not in others and t not in seen and t not in re.findall(r'\bid="([^"]+)"', ''.join(chapter_text(new))):
                errors.append('%s: link to "#%s" has no target' % (where, t))
        # 9. house style
        p = prose(tn)
        for ch, name in ((';', 'semicolon'), ('\u2014', 'em dash'), ('\u2013', 'en dash')):
            if ch in p:
                k = p.find(ch)
                errors.append('%s: %s in prose near %r' % (where, name, re.sub(r'\s+', ' ', p[max(0, k - 60):k + 20])))
    notes.append('%s: %d -> %d words of prose (%+d%%)' % (cid, w_old, w_new, round(100.0 * (w_new - w_old) / max(1, w_old))))
    return errors, notes


PAGE = set(re.findall(r'<(?:span|section|div|h\d)[^>]*\bid=\\?"(part-[^"\\]+)', open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()))      # anchors of the start page


def main(argv):
    args, ref = argv[1:], 'HEAD'
    if args[:1] == ['--base']:
        ref, args = args[1], args[2:]
    if not args:
        print(__doc__)
        return 2
    bad = 0
    for cid in args:
        errors, notes = check(cid, ref)
        for n in notes:
            print(n)
        for e in errors:
            print('  FAIL ' + e)
        bad += len(errors)
    print('check: %d chapter(s), %d problem(s)' % (len(args), bad))
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
