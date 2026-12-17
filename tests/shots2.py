import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from h import *
with sync_playwright() as p:
    b, pg, errs = open_page(p, 390, 800, mobile=True)
    pg.wait_for_timeout(2500); pg.click('#dk1'); pg.wait_for_timeout(2200); pg.click('#dk1'); pg.wait_for_timeout(1800)
    pg.evaluate("()=>document.getElementById('menu').scrollTo(0,0)")
    pg.screenshot(path='/tmp/m_game.png')
    pg.evaluate("()=>window.scrollTo(0,99999);document.getElementById('menu').scrollTo(0,99999)"); pg.wait_for_timeout(300)
    pg.screenshot(path='/tmp/m_game2.png')
    b.close()
