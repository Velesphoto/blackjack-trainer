import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from h import *
with sync_playwright() as p:
    b, pg, errs = open_page(p)
    to_menu(pg,'practice'); go(pg)
    pg.evaluate("()=>{const g=__bj.G;g.shoe.cards.splice(g.shoe.pos,0);}")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(2500)
    print(pg.evaluate("()=>[__bj.G.phase,__bj.G.hands[0]&&__bj.G.hands[0].cards.map(c=>c.r)]"))
    # force 16 v 10
    pg.evaluate("()=>{const g=__bj.G;if(g.phase==='play'){g.hands[0].cards=[{r:'10',s:'S',id:900},{r:'6',s:'S',id:901}];g.dealer[0]={r:'10',s:'H',id:902};}}")
    pg.evaluate("()=>__bj.act('S')"); pg.wait_for_timeout(300)
    print(pg.evaluate("()=>__bj.G.fb"))
    b.close()
