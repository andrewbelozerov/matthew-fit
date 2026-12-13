"""FIT UX smoke: real Chromium/WebKit, no deploy. Run from repo root."""
import json, pathlib, threading, http.server, functools, re, time, os
from playwright.sync_api import sync_playwright, expect
ROOT=pathlib.Path(__file__).resolve().parents[2]
server=http.server.ThreadingHTTPServer(("127.0.0.1",0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
url=f"http://127.0.0.1:{server.server_port}/"
results=[]
def check(page,tag):
    assert not re.search(r"(?m)^\s*(undefined|null|NaN|\[object Object\])\s*$",page.locator("body").inner_text()),tag
    assert page.evaluate("document.documentElement.scrollWidth<=innerWidth+1"),tag+": horizontal overflow"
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
    ctx=browser.new_context(viewport={"width":width,"height":height},color_scheme=theme,has_touch=True)
    ctx.add_init_script("localStorage.setItem('matthew.fit.preview.welcome.v1','1')")
    page=ctx.new_page(); errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(url,wait_until="load")
    expect(page.locator('meta[name="fit-build"]')).to_have_attribute("content","1.6.9")
    check(page,"launch")
    menu(page);panel_bounds(page);check(page,"root menu")
    for k in ("send","paste","share-app","about","install-guide"):
        if page.locator(f'[data-action="{k}"]').count():
            action(page,k);panel_bounds(page);check(page,k);action(page,"menu-back")
    action(page,"settings")
    expect(page.locator("#profile-editor")).to_be_visible()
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
    opts=page.locator("#palette-color option").evaluate_all("els=>els.map(e=>e.value)")
    assert len(opts)==13
    for opt in opts:
        page.locator("#palette-color").select_option(opt)
        expect(page.locator(".fabric-family").first).to_be_visible()
        check(page,opt)
        assert page.evaluate("localStorage.getItem('matthew.fit.preview.profile.v1')")==saved
    action(page,"mode:metrics");check(page,"measurements")
    action(page,"edit");page.locator("#person-age").fill("abc");action(page,"profile-save")
    expect(page.locator("#e-age")).not_to_be_empty()
    assert page.evaluate("localStorage.getItem('matthew.fit.preview.profile.v1')")==saved
    action(page,"profile-cancel")
    assert page.locator("#profile-editor form").evaluate("e=>e.inert")
    action(page,"profile-continue")
    assert not page.locator("#profile-editor form").evaluate("e=>e.inert")
    action(page,"profile-cancel");action(page,"profile-discard")
    action(page,"mode:sizes")
    for k in ("base","daily","outer"):
        action(page,"layer:"+k);check(page,k)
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
    action(page,"menu-back");action(page,"settings");page.wait_for_timeout(100)
    rect=page.locator("#profile-editor").bounding_box()
    assert rect["height"]<=251 and rect["width"]<=width+1,rect
    page.set_viewport_size({"width":width,"height":height});page.wait_for_timeout(150)
    action(page,"profile-cancel");close(page)
    page.reload(wait_until="load")
    assert json.loads(page.evaluate("localStorage.getItem('matthew.fit.preview.profile.v1')"))["measurements"]["height"]["value"]==152
    # PWA cache and offline reload, actual browser SW
    page.wait_for_function("navigator.serviceWorker && navigator.serviceWorker.controller",timeout=15000)
    cache=page.evaluate("async()=>await caches.keys()")
    assert any(k.endswith("-1.6.9") for k in cache),cache
    ctx.set_offline(True);page.reload(wait_until="load");action(page,"mode:colors")
    expect(page.locator("#palette-color")).to_have_value("Глубокая зима · персональная")
    assert not errors,errors
    results.append({"engine":engine,"width":width,"height":height,"theme":theme,"status":"PASS"})
    ctx.close()
if __name__=="__main__":
    try:
        with sync_playwright() as p:
            for engine in ("chromium","webkit"):
                browser=getattr(p,engine).launch()
                try:
                    for width,height in ((320,667),(390,844),(768,1024)):
                        for theme in ("light","dark"):run(browser,engine,width,height,theme)
                finally:browser.close()
    finally:
        server.shutdown()
        pathlib.Path("ux-browser-results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
        print(json.dumps(results,ensure_ascii=False,indent=2))
