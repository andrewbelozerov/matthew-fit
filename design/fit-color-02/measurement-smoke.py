"""Focused browser acceptance: measurement disclosure, not a redesign."""
import hashlib, json, pathlib, http.server, threading, functools, re
from playwright.sync_api import sync_playwright, expect
ROOT=pathlib.Path(__file__).resolve().parents[2]
class Handler(http.server.SimpleHTTPRequestHandler):
    extensions_map={**http.server.SimpleHTTPRequestHandler.extensions_map,'.webmanifest':'application/manifest+json','.ico':'image/x-icon'}
    def end_headers(self):
        self.send_header('Cache-Control','no-store')
        super().end_headers()
class Server(http.server.ThreadingHTTPServer):
    request_queue_size=64
server=Server(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/'
sw=(ROOT/'sw.js').read_text()
files=json.loads(re.search(r'files=(\[.*?\]);',sw).group(1))
for path,digest,_ in files:
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
primary=['height','chest','waist','hips','foot']
extra=['head','neck','arm','handGirth','shoulders','belt','wrist','handLength','inside','outside','thigh','calf','width']
screens=ROOT/'measurement-screens';screens.mkdir(exist_ok=True)
results=[]
key='matthew.fit.preview.profile.v1'
def action(p,k):p.locator(f'[data-action="{k}"]').click()
def snap(p,tag):
    p.screenshot(path=str(screens/(tag+'.png')),animations='disabled')
def case(browser,engine,width,theme):
    tag=f'{engine}-{width}-{theme}'
    ctx=browser.new_context(viewport={'width':width,'height':844},color_scheme=theme,has_touch=True)
    ctx.add_init_script("localStorage.setItem('matthew.fit.preview.welcome.v1','1')")
    p=ctx.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    try:
        p.goto(url,wait_until='load')
        if p.locator('m-install').count():
            p.evaluate("document.querySelector('m-install').proceed()")
        action(p,'mode:metrics')
        disclosure=p.locator('details.fit-extra-measures')
        expect(disclosure).not_to_have_attribute('open','')
        expect(p.locator('.fit-measurements .metric:visible')).to_have_count(5)
        expect(p.locator('.fit-measurements .metric')).to_have_count(18)
        if width==390:snap(p,tag+'-collapsed')
        disclosure.locator('summary').click()
        expect(p.locator('.fit-measurements .metric:visible')).to_have_count(18)
        if width==390:snap(p,tag+'-expanded')
        disclosure.locator('summary').click()
        action(p,'edit')
        expect(p.locator('#profile-editor .metric:visible')).to_have_count(5)
        assert p.locator('#profile-editor .metric input').count()==18
        p.locator('#person-name').fill('QA')
        p.locator('#person-category').select_option('boy')
        p.locator('#person-age').fill('11')
        for k in primary:p.locator('#m-'+k).fill('')
        p.locator('#m-height').fill('150')
        disclosure.locator('summary').click()
        p.locator('#m-neck').fill('31')
        p.locator('#m-shoulders').fill('34')
        if width==390:snap(p,tag+'-editor-expanded')
        disclosure.locator('summary').click()
        if width==390:snap(p,tag+'-editor-collapsed')
        action(p,'profile-save')
        saved=json.loads(p.evaluate(f"localStorage.getItem('{key}')"))
        assert len(saved['measurements'])==18
        assert saved['measurements']['height']['value']==150
        assert saved['measurements']['chest']['value'] is None
        assert saved['measurements']['neck']['value']==31
        assert saved['measurements']['shoulders']['value']==34
        action(p,'edit')
        expect(disclosure).not_to_have_attribute('open','')
        disclosure.locator('summary').click()
        expect(p.locator('#m-neck')).to_have_value('31')
        p.locator('#m-neck').fill('bad')
        disclosure.locator('summary').click()
        action(p,'profile-save')
        expect(disclosure).to_have_attribute('open','')
        expect(p.locator('#m-neck')).to_have_attribute('aria-invalid','true')
        p.locator('#m-neck').fill('32')
        disclosure.locator('summary').click()
        action(p,'profile-save')
        p.reload(wait_until='load')
        action(p,'mode:metrics')
        expect(p.locator('.fit-measurements .metric:visible')).to_have_count(5)
        saved=json.loads(p.evaluate(f"localStorage.getItem('{key}')"))
        assert saved['measurements']['neck']['value']==32
        assert saved['measurements']['shoulders']['value']==34
        action(p,'menu');action(p,'paste')
        p.locator('#measure-text').fill('Обхват головы: 54 см')
        action(p,'import-text')
        expect(disclosure).to_have_attribute('open','')
        expect(p.locator('#m-head')).to_have_value('54')
        action(p,'profile-save')
        assert json.loads(p.evaluate(f"localStorage.getItem('{key}')"))['measurements']['head']['value']==54
        action(p,'menu') if not p.locator('#app-menu').count() else None
        action(p,'menu')
        action(p,'mode:metrics')
        p.evaluate("document.documentElement.style.fontSize='32px'")
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
        disclosure.locator('summary').click()
        assert p.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
        if width==390:snap(p,tag+'-200')
        assert not errors,errors
        results.append({'case':tag,'status':'PASS'})
    except Exception as e:
        snap(p,tag+'-FAIL')
        results.append({'case':tag,'status':'FAIL','error':str(e)})
    finally:ctx.close()
try:
    with sync_playwright() as pw:
        for engine in ['chromium','webkit']:
            b=getattr(pw,engine).launch()
            try:
                for width,theme in [(320,'light'),(390,'light'),(390,'dark'),(768,'dark')]:
                    case(b,engine,width,theme)
            finally:b.close()
finally:
    server.shutdown();server.server_close()
    (ROOT/'measurement-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
    print(json.dumps(results,ensure_ascii=False,indent=2))
assert len(results)==8 and all(r['status']=='PASS' for r in results),results
