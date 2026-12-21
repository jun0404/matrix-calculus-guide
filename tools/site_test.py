#!/usr/bin/env python3
"""Browser test of the rebuilt modules. Serves the repository locally and drives headless Chrome.

    KATEX_JS=/path/to/katex.min.js python3 tools/site_test.py

Checks, at desktop and phone width: every rebuilt module renders with no formula errors, every moved item opens
from its old address inside its new module, a solved mark and a memo page keyed to a moved problem are still
attached to it, a highlight made on moved text follows the text, and a clean browser shows nothing as finished.
"""
import asyncio, json, os, subprocess, sys, time
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PORT = 8791
KATEX = open(os.environ['KATEX_JS'], 'rb').read()
CFG = json.load(open(os.path.join(ROOT, 'course', 'modules.json'), encoding='utf-8'))
PL = json.load(open(os.path.join(ROOT, 'course', 'placements.json'), encoding='utf-8'))
INV = dict((u['id'], u) for u in json.load(open(os.path.join(ROOT, 'course', 'inventory.json'), encoding='utf-8'))['units'])
fails, notes = [], []
SEEN = """id => { const e=document.getElementById(id); if(!e) return false;
    if (e.closest('defs') || /^(marker|linearGradient|radialGradient|clipPath|pattern|mask|symbol|filter)$/.test(e.tagName)) return 'drawing';
    const r=e.getBoundingClientRect(); return r.top<innerHeight && r.bottom>0; }"""


async def page_for(b, width, storage=None):
    ctx = await b.new_context(viewport={'width': width, 'height': 900})
    page = await ctx.new_page()
    await page.route('**/katex.min.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=KATEX, headers={'access-control-allow-origin': '*'}))
    await page.route('https://fonts.googleapis.com/**', lambda r: r.abort())
    if storage:
        await page.add_init_script('(function(){var s=%s;for(var k in s){if(localStorage.getItem(k)===null)localStorage.setItem(k,s[k]);}})();' % json.dumps(storage))
    return ctx, page


async def go(page, anchor):
    await page.goto('http://127.0.0.1:%d/#%s' % (PORT, anchor), wait_until='load')
    await page.wait_for_function("document.querySelector('#chapter') && document.querySelector('#chapter').getAttribute('data-ready')==='1'", timeout=40000)
    await page.wait_for_timeout(500)
    return await page.evaluate("document.querySelector('#chapter').getAttribute('data-ch')")


async def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(1.0)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
            for width in (1100, 390):
                ctx, page = await page_for(b, width)
                for mod in CFG['modules']:
                    ch = await go(page, mod['id'])
                    info = await page.evaluate("""() => { const c=document.querySelector('#content'); return {
                        katex:c.querySelectorAll('.katex').length, kerr:c.querySelectorAll('.katex-error').length, secs:c.querySelectorAll('h3').length,
                        exer:c.querySelectorAll('.box.exer').length, tools:c.querySelectorAll('.box.exer .ptools').length,
                        ptype:[...c.querySelectorAll('.box.thm .ptype')].map(e=>e.textContent), title:document.title,
                        clip:[...c.querySelectorAll('p,li')].filter(e=>e.scrollWidth>e.clientWidth+6).length,
                        done:document.querySelectorAll('a.ch.done').length}; }""")
                    notes.append('%s at %dpx: %s' % (mod['id'], width, json.dumps(info)))
                    if ch != mod['id'] or info['kerr'] or info['exer'] != info['tools'] or info['done']:
                        fails.append('%s at %dpx: %s' % (mod['id'], width, info))
                # every moved item opens from its old address in its new module
                bad = 0
                for uid, pl in PL.items():
                    u = INV[uid]
                    if not u['ids']:
                        continue
                    ch = await go(page, u['ids'][0])
                    ok = await page.evaluate(SEEN, u['ids'][0])
                    if ok == 'drawing':
                        # an id that only names a part of a drawing (an arrowhead) is not an address a reader can be
                        # taken to: follow the link left in the old chapter instead, which must lead to the item
                        await go(page, u['chapter'])
                        href = await page.evaluate("uid => { const a=document.querySelector('p[data-moved=\"'+uid+'\"] a.ref'); return a ? a.getAttribute('href') : null; }", uid)
                        ch = await go(page, href[1:]) if href else None
                        ok = bool(href) and (await page.evaluate(SEEN, href[1:])) is True
                    if ch != pl['module'] or not ok:
                        bad += 1; fails.append('old address #%s opens %s (expected %s), visible %s' % (u['ids'][0], ch, pl['module'], ok))
                notes.append('%dpx: %d old addresses of moved items checked, %d wrong' % (width, sum(1 for u in PL if INV[u]['ids']), bad))
                await ctx.close()
            # saved data: a solved mark, a memo page and a highlight on a moved problem
            moved_ex = [u for u in PL if INV[u]['type'] == 'exer' and INV[u]['subtype'] == 'problem']
            if moved_ex:
                uid = moved_ex[-1]; u = INV[uid]; old = u['chapter']; new = PL[uid]['module']
                quote = await find_quote(b, new, u['ids'][0])
                store = {'mcg:solved': json.dumps({u['ids'][0]: 1}), 'mcg:done': json.dumps({old: 1}),
                         'mcg:hl': json.dumps({old: [{'id': 'h1', 'c': 'y', 't': 1, 'segs': [{'b': u['block'], 's': 5, 'e': 5 + len(quote), 'q': quote}]}]})}
                ctx, page = await page_for(b, 1100, store)
                await go(page, old)                       # the old module can no longer place the highlight
                lost = await page.evaluate("JSON.parse(localStorage.getItem('mcg:hl'))")
                await go(page, u['ids'][0])               # the new module picks it up
                after = await page.evaluate("JSON.parse(localStorage.getItem('mcg:hl'))")
                state = await page.evaluate("""id => { const e=document.getElementById(id); return {
                    solved: e.querySelector('[data-solved]').textContent, painted: e.querySelectorAll('[data-h]').length,
                    newDone: !!document.querySelector('a.ch.done[data-ch="%s"]'), oldDone: !!document.querySelector('a.ch.done[data-ch="%s"]'),
                    log: JSON.parse(localStorage.getItem('mcg:hlmig')||'null')}; }""" % (new, old), u['ids'][0])
                notes.append('saved data on %s (%s): lost in old module=%s, after=%s, state=%s' % (u['label'], uid, bool(lost.get(old, [{}])[0].get('lost')), json.dumps(after)[:160], json.dumps(state)))
                if state['solved'] != 'Solved' or not state['painted'] or new not in after or state['newDone'] or not state['oldDone']:
                    fails.append('saved data did not carry over: %s' % state)
                await ctx.close()
            await b.close()
    finally:
        srv.terminate()
    for n in notes:
        print(n)
    for f in fails:
        print('  FAIL ' + f)
    print('site test: %d check(s) failed' % len(fails))
    return 1 if fails else 0


async def find_quote(b, new, anchor):
    """A stretch of plain text inside the moved problem, used as the text of a test highlight."""
    ctx, page = await page_for(b, 1100)
    await go(page, anchor)
    q = await page.evaluate("""id => { const e=document.getElementById(id); const w=document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
        let n; while(n=w.nextNode()){ const t=n.nodeValue.trim(); if(t.split(' ').length>=6 && !n.parentElement.closest('.katex,details,.label,.ptools')) return t.slice(0,40); } return ''; }""", anchor)
    await ctx.close()
    return q


if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
