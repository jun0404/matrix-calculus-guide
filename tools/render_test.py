#!/usr/bin/env python3
"""Open every chapter in a browser at phone and desktop width.  KATEX_JS=/path/katex.min.js python3 tools/render_test.py
Checks: it loads, no formula errors, no sideways scrolling of the page, every exercise has its tools, the next button
follows course/order.json, the contents list every module once, and items of the new sections open from their address."""
import asyncio, json, os, re, subprocess, sys, time
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PORT = 8793
KATEX = open(os.environ['KATEX_JS'], 'rb').read(); fails = []
D = json.loads(re.search(r'<script id="guide-data" type="application/json">(.*?)</script>', open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read(), re.S).group(1))


async def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as p:
            b = await p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
            for width in (390, 1100):
                ctx = await b.new_context(viewport={'width': width, 'height': 900}); page = await ctx.new_page(); errs = []
                page.on('pageerror', lambda e: errs.append(str(e)[:200]))
                await page.route('**/katex.min.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=KATEX, headers={'access-control-allow-origin': '*'}))
                await page.route('https://fonts.googleapis.com/**', lambda r: r.abort())
                await page.goto('http://127.0.0.1:%d/' % PORT, wait_until='load')
                toc = await page.evaluate("[...document.querySelectorAll('#drawer a.ch')].map(a=>a.dataset.ch)")
                cards = await page.evaluate("[...document.querySelectorAll('.modlist a[data-ch]')].map(a=>a.dataset.ch)")
                if toc != [c['id'] for c in D['ch']] or cards != toc[1:]: fails.append('contents differ from the chapter order')
                for k, c in enumerate(D['ch']):
                    await page.evaluate("h=>{location.hash=h}", c['id'])
                    try:
                        await page.wait_for_function("id=>{const e=document.querySelector('#chapter');return e&&e.getAttribute('data-ch')===id&&e.getAttribute('data-ready')==='1'&&document.querySelector('.pager')}", arg=c['id'], timeout=60000)
                    except Exception:
                        fails.append('%s at %d did not load' % (c['id'], width)); continue
                    r = await page.evaluate("""()=>{const c=document.querySelector('#chapter');return {k:c.querySelectorAll('.katex-error').length,o:document.documentElement.scrollWidth-innerWidth,
                        x:c.querySelectorAll('.box.exer').length,t:c.querySelectorAll('.box.exer .ptools').length,h:[...c.querySelectorAll('h3')].map(e=>e.id),
                        n:(c.querySelector('.pager .nx')||{getAttribute:()=>''}).getAttribute('href'),sketch:[...c.querySelectorAll('.box.thm')].filter(e=>/-o-|^mp-/.test(e.id)&&!e.querySelector('.ptype')).length,
                        wide:[...c.querySelectorAll('.box p, .box li')].filter(e=>e.scrollWidth>e.clientWidth+8).length}}""")
                    want = '#' + D['ch'][k + 1]['id'] if k + 1 < len(D['ch']) else ''
                    if r['k'] or r['o'] > 0 or r['x'] != r['t'] or (r['n'] or '') != want: fails.append('%s at %d: %s' % (c['id'], width, {a: v for a, v in r.items() if a != 'h'}))
                    if r['sketch'] : fails.append('%s at %d: %d new results without a proof label' % (c['id'], width, r['sketch']))
                    if [s[0] for s in c['secs']] != [i for i in r['h'] if i in [s[0] for s in c['secs']]]: fails.append('%s: section list differs from the page' % c['id'])
                if errs: fails.append('script errors at %d: %s' % (width, errs[:3]))
                for a in ('gd-o-epi', 'mp-change-rn', 'kern-o-moore', 'fr-slt-o-ab', 'appF-stoch', 'appG-ito', 'sp-num-bias', 'sp-exit-feller', 'sp-ml-signal', 'part-mixed', 'part-found'):
                    await page.goto('http://127.0.0.1:%d/?x=%s#%s' % (PORT, a, a), wait_until='load'); await page.wait_for_timeout(1500)
                    v = await page.evaluate("id=>{const e=document.getElementById(id); if(!e) return null; const r=e.getBoundingClientRect(); return [r.top, innerHeight]}", a)
                    if not v or not -60 <= v[0] < v[1]: fails.append('address #%s at %d opens at %s' % (a, width, v))
                # the planner of Appendix G gives the numbers of its table, for every route and speed, and leaves out finished modules
                await page.goto('http://127.0.0.1:%d/?x=cal#appG-make' % PORT, wait_until='load'); await page.wait_for_selector('.calapp select', timeout=30000)
                v = await page.evaluate("""()=>{const h=document.querySelector('.calapp'),S={};h.querySelectorAll('select').forEach(s=>S[s.dataset.c]=s);
                    const set=(k,x)=>{S[k].value=x;S[k].dispatchEvent(new Event('change',{bubbles:true}))},wk=()=>parseInt(h.querySelector('.calsum').textContent),bad=[];
                    const rows=[...document.querySelectorAll('#appG-routes')].map(e=>e.closest('section').querySelector('table'))[0].querySelectorAll('tr');
                    for(let r=0;r<S.r.options.length;r++){const c=[...rows[r+1].children].slice(4).map(e=>e.textContent.match(/\\d+/g).map(Number));set('r',r);
                      ['3','5','10'].forEach((x,j)=>{set('h',x);['0','1'].forEach((y,i)=>{set('c',y);if(wk()!==c[j][i])bad.push([r,x,y,wk(),c[j][i]])})});set('c','0')}
                    set('r',0);set('h','5');const n=h.querySelectorAll('.calw').length;h.querySelector('[data-c=more]').click();
                    return {bad,n,m:h.querySelectorAll('.calw').length,links:h.querySelectorAll('.calw a.ref').length,raw:/\\[\\[|undefined|NaN/.test(h.textContent),o:document.documentElement.scrollWidth-innerWidth}}""")
                if v['bad'] or v['n'] != 4 or v['m'] != 12 or v['raw'] or v['o'] > 0 or v['links'] < 40: fails.append('planner at %d: %s' % (width, v))
                await ctx.close()
            await b.close()
    finally:
        srv.terminate()
    print('\n'.join('  FAIL ' + f for f in fails)); print('render test: %d chapters at 2 widths, %d problem(s)' % (len(D['ch']), len(fails))); return 1 if fails else 0
sys.exit(asyncio.run(main()))
