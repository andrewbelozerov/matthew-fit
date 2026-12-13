"""FIT UX smoke: real Chromium/WebKit, no deploy. Run from repo root."""
import json, pathlib, threading, http.server, functools, re, time, os
from playwright.sync_api import sync_playwright, expect
ROOT=pathlib.Path(__file__).resolve().parents[2]
class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        if self.server.no_store:
            self.send_header("Cache-Control","no-store")
        super().end_headers()
class TestServer(http.server.ThreadingHTTPServer):
    request_queue_size=64
    allow_reuse_address=True
def start_server(port=0,no_store=True):
    srv=TestServer(("127.0.0.1",port),functools.partial(Handler,directory=str(ROOT)))
    srv.no_store=no_store
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    return srv
server=start_server()
port=server.server_port
url=f"http://127.0.0.1:{port}/"
def offline_reload(page,ctx,engine):
    global server
    if engine=="chromium":
        ctx.set_offline(True)
        try:page.reload(wait_until="load")
        finally:ctx.set_offline(False)
        return "browser-offline"
    # Playwright WebKit context.set_offline + reload gave an engine internal error.
    # Stop the origin entirely instead; no-store prohibits relying on HTTP cache.
    origin_port=server.server_port
    server.shutdown()
    server.server_close()
    try:
        page.reload(wait_until="load")
        assert page.evaluate("!!navigator.serviceWorker.controller")
        return "origin-disconnected"
    finally:server=start_server(origin_port)
results=[]
screens=pathlib.Path("ux-screens")
screens.mkdir(exist_ok=True)
def snap(page,tag):
    if page.viewport_size["width"]==390:
        page.screenshot(path=str(screens/(tag+".png")),animations="disabled")
def check(page,tag):
    assert not re.search(r"(?m)^\s*(undefined|null|NaN|\[object Object\])\s*$",page.locator("body").inner_text()),tag
    info=page.evaluate("""()=>({scroll:document.documentElement.scrollWidth,client:document.documentElement.clientWidth,inner:innerWidth,vw:visualViewport.width,offenders:[...document.querySelectorAll('#fit, #fit header, #fit main, #fit nav, #fit select, #fit .fabric, #fit .fabric-rows, #fit .fabric-family, #app-menu, #profile-editor')].map(e=>({tag:e.tagName,cls:e.className?.baseVal??e.className,x:e.getBoundingClientRect().left,right:e.getBoundingClientRect().right,width:e.getBoundingClientRect().width,scroll:e.scrollWidth,client:e.clientWidth})).filter(e=>e.x< -1||e.right>innerWidth+1||e.scroll>e.client+1).slice(0,12)})""")
    assert info["scroll"]<=inner_limit(page)+1,(tag,info)
def inner_limit(page):
    return page.viewport_size["width"]
def action(page,k):
    page.locator(f'[data-action="{k}"]').click(timeout=7000)
def menu(page):
    if not page.locator("#app-menu").count(): action(page,"menu")
def close(page):
    if page.locator("#app-menu").count(): action(page,"menu")
def panel_bounds(page):
    rect=page.locator("#app-menu").bounding_box()
    v=page.evaluate("({x:visualViewport.offsetLeft,y:visualViewport.offsetTop,w:visualViewport.width,h:visualViewport.height})")
    assert rect["x"]>=v["x"]-1 and rect["y"]>=v["y"]-1 and rect["x"]+rect["width"]<=v["x"]+v["w"]+1 and rect["y"]+rect["height"]<=v["y"]+v["h"]+1,(rect,v)
def run(browser,engine,width,height,theme):
    tag=f"{engine}-{width}-{theme}"
    print("CASE",tag,flush=True)
    ctx=browser.new_context(viewport={"width":width,"height":height},color_scheme=theme,has_touch=True)
    ctx.add_init_script("localStorage.setItem('matthew.fit.preview.welcome.v1','1')")
    page=ctx.new_page(); errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(url,wait_until="load")
    expect(page.locator('meta[name="fit-build"]')).to_have_attribute("content","1.6.10")
    check(page,"launch")
    menu(page);panel_bounds(page);check(page,"root menu");snap(page,tag+"-menu")
    for k in ("send","paste","share-app","about","install-guide"):
        if page.locator(f'[data-action="{k}"]').count():
            action(page,k);panel_bounds(page);check(page,k);snap(page,tag+"-"+k);action(page,"menu-back")
    action(page,"settings")
    expect(page.locator("#profile-editor")).to_be_visible();snap(page,tag+"-editor")
    page.locator("#person-name").fill("QA")
    page.locator("#person-category").select_option("boy")
    page.locator("#person-age").fill("11")
    page.locator("#person-color").select_option("Глубокая зима · персональная")
    page.locator("#m-height").fill("150")
    page.locator("#m-foot").fill("24,5")
    action(page,"profile-save");close(page)
    saved=page.evaluate("localStorage.getItem('matthew.fit.preview.profile.v1')")
    assert json.loads(saved)["measurements"]["height"]["value"]==150
    action(page,"mode:colors")
    expect(page.locator("#palette-color")).to_have_value("Глубокая зима · персональная")
    snap(page,tag+"-personal")
    opts=page.locator("#palette-color option").evaluate_all("els=>els.map(e=>e.value)")
    assert len(opts)==13
    for opt in opts:
        page.locator("#palette-color").select_option(opt)
        expect(page.locator(".fabric-family").first).to_be_visible()
        check(page,opt)
        assert page.evaluate("localStorage.getItem('matthew.fit.preview.profile.v1')")==saved
    action(page,"mode:metrics");check(page,"measurements");snap(page,tag+"-metrics")
    action(page,"edit");page.locator("#person-age").fill("abc");action(page,"profile-save")
    expect(page.locator("#e-age")).not_to_be_empty()
    assert page.evaluate("localStorage.getItem('matthew.fit.preview.profile.v1')")==saved
    action(page,"profile-cancel")
    assert page.locator("#profile-editor form").evaluate("e=>e.inert");snap(page,tag+"-confirm")
    action(page,"profile-continue")
    assert not page.locator("#profile-editor form").evaluate("e=>e.inert")
    action(page,"profile-cancel");action(page,"profile-discard")
    action(page,"mode:sizes")
    for k in ("base","daily","outer"):
        action(page,"layer:"+k);check(page,k);snap(page,tag+"-size-"+k)
        details=page.locator('[data-action^="detail:"]')
        if details.count():
            details.first.click();check(page,k+" detail");action(page,"close")
    menu(page);action(page,"paste");msg="Рост: 152 см\nДлина стопы: 245 мм"
    page.locator("#measure-text").fill(msg);action(page,"menu-back");action(page,"paste")
    expect(page.locator("#measure-text")).to_have_value(msg)
    close(page);menu(page);action(page,"paste");expect(page.locator("#measure-text")).to_have_value(msg)
    action(page,"import-text");expect(page.locator("#m-height")).to_have_value("152")
    action(page,"profile-cancel");action(page,"profile-discard")
    expect(page.locator("#measure-text")).to_have_value(msg)
    action(page,"import-text");action(page,"profile-save");action(page,"paste")
    expect(page.locator("#measure-text")).to_have_value("")
    close(page)
    # resize while a menu or editor is open; simulates viewport shrink, not native OS keyboard
    menu(page);action(page,"paste");page.set_viewport_size({"width":width,"height":250});page.wait_for_timeout(150);panel_bounds(page)
    snap(page,tag+"-short-paste");action(page,"menu-back");action(page,"settings");page.wait_for_timeout(100);snap(page,tag+"-short-editor")
    rect=page.locator("#profile-editor").bounding_box()
    assert rect["height"]<=251 and rect["width"]<=width+1,rect
    page.set_viewport_size({"width":width,"height":height});page.wait_for_timeout(150)
    action(page,"profile-cancel");close(page)
    if width==390:
        page.evaluate("document.documentElement.style.fontSize='32px'")
        check(page,"200% sizes")
        menu(page);panel_bounds(page);check(page,"200% menu");snap(page,tag+"-200-menu")
        action(page,"settings");check(page,"200% editor");snap(page,tag+"-200-editor")
        action(page,"profile-cancel");close(page);action(page,"mode:colors");check(page,"200% palette");snap(page,tag+"-200-color")
        page.evaluate("document.documentElement.style.fontSize=''")
    page.reload(wait_until="load")
    assert json.loads(page.evaluate("localStorage.getItem('matthew.fit.preview.profile.v1')"))["measurements"]["height"]["value"]==152
    # PWA cache and offline reload, actual browser SW
    try:page.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.controller",timeout=15000)
    except Exception as exc:
        diagnostic=page.evaluate("""async()=>({registrations:(await navigator.serviceWorker.getRegistrations()).map(r=>({installing:r.installing?.state,waiting:r.waiting?.state,active:r.active?.state})),caches:await caches.keys()})""")
        raise AssertionError(("Service Worker not controlling page",diagnostic)) from exc
    cache=page.evaluate("async()=>await caches.keys()")
    assert page.evaluate("async()=>{const keys=await caches.keys();const c=await caches.open(keys.find(k=>k.endsWith(\"-1.6.10\")));return (await c.keys()).length}")==9
    assert any(k.endswith("-1.6.10") for k in cache),cache
    offline_mode=offline_reload(page,ctx,engine);action(page,"mode:colors")
    expect(page.locator("#palette-color")).to_have_value("Глубокая зима · персональная")
    assert not errors,errors
    results.append({"engine":engine,"width":width,"height":height,"theme":theme,"offline":offline_mode,"status":"PASS"})
    ctx.close()
def upgrade(browser,engine):
    global server,ROOT,url
    import tempfile,subprocess,shutil
    original=ROOT
    baseline="adbede19e9a72523fc64ecf6fb3c802cb906b14f"
    assets=["index.html","sw.js","manifest.webmanifest","icons/apple-touch-icon.png","icons/favicon.ico","icons/favicon.svg","icons/icon-192.png","icons/icon-512.png","icons/maskable-192.png","icons/maskable-512.png"]
    server.shutdown();server.server_close()
    with tempfile.TemporaryDirectory() as tmp:
        ROOT=pathlib.Path(tmp)
        for f in assets:
            dest=ROOT/f;dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(subprocess.check_output(["git","show",baseline+":"+f],cwd=original))
        # Seed an actual installed baseline under ordinary HTTP headers. The old
        # parallel worker stalls on the synthetic no-store origin in Chromium.
        # Do not alter the pinned 1.6.5 source or bypass its Service Worker.
        server=start_server(no_store=False)
        url=f"http://127.0.0.1:{server.server_port}/"
        ctx=browser.new_context(viewport={"width":390,"height":844})
        ctx.add_init_script("localStorage.setItem('matthew.fit.preview.welcome.v1','1')")
        stage="baseline-install"
        page=None
        try:
            print("UPGRADE",engine,stage,flush=True)
            page=ctx.new_page();page.goto(url,wait_until="load")
            expect(page.locator('meta[name="fit-build"]')).to_have_attribute("content","1.6.5")
            page.wait_for_function("!!navigator.serviceWorker.controller",timeout=20000)
            assert page.evaluate('''async()=>{const k=(await caches.keys()).find(k=>k.endsWith("-1.6.5"));return !!k && (await (await caches.open(k)).keys()).length===9}'''),"Baseline cache incomplete"
            stage="baseline-profile"
            print("UPGRADE",engine,stage,flush=True)
            menu(page);action(page,"settings")
            page.locator("#person-name").fill("QA upgrade")
            page.locator("#person-category").select_option("boy")
            page.locator("#person-age").fill("11")
            page.locator("#person-color").select_option("Глубокая зима · персональная")
            page.locator("#m-height").fill("150")
            action(page,"profile-save");close(page)
            menu(page);action(page,"settings");page.locator("#m-height").fill("153")
            stage="candidate-waiting"
            print("UPGRADE",engine,stage,flush=True)
            for f in assets:shutil.copyfile(original/f,ROOT/f)
            server.no_store=True
            page.evaluate("async()=>{const r=await navigator.serviceWorker.getRegistration();await r.update()}")
            page.wait_for_function("async()=>!!(await navigator.serviceWorker.getRegistration()).waiting",timeout=20000)
            assert page.evaluate('''async()=>{const keys=await caches.keys();return keys.some(k=>k.endsWith("-1.6.5")) && !!keys.find(k=>k.endsWith("-1.6.10")) && (await (await caches.open(keys.find(k=>k.endsWith("-1.6.10")))).keys()).length===9}'''),"Old or candidate cache incomplete"
            stage="save-open-editor"
            print("UPGRADE",engine,stage,flush=True)
            expect(page.locator("#m-height")).to_have_value("153")
            expect(page.locator('meta[name="fit-build"]')).to_have_attribute("content","1.6.5")
            action(page,"profile-save");close(page)
            saved=page.evaluate("localStorage.getItem('matthew.fit.preview.profile.v1')")
            assert json.loads(saved)["measurements"]["height"]["value"]==153
            stage="candidate-activation"
            print("UPGRADE",engine,stage,flush=True)
            page.close()
            page=ctx.new_page()
            # No old controlled client remains; activation is asynchronous.
            for _ in range(10):
                page.goto(url,wait_until="load")
                if page.locator('meta[name="fit-build"]').get_attribute("content")=="1.6.10":break
                page.close();time.sleep(.25);page=ctx.new_page()
            expect(page.locator('meta[name="fit-build"]')).to_have_attribute("content","1.6.10")
            page.wait_for_function("!!navigator.serviceWorker.controller",timeout=20000)
            assert page.evaluate("localStorage.getItem('matthew.fit.preview.profile.v1')")==saved
            action(page,"mode:colors")
            expect(page.locator("#palette-color")).to_have_value("Глубокая зима · персональная")
            assert not any(k.endswith("-1.6.5") for k in page.evaluate("async()=>await caches.keys()"))
            stage="candidate-offline-restart"
            print("UPGRADE",engine,stage,flush=True)
            offline_mode=offline_reload(page,ctx,engine)
            expect(page.locator('meta[name="fit-build"]')).to_have_attribute("content","1.6.10")
            assert page.evaluate("localStorage.getItem('matthew.fit.preview.profile.v1')")==saved
            results.append({"engine":engine,"test":"upgrade 1.6.5 to 1.6.10","offline":offline_mode,"status":"PASS"})
        except Exception as exc:
            diagnostic={}
            if page is not None and not page.is_closed():
                try:
                    diagnostic=page.evaluate("""async()=>({registrations:(await navigator.serviceWorker.getRegistrations()).map(r=>({installing:r.installing?.state,waiting:r.waiting?.state,active:r.active?.state})),controller:navigator.serviceWorker.controller?.state,caches:await caches.keys()})""")
                except Exception:pass
            raise AssertionError(f"Upgrade stage={stage}; diagnostic={diagnostic}; error={exc}") from exc
        finally:
            ctx.close();server.shutdown();server.server_close()
            ROOT=original;server=start_server(port);url=f"http://127.0.0.1:{port}/"
if __name__=="__main__":
    try:
        with sync_playwright() as p:
            for engine in ("chromium","webkit"):
                browser=getattr(p,engine).launch()
                try:
                    for width,height in ((320,667),(390,844),(768,1024)):
                        for theme in ("light","dark"):
                            try:run(browser,engine,width,height,theme)
                            except Exception as exc:
                                results.append({"engine":engine,"width":width,"height":height,"theme":theme,"status":"FAIL","error":str(exc)})
                                for c in list(browser.contexts):
                                    for pg in c.pages:
                                        try:pg.screenshot(path=str(screens/f"FAIL-{engine}-{width}-{theme}.png"))
                                        except Exception:pass
                                    c.close()
                    try:upgrade(browser,engine)
                    except Exception as exc:results.append({"engine":engine,"test":"upgrade 1.6.5 to 1.6.10","status":"FAIL","error":str(exc)})
                finally:browser.close()
    finally:
        server.shutdown()
        server.server_close()
        pathlib.Path("ux-browser-results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
        print(json.dumps(results,ensure_ascii=False,indent=2))
    assert len(results)==14 and all(r["status"]=="PASS" for r in results),"Browser acceptance failed"
