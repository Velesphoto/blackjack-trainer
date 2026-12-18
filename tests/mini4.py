import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from h import *
def T(sel):
    return pg.evaluate("s=>{const w=window.documentPictureInPicture&&documentPictureInPicture.window;const d=w?w.document:document;const e=d.querySelector('#mini '+s);return e?e.innerText:null}", sel)
with sync_playwright() as p:
    b, pg, errs = open_page(p); globals()['pg']=pg
    to_menu(pg, 'game'); go(pg)
    pg.evaluate("()=>document.getElementById('popChk').click()"); pg.wait_for_timeout(400)
    print('bet phase bank:', T('.mbk'), '| hint:', T('.mh'))
    assert 'heat' in T('.mh') and 'decks' in T('.mh')
    pg.keyboard.press('Enter'); pg.wait_for_timeout(2500)
    print('during hand bank:', T('.mbk'), '| hint:', T('.mh'))
    pg.evaluate("()=>{__bj.G.heat=42}")
    pg.keyboard.press('s'); pg.wait_for_timeout(300)
    print('heat hint:', T('.mh'))
    h2=T('.mh') or ''
    assert 'heat' not in h2 and 'decks' in h2, h2
    # force new shoe at next round
    for i in range(25):
        ph = pg.evaluate("()=>__bj.G.phase")
        if ph in ('esur','insure'): pg.keyboard.press('n')
        elif ph == 'play': pg.keyboard.press('s')
        elif ph == 'between': break
        pg.wait_for_timeout(600)
    pg.evaluate("()=>{__bj.G.shoe.pos=__bj.G.shoe.cutAt}")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    print('shoe notice:', T('.mshoe'))
    pg.wait_for_timeout(2300)
    print('after:', T('.mshoe'), '| bank', T('.mbk'), '| box', T('.mbx'), errs)
    b.close()
