#!/usr/bin/env python3
"""Convert chapter files between the site's JSON (ch/*.json) and an editable text form (src/*.src.html).

The site stores each chapter as {"id", "src", "blocks": [{"i", "t", "c": [...]}]} where "c" mixes HTML strings
with formula tokens [tex, display(0|1), trailing punctuation]. That is hard to edit by hand, so this tool
writes the same content as text:

    @@id m1
    @@src Source: MIT notes, Chapter 1
    @@block
    <p class="lead">...</p>
    @@block i=m1-why
    @@title Why go beyond vector calculus?
    <h3 id="m1-why">...</h3>
    <p>Inline formula \u27e6f(x+dx)\u27e7, and a displayed one:</p>
    \u27eaf(x+dx)-f(x)=f'(x)[dx]\u27eb

Formulas: \u27e6 ... \u27e7 is inline, \u27ea ... \u27eb is displayed. Punctuation typed right after the closing bracket
( . , : ? ) and the pairs ). ), ): .) ) is glued to the formula so a line never breaks between them.
Type \u00a6 after the bracket (or after the glued punctuation) to stop the gluing.

Usage:
    python3 tools/chsrc.py dump  [ids...]     ch/ID.json -> src/ID.src.html   (all chapters when no id is given)
    python3 tools/chsrc.py build [ids...]     src/ID.src.html -> ch/ID.json
    python3 tools/chsrc.py roundtrip          prove dump+build reproduces every ch/*.json byte for byte
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CH = os.path.join(ROOT, 'ch')
SRC = os.path.join(ROOT, 'src')

IL, IR, DL, DR, STOP = '\u27e6', '\u27e7', '\u27ea', '\u27eb', '\u00a6'
PUNCT = ['):', '),', ').', '.)', ')', '.', ',', ':', '?']   # longest first


def absorb(s):
    """The punctuation the parser would glue to a formula when the text after it starts with s."""
    for p in PUNCT:
        if s.startswith(p):
            return p
    return ''


def dumps(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(',', ':'))


def to_text(tokens):
    out = []
    n = len(tokens)
    for k, tok in enumerate(tokens):
        if isinstance(tok, str):
            for ch in (IL, IR, DL, DR, STOP):
                if ch in tok:
                    raise ValueError('reserved character %r in text' % ch)
            if k > 0 and isinstance(tokens[k - 1], str):
                out.append(STOP + STOP)          # keeps two neighbouring strings apart
            out.append(tok)
            continue
        tex, disp = tok[0], tok[1]
        punct = tok[2] if len(tok) > 2 else ''
        for ch in (IL, IR, DL, DR, STOP):
            if ch in tex:
                raise ValueError('reserved character %r in formula' % ch)
        if disp not in (0, 1) or len(tok) > 3:
            raise ValueError('unexpected formula token %r' % (tok,))
        out.append((DL if disp else IL) + tex + (DR if disp else IR) + punct)
        nxt = tokens[k + 1] if k + 1 < n else ''
        follow = nxt if isinstance(nxt, str) else ''
        if absorb(punct + follow[:2]) != punct or (len(tok) > 2 and punct == ''):
            out.append(STOP + ('0' if (len(tok) > 2 and punct == '') else ''))
    return ''.join(out)


def to_tokens(text):
    toks, buf, i, n = [], [], 0, len(text)

    def flush():
        if buf:
            toks.append(''.join(buf))
            del buf[:]

    while i < n:
        ch = text[i]
        if ch in (IL, DL):
            close = IR if ch == IL else DR
            j = text.find(close, i + 1)
            if j < 0:
                raise ValueError('formula opened at offset %d is never closed: %r' % (i, text[i:i + 60]))
            tex = text[i + 1:j]
            if any(c in tex for c in (IL, DL, IR, DR)):
                raise ValueError('nested formula brackets near %r' % text[i:i + 60])
            flush()
            i = j + 1
            punct = absorb(text[i:i + 2])
            i += len(punct)
            tok = [tex, 1 if ch == DL else 0]
            if punct:
                tok.append(punct)
            if i < n and text[i] == STOP and text[i:i + 2] != STOP + STOP:
                i += 1
                if i < n and text[i] == '0' and not punct:
                    tok.append('')
                    i += 1
            toks.append(tok)
        elif ch == STOP and text[i:i + 2] == STOP + STOP:
            flush()
            toks.append(None)                      # boundary between two strings
            i += 2
        elif ch in (IR, DR):
            raise ValueError('stray closing formula bracket at offset %d: %r' % (i, text[max(0, i - 40):i + 20]))
        else:
            buf.append(ch)
            i += 1
    flush()
    return [t for t in toks if t is not None]


def dump_chapter(cid):
    d = json.load(open(os.path.join(CH, cid + '.json'), encoding='utf-8'))
    extra = set(d) - {'id', 'src', 'blocks'}
    if extra:
        raise ValueError('%s: unexpected keys %s' % (cid, extra))
    lines = ['@@id ' + d['id'], '@@src ' + d['src'].replace('\n', '\\n')]
    for b in d['blocks']:
        extra = set(b) - {'i', 't', 'c'}
        if extra:
            raise ValueError('%s: unexpected block keys %s' % (cid, extra))
        order = ''.join(k for k in b)                      # key order differs between files, keep it
        lines.append('@@block' + (' i=' + b['i'] if 'i' in b else '') + ('' if order in ('cit', 'c') else ' order=' + order))
        if 't' in b:
            lines.append('@@title ' + b['t'])
        body = to_text(b['c'])
        if '\n@@' in '\n' + body:
            raise ValueError('%s: a content line starts with @@' % cid)
        lines.append(body)
    return '\n'.join(lines) + '\n'


def build_chapter(text):
    if not text.endswith('\n'):
        text += '\n'
    lines = text[:-1].split('\n')
    d = {}
    blocks, cur, body = [], None, []

    def close():
        if cur is not None:
            cur['c'] = to_tokens('\n'.join(body))
            blocks.append(cur)

    k = 0
    while k < len(lines):
        ln = lines[k]
        if ln.startswith('@@id '):
            d['id'] = ln[5:]
        elif ln == '@@src' or ln.startswith('@@src '):          # the source line may be empty
            d['src'] = ln[6:].replace('\\n', '\n')
        elif ln.startswith('@@block'):
            close()
            cur, body = {}, []
            for part in ln[7:].split():
                if part.startswith('i='):
                    cur['i'] = part[2:]
                elif part.startswith('order='):
                    cur['_order'] = part[6:]
                else:
                    raise ValueError('bad block header: ' + ln)
            if k + 1 < len(lines) and lines[k + 1].startswith('@@title '):
                cur['t'] = lines[k + 1][8:]
                k += 1
        elif ln.startswith('@@'):
            raise ValueError('unknown directive: ' + ln)
        else:
            if cur is None:
                raise ValueError('content before the first @@block')
            body.append(ln)
        k += 1
    close()
    out = {'id': d['id'], 'src': d['src'], 'blocks': []}
    for b in blocks:
        nb = {}
        for key in b.get('_order', 'cit'):
            if key in b:
                nb[key] = b[key]
        if set(nb) != set(b) - {'_order'}:
            raise ValueError('block order= does not list every key: %r' % (b.get('_order'),))
        out['blocks'].append(nb)
    return out


def all_ids():
    return sorted(f[:-5] for f in os.listdir(CH) if f.endswith('.json'))


def main(argv):
    if len(argv) < 2 or argv[1] not in ('dump', 'build', 'roundtrip'):
        print(__doc__)
        return 2
    cmd, ids = argv[1], argv[2:] or all_ids()
    if cmd == 'dump':
        os.makedirs(SRC, exist_ok=True)
        for cid in ids:
            with open(os.path.join(SRC, cid + '.src.html'), 'w', encoding='utf-8', newline='\n') as f:
                f.write(dump_chapter(cid))
        print('dumped %d chapter(s) to src/' % len(ids))
    elif cmd == 'build':
        for cid in ids:
            text = open(os.path.join(SRC, cid + '.src.html'), encoding='utf-8').read()
            obj = build_chapter(text)
            if obj['id'] != cid:
                raise ValueError('%s: @@id says %s' % (cid, obj['id']))
            with open(os.path.join(CH, cid + '.json'), 'w', encoding='utf-8', newline='\n') as f:
                f.write(dumps(obj))
        print('built %d chapter(s) into ch/' % len(ids))
    else:
        bad = 0
        for cid in all_ids():
            raw = open(os.path.join(CH, cid + '.json'), encoding='utf-8', newline='').read()
            again = dumps(build_chapter(dump_chapter(cid)))
            if again != raw:
                bad += 1
                k = next((i for i, (a, b) in enumerate(zip(raw, again)) if a != b), min(len(raw), len(again)))
                print('MISMATCH %s at %d\n  file : %r\n  again: %r' % (cid, k, raw[max(0, k - 60):k + 60], again[max(0, k - 60):k + 60]))
        print('roundtrip: %d chapters, %d mismatches' % (len(all_ids()), bad))
        return 1 if bad else 0
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv))
