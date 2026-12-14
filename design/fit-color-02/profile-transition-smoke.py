"""Reusable profile-transition contract: actual browser storage, native dialog and offline."""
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
key='matthew.fit.preview.profile.v1'
receipt='matthew.fit.profile-transition.v1'
welcome='matthew.fit.preview.welcome.v1'
html=(ROOT/'index.html').read_text()
files=json.loads(re.search(r'files=(\[.*?\]);',(ROOT/'sw.js').read_text()).group(1))
for path,digest,_ in files:
    assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
labels={'height':'Рост','head':'Обхват головы','neck':'Обхват шеи','chest':'Обхват груди','shoulders':'Ширина плеч','waist':'Обхват талии','belt':'Обхват пояса','hips':'Обхват бёдер','arm':'От плеча до запястья','wrist':'Обхват запястья','handLength':'Длина кисти','handGirth':'Обхват кисти','inside':'От паха до пола','outside':'От талии до пола','thigh':'Обхват бедра','calf':'Обхват голени','foot':'Длина стопы','width':'Ширина стопы'}
seed={'height':150,'head':53,'neck':29,'chest':68,'shoulders':33,'belt':63,'hips':73,'arm':53,'wrist':13,'inside':73,'thigh':36,'calf':26,'foot':24.5}
old={'name':'Старый профиль','sex':'male','category':'boy','age':12,'colorType':'Мягкая осень','paletteVersion':2,'measurements':{k:{'name':n,'value':151 if k=='height' else None,'unit':'см'} for k,n in labels.items()},'unknownLegacyField':'preserve'}
raw=json.dumps(old,ensure_ascii=False,indent=2)
screens=ROOT/'transition-screens';screens.mkdir(exist_ok=True)
results=[]
def stored(p,k=key):return p.evaluate('(k)=>localStorage.getItem(k)',k)
def click(p,k):p.locator('#transition-'+k).click()
def absent(p):expect(p.locator('#profile-transition')).to_have_count(0)
def present(p):expect(p.locator('#profile-transition')).to_be_visible()
def shot(p,tag):p.screenshot(path=str(screens/(tag+'.png')),animations='disabled')
def open_case(b,width,theme,value):
    ctx=b.new_context(viewport={'width':width,'height':844},color_scheme=theme,has_touch=True)
    p=ctx.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
    p.goto(url,wait_until='load')
    p.evaluate('([k,r,w,v])=>{localStorage.setItem(w,"1");localStorage.removeItem(r);if(v===null)localStorage.removeItem(k);else localStorage.setItem(k,v)}',[key,receipt,welcome,value])
    p.reload(wait_until='load')
    return ctx,p,errors
def starter(p):
    expect(p.locator('#profile-title')).to_have_text('Гарри Поттер')
    r=json.loads(stored(p));assert r['profileTransition']==1
    assert r['category']=='boy' and r['age']==11 and r['colorType']=='Глубокая зима'
    assert {k:v['value'] for k,v in r['measurements'].items()}=={k:seed.get(k) for k in labels}
def run(b,engine,theme,case):
    tag=f'{engine}-{theme}-{case}'
    width=320 if theme=='dark' else 390
    ctx,p,errors=open_case(b,width,theme,None if case=='fresh' else '{broken' if case=='corrupt' else raw)
    try:
        if case=='fresh':
            absent(p);expect(p.locator('#profile-title')).to_have_text('Гарри Поттер')
            assert stored(p) is None and stored(p,receipt) is None
        elif case=='keep':
            present(p);assert stored(p)==raw;shot(p,tag)
            assert p.locator('#profile-transition').evaluate('e=>e.scrollWidth<=e.clientWidth+1')
            p.keyboard.press('Escape');present(p)
            click(p,'keep');absent(p);assert stored(p)==raw and stored(p,receipt)=='1'
            p.reload(wait_until='load');absent(p);assert stored(p)==raw
        elif case=='replace':
            present(p);click(p,'replace');absent(p);starter(p)
            p.reload(wait_until='load');absent(p);starter(p)
        elif case=='failure':
            present(p)
            p.evaluate("Storage.prototype.setItem=function(){throw new DOMException('test','QuotaExceededError')}")
            for decision in ['keep','replace']:
                click(p,decision);present(p);expect(p.locator('#transition-status')).to_contain_text('Не удалось сохранить выбор')
                assert stored(p)==raw and stored(p,receipt) is None
            p.reload(wait_until='load');present(p);click(p,'keep');absent(p)
        elif case=='conflict':
            present(p)
            p.evaluate('([k,v])=>localStorage.setItem(k,v)',[key,raw+' '])
            click(p,'replace');present(p);expect(p.locator('#transition-status')).to_contain_text('другом окне')
            assert stored(p)==raw+' '
        elif case=='corrupt':
            present(p);shot(p,tag);click(p,'keep');absent(p);assert stored(p)=='{broken'
            p.reload(wait_until='load');absent(p);assert stored(p)=='{broken'
            p.locator('[data-action=recover-profile]').click();present(p);click(p,'replace');absent(p);starter(p)
        elif case=='already':
            present(p);click(p,'replace');absent(p)
            # The same policy marker is independent of the app build version.
            p.reload(wait_until='load');absent(p);starter(p)
            p.locator('[data-action="mode:metrics"]').click()
            p.locator('[data-action=edit]').click();p.locator('#m-height').fill('151')
            p.locator('[data-action=profile-save]').click()
            r=json.loads(stored(p));assert r['profileTransition']==1 and r['measurements']['height']['value']==151
            p.reload(wait_until='load');absent(p)
        elif case=='offline':
            present(p)
            p.wait_for_function("!!navigator.serviceWorker.controller",timeout=35000)
            ctx.set_offline(True)
            p.reload(wait_until='load');present(p);assert stored(p)==raw
            click(p,'replace');absent(p);starter(p)
            p.reload(wait_until='load');absent(p);starter(p)
        assert not errors,errors
        results.append({'case':tag,'status':'PASS'})
    except Exception as e:
        shot(p,tag+'-FAIL');results.append({'case':tag,'status':'FAIL','error':str(e)})
    finally:ctx.close()
try:
    with sync_playwright() as pw:
        for engine in ['chromium','webkit']:
            b=getattr(pw,engine).launch()
            try:
                for theme in ['light','dark']:
                    for case in ['fresh','keep','replace','failure','conflict','corrupt','already']:
                        run(b,engine,theme,case)
                run(b,engine,'light','offline')
            finally:b.close()
finally:
    server.shutdown();server.server_close()
    (ROOT/'transition-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
    print(json.dumps(results,ensure_ascii=False,indent=2))
assert len(results)==30 and all(r['status']=='PASS' for r in results),results
