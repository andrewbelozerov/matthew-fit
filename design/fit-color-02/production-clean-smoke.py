"""Production text hygiene and approved starter-profile regression on real browser engines."""
import functools, hashlib, http.server, json, pathlib, re, threading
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
html=(ROOT/'index.html').read_text()
assert 'Баба Яга' not in html and 'value:[164,56,36,96' not in html
files=json.loads(re.search(r'files=(\[.*?\]);',(ROOT/'sw.js').read_text()).group(1))
for path,digest,_ in files:
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
key='matthew.fit.preview.profile.v1'
welcome='matthew.fit.preview.welcome.v1'
screens=ROOT/'clean-screens';screens.mkdir(exist_ok=True)
results=[]
bad=re.compile(r'Баба Яга|\b(?:undefined|NaN|TODO|FIXME|Lorem ipsum|debug|QA)\b|\[object Object\]|\{\{[^}]+\}\}|data:image/|(?:^|\s)null(?:$|\s)',re.I|re.M)
def scan(p):
    text=p.locator('body').inner_text()
    for el in p.locator('m-install').all():
        text+='\n'+el.evaluate("e=>e.shadowRoot?.querySelector('main')?.innerText||e.shadowRoot?.textContent||''")
    hit=bad.search(text)
    assert not hit,(hit.group(0) if hit else '',text[:300])
def action(p,k):p.locator(f'[data-action="{k}"]').click()
def shot(p,tag):p.screenshot(path=str(screens/(tag+'.png')),animations='disabled')
def get(p):return p.evaluate(f"localStorage.getItem('{key}')")
def run(b,engine,theme):
    tag=engine+'-'+theme
    ctx=b.new_context(viewport={'width':390,'height':844},color_scheme=theme,has_touch=True,user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1')
    p=ctx.new_page(); errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    try:
        p.goto(url,wait_until='load')
        expect(p.locator('m-install')).to_be_visible()
        scan(p)
        p.get_by_role('button',name='Продолжить в браузере').click()
        expect(p.locator('#profile-title')).to_have_text('Гарри Поттер')
        expect(p.locator('.slot-main').first).to_be_visible()
        assert get(p) is None
        scan(p);shot(p,tag+'-starter-sizes')
        action(p,'mode:metrics')
        expect(p.locator('.fit-measurements .metric:visible')).to_have_count(5)
        expect(p.locator('.fit-measurements .metric strong:visible')).to_have_text(['150','68','—','73','24,5'])
        scan(p);shot(p,tag+'-starter-metrics')
        p.locator('details.fit-extra-measures summary').click()
        expect(p.locator('.fit-measurements .metric strong')).to_have_text(['150','68','—','73','24,5','53','29','53','—','33','63','13','—','73','—','36','26','—'])
        scan(p);p.locator('details.fit-extra-measures summary').click()
        action(p,'mode:colors')
        expect(p.locator('#palette-color')).to_have_value('Глубокая зима')
        expect(p.locator('.palette-context')).to_have_text('Ваша палитра')
        expect(p.locator('.fabric')).to_be_visible()
        scan(p);shot(p,tag+'-starter-colors')
        p.locator('#palette-color').select_option('Мягкая осень')
        expect(p.locator('.palette-context')).to_have_text('Справочный просмотр')
        expect(p.locator('.fabric')).to_be_visible()
        assert get(p) is None
        scan(p);p.locator('#palette-color').select_option('Глубокая зима')
        expect(p.locator('.palette-context')).to_have_text('Ваша палитра')
        action(p,'menu');scan(p);action(p,'send')
        exported=p.locator('#measure-text').input_value()
        assert 'Имя: Гарри Поттер' in exported and 'Обхват пояса: 63 см' in exported and 'Обхват талии:' not in exported
        scan(p);action(p,'menu-back')
        for k in ['about','install-guide','share-app','paste']:
            action(p,k);scan(p);action(p,'menu-back')
        action(p,'settings')
        expect(p.locator('#person-name')).to_have_value('Гарри Поттер')
        expect(p.locator('#person-age')).to_have_value('11')
        expect(p.locator('#person-category')).to_have_value('boy')
        expect(p.locator('#person-color')).to_have_value('Глубокая зима')
        expected={'height':'150','chest':'68','waist':'','hips':'73','foot':'24,5','head':'53','neck':'29','arm':'53','handGirth':'','shoulders':'33','belt':'63','wrist':'13','handLength':'','inside':'73','outside':'','thigh':'36','calf':'26','width':''}
        actual=p.locator('#profile-editor .metric input').evaluate_all('xs=>Object.fromEntries(xs.map(x=>[x.name,x.value]))')
        assert actual==expected,actual
        scan(p);shot(p,tag+'-starter-editor')
        p.locator('#person-name').fill('Иван')
        p.locator('#person-category').select_option('boy')
        p.locator('#person-age').fill('11')
        p.locator('#person-color').select_option('')
        p.locator('details.fit-extra-measures summary').click()
        for k in expected:p.locator('#m-'+k).fill('')
        p.locator('#m-height').fill('150')
        p.locator('#m-chest').fill('71')
        p.locator('#m-foot').fill('24,5')
        action(p,'profile-save')
        raw=get(p); rec=json.loads(raw)
        assert rec['name']=='Иван' and rec['category']=='boy' and rec['colorType']==''
        assert len(rec['measurements'])==18 and sum(x['value'] is not None for x in rec['measurements'].values())==3
        if p.locator('#app-menu').count():action(p,'menu')
        action(p,'mode:sizes');scan(p)
        expect(p.locator('.slot-main').first).to_be_visible()
        for k in ['base','outer','daily']:
            action(p,'layer:'+k);scan(p)
            links=p.locator('[data-action^="detail:"]')
            if links.count():links.first.click();scan(p);action(p,'close')
        action(p,'mode:colors')
        for opt in p.locator('#palette-color option').evaluate_all('xs=>xs.map(x=>x.value)'):
            p.locator('#palette-color').select_option(opt);scan(p)
        assert get(p)==raw
        p.reload(wait_until='load');scan(p)
        expect(p.locator('#profile-title')).to_have_text('Иван')
        assert get(p)==raw
        action(p,'menu');action(p,'send');scan(p)
        exported=p.locator('#measure-text').input_value()
        assert 'Рост: 150 см' in exported and 'Цветотип:' not in exported and 'Обхват головы:' not in exported
        action(p,'menu-back');action(p,'paste')
        p.locator('#measure-text').fill('Обхват головы: 54 см')
        action(p,'import-text');scan(p)
        expect(p.locator('#m-head')).to_have_value('54')
        action(p,'profile-save')
        saved=json.loads(get(p))
        assert saved['measurements']['head']['value']==54 and saved['measurements']['height']['value']==150
        assert not errors,errors
        results.append({'case':tag,'status':'PASS'})
    except Exception as e:
        shot(p,tag+'-FAIL')
        results.append({'case':tag,'status':'FAIL','error':str(e)})
    finally:ctx.close()
try:
    with sync_playwright() as pw:
        for engine in ['chromium','webkit']:
            b=getattr(pw,engine).launch()
            try:
                for theme in ['light','dark']:run(b,engine,theme)
            finally:b.close()
finally:
    server.shutdown();server.server_close()
    (ROOT/'clean-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
    print(json.dumps(results,ensure_ascii=False,indent=2))
assert len(results)==4 and all(r['status']=='PASS' for r in results),results
