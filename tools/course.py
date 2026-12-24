#!/usr/bin/env python3
"""Build the rebuilt modules of the revised course and wire them into the site.

    python3 tools/course.py build      (reads course/modules.json and course/lessons/*.src.html)

A lesson source is a chapter in the editable text form of tools/chsrc.py. It may pull original units from the baseline
(the main branch) by id, so that moved material is copied by the machine and never retyped:

    {{UNIT:m0-p-center}}             the whole unit, unchanged
    {{UNIT:thm-cyclic+proof}}        a result followed by its proof

What the build does, and checks:
  1. Fills the placeholders and writes ch/<new id>.json.
  2. Takes each moved unit out of its old chapter and leaves one line there that links to the new place, so the old
     chapter stays a complete ordered index of its original items.
  3. Preservation: every formula and every piece of text of a moved unit must be present in its new module.
     Nothing else of the baseline may change.
  4. Registers the new modules: contents drawer, home page, chapter records, legacy anchors (old links, solved marks
     and memo pages keep working because every moved item keeps its id), search entries, and the list that lets a
     reader's highlight follow moved text.
  5. Writes course/placements.json for the map and the "Where did it go?" lookup.
"""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from chsrc import ROOT, CH, to_text, to_tokens, build_chapter, dumps
from check import parse, MATH, prose
import inventory
import fnd, graduate, sessions, studycal
import arrange
import fold

C = os.path.join(ROOT, 'course')
BASE = 'c41a604d52b45d4794bc3262bc7c21df94cd8e14'      # the course before the revision (merged on 2026-12-24). Not 'main', which now holds the result
TAGS = {'Theorem': 'T', 'Definition': 'D', 'Example': 'E', 'Problem': 'P', 'Drill': 'P', 'Exercise': 'P', 'Lemma': 'L', 'Corollary': 'C', 'Proposition': 'R'}


DRAWING_PART = re.compile(r'<(?:marker|linearGradient|radialGradient|clipPath|pattern|mask|symbol|filter)\b[^>]*\bid="([^"]+)"')


def reader_href(u, pl, anchor):
    """Where the link left in the old chapter points: the unit's own address, unless the unit has none or its first id
    only names a part of a drawing (an arrowhead, a gradient), which a reader cannot be taken to. Then the session of
    the new module that holds the unit, or the module itself."""
    inner = set(DRAWING_PART.findall(u['_raw']))
    for d in re.findall(r'<defs>(.*?)</defs>', u['_raw'], re.S):
        inner |= set(re.findall(r'\bid="([^"]+)"', d))
    if u['ids'] and u['old_url'][1:] not in inner:
        return u['old_url']
    return '#' + (anchor or pl['module'])


def atoms(raw):
    """Formulas and text fragments of a unit, for the preservation check."""
    f = [re.sub(r'\s+', '', m.group(0)[1:-1]) for m in MATH.finditer(raw)]
    t = [re.sub(r'\s+', ' ', x).strip() for x in re.split(r'<[^>]+>|[\u27e6\u27ea][^\u27e7\u27eb]*[\u27e7\u27eb][.,:?)]*', raw)]
    return f, [x for x in t if len(x.split()) >= 3]


def main():
    cfg = json.load(open(os.path.join(C, 'modules.json'), encoding='utf-8'))
    core, openings, extras = fnd.load('core'), fnd.load('openings'), fnd.load('extra')
    for f in core:                                    # modules written in the compact form of tools/fnd.py
        cfg['modules'].append({'id': f.ch, 'label': f.meta['label'], 'title': f.meta['title'], 'short': f.meta['short'], 'group': '05', 'core': f})
    data, units = inventory.build(BASE, keep_raw=True)
    # labels for [[references]], collected from the baseline, the lessons and the compact files
    LAB = dict((c['id'], c['l']) for c in data['ch'])
    LAB.update((m['id'], m['label']) for m in cfg['modules'])
    grab = lambda t: LAB.update((i, re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', l)).strip()) for i, l in re.findall(r'<div class="box (?:thm|def|ex|exer)\b[^"]*"[^>]*?\bid="([^"]+)"[^>]*><div class="label">([^<]*(?:<(?!/div|span)[^>]*>[^<]*)*)', t))
    for u in units:
        if u.get('label') and u['old_url'][1:] not in LAB:
            LAB[u['old_url'][1:]] = u['label']
    for m in cfg['modules']:
        if 'core' not in m:
            grab(open(os.path.join(C, 'lessons', m['id'] + '.src.html'), encoding='utf-8').read())
    for f in core + openings + extras:
        LAB.update(f.labels)
    U = dict((u['id'], u) for u in units)
    base_ids = set(i for u in units for i in u['ids']) | set(c['id'] for c in data['ch']) | set(s[0] for c in data['ch'] for s in c['secs']) | set(p['id'] for p in data['parts'])
    errors, placements, moved_by_old, new_objs, splits, anchors = [], {}, {}, {}, {}, {}
    for mod in cfg['modules']:
        src = mod['core'].chapter(LAB) if 'core' in mod else open(os.path.join(C, 'lessons', mod['id'] + '.src.html'), encoding='utf-8').read()
        used = []

        def fill(m):
            out = []
            for uid in m.group(1).split('+'):
                if uid == 'proof':
                    uid = used[-1] + '~proof'
                first_part = uid.endswith('#1')              # a split unit: its first part goes here, the rest stays behind
                if first_part:
                    uid = uid[:-2]
                if uid not in U:
                    errors.append('%s: unknown unit %s' % (mod['id'], uid)); return ''
                raw = U[uid]['_raw']
                if first_part:
                    sp = [x for x in mod.get('splits', []) if x['unit'] == uid][0]
                    cut = raw.index(sp['at'])
                    splits[uid] = (cut, sp)
                    raw = raw[:cut] + '<p class="uses">This item continues in <a class="ref" href="#%s-b">its second part</a>, %s.</p>\n</div>' % (uid, sp['why'])
                for e in mod.get('edits', []):
                    if e['unit'] == uid and 'cut_from' in e:
                        a0, b0 = raw.find(e['cut_from']), raw.find(e['cut_to'])
                        if a0 < 0 or b0 < a0:
                            errors.append('%s: edit of %s does not apply' % (mod['id'], uid)); continue
                        b0 += len(e['cut_to'])
                        piece, rest = raw[a0:b0], raw[:a0] + raw[b0:]
                        k0 = rest.index(e['insert_before'])
                        raw = rest[:k0] + e['before'] + piece + e['after'] + rest[k0:]
                    if e['unit'] == uid and 'replace' in e:         # a recorded correction of a typo or a formatting error
                        if raw.count(e['replace']) != 1:
                            errors.append('%s: replacement in %s does not apply exactly once' % (mod['id'], uid)); continue
                        raw = raw.replace(e['replace'], e['with'])
                    if e['unit'] == uid and 'insert' in e:          # add a note (a visit, a correction), remove nothing
                        k0 = raw.find(e['insert_before'])
                        if k0 < 0:
                            errors.append('%s: insertion into %s does not apply' % (mod['id'], uid)); continue
                        raw = raw[:k0] + e['insert'] + raw[k0:]
                used.append(uid); out.append(raw)
            return '\n'.join(out)
        text = re.sub(r'\{\{UNIT:([^}]+)\}\}', fill, src)
        text = arrange.relink(text)
        obj = build_chapter(text)
        if obj['id'] != mod['id']:
            errors.append('%s: @@id mismatch' % mod['id'])
        new_objs[mod['id']] = obj
        full = ''.join(to_text(b['c']) for b in obj['blocks'])
        ff = set(re.sub(r'\s+', '', m.group(0)[1:-1]) for m in MATH.finditer(full))
        ft = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>|[\u27e6\u27ea][^\u27e7\u27eb]*[\u27e7\u27eb][.,:?)]*', ' ', full))
        for uid in used:
            f, t = atoms(U[uid]['_raw'][:splits[uid][0]] if uid in splits else U[uid]['_raw'])
            miss = [x for x in f if x not in ff] + [x for x in t if x not in ft]
            if miss:
                errors.append('%s: %d pieces of %s are missing after the move, first: %r' % (mod['id'], len(miss), uid, miss[0][:80]))
            sec = None
            for b in obj['blocks']:
                t = to_text(b['c'])                              # the whole unit, or its first words if an edit changed it
                if arrange.relink(U[uid]['_raw']) in t or (sec is None and U[uid]['_raw'][:60] in t):
                    sec = b.get('t'); anchors[uid] = b.get('i')
            placements[uid] = {'module': mod['id'], 'module_label': mod['label'], 'session': sec or '', 'group': mod['group']}
            if uid in splits:
                placements[uid]['note'] = 'first part placed, second part (#%s-b) planned: %s' % (uid, splits[uid][1]['why'])
            moved_by_old.setdefault(U[uid]['chapter'], []).append(uid)
        mod['_used'] = used
    # old chapters: take the moved units out, leave a link
    old_objs = {}
    for old, uids in moved_by_old.items():
        obj = json.loads(inventory.git_show(BASE, 'ch/%s.json' % old))
        for uid in uids:
            u, done = U[uid], False
            for b in obj['blocks']:
                t = to_text(b['c'])
                if t.count(u['_raw']) == 1:
                    pl = placements[uid]
                    name = (u['label'] + (' (%s)' % u['title'] if u['title'] else '')) or 'This passage'
                    stub = '<p class="uses" data-moved="%s">%s: now in <a class="ref" href="%s">%s</a>.</p>' % (uid, name, reader_href(u, pl, anchors.get(uid)), pl['module_label'])
                    if uid in splits:
                        cut, sp = splits[uid]
                        stub += '\n<div class="box %s" id="%s-b"><div class="label">%s</div>\n%s' % (u['type'], uid, sp['label'], u['_raw'][cut:])
                    b['c'] = to_tokens(t.replace(u['_raw'], stub)); done = True
                    break
            if not done:
                errors.append('%s: could not find unit %s exactly once in its old chapter' % (old, uid))
        old_objs[old] = obj
    # openings: definitions first, then the first results, before the first section of an existing module
    opened = {}
    for f in openings:
        obj = old_objs.get(f.ch) or json.loads(inventory.git_show(BASE, 'ch/%s.json' % f.ch))
        (sid, title, html), = f.blocks(LAB)
        at = next(k for k, b in enumerate(obj['blocks']) if 'i' in b)
        obj['blocks'].insert(at, {'i': sid, 't': title, 'c': to_tokens(html)})
        old_objs[f.ch] = obj; opened[f.ch] = (sid, title, html)
    # complete proofs for statements that had none
    proof_ids, proofs = {}, fnd.load_proofs()
    for f in proofs:
        obj = old_objs.get(f.ch) or json.loads(inventory.git_show(BASE, 'ch/%s.json' % f.ch))
        for i in fnd.place_proofs(f, obj['blocks'], LAB, to_text, to_tokens):
            proof_ids[i] = f.ch
        old_objs[f.ch] = obj
    # new sections for existing modules
    added, behind, later = {}, {}, []
    for f in extras:
        obj = new_objs.get(f.ch) or old_objs.get(f.ch) or json.loads(inventory.git_show(BASE, 'ch/%s.json' % f.ch))
        for sid, title, html in f.blocks(LAB):
            if sid is None:
                continue
            if sid.startswith('after:'):
                later.append((f, sid, title, html)); continue
            if f.meta.get('before') not in (None, 'end') and not any(b.get('i') == f.meta['before'] for b in obj['blocks']):
                errors.append('%s: no section %s to stand before' % (f.path, f.meta['before']))
            ix = [k for k, b in enumerate(obj['blocks']) if 'i' in b and b['i'] == f.meta.get('before')] or [k for k, b in enumerate(obj['blocks']) if (b.get('i') or '').endswith('-practice') and f.meta.get('before') != 'end'] or [len(obj['blocks'])]
            obj['blocks'].insert(ix[0], {'i': sid, 't': title, 'c': to_tokens(html)})
            nxt = obj['blocks'][ix[0] + 1].get('i') if ix[0] + 1 < len(obj['blocks']) else None
            added.setdefault(f.ch, []).append((sid, title, html, nxt))
        if f.ch not in new_objs:
            old_objs[f.ch] = obj
    for f, sid, title, html in later:                 # boxes behind an existing box, when all sections are in place
        obj = new_objs.get(f.ch) or old_objs[f.ch]; pat = r'<div class="box [^>]*\bid="%s"' % re.escape(sid[6:])
        hit = next((b for b in obj['blocks'] if re.search(pat, to_text(b['c']))), None)
        if hit is None:
            errors.append('%s: no box %s' % (f.path, sid[6:])); continue
        t = to_text(hit['c']); at = fnd.box_end(t, re.search(pat, t).start())
        hit['c'] = to_tokens(t[:at] + '\n' + html.rstrip() + t[at:]); behind.setdefault(f.ch, []).append((sid, title, html, None))
    # one closed list per section for the lines that moved items leave behind
    folded = {}
    for cid in moved_by_old:
        old_objs[cid]['blocks'], gone, last = fold.fold(cid, old_objs[cid]['blocks'])
        folded[cid] = (gone, last)
    # a question before each section
    Q = sessions.load_questions()
    comp = lambda cid, t: fnd.Extra(cid).body(t, LAB)
    asked = []
    for cid in sorted(set(k[0] for k in Q)):
        obj = new_objs.get(cid) or old_objs.get(cid) or json.loads(inventory.git_show(BASE, 'ch/%s.json' % cid))
        asked += sessions.add_questions(cid, obj['blocks'], Q, comp)
        if cid not in new_objs:
            old_objs[cid] = obj
    for k in set(Q) - set(k for k, _ in asked):
        errors.append('question: no section %s in %s' % (k[1], k[0]))
    # checks on the new chapters
    new_ids = dict(proof_ids)
    for (cid, sec), html in asked:
        parse(html, errors, 'question ' + sec); p = prose(html)
        if '$' in html or '[[' in html:
            errors.append('question %s: text that was not compiled' % sec)
        for ch, nm in ((';', 'semicolon'), ('\u2014', 'em dash'), ('\u2013', 'en dash')):
            if ch in p:
                errors.append('question %s: %s' % (sec, nm))
    for cid, secs_ in list(added.items()) + list(behind.items()):
        for sid, title, html, _ in secs_:
            parse(html, errors, sid); p = prose(html)
            if '$' in html or '[[' in html:
                errors.append('%s: text that was not compiled' % sid)
            for i in re.findall(r'\bid="([^"]+)"', MATH.sub('', html)):
                if i in base_ids or i in new_ids:
                    errors.append('%s: id %s is not new' % (cid, i))
                new_ids[i] = cid
            for ch, nm in ((';', 'semicolon'), ('\u2014', 'em dash'), ('\u2013', 'en dash')):
                if ch in p:
                    k = p.find(ch); errors.append('%s: %s near %r' % (sid, nm, re.sub(r'\s+', ' ', p[max(0, k - 50):k + 10])))
    for cid, (gone, last) in folded.items():
        if last:
            new_ids[last[0]] = cid
    for cid, (sid, title, html) in opened.items():
        parse(html, errors, cid + ' opening')
        for i in re.findall(r'\bid="([^"]+)"', MATH.sub('', html)):
            if i in base_ids or i in new_ids:
                errors.append('%s: id %s is not new' % (cid, i))
            new_ids[i] = cid
        p = prose(html)
        for ch, nm in ((';', 'semicolon'), ('\u2014', 'em dash'), ('\u2013', 'en dash')):
            if ch in p:
                k = p.find(ch); errors.append('%s opening: %s near %r' % (cid, nm, re.sub(r'\s+', ' ', p[max(0, k - 50):k + 10])))
    for f in proofs:
        for i, lab, html in f.html(LAB):
            parse('<div>' + html + '</div>', errors, i + ' proof'); p = prose(html)
            if '$' in html or '[[' in html or ' | ' in (lab or '') or len(lab or '') > 90:
                errors.append('%s proof: text that was not compiled' % i)
            for ch, nm in ((';', 'semicolon'), ('\u2014', 'em dash'), ('\u2013', 'en dash')):
                if ch in p:
                    k = p.find(ch); errors.append('%s proof: %s near %r' % (i, nm, re.sub(r'\s+', ' ', p[max(0, k - 50):k + 10])))
    for cid, obj in new_objs.items():
        for bi, b in enumerate(obj['blocks']):
            t = to_text(b['c'])
            parse(t, errors, '%s block %d' % (cid, bi))
            for i in re.findall(r'\bid="([^"]+)"', MATH.sub('', t)):
                if i in new_ids:
                    errors.append('%s: id %s used twice' % (cid, i))
                new_ids[i] = cid
            p = prose(t)
            for ch, nm in ((';', 'semicolon'), ('\u2014', 'em dash'), ('\u2013', 'en dash')):
                if ch in p:
                    k = p.find(ch); errors.append('%s block %d: %s near %r' % (cid, bi, nm, re.sub(r'\s+', ' ', p[max(0, k - 50):k + 10])))
    moved_ids = set(i for uids in moved_by_old.values() for uid in uids for i in U[uid]['ids'])
    for i, cid in new_ids.items():
        if i in base_ids and i not in moved_ids:
            errors.append('%s: new id %s collides with an existing id' % (cid, i))
    for cid, obj in list(new_objs.items()) + list(old_objs.items()):
        for b in obj['blocks']:
            for t in re.findall(r'href="#([^"]+)"', MATH.sub('', to_text(b['c']))):
                if not t.startswith('appG-') and t not in base_ids and t not in new_ids and t not in new_objs and not (t.endswith('-b') and t[:-2] in splits):
                    errors.append('%s: link to #%s has no target' % (cid, t))
    if errors:
        print('\n'.join('  FAIL ' + e for e in errors)); print('course build: %d problem(s), nothing written' % len(errors)); return 1
    for c in data['ch']:
        if c['id'] not in old_objs:
            old_objs[c['id']] = json.loads(inventory.git_show(BASE, 'ch/%s.json' % c['id']))
    intro_new = open(os.path.join(C, 'intro-parts.src.html'), encoding='utf-8').read()
    for b in old_objs['intro']['blocks']:
        if b.get('i') == 'parts-overview':
            b['t'] = re.search(r'<h3 id="parts-overview">(.*?)</h3>', intro_new).group(1); b['c'] = to_tokens(intro_new)
    for cid, obj in list(new_objs.items()) + list(old_objs.items()):
        if cid in old_objs:
            for b in obj['blocks']:
                t = to_text(b['c']); r = arrange.relabel(t, cid) if b.get('i') != 'parts-overview' else t
                if r != t:
                    b['c'] = to_tokens(r)
        open(os.path.join(CH, cid + '.json'), 'w', encoding='utf-8', newline='\n').write(dumps(obj))
    # timed sessions for every module that is written as sections
    pf = os.path.join(C, 'plan-fixes.json'); pf = json.load(open(pf, encoding='utf-8')) if os.path.exists(pf) else {}
    plans, lesson_ids = {}, set(m['id'] for m in cfg['modules'] if 'core' not in m)
    for cid, obj in list(new_objs.items()) + list(old_objs.items()):
        kind = next((c['k'] for c in data['ch'] if c['id'] == cid), 'm')
        if cid in lesson_ids:
            plans[cid] = sessions.lesson_plan(cid, obj)
        elif kind == 'm' or cid in ('appE', 'next'):
            plans[cid] = sessions.apply(cid, obj, pf)
            open(os.path.join(CH, cid + '.json'), 'w', encoding='utf-8', newline='\n').write(dumps(obj))
    json.dump(plans, open(os.path.join(C, 'plans.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    bad = arrange.check_fixes()
    if bad:
        print('\n'.join('  FAIL ' + e for e in bad)); return 1
    ov = json.loads(arrange.relabel(inventory.git_show(BASE, 'ov.json'), 'ov'))     # overview boxes: they follow their sections into the lessons
    new_ov = json.load(open(os.path.join(C, 'intros', 'overviews.json'), encoding='utf-8'))
    for old, new in new_ov['sections'].items():                              # these six became a closing summary, so that the session still opens with its question
        if 'Looking back: ' not in json.dumps([b for o in new_objs.values() for b in o['blocks'] if b.get('i') == new], ensure_ascii=False):
            print('  FAIL overviews.json: no closing summary in', new); return 1
        del ov['sec'][old]
    memo = sum(open(os.path.join(ROOT, 'ch', f), encoding='utf-8').read().count('<strong>Memorize.</strong>') for f in os.listdir(os.path.join(ROOT, 'ch')))
    for kind, key, a, b in new_ov['text']:                                     # each correction applies exactly once
        t = json.dumps(ov[kind][key], ensure_ascii=False)
        if t.count(a) != 1:
            print('  FAIL overview %s: %s' % (key, a)); return 1
        ov[kind][key] = json.loads(t.replace(a, b.replace('{memo}', str(memo))))
    for cid, html in new_ov['modules'].items():
        ov['ch'][cid] = to_tokens(html)
    open(os.path.join(ROOT, 'ov.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(ov, ensure_ascii=False, separators=(',', ':')))
    json.dump(placements, open(os.path.join(C, 'placements.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
    # ---- register in index.html ----
    page = inventory.git_show(BASE, 'index.html')
    m = re.search(r'(<script id="guide-data" type="application/json">)(.*?)(</script>)', page, re.S)
    D = json.loads(m.group(2))
    part = cfg['part']; D['parts'].append(part); pi = len(D['parts']) - 1
    search, moved_map = [], {}
    for mod in cfg['modules']:
        obj = new_objs[mod['id']]; ci = len(D['ch'])
        full = ''.join(to_text(b['c']) for b in obj['blocks'])
        D['ch'].append({'id': mod['id'], 'k': 'm', 'l': mod['label'], 't': mod['title'], 's': mod['short'], 'p': pi,
                        'secs': [[b['i'], b['t']] for b in obj['blocks'] if 'i' in b], 'np': full.count('class="box exer"')})
        search.append(['M', ci, mod['id'], mod['label'], mod['title'], ''])
        for b in obj['blocks']:
            if 'i' in b:
                search.append(['S', ci, b['i'], mod['label'], b['t'], ''])
            t = to_text(b['c'])
            for bx in re.finditer(r'<div class="box (?:thm|def|ex|exer)"[^>]*\bid="([^"]+)"[^>]*><div class="label">(.*?)</div>', t, re.S):
                lab = re.sub(r'\s+', ' ', re.sub(r'<span class="(?:chip[^"]*|stars|bname)"[^>]*>.*?</span>|<[^>]+>', '', bx.group(2), flags=re.S)).strip()
                nm = re.search(r'<span class="bname">\((.*?)\)</span>', bx.group(2), re.S)
                if bx.group(1) not in moved_ids and lab.split(' ')[0] in TAGS:
                    search.append([TAGS[lab.split(' ')[0]], ci, bx.group(1), lab, re.sub(r'<[^>]+>|[\u27e6\u27e7]', '', nm.group(1)) if nm else '', ''])
        for uid in mod['_used']:
            for i in U[uid]['ids']:
                D['ids'][i] = ci
            moved_map.setdefault(mod['id'], [])
            if U[uid]['chapter'] not in moved_map[mod['id']]:
                moved_map[mod['id']].append(U[uid]['chapter'])
    for cid, obj in new_objs.items():                    # an item of an earlier opening that moved into a lesson keeps its address
        ci = [k for k, c in enumerate(D['ch']) if c['id'] == cid][0]
        for b in obj['blocks']:
            for i in re.findall(r'<div class="box [^"]*" id="([^"]+)"', to_text(b['c'])):
                if not i.startswith(cid + '-') and i not in D['ids']:
                    D['ids'][i] = ci
    place = dict((c['id'], k) for k, c in enumerate(D['ch']))
    for cid, (sid, title, html) in opened.items():
        c = D['ch'][place[cid]]; c['secs'].insert(0, [sid, title]); search.append(['S', place[cid], sid, c['l'], title, ''])
        for bx in re.finditer(r'<div class="box (?:thm|def|ex)" id="([^"]+)"><div class="label">(\w+ [\w.]+)(?: <span class="bname">\((.*?)\)</span>)?</div>', html, re.S):
            search.append([TAGS[bx.group(2).split(' ')[0]] if bx.group(2).split(' ')[0] in TAGS else 'D', place[cid], bx.group(1), bx.group(2), re.sub(r'<[^>]+>|[\u27e6\u27e7]', '', bx.group(3) or ''), ''])
    for cid, secs_ in added.items():
        c = D['ch'][place[cid]]
        for sid, title, html, nxt in secs_:
            ix = [k for k, x in enumerate(c['secs']) if x[0] == nxt]
            c['secs'].insert(ix[0] if ix else len(c['secs']), [sid, title]); search.append(['S', place[cid], sid, c['l'], title, ''])
            c['np'] = (c.get('np') or 0) + html.count('class="box exer"')
            for bx in re.finditer(r'<div class="box (?:thm|def|ex|exer)" id="([^"]+)"><div class="label">(\w+ [\w.]+)(?: <span class="stars"[^>]*>[^<]*</span>)?(?: <span class="bname">\((.*?)\)</span>)?</div>', html, re.S):
                if bx.group(2).split(' ')[0] in TAGS:
                    search.append([TAGS[bx.group(2).split(' ')[0]], place[cid], bx.group(1), bx.group(2), re.sub(r'<[^>]+>|[\u27e6\u27e7]', '', bx.group(3) or ''), ''])
    for cid, (gone, last) in folded.items():
        c = D['ch'][place[cid]]
        c['secs'] = [[x[0], fold.TITLES.get(x[0], x[1])] for x in c['secs'] if x[0] not in gone] + ([list(last)] if last else [])
    for c in D['ch']:
        if c['id'] == 'intro':
            for sec in c['secs']:
                if sec[0] == 'parts-overview':
                    sec[1] = 'The fourteen parts'
    D['moved'] = moved_map
    hook = "    function paintLate() {\n      var ch = chId(); if (!ch || !all[ch]) return;"
    if hook not in page:
        print('  FAIL the highlight hook was not found in index.html'); return 1
    mig = ("    // Revision migration, version 1. When text moved from an old module to this one, a highlight that the old\n"
           "    // module can no longer place follows its text here. A highlight that is not found stays where it was, listed as lost.\n"
           "    function migrateInto(ch) {\n      var from = (D.moved && D.moved[ch]) || [], bl = blocks(), log = store.get('hlmig', { v: 1, moved: [] }), n = 0;\n"
           "      from.forEach(function (old) {\n        (all[old] || []).slice().forEach(function (h) {\n          if (!h.lost) return;\n"
           "          var at = h.segs.map(function (sg) { for (var i = 0; i < bl.length; i++) { var j = textOf(nodes(bl[i])).indexOf(sg.q); if (j >= 0) return { b: i, s: j, e: j + sg.q.length }; } return null; });\n"
           "          if (at.some(function (x) { return !x; })) return;\n"
           "          h.segs.forEach(function (sg, i) { sg.b = at[i].b; sg.s = at[i].s; sg.e = at[i].e; });\n"
           "          delete h.lost; h.from = old; list(ch).push(h);\n"
           "          all[old] = all[old].filter(function (x) { return x.id !== h.id; }); if (!all[old].length) delete all[old];\n"
           "          log.moved.push({ id: h.id, from: old, to: ch }); n++;\n        });\n      });\n"
           "      if (n) { store.set('hlmig', log); save(); }\n    }\n")
    page = page.replace(hook, mig + "    function paintLate() {\n      var ch0 = chId(); if (ch0) migrateInto(ch0);\n      var ch = chId(); if (!ch || !all[ch]) return;")
    s1 = json.loads(inventory.git_show(BASE, 'search.json'))
    for e in s1:
        if e[0] == 'S' and e[2] in fold.TITLES:
            e[4] = fold.TITLES[e[2]]
        if e[2] in D['ids'] and e[2] in moved_ids:
            e[1] = D['ids'][e[2]]
        if e[2] == 'parts-overview':
            e[4] = 'The fourteen parts'
    # Appendix F, the list of all definitions and results, needs every chapter in its final form
    order = json.load(open(arrange.ORDER, encoding='utf-8'))
    app = build_chapter(arrange.spine(D, order))
    open(os.path.join(CH, 'appF.json'), 'w', encoding='utf-8', newline='\n').write(dumps(app))
    D['ch'].append({'id': 'appF', 'k': [c for c in D['ch'] if c['id'] == 'appE'][0]['k'], 'l': 'Appendix F', 't': 'Every Definition and Result, in Logical Order', 's': 'Definitions and results', 'p': -1, 'secs': [[b['i'], b['t']] for b in app['blocks'] if 'i' in b], 'np': 0})
    # Appendix G, the study calendars. The introduction names the times of one route
    chapters = dict((c['id'], ''.join(to_text(b['c']) for b in json.load(open(os.path.join(CH, c['id'] + '.json'), encoding='utf-8'))['blocks'])) for c in D['ch'])
    load = os.path.join(C, 'reports', 'workload-parts.json'); load = json.load(open(load, encoding='utf-8')) if os.path.exists(load) else None
    src, cal, wk = studycal.page(D, order, plans, chapters, load)
    app = build_chapter(src)
    open(os.path.join(CH, 'appG.json'), 'w', encoding='utf-8', newline='\n').write(dumps(app))
    open(os.path.join(ROOT, 'cal.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(cal, ensure_ascii=False, separators=(',', ':')))
    x = next(v for k, v in wk.items() if k.startswith('A minimal core'))
    t = open(os.path.join(CH, 'intro.json'), encoding='utf-8').read(); assert t.count('{{mincore}}') == 1
    open(os.path.join(CH, 'intro.json'), 'w', encoding='utf-8', newline='\n').write(t.replace('{{mincore}}', '%d sessions: %d weeks at 5 hours, %d weeks at 10 hours' % (x['n'], x['w'][5], x['w'][10])))
    D['ch'].append({'id': 'appG', 'k': [c for c in D['ch'] if c['id'] == 'appE'][0]['k'], 'l': 'Appendix G', 't': 'Study Calendars for 3, 5 and 10 Hours a Week', 's': 'Study calendars', 'p': -1, 'secs': [[b['i'], b['t']] for b in app['blocks'] if 'i' in b], 'np': 0})
    s2 = json.loads(inventory.git_show(BASE, 'search2.json')) + search + [['M', len(D['ch']) - 2, 'appF', 'Appendix F', 'Every Definition and Result, in Logical Order', ''], ['M', len(D['ch']) - 1, 'appG', 'Appendix G', 'Study Calendars for 3, 5 and 10 Hours a Week', '']]
    s2 += [['S', len(D['ch']) - 1, b['i'], 'Appendix G', b['t'], ''] for b in app['blocks'] if 'i' in b]
    chapters['appG'] = ''.join(to_text(b['c']) for b in app['blocks']); graduate.build(D, order, chapters)
    page = arrange.arrange(page, D, [s1, s2])
    m = re.search(r'(<script id="guide-data" type="application/json">)(.*?)(</script>)', page, re.S)
    page = page[:m.start(2)] + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + page[m.end(2):]
    open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8', newline='\n').write(page)
    open(os.path.join(ROOT, 'search.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(s1, ensure_ascii=False, separators=(',', ':')))
    open(os.path.join(ROOT, 'search2.json'), 'w', encoding='utf-8', newline='\n').write(json.dumps(s2, ensure_ascii=False, separators=(',', ':')))
    print('%d proof(s) added to statements that had none' % len(proof_ids))
    print('course build: %d new module(s), %d unit(s) moved out of %d old chapter(s), %d search entries added' % (len(new_objs), len(placements), len(old_objs), len(search)))
    return 0


if __name__ == '__main__':
    sys.exit(main())
