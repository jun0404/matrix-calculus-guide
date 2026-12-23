#!/usr/bin/env python3
"""Tidy a module after items moved out of it.

The build leaves one line "X: now in Module Y" for every moved item. Many such lines in a row make a page that looks
empty. This step keeps every line, because old addresses and the tests use them, but

  * inside a section that still has content, all lines of the section go into one closed list at its end, together
    with sub-headings and connecting sentences that have nothing left under them,
  * a section with nothing left disappears from the contents. Its heading and its list go to a last section,
    "Where the moved items are now".

A new introduction in course/intros/<chapter>.src.html replaces the old one, which is kept in the last section.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chsrc import ROOT, to_text, to_tokens

TITLES = json.load(open(os.path.join(ROOT, 'course', 'intros', 'titles.json'), encoding='utf-8'))      # sections whose main content moved
NOTE = re.compile(r'<p class="uses" data-moved="[^"]*">.*?</p>\s*', re.S)
WORDS = lambda h: len(re.sub(r'<[^>]+>', ' ', h).split())


def listing(notes, extra=''):
    """One closed list for the lines in notes."""
    seen = []
    for n in notes:
        for m in re.findall(r'now in <a[^>]*>([^<]+)</a>', n):
            if m not in seen:
                seen.append(m)
    seen.sort()
    where = seen[0] if len(seen) == 1 else ', '.join(seen[:-1]) + ' and ' + seen[-1]
    where = where if len(seen) == 1 else 'Modules ' + where.replace('Module ', '')
    head = 'One item of this section is now in %s' % where if len(notes) == 1 else '%d items of this section are now in %s' % (len(notes), where)
    return '<details class="ans moved"><summary>%s</summary><div>\n%s%s</div></details>\n' % (head, extra, ''.join(notes))


def fold(cid, blocks):
    """Returns (new blocks, ids of the sections that left the contents, id and title of the last section or None)."""
    out, gone, tail = [], [], []
    for b in blocks:
        t = to_text(b['c'])
        if 'i' not in b:
            p = os.path.join(ROOT, 'course', 'intros', cid + '.src.html')
            if os.path.exists(p):
                tail.append('<h4>The first introduction</h4>\n<details class="ans moved"><summary>The introduction of this module before its first sections moved</summary><div>\n%s</div></details>\n' % t)
                b = dict(b, c=to_tokens(open(p, encoding='utf-8').read()))
            out.append(b); continue
        if not NOTE.search(t):
            out.append(b); continue
        h3 = re.match(r'\s*<h3[^>]*>.*?</h3>\s*', t, re.S).group(0)
        rest = t[len(h3):]
        parts = re.split(r'(?=<h4\b)', rest)                                  # pieces under one sub-heading
        kept, notes, loose = [], [], []
        for p in parts:
            ns = NOTE.findall(p); body = NOTE.sub('', p)
            hd = re.match(r'<h4\b.*?</h4>\s*', body, re.S)
            inner = body[hd.end():] if hd else body
            if ns and '<div class="box' not in inner and WORDS(inner) < 120:
                if hd or inner.strip():
                    loose.append(body.strip())
                notes += ns
            else:
                kept.append(body); notes += ns
        body = ''.join(kept).strip()
        extra = '<div class="movedrest">\n%s\n</div>\n' % '\n'.join(loose) if any(re.sub(r'<h4\b.*?</h4>', '', x, flags=re.S).strip() for x in loose) else \
                ''.join(re.findall(r'<h4[^>]*\bid="[^"]*"[^>]*>.*?</h4>', '\n'.join(loose), re.S))
        if body:
            if b['i'] in TITLES:
                h3 = re.sub(r'(<h3[^>]*>).*?(</h3>)', lambda m: m.group(1) + TITLES[b['i']] + m.group(2), h3, flags=re.S); b = dict(b, t=TITLES[b['i']])
            out.append(dict(b, c=to_tokens(h3 + body + '\n' + listing(notes, extra))))
        else:
            gone.append(b['i'])
            tail.append(re.sub(r'<h3([^>]*)>(.*?)</h3>', r'<h4\1>\2</h4>', h3, flags=re.S) + listing(notes, extra))
    last = None
    if tail:
        last = (cid + '-moved', 'Where the moved items are now')
        intro = [x for x in tail if x.startswith('<h4>The first introduction')]
        rest = [x for x in tail if x not in intro]
        html = '<h3 id="%s">%s</h3>\n<p>Every item that left this module kept its number and its address. The lists below lead to the new places.</p>\n%s' % (last[0], last[1], ''.join(rest + intro))
        out.append({'i': last[0], 't': last[1], 'c': to_tokens(html)})
    return out, gone, last
