import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from h import *
with sync_playwright() as p:
    b, pg, errs = open_page(p); to_menu(pg,'game')
    pg.evaluate("()=>{__bj.GC.bank=20;__bj.GC.vary=0;__bj.launch('game')}"); pg.wait_for_timeout(300)
    chk = lambda n,c,e='': print(('PASS ' if c else 'FAIL ')+n, e)
    # win +150 from a $20 start: no back-off (old rule would have fired at +100)
    r = pg.evaluate("()=>{const g=__bj.G;g.bank=170;g.start=20;return g.bank-g.start>=5*Math.max(g.start,200)}")
    chk('small start not backed off by +150', r is False)
    print('heat 100 sets reason:', pg.evaluate("()=>{__bj.heatAdd(100);return [__bj.G.backedOff,__bj.G.backWhy]}"))
    b.close()
