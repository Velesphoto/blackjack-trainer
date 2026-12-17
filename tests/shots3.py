import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from h import *
with sync_playwright() as p:
    b, pg, errs = open_page(p, 390, 800, mobile=True)
    pg.wait_for_timeout(2500); pg.click('#dk1'); pg.wait_for_timeout(2200); pg.screenshot(path='/tmp/s_intro.png')
    pg.click('#dk2'); pg.wait_for_timeout(1800); pg.evaluate("()=>document.getElementById('goBtn').click()"); pg.wait_for_timeout(1200)
    pg.screenshot(path='/tmp/s_table.png')
    b.close()
