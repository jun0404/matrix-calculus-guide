#!/usr/bin/env python3
"""The four reader tasks of the graduate route, on a desktop with the keyboard and on a phone with touch.

    KATEX_JS=/path/to/katex.min.js python3 tools/graduate_test.py [folder for screenshots]

Keyboard: every control is focused, must take the focus, and is used with Enter or the space bar. Touch: every control is tapped.
A screenshot is taken at the main points. Afterwards: seven kinds of pages at five widths, both color themes, large text, the
200 percent zoom (a 1280 pixel window with 640 CSS pixels) and reduced motion are checked for sideways scrolling, small touch
targets and errors."""
import asyncio, json, os, re, subprocess, sys, time
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PORT = 8794
KATEX = open(os.environ['KATEX_JS'], 'rb').read(); OUT = sys.argv[1] if len(sys.argv) > 1 else ''
fails, n = [], [0]
URL = 'http://127.0.0.1:%d/' % PORT


def ok(c, name):
    n[0] += 1
    if not c:
        fails.append(name)
    print(('   ok   ' if c else ' WRONG  ') + name)


async def fresh(b, w, h, touch=False, storage=None, **k):
    ctx = await b.new_context(viewport={'width': w, 'height': h}, has_touch=touch, is_mobile=touch, **k); p = await ctx.new_page(); p.errs = []; p.touch = touch
    p.on('pageerror', lambda e: p.errs.append(str(e)[:200]))
    await p.route('**/katex.min.js', lambda r: r.fulfill(status=200, content_type='application/javascript', body=KATEX, headers={'access-control-allow-origin': '*'}))
    await p.route('https://fonts.googleapis.com/**', lambda r: r.abort())
    if storage:
        await p.add_init_script('(function(){var s=%s;for(var k in s){if(localStorage.getItem(k)===null)localStorage.setItem(k,s[k]);}})();' % json.dumps(storage))
    return p


async def go(p, h=''):
    await p.goto(URL + ('#' + h if h else ''), wait_until='load'); await ready(p)


async def ready(p):
    await p.wait_for_function("()=>{const c=document.querySelector('#chapter');return c.hidden||c.getAttribute('data-ready')==='1'}"); await p.wait_for_timeout(350)


async def use(p, sel, key='Enter'):
    """Activate a control: by keyboard on the desktop, by touch on the phone."""
    e = p.locator(sel).first
    if p.touch:
        await e.scroll_into_view_if_needed(); await e.tap()
    else:
        await e.focus()
        ok(await e.evaluate('x=>document.activeElement===x'), 'takes the focus: ' + sel)
        ok(await e.evaluate("x=>{const s=getComputedStyle(x);return s.outlineStyle!=='none'||s.boxShadow!=='none'}"), 'shows the focus: ' + sel)
        await p.keyboard.press(key)
    await p.wait_for_timeout(300)


async def choose(p, sel, v):
    e = p.locator(sel).first
    if not p.touch:
        await e.focus()
    await e.select_option(v); await p.wait_for_timeout(250)


async def shot(p, name):
    if OUT:
        await p.screenshot(path=os.path.join(OUT, '%s-%s.png' % ('phone' if p.touch else 'desktop', name)))
txt = lambda p, s: p.locator(s).first.inner_text()
ls = lambda p, k: p.evaluate("k=>JSON.parse(localStorage.getItem('mcg:'+k)||'null')", k)


async def write(p, text):
    """Type into the page of the memo pad."""
    if await p.locator('#pad-ta').is_hidden():
        await use(p, '#pad [data-mode=type]')
    await p.locator('#pad-ta').fill(text) if p.touch else None
    if not p.touch:
        await p.locator('#pad-ta').focus(); await p.keyboard.type(text)
    await p.wait_for_timeout(900)


async def task1(b, w, h, touch):
    p = await fresh(b, w, h, touch); await go(p); await shot(p, '1a-start')
    ok('Start graduate core' in await txt(p, '#entry'), 'the start screen offers the graduate core'); ok('Resume' not in await txt(p, '#entry'), 'a new reader is not told to resume')
    if not touch:
        await p.keyboard.press('Tab'); ok(await p.evaluate("()=>document.activeElement.textContent") == 'Skip to the text', 'the first Tab offers to skip the menus'); await p.keyboard.press('Enter')
        for k in range(40):
            await p.keyboard.press('Tab')
            if await p.evaluate("()=>document.activeElement.getAttribute('data-setroute')==='grad'"):
                break
        ok(k < 8, 'the button is reached with the Tab key (%d steps)' % (k + 1))
    await use(p, '[data-setroute=grad]'); await ready(p)
    ok(await p.evaluate('location.hash') == '#g-log', 'it opens the lesson on thresholds'); ok('on your route' in await txt(p, '.rpos'), 'the page shows the position on the route')
    await go(p, 'g-log-main')
    await use(p, '#g-log-main-proof [data-view-set=rec]'); ok(await p.locator('#g-log-main-proof .gapa').first.is_hidden(), 'Reconstruct hides the decisive step'); await shot(p, '1b-reconstruct')
    await use(p, '#g-log-main-proof [data-gr=gapshow]'); ok(await p.locator('#g-log-main-proof .gapa').first.is_visible(), 'the missing argument can be shown')
    link = '#g-log-main-proof a.ref >> visible=true'; y = await p.locator(link).first.evaluate('x=>{x.scrollIntoView({block:"center"});return scrollY}')
    await use(p, link); ok(await p.locator('#peek').evaluate("x=>x.classList.contains('open')"), 'a prerequisite opens in the panel'); await shot(p, '1c-prerequisite')
    await use(p, '#peek-go'); await ready(p); ok(await p.evaluate('scrollY') != y or 'g-log-main' not in await p.evaluate('location.hash'), 'and as a page of its own')
    await use(p, '#backpill'); await p.wait_for_timeout(900); await ready(p); ok(abs(await p.evaluate('scrollY') - y) < 60, 'back leads to the same line'); ok('g-log' == await p.evaluate("document.querySelector('#chapter').dataset.ch"), 'in the same lesson')
    await go(p, 'g-log-p-int'); await use(p, '#g-log-p-int [data-pad]'); ok(await p.locator('#exq').is_visible(), 'the exercise opens beside the memo pad')
    await write(p, 'max over i<=j of S_j - S_i, both ends of the walk'); await choose(p, '#exq [data-att]', 'i'); await shot(p, '1d-exercise')
    await p.reload(wait_until='load'); await ready(p)
    ok((await ls(p, 'att') or {}).get('g-log-p-int', {}).get('s') == 'i', 'the result is saved'); ok((await ls(p, 'solved') or {}).get('g-log-p-int') == 1, 'and counts as solved')
    await use(p, '#g-log-p-int [data-pad]'); ok('S_j - S_i' in await p.locator('#pad-ta').input_value(), 'the notes are saved'); ok(not p.errs, 'no script errors: %s' % p.errs[:1]); await p.context.close()


async def task2(b, w, h, touch):
    p = await fresh(b, w, h, touch); await go(p, 'gen-bk-p6'); await use(p, '#gen-bk-p6 [data-pad]'); await write(p, 'old draft on Dudley')
    # turn the storage into that of a reader from before the graduate route: a draft, one solved problem, one finished module, no new keys
    await p.evaluate("()=>{['route','att','rev','known'].forEach(k=>localStorage.removeItem('mcg:'+k));localStorage.setItem('mcg:solved','{\"gen-p1\":1}');localStorage.setItem('mcg:done','{\"m1\":1}')}")
    await p.goto('about:blank'); await go(p, 'gen-bk-p6')
    ok('41.16' in await txt(p, '#gen-bk-p6 .label'), 'the old address leads to Problem 41.16'); top = await p.locator('#gen-bk-p6').evaluate('x=>x.getBoundingClientRect().top'); ok(0 <= top < h / 2, 'and shows it on the screen')
    await use(p, '#gen-bk-p6 [data-pad]'); ok('old draft on Dudley' in await p.locator('#pad-ta').input_value(), 'the old draft is there'); await write(p, ' new line' if not touch else 'old draft on Dudley new line'); await shot(p, '2a-old-draft')
    await use(p, '#exq [data-gr=exclose]'); place = lambda: p.locator('#gen-bk-p6').evaluate('x=>x.getBoundingClientRect().top'); y = await place()
    if await p.locator('#tocr').first.is_hidden():
        await use(p, '.appbar [data-act=menu]')
    await choose(p, '#tocr', 'grad'); ok(abs(await place() - y) < 4, 'switching the route keeps the place (%d to %d)' % (y, await place())); await shot(p, '2b-route'); await choose(p, '#tocr', 'found')
    await p.reload(wait_until='load'); await ready(p); await go(p, 'gen-bk-p6'); await use(p, '#gen-bk-p6 [data-pad]'); ok('new line' in await p.locator('#pad-ta').input_value(), 'the draft survives the switch and a reload')
    ok(await ls(p, 'solved') == {'gen-p1': 1} and await ls(p, 'done') == {'m1': 1}, 'no credit was added and none was lost'); ok(not p.errs, 'no script errors: %s' % p.errs[:1]); await p.context.close()


async def task3(b, w, h, touch):
    p = await fresh(b, w, h, touch); await go(p); await use(p, '[data-act=search] >> visible=true'); await p.locator('#q').fill('77.2'); await p.wait_for_timeout(900); r = await p.locator('#results').inner_text(); await shot(p, '3a-search')
    ok('theorem 77.2' in r.lower() and 'problem 77.2' in r.lower(), 'the search shows the theorem and the problem 77.2 apart')
    await use(p, '#results a[href="#fr-diff-t2"]'); await ready(p); ok('theorem 77.2' in (await txt(p, '#fr-diff-t2 .label')).lower(), 'the theorem opens')
    await go(p, 'fr-diff-compare'); await use(p, '#fr-diff-compare .gxm'); await use(p, '#fr-diff-compare [data-gr=pin]'); ok(await p.locator('#pinbox').is_visible(), 'the assumptions are pinned')
    await p.evaluate("document.getElementById('fr-diff-lab-samp').scrollIntoView()"); await p.wait_for_selector('[data-lab=samp] [data-r=init]'); ok(await p.locator('#pinbox').is_visible(), 'and stay in view at the experiment'); await shot(p, '3b-pinned')
    if touch:
        await use(p, '#pinbox .ib')
    L = '[data-lab=samp] '; await use(p, L + '[data-v=end]'); await choose(p, L + '[data-r=init]', 'normal'); seen = []
    for s in await p.locator(L + '[data-r=solver] option').evaluate_all('o=>o.map(x=>x.value)'):
        await choose(p, L + '[data-r=solver]', s); seen.append(await txt(p, L + '[data-r=out]'))
    ok(len(set(seen)) == len(seen) >= 3, 'each solver has its own numbers'); await choose(p, L + '[data-r=solver]', 'exact'); t = await txt(p, L); await shot(p, '3c-start-error')
    ok('0.3133' in t and '0.1144' in t or '0.1145' in t, 'the exact solver still has the start errors 0.3133 and 0.1145'); ok(not p.errs, 'no script errors: %s' % p.errs[:1]); await p.context.close()


async def task4(b, w, h, touch):
    p = await fresh(b, w, h, touch); await go(p, 'fr-icl-lab-attn'); L = '[data-lab=attn] '; await p.wait_for_selector(L + '[data-r=fwd]'); big = lambda: txt(p, L + '[data-r=big]')
    b0 = await big(); await use(p, L + '[data-r=fwd]'); b1 = await big(); await use(p, L + '[data-r=fwd]'); b2 = await big(); await shot(p, '4a-two-layers')
    ok('0.5' in b1 and b0 != b1 != b2, 'the predictions change from layer to layer: %s' % [x.replace('\n', ' ')[:60] for x in (b0, b1, b2)])
    inp = p.locator(L + '[data-r=E] input'); old = await inp.nth(0).input_value(); await inp.nth(0).fill('2'); await inp.nth(0).press('Enter') if not touch else await inp.nth(0).blur(); await p.wait_for_timeout(300); await inp.nth(3).fill('-1'); await inp.nth(3).press('Enter') if not touch else await inp.nth(3).blur(); await p.wait_for_timeout(300)
    b3 = await big(); ok(b3 != b2, 'changed examples change the result: %s' % b3.replace('\n', ' ')[:60]); await shot(p, '4b-changed')
    await use(p, L + '[data-r=reset]'); ok(await inp.nth(0).input_value() == old, 'reset restores the examples')
    for _ in range(9):
        if await p.locator(L + '[data-r=back]').is_enabled():
            await p.locator(L + '[data-r=back]').click()
    await use(p, L + '[data-r=fwd]'); c1 = await big(); await use(p, L + '[data-r=fwd]'); c2 = await big(); ok((c1, c2) == (b1, b2), 'and the reference predictions come back')
    ok(not p.errs, 'no script errors: %s' % p.errs[:1]); await p.context.close()


async def layouts(b):
    pages = ['', 'g-log-main', 'gen-bk-p6', 'fr-icl-lab-attn', 'fr-diff-lab-samp', 'g-sem-inf', 'appG-sem1']
    wide = "()=>document.documentElement.scrollWidth-document.documentElement.clientWidth"
    small = "()=>[...document.querySelectorAll('#entry .btn,.ptools .btn,.pnavbar .btn,.labbar .btn,.tabbar a,.tabbar button,.appbar button')].filter(e=>e.offsetParent&&getComputedStyle(e).visibility!=='hidden').map(e=>[e.textContent.trim().slice(0,20)||e.getAttribute('aria-label'),Math.round(e.getBoundingClientRect().height)]).filter(x=>x[1]<%d)"
    contrast = """()=>{const P=c=>{const v=(c.match(/[\\d.]+(e-?\\d+)?/g)||[0,0,0,0]).map(Number),m=/^color/.test(c)?255:1;return [v[0]*m,v[1]*m,v[2]*m,v.length>3?v[3]:/transparent/.test(c)?0:1]};
      const over=(a,b)=>[0,1,2].map(i=>a[i]*a[3]+b[i]*(1-a[3])).concat(1), f=x=>{x/=255;return x<=.03928?x/12.92:Math.pow((x+.055)/1.055,2.4)}, L=v=>.2126*f(v[0])+.7152*f(v[1])+.0722*f(v[2]);
      const bg=e=>{const s=[];for(;e;e=e.parentElement){const c=P(getComputedStyle(e).backgroundColor);if(c[3]>0)s.push(c);if(c[3]===1)break}let r=[255,255,255,1];while(s.length)r=over(s.pop(),r);return r};
      const bad=[];document.querySelectorAll('#entry *,.box .label,.gx .btn,.labbar *,.labnow,.labhint,.unit dt,.unit dd,.hyp,.pst,details.rubric>summary,details.wrongp>summary,.gapq,.rpos,.deps summary').forEach(e=>{if(!e.offsetParent||![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim())||e.disabled||e.closest('.katex'))return;const g=bg(e),a=L(over(P(getComputedStyle(e).color),g)),b=L(g),r=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);if(r<4.5)bad.push(e.className+' '+e.textContent.trim().slice(0,24)+' '+r.toFixed(2))});return bad}"""
    for name, w, k, st in [('360', 360, {}, {}), ('390', 390, {}, {}), ('768', 768, {}, {}), ('1024', 1024, {}, {}), ('1440', 1440, {}, {}), ('zoom 200%', 640, {'device_scale_factor': 2}, {}), ('reduced motion', 390, {'reduced_motion': 'reduce'}, {}),
                           ('dark 390', 390, {'color_scheme': 'dark'}, {}), ('dark 1440', 1440, {'color_scheme': 'dark'}, {}), ('large text 390', 390, {}, {'fs': 1}), ('large text 1024', 1024, {}, {'fs': 1})]:
        p = await fresh(b, w, 800, w < 700, {'mcg:settings': json.dumps({'theme': 'auto', 'size': 2})} if st else None, **k); worst, sm, low = 0, [], []
        for h in pages:
            await go(p, h)
            if st:
                await p.evaluate("()=>{document.documentElement.style.fontSize='130%'}"); await p.wait_for_timeout(250)
            if 'color_scheme' in k:
                lum = await p.evaluate("()=>getComputedStyle(document.body).backgroundColor.match(/[\\d.]+/g).slice(0,3).reduce((a,x)=>a+Number(x),0)"); ok(lum < 200, '%s %s: the page is dark (%d)' % (name, h or 'start', lum))
            worst = max(worst, await p.evaluate(wide)); sm += await p.evaluate(small % (40 if w < 700 else 30)); low += await p.evaluate(contrast)
            if OUT and name in ('360', 'dark 390', 'dark 1440', '768', 'large text 390') and h in ('', 'g-log-main', 'fr-diff-lab-samp'):
                await p.screenshot(path=os.path.join(OUT, 'layout-%s-%s.png' % (name.replace(' ', '-'), h or 'start')))
        ok(worst <= 0, '%s: no sideways scrolling (%d)' % (name, worst)); ok(not sm, '%s: controls are large enough %s' % (name, sm[:3])); ok(not low, '%s: text contrast at least 4.5 %s' % (name, sorted(set(low))[:4])); ok(not p.errs, '%s: no script errors %s' % (name, p.errs[:1])); await p.context.close()


async def main():
    srv = subprocess.Popen([sys.executable, '-m', 'http.server', str(PORT), '--bind', '127.0.0.1'], cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
    try:
        async with async_playwright() as pw:
            b = await pw.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
            for w, h, touch in ((1280, 900, False), (390, 844, True)):
                for f in (task1, task2, task3, task4):
                    print('\n%s, %s' % ('phone, touch' if touch else 'desktop, keyboard', f.__name__))
                    try:
                        await f(b, w, h, touch)
                    except Exception as e:
                        ok(False, '%s stopped: %s' % (f.__name__, str(e)[:300].replace('\n', ' ')))
            print('\nlayouts'); await layouts(b); await b.close()
    finally:
        srv.terminate()
    print('\ngraduate test: %d checks, %d failed' % (n[0], len(fails))); print('\n'.join(' - ' + f for f in fails)); return bool(fails)

if __name__ == '__main__':
    sys.exit(asyncio.run(main()))
