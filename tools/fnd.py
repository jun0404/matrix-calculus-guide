#!/usr/bin/env python3
"""Compact source for mathematical text, compiled to the editable chapter form of tools/chsrc.py.

Two kinds of files use it:

    course/openings/<chapter id>.txt    the opening section of an existing module: definitions first, then lemmas and
                                        propositions with full proofs. It is inserted before the first section.
    course/core/<module id>.txt         a complete new module.
    course/extra/<chapter id>.txt       new sections for an existing module ("problems: 12" continues its problem numbers after 12,
                                        "items: 65.A" numbers new statements 65.A.1, "before: <section id>" gives the place, "before: end" means the end)

Format. The first line is "# <chapter id> <number>". A blank line separates paragraphs. A line that starts with
"- " or "1. " makes a list. $...$ is an inline formula, $$...$$ a displayed one. **...** is a key term, *...* is
emphasis.
[[id]] links to an item and prints its label, looked up in the course, so a reference can never name the wrong
number. [[.slug]] is an item of the same file, [[id|text]] prints the given text. Commands, each on its own line:

    === slug | Section title        a new section (new modules only, the opening has one section)
    === after:<box id>              (course/extra only) the text stands directly behind that box of the existing module
    :def slug | Name                also :prop :lem :thm :cor :axiom :ex
    :proof                          the end sign is added
    :check question                 followed by :answer
    :problem slug | Name | stars    followed by the statement, :hint (any number), :sol
    :drill slug | Name              the same for a short calculation. The drills of a core module stand in their own
                                    file course/core/<module id>.drills, under "=== slug" of the section they belong
                                    to, and are placed at the end of that section, before the study notes
    :goal  :note Title  :memo       boxes: goals, a note, what to memorize
    :text                           back to ordinary text

Graduate lessons use these too.

    :unit                           the opening box of a graduate unit. One "key: text" per line, keys: question, target,
                                    needs, later, counter, use, ready, next
    :gloss                          the symbols of a lesson. One "symbol | type | normalization | first defined | meaning" per line
    :lab name | Title               an interactive experiment. The text below it is what a reader sees without scripts
    :paper Title                    a paper view for a seminar. One "Label: text" per line
    :prove                          the box "What can I now prove?" of a research module
    :table Caption                  one row per line, cells separated by " | ", first row is the head
    :code Title                     a program listing (folded), taken literally
    :rubric  :wrong                 after :sol, a marking guide and a common wrong proof (folded)
    :hyps                           after a proof. One "h1 | kind | text" per line, kind: needed (a counterexample shows it),
                                    weaker (a weaker condition is enough), open (necessity is not settled here), setting

In a statement \u2039h1|words\u203a marks an assumption. Inside :proof a line that starts with % is a directive:

    %step Name                      a numbered step with its own address <statement id>-s1, -s2, ...
    %use h1 h2                      the text up to the next directive uses these assumptions
    %plain                          ends %use
    %why text                       shown in the view "Why this step?" (one paragraph, also over several lines)
    %gap question | hint | wrong    the text up to %end is the decisive step that the view "Reconstruct" hides.
                                    wrong is a tempting step that fails, with the reason
"""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chsrc import ROOT

KIND = {'def': ('def', 'Definition'), 'axiom': ('def', 'Axiom'), 'prop': ('thm', 'Proposition'), 'lem': ('thm', 'Lemma'), 'thm': ('thm', 'Theorem'),
        'cor': ('thm', 'Corollary'), 'ex': ('ex', 'Example')}
CMD = re.compile(r'^(?::(\w+)[ \t]*(.*)|===[ \t]*(.*))$')


class Src:
    def __init__(self, path):
        raw = open(path, encoding='utf-8').read()
        head, body = raw.split('\n', 1)
        _, self.ch, self.num = head.split()
        self.path, self.meta = path, {}
        lines = body.split('\n')
        while lines and re.match(r'^(src|title|short|label|heading|problems|drills|before|items): ', lines[0]):
            k, v = lines.pop(0).split(': ', 1); self.meta[k] = v
        self.opening = '/openings/' in path.replace(os.sep, '/')
        self.items = []          # [cmd, arg, text]
        cur = ['text', '', []]
        for ln in lines:
            m = CMD.match(ln)
            if m:
                self.items.append(cur)
                cur = ['===', m.group(3), []] if m.group(3) is not None else [m.group(1), m.group(2).strip(), []]
            else:
                cur[2].append(ln)
        self.items.append(cur)
        self.items = [(a, b, '\n'.join(c).strip()) for a, b, c in self.items]
        if not self.opening and os.path.exists(path[:-4] + '.drills'):
            self.add_drills(path[:-4] + '.drills')
        self.labels, n, p, q = {}, 0, int(self.meta.get('problems', 0)), int(self.meta.get('drills', 0))   # an extension of a module continues its numbers
        for c, a, _ in self.items:
            if c in KIND:
                n += 1; self.labels[self.iid(a.split('|')[0].strip())] = '%s %s.%d' % (KIND[c][1], self.meta.get('items', self.num), n)
            elif c == 'problem':
                p += 1; self.labels[self.iid(a.split('|')[0].strip())] = 'Problem %s.%d' % (self.num, p)
            elif c == 'drill':
                q += 1; self.labels[self.iid(a.split('|')[0].strip())] = 'Drill %s.%d' % (self.num, q)

    def add_drills(self, path):
        sec, groups = None, {}
        for ln in open(path, encoding='utf-8').read().split('\n'):
            m = CMD.match(ln)
            if m and m.group(3) is not None:
                sec = m.group(3).strip(); groups[sec] = []
            elif m:
                groups[sec].append([m.group(1), m.group(2).strip(), []])
            elif ln.strip() or (sec and groups[sec]):
                groups[sec][-1][2].append(ln)
        out, sec = [], None

        def close():
            g = groups.pop(sec, None)
            if g:
                at = next((k for k in range(len(out) - 1, -1, -1) if out[k][0] == 'memo'), len(out)) if out and any(x[0] == 'memo' for x in out[self._start:]) else len(out)
                out[at:at] = [('drills', sec, '')] + [(a, b, '\n'.join(c).strip()) for a, b, c in g]
        self._start = 0
        for x in self.items:
            if x[0] == '===':
                close(); sec = x[1].split('|')[0].strip(); self._start = len(out)
            out.append(x)
        close()
        assert not groups, (path, 'sections not found', list(groups))
        self.items = out

    def iid(self, slug):
        return '%s-%s%s' % (self.ch, 'o-' if self.opening else '', slug)

    # ---- inline text ----
    def inline(self, s, L):
        out = []
        for k, seg in enumerate(re.split(r'(\$\$.+?\$\$|\$[^$]+?\$)', s, flags=re.S)):
            if k % 2:
                disp = seg.startswith('$$'); tex = seg[2:-2] if disp else seg[1:-1]
                tex = re.sub(r'\s*<\s*', r'\\lt ', tex); tex = re.sub(r'\s*>\s*', r'\\gt ', tex)
                out.append(('\u27ea%s\u27eb' if disp else '\u27e6%s\u27e7') % tex.strip())
            else:
                seg = seg.replace('&', '&amp;') if '&' in seg and not re.search(r'&\w+;', seg) else seg

                def link(m):
                    i, _, t = m.group(1).partition('|')
                    if i.startswith('https://'):
                        return '<a href="%s" rel="noopener">%s</a>' % (i, t or i)
                    if i.startswith('.'):
                        i = self.iid(i[1:])
                    if not t:
                        if i not in L:
                            raise SystemExit('%s: no label for [[%s]]' % (self.path, i))
                        if not re.match(r'(Theorem|Lemma|Proposition|Corollary|Definition|Example|Problem|Drill|Module|Appendix|Axiom|Exercise|Heuristic principle|Conjecture|Fact|Claim|Remark|Assumption)\b', L[i]):
                            raise SystemExit('%s: [[%s]] is not a numbered item, its label would be %r. Write [[%s|text]]' % (self.path, i, L[i], i))
                        t = L[i]
                    return '<a class="ref" href="#%s">%s</a>' % (i, t)
                seg = re.sub(r'\[\[([^\]]+)\]\]', link, seg)
                seg = seg.replace(' < ', ' &lt; ')
                out.append(seg.replace('**', '\u0001').replace('*', '\u0002'))
        t = ''.join(out)
        while '\u0001' in t:
            t = t.replace('\u0001', '<strong>', 1)
            if '\u0001' not in t:
                raise SystemExit('%s: unbalanced ** near %r' % (self.path, t[-80:]))
            t = t.replace('\u0001', '</strong>', 1)
        while '\u0002' in t:                                                  # *text* is emphasis
            t = t.replace('\u0002', '<em>', 1)
            if '\u0002' not in t:
                raise SystemExit('%s: unbalanced * near %r' % (self.path, t[-80:]))
            t = t.replace('\u0002', '</em>', 1)
        return t

    def body(self, s, L):
        out = []
        for para in re.split(r'\n[ \t]*\n', s.strip()):
            if not para.strip():
                continue
            chunks, cur, mode = [], [], None
            for ln in para.split('\n'):
                m = re.match(r'^(- |\d+\. )(.*)$', ln)
                if m:
                    md = 'ul' if m.group(1) == '- ' else 'ol'
                    if mode != md:
                        chunks.append((mode, cur)); cur, mode = [], md
                    cur.append(m.group(2))
                elif mode in ('ul', 'ol') and ln.startswith('  '):
                    cur[-1] += '\n' + ln.strip()
                elif mode in ('ul', 'ol'):
                    chunks.append((mode, cur)); cur, mode = [ln], None
                else:
                    cur.append(ln)
            chunks.append((mode, cur))
            for md, c in chunks:
                if not c:
                    continue
                if md:
                    out.append('<%s>\n%s\n</%s>' % (md, '\n'.join('<li>%s</li>' % self.inline(x, L) for x in c), md))
                else:
                    # displayed formulas stand between paragraphs, as in the rest of the site
                    for k, seg in enumerate(re.split(r'(\$\$.+?\$\$)', '\n'.join(c), flags=re.S)):
                        if k % 2:
                            out.append(self.inline(seg, L))
                        elif seg.strip():
                            if re.match(r'^[.,:?]\s*$', seg.strip()):
                                out[-1] += seg.strip(); continue
                            m2 = re.match(r'^([.,:?])\s+(.*)$', seg, re.S) if k else None
                            if m2:
                                out[-1] += m2.group(1); seg = m2.group(2)
                            out.append('<p>%s</p>' % self.inline(seg.strip(), L))
        return '\n'.join(out)

    def mark(self, h):
        """\u2039h1|words\u203a in a statement: an assumption that can be selected."""
        return re.sub('\u2039(\\w+)\\|(.*?)\u203a', r'<span class="hyp" data-h="\1">\2</span>', h, flags=re.S)

    def proofbody(self, t, L, iid):
        """The body of a proof with its directives."""
        if not re.search(r'^%', t, re.M):
            return self.body(t, L), False
        out, buf, use, gap, n = [], [], None, None, 0

        def flush():
            x = '\n'.join(buf).strip(); buf[:] = []
            if x:
                b = self.body(x, L); out.append('<div class="pl" data-h="%s">\n%s\n</div>' % (use, b) if use else b)
        lines = t.split('\n'); i = 0
        while i < len(lines):
            m = re.match(r'^%(\w+)[ \t]*(.*)$', lines[i])
            if not m:
                buf.append(lines[i]); i += 1; continue
            c, a = m.groups(); flush()
            if c == 'step':
                n += 1; out.append('<p class="pst" id="%s-s%d"><strong>Step %d. %s.</strong></p>' % (iid, n, n, self.inline(a.rstrip('.'), L)))
            elif c == 'use':
                use = a.strip()
            elif c == 'plain':
                use = None
            elif c == 'why':
                out.append('<div class="why"><p><strong>Why?</strong> %s</p></div>' % self.inline(a.strip(), L))
            elif c == 'gap':
                q, h, w = [x.strip() for x in re.split(r'\s\|\s', a)]; gap = True
                out.append('<div class="gap"><div class="gapq"><p><strong>Your turn.</strong> %s</p><details class="hint"><summary>Hint</summary><div><p>%s</p></div></details><details class="hint wrongp"><summary>A tempting step that fails</summary><div><p>%s</p></div></details></div>\n<div class="gapa">' % (self.inline(q, L), self.inline(h, L), self.inline(w, L)))
            elif c == 'end':
                assert gap and not out[-1].endswith('<div class="gapa">'), (self.path, iid, 'gap without an argument'); gap = None; out.append('</div></div>')
            else:
                raise SystemExit('%s: unknown directive %%%s in the proof of %s' % (self.path, c, iid))
            i += 1
        flush(); assert not gap, (self.path, iid, 'gap not closed')
        return '\n'.join(out), True

    def hypsbox(self, iid, t, L):
        K = {'needed': 'Needed: a counterexample', 'weaker': 'Can be weakened', 'open': 'Not settled here', 'setting': 'Part of the setting'}
        rows = [[x.strip() for x in ln.split(' | ', 2)] for ln in t.split('\n') if ln.strip()]
        return '<div class="box hyps" data-for="%s"><div class="label">What each assumption does</div>\n<ul>\n%s\n</ul>\n</div>' % (
            iid, '\n'.join('<li data-h="%s"><strong>%s.</strong> %s</li>' % (h, K[k], self.inline(x, L)) for h, k, x in rows))

    def blocks(self, L):
        """List of (section id, title, html)."""
        secs, cur, i, n = [], None, 0, 0
        if self.opening:
            sid = self.ch + '-o'
            title = self.meta.get('heading', 'The objects of this module: definitions and first results')
            cur = [sid, title, ['<h3 id="%s">%s</h3>' % (sid, title)]]
        else:
            cur = [None, None, []]
        it = self.items; last = None
        while i < len(it):
            c, a, t = it[i]
            parts = [x.strip() for x in a.split('|')] if a else ['']
            if c == '===' and parts[0].startswith('after:'):                    # not a section: boxes that stand directly behind the box with this id
                secs.append(cur); cur = [parts[0], '', [self.body(t, L)] if t else []]
            elif c == '===':
                secs.append(cur); sid = self.ch + '-' + parts[0]
                cur = [sid, parts[1], ['<h3 id="%s">%s</h3>' % (sid, parts[1])]]
                if t:
                    cur[2].append(self.body(t, L))
            elif c == 'text':
                if t:
                    b = self.body(t, L)
                    if i == 0 and not self.opening:
                        b = b.replace('<p>', '<p class="lead">', 1)
                    cur[2].append(b)
            elif c in KIND:
                iid = last = self.iid(parts[0])
                cur[2].append('<div class="box %s" id="%s"><div class="label">%s%s</div>\n%s\n</div>' % (
                    KIND[c][0], iid, self.labels[iid], ' <span class="bname">(%s)</span>' % self.inline(parts[1], L) if len(parts) > 1 else '', self.mark(self.body(t, L))))
            elif c == 'proof':
                b, nav = self.proofbody(t, L, last); q = ' <span class="qed">\u220e</span>'
                b = b[:-4] + q + '</p>' if b.endswith('</p>') else (b[:-11] + q + '</li>\n</ol>' if b.endswith('</li>\n</ol>') else b + '\n<p><span class="qed">\u220e</span></p>')
                cur[2].append('<div class="box prf%s"%s><div class="label">%s</div>\n%s\n</div>' % (' pnav' if nav else '', ' id="%s-proof"' % last if nav else '', a or 'Proof', b))
            elif c == 'hyps':
                cur[2].append(self.hypsbox(last, t, L))
            elif c == 'unit':
                K = {'question': 'The question', 'target': 'You will prove', 'needs': 'Needed here', 'later': 'Used later', 'counter': 'Where it breaks', 'use': 'In research', 'ready': 'You are ready for the next unit when', 'next': 'First exercise'}
                rows = [ln.split(': ', 1) for ln in t.split('\n') if ln.strip()]
                cur[2].append('<div class="box unit"><div class="label">This unit</div>\n<dl>\n%s\n</dl>\n</div>' % '\n'.join('<div data-k="%s"><dt>%s</dt><dd>%s</dd></div>' % (k, K[k], self.inline(x.strip(), L)) for k, x in rows))
            elif c == 'paper':
                rows = [ln.split(': ', 1) for ln in t.split('\n') if ln.strip()]
                cur[2].append('<div class="box unit paper"><div class="label">Paper <span class="bname">(%s)</span></div>\n<dl>\n%s\n</dl>\n</div>' % (self.inline(a, L), '\n'.join('<div><dt>%s</dt><dd>%s</dd></div>' % (k, self.inline(x.strip(), L)) for k, x in rows)))
            elif c == 'prove':
                h = self.body(t, L)
                while i + 1 < len(it) and it[i + 1][0] in ('hint', 'sol'):
                    i += 1; cc, aa, tt = it[i]; bb = self.body((aa + '\n' + tt).strip(), L)
                    h += '\n<details class="%s"><summary>%s</summary><div>\n%s\n</div></details>' % (cc, 'Hint' if cc == 'hint' else 'Show solution', bb)
                cur[2].append('<div class="box note prove"><div class="label">What can I now prove?</div>\n%s\n</div>' % h)
            elif c == 'gloss':
                rows = [[x.strip() for x in ln.split(' | ')] for ln in t.split('\n') if ln.strip()]
                assert all(len(x) == 5 for x in rows), (self.path, [x for x in rows if len(x) != 5])
                cur[2].append('<details class="gloss"><summary>Symbols in this lesson</summary><div class="tablewrap"><table>\n<tr><th>Symbol</th><th>Type</th><th>Normalization</th><th>First defined</th><th>Meaning here</th></tr>\n%s\n</table></div></details>' % '\n'.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % self.inline(x, L) for x in r) for r in rows))
            elif c == 'lab':
                cur[2].append('<div class="box lab" id="%s-lab-%s" data-lab="%s"><div class="label">Experiment <span class="bname">(%s)</span></div>\n<div class="labstatic">\n%s\n</div>\n</div>' % (self.ch, parts[0], parts[0], self.inline(parts[1], L), self.body(t, L)))
            elif c == 'check':
                ans = it[i + 1]; assert ans[0] == 'answer', (self.path, 'check without answer', a)
                q = (a + '\n' + t).strip()
                cur[2].append('<div class="qc"><p><strong>Quick check.</strong> %s</p>\n<details class="ans"><summary>Answer</summary><div>%s</div></details></div>' % (
                    self.inline(q, L), self.body((ans[1] + '\n' + ans[2]).strip(), L)))
                i += 1
            elif c == 'drills':
                cur[2].append('<h4 class="drillh" id="%s-%s-drills">Calculation practice</h4>' % (self.ch, a))
            elif c in ('problem', 'drill'):
                iid = self.iid(parts[0]); st = int(parts[2]) if len(parts) > 2 else 1
                stars = '' if c == 'drill' else ' <span class="stars" title="difficulty %d of 3">%s</span>' % (st, '\u2605' * st + '\u2606' * (3 - st))
                h = ['<div class="box exer" id="%s"><div class="label">%s%s <span class="bname">(%s)</span></div>' % (
                    iid, self.labels[iid], stars, parts[1]), self.body(t, L).replace('<p>Skill: ', '<p class="uses">Skill: ', 1)]
                k = 0
                many = sum(1 for x in it[i + 1:i + 1 + next((j for j, y in enumerate(it[i + 1:]) if y[0] not in ('hint', 'sol', 'rubric', 'wrong')), len(it))] if x[0] == 'hint') > 1
                while i + 1 < len(it) and it[i + 1][0] in ('hint', 'sol', 'rubric', 'wrong'):
                    i += 1; cc, aa, tt = it[i]; bb = self.body((aa + '\n' + tt).strip(), L)
                    if cc == 'hint':
                        k += 1; h.append('<details class="hint"><summary>Hint%s</summary><div>%s</div></details>' % (' %d' % k if many or c == 'problem' else '', bb))
                    elif cc in ('rubric', 'wrong'):
                        h.append('<details class="%s"><summary>%s</summary><div>\n%s\n</div></details>' % ('hint rubric' if cc == 'rubric' else 'hint wrongp', 'Marking guide' if cc == 'rubric' else 'A common wrong proof', bb))
                    else:
                        h.append('<details class="sol"><summary>Show solution</summary><div>\n%s\n</div></details>' % bb)
                assert any('class="sol"' in x for x in h), (self.path, 'problem without solution', iid)
                cur[2].append('\n'.join(h) + '\n</div>')
            elif c == 'goal':
                cur[2].append('<div class="box goal"><div class="label">In this module</div>\n%s\n</div>' % self.body(t, L))
            elif c == 'note':
                cur[2].append('<div class="box note"><div class="label">%s</div>\n%s\n</div>' % (self.inline(a, L), self.body(t, L)))
            elif c == 'table':
                rows = [[self.inline(x.strip(), L) for x in ln.split(' | ')] for ln in t.split('\n') if ln.strip()]
                assert len(set(map(len, rows))) == 1, (self.path, 'table with unequal rows', a)
                cur[2].append('<div class="tablewrap"><table>%s\n<tr>%s</tr>\n%s\n</table></div>' % ('<caption>%s</caption>' % self.inline(a, L) if a else '', ''.join('<th>%s</th>' % x for x in rows[0]), '\n'.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % x for x in r) for r in rows[1:])))
            elif c == 'code':
                e = lambda x: x.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                cur[2].append('<details class="gloss code"%s><summary>%s</summary><pre tabindex="0"><code>%s</code></pre></details>' % (' open' if a.startswith('+') else '', e(a.lstrip('+ ')), e(t.strip('\n'))))
            elif c == 'memo':
                cur[2].append('<div class="box study"><div class="label">Study notes</div>\n<p><strong>Memorize.</strong></p>\n%s\n</div>' % self.body(t, L))
            elif c == 'practice':
                cur[2].append('<h4 class="drillh">%s</h4>' % (a or 'Practice'))
            else:
                raise SystemExit('%s: unknown command :%s' % (self.path, c))
            i += 1
        secs.append(cur)
        return [(a, b, '\n'.join(c) + '\n') for a, b, c in secs if c]

    def chapter(self, L):
        out = ['@@id ' + self.ch, '@@src ' + self.meta.get('src', '')]
        for sid, title, html in self.blocks(L):
            out.append('@@block' + (' i=%s\n@@title %s' % (sid, title) if sid else ''))
            out.append(html)
        return '\n'.join(out)


def load(kind):
    d = os.path.join(ROOT, 'course', kind)
    return [Src(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith('.txt')] if os.path.isdir(d) else []


class Extra:
    """Compiles a piece of text in the format above that belongs to an existing chapter."""
    def __init__(self, ch):
        self.ch = self.path = ch

    iid = lambda self, slug: self.ch + '-' + slug
    inline, body = Src.inline, Src.body


class Proofs:
    """course/proofs/<chapter id>.txt: complete proofs for statements of an existing module that had none.

    The first line is "# <chapter id>". Then, for every proof,

        :for <id of the statement> | optional label (default "Proof", "Complete proof" after an idea of proof)

    A label that starts with "part: " marks a proof that covers a part of the statement or quotes a tool. All others
    count as complete, and the badge next to the statement says so.

    followed by the text in the format above. The proof is placed after the statement, or after the box with the idea
    of the proof or the source that already follows it.
    """
    def __init__(self, path):
        raw = open(path, encoding='utf-8').read()
        head, body = raw.split('\n', 1)
        self.ch, self.path, self.items = head.split()[1], path, []
        for part in re.split(r'^(?=:for )', body, flags=re.M):
            if not part.strip():
                continue
            m = re.match(r':for ([\w-]+)(?: \| ([^\n]*))?\n(.*)$', part, re.S)
            assert m, (path, part[:80])
            self.items.append((m.group(1), m.group(2), m.group(3).strip()))

    iid = lambda self, slug: self.ch + '-' + slug
    inline, body, proofbody, hypsbox = Src.inline, Src.body, Src.proofbody, Src.hypsbox

    def html(self, L):
        """The text may use the directives of a proof in steps, and end with ":hyps" and the list of assumptions."""
        for i, lab, t in self.items:
            t, _, hy = t.partition('\n:hyps\n')
            b, nav = self.proofbody(t.strip(), L, i); q = ' <span class="qed">\u220e</span>'
            b = b[:-4] + q + '</p>' if b.endswith('</p>') else b + '\n<p>%s</p>' % q.strip()
            yield i, lab, b + ('\n</div>\n' + self.hypsbox(i, hy, L)[:-7] if hy else '')


def box_end(t, start):
    """Position after the </div> that closes the box starting at start."""
    depth = 0
    for m in re.finditer(r'<div\b|</div>', t[start:]):
        depth += 1 if m.group(0) != '</div>' else -1
        if depth == 0:
            return start + m.end()
    raise SystemExit('box not closed')


def place_proofs(p, blocks, L, to_text, to_tokens):
    ids = []
    for i, lab, b in p.html(L):
        for bl in blocks:
            t = to_text(bl['c'])
            m = re.search(r'<div class="box thm[^"]*"[^>]*\bid="%s"' % re.escape(i), t)
            if not m:
                continue
            at = box_end(t, m.start()); idea = False
            while True:                                                       # skip a box with an idea or a source
                n = re.match(r'\s*<div class="box prf"[^>]*><div class="label">(.*?)</div>', t[at:], re.S)
                if not n:
                    break
                idea = True; at = box_end(t, at + n.group(0).index('<div'))
            t = t[:at] + '\n<div class="box prf%s" id="%s-proof" data-kind="%s"><div class="label">%s</div>\n%s\n</div>' % (
                ' pnav' if 'class="pst"' in b else '', i, 'part' if (lab or '').startswith('part: ') else 'full', (lab or ('Complete proof' if idea else 'Proof')).replace('part: ', ''), b) + t[at:]
            bl['c'] = to_tokens(t); ids.append(i + '-proof'); break
        else:
            raise SystemExit('%s: no statement %s' % (p.path, i))
    return ids


def load_proofs():
    d = os.path.join(ROOT, 'course', 'proofs')
    return [Proofs(os.path.join(d, f)) for f in sorted(os.listdir(d)) if f.endswith('.txt')] if os.path.isdir(d) else []
