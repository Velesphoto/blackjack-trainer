import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from h import *
def T(sel):
    return pg.evaluate("s=>{const w=window.documentPictureInPicture&&documentPictureInPicture.window;const d=w?w.document:document;const e=d.querySelector('#mini '+s);return e?e.innerText:null}", sel)
with sync_playwright() as p:
    b, pg, errs = open_page(p); globals()['pg']=pg
    to_menu(pg,'practice'); pg.evaluate("()=>{__bj.PC.rmid=1}"); go(pg)
    pg.evaluate("()=>document.getElementById('popChk').click()"); pg.wait_for_timeout(400)
    pg.evaluate("()=>{Math.random=()=>0.01}")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(2800)
    print('ask', pg.evaluate("()=>[__bj.G.phase,__bj.G.ask]"), '| hint', T('.mh'), '| box', T('.mbx'))
    rc = pg.evaluate("()=>__bj.G.rc"); 
    for ch in str(rc): pg.keyboard.press(ch if ch!='-' else '-')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(400)
    print('after', pg.evaluate("()=>[__bj.G.ask,__bj.G.checks.length,__bj.G.checks[0]&&__bj.G.checks[0].ok]"), '| hint', T('.mh'))
    print(errs); b.close()
