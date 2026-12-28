import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from h import *
with sync_playwright() as p:
    b, pg, errs = open_page(p, 390, 900, mobile=True)
    pg.wait_for_timeout(2500); pg.click('#dk1'); pg.wait_for_timeout(2200); pg.click('#dk2'); pg.wait_for_timeout(2000)
    pg.evaluate("()=>document.querySelector('[data-drill=focus]').click()")
    pg.evaluate("()=>document.querySelector('[data-drill=focus]').scrollIntoView({block:'center'})"); pg.wait_for_timeout(500)
    pg.screenshot(path='/tmp/m_pick.png'); b.close()
