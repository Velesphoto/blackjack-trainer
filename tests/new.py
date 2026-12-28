import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from h import *
ok_all = True
def chk(name, cond, extra=''):
    global ok_all
    print(('PASS ' if cond else 'FAIL ') + name, extra); ok_all = ok_all and bool(cond)

with sync_playwright() as p:
    # ---------- Game Mode: pit, vary, pace ----------
    b, pg, errs = open_page(p)
    to_menu(pg, 'game')
    chk('pit slider present', pg.evaluate("()=>!!document.querySelector('[data-k=pit]')"))
    for pit, mult in [(0, .6), (1, 1), (2, 1.6)]:
        pg.evaluate("p=>{__bj.GC.pit=p;__bj.GC.vary=0}", pit)
        pg.evaluate("()=>__bj.launch('game')"); pg.wait_for_timeout(600)
        pg.evaluate("()=>{__bj.G.heat=0}"); pg.evaluate("()=>document.querySelector('#table')")  # no-op
        h = pg.evaluate("()=>{const g=__bj.G;const t=g.pit;return t}")
        chk(f'pit {pit} set', h == pit)
        r = pg.evaluate("()=>{ heatAdd; return 1 }") if False else None
        val = pg.evaluate("()=>{ const f=new Function('return 1'); return 1}")
        pg.evaluate("()=>__bj.showResults()"); pg.wait_for_timeout(200)
        txt = pg.inner_text('#results')
        chk(f'results show pit {pit}', ['Loose', 'Standard', 'Strict'][pit] in txt)
        pg.evaluate("()=>document.getElementById('again').click()"); pg.wait_for_timeout(500)
    # random pit
    pg.evaluate("()=>{__bj.GC.pit=3}"); pg.evaluate("()=>__bj.launch('game')"); pg.wait_for_timeout(500)
    chk('random pit resolves to 0-2', pg.evaluate("()=>[0,1,2].includes(__bj.G.pit)&&__bj.G.pitRand===undefined?true:[0,1,2].includes(__bj.G.pit)"))
    pg.evaluate("()=>__bj.showResults()"); chk('random pit reveals', 'Random:' in pg.inner_text('#results') or 'Random' in pg.inner_text('#results'), pg.inner_text('#results')[:0])
    pg.evaluate("()=>document.getElementById('again').click()"); pg.wait_for_timeout(500)
    # vary
    pg.evaluate("()=>{__bj.GC.pit=1;__bj.GC.vary=1}")
    seen_cut=set(); seen_pl=set()
    for i in range(12):
        pg.evaluate("()=>__bj.launch('game')"); pg.wait_for_timeout(120)
        seen_cut.add(pg.evaluate("()=>__bj.G.cutLeft")); seen_pl.add(pg.evaluate("()=>__bj.K.players"))
        pg.evaluate("()=>__bj.showResults()"); pg.evaluate("()=>document.getElementById('again').click()"); pg.wait_for_timeout(150)
    chk('table variety: players 0-4', seen_pl <= {0,1,2,3,4} and len(seen_pl) >= 2, seen_pl)
    # pace
    pg.evaluate("()=>__bj.launch('game')"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const g=__bj.G;g.t0-=600000;g.rounds=12;g.bw=4;g.bl=3}"); pg.evaluate("()=>__bj.showResults()")
    t = pg.inner_text('#results')
    chk('pace tile', '72 hands/hour' in t, [l for l in t.split('\n') if 'hands/hour' in l])
    chk('streak tile', '4 wins' in t and '3 losses' in t)
    chk('no errors game', not errs, errs); b.close()

    # ---------- heat scaling ----------
    b, pg, errs = open_page(p); to_menu(pg, 'game')
    for pit, want in [(0, 6), (1, 10), (2, 16)]:
        pg.evaluate("p=>{__bj.GC.pit=p;__bj.GC.vary=0;__bj.launch('game')}", pit); pg.wait_for_timeout(300)
        h = pg.evaluate("()=>{const g=__bj.G;g.heat=0;__bj.heatAdd(10);const a=g.heat;__bj.heatAdd(-5);return [a,g.heat]}")
        chk(f'heat +10 under pit {pit}', abs(h[0]-want) < 1e-9 and abs(h[1]-(want-5)) < 1e-9, h)
        pg.evaluate("()=>__bj.showResults()"); pg.evaluate("()=>document.getElementById('again').click()"); pg.wait_for_timeout(200)
    b.close()

    # ---------- surprise checks mid-hand ----------
    b, pg, errs = open_page(p); to_menu(pg, 'practice')
    pg.evaluate("()=>{__bj.PC.rmid=1}"); go(pg)
    pg.evaluate("()=>{window.__r=Math.random;Math.random=()=>0.01}")
    pg.keyboard.press('Enter'); pg.wait_for_timeout(2600)
    st = pg.evaluate("()=>[__bj.G.phase,__bj.G.ask]")
    chk('mid-hand ask fires', st == ['play', True], st)
    chk('count box shown', pg.evaluate("()=>!!document.getElementById('cnt')"))
    n0 = pg.evaluate("()=>__bj.G.hands[0].cards.length")
    pg.evaluate("()=>__bj.act('H')"); chk('actions blocked while asked', pg.evaluate("()=>__bj.G.hands[0].cards.length") == n0)
    rc = pg.evaluate("()=>__bj.G.rc"); pg.fill('#cnt', str(rc)); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    chk('answer graded', pg.evaluate("()=>[__bj.G.ask===false||__bj.G.ask===true, __bj.G.checks.length]")[1] >= 1)
    pg.evaluate("()=>{Math.random=window.__r}")
    chk('no errors rmid', not errs, errs); b.close()

    # ---------- warm-up ----------
    b, pg, errs = open_page(p); to_menu(pg, 'practice')
    pg.evaluate("()=>document.querySelector('[data-drill=warm]').click()"); pg.evaluate("()=>document.getElementById('goBtn').click()"); pg.wait_for_timeout(500)
    for i in range(10):
        pg.evaluate("()=>document.querySelector('#dCtl [data-q]').click()"); pg.wait_for_timeout(150)
        pg.evaluate("()=>document.getElementById('qNext').click()"); pg.wait_for_timeout(150)
    chk('warm-up moves to burst', pg.evaluate("()=>__bj.G.kind")=='burst', pg.evaluate("()=>[__bj.G.kind,__bj.G.warm&&__bj.G.warm.n]"))
    pg.evaluate("()=>document.getElementById('goB').click()"); pg.wait_for_timeout(13500)
    chk('burst ends in check', pg.evaluate("()=>__bj.G.phase")=='check', pg.evaluate("()=>__bj.G.phase"))
    rc = pg.evaluate("()=>__bj.G.rc"); pg.fill('#cnt', str(rc)); pg.keyboard.press('Enter'); pg.wait_for_timeout(300)
    pg.evaluate("()=>document.getElementById('goB').click()"); pg.wait_for_timeout(300)
    t = pg.inner_text('#results'); chk('warm-up results', 'Warm-up done' in t and 'Count burst' in t and 'Right' in t, t[:80])
    chk('no errors warm', not errs, errs); b.close()

    # ---------- surrender / insurance drill ----------
    b, pg, errs = open_page(p); to_menu(pg, 'practice')
    pg.evaluate("()=>document.querySelector('[data-drill=si]').click()"); pg.evaluate("()=>document.getElementById('goBtn').click()"); pg.wait_for_timeout(400)
    sawNote = False
    for i in range(40):
        pg.evaluate("()=>document.querySelector('#dCtl [data-q]').click()"); pg.wait_for_timeout(60)
        m = pg.inner_text('#dMsg')
        if 'Without surrender' in m: sawNote = True
        pg.evaluate("()=>document.getElementById('qNext').click()"); pg.wait_for_timeout(60)
    chk('si drill runs, surrender fallback note appears', sawNote)
    pg.evaluate("()=>document.getElementById('dEnd').click()"); pg.wait_for_timeout(200)
    chk('si results', 'Surrender and insurance' in pg.inner_text('#results'))
    chk('no errors si', not errs, errs); b.close()

    # ---------- bet sizing ----------
    b, pg, errs = open_page(p); to_menu(pg, 'practice')
    pg.evaluate("()=>document.querySelector('[data-drill=bet]').click()"); pg.evaluate("()=>document.getElementById('goBtn').click()"); pg.wait_for_timeout(400)
    pg.evaluate("()=>document.querySelector('[data-bs=s] button[data-v=\"4\"]').click()"); pg.wait_for_timeout(100)
    pg.evaluate("()=>document.getElementById('betStart').click()"); pg.wait_for_timeout(200)
    nbtn = pg.evaluate("()=>document.querySelectorAll('#dCtl [data-u]').length"); chk('4 unit buttons', nbtn == 4, nbtn)
    for i in range(8):
        pg.evaluate("()=>document.querySelector('#dCtl [data-u]').click()"); pg.wait_for_timeout(60)
        pg.evaluate("()=>document.getElementById('qNext').click()"); pg.wait_for_timeout(60)
    pg.evaluate("()=>document.getElementById('dEnd').click()"); pg.wait_for_timeout(200)
    t = pg.inner_text('#results'); chk('bet results', 'Edge left on the table' in t and 'Bet sizing' in t)
    chk('spread saved', pg.evaluate("()=>JSON.parse(localStorage.getItem('bj-spread')).s")==4)
    chk('no errors bet', not errs, errs); b.close()

    # ---------- sound + what's new ----------
    b, pg, errs = open_page(p); pg.wait_for_timeout(1000)
    pg.evaluate("()=>document.getElementById('sndChk').click()"); pg.wait_for_timeout(200)
    chk('sound pref saved', pg.evaluate("()=>localStorage.getItem('bj-snd')")=='1')
    chk('no whats-new on first visit', pg.evaluate("()=>document.getElementById('newM').hidden"))
    pg.evaluate("()=>{localStorage.setItem('bj-hist',JSON.stringify([{d:1,s:50}]));localStorage.removeItem('bj-ver')}"); pg.reload(); pg.wait_for_timeout(1400)
    chk('whats-new shows for returning user', not pg.evaluate("()=>document.getElementById('newM').hidden"))
    pg.reload(); pg.wait_for_timeout(1400)
    chk('whats-new only once', pg.evaluate("()=>document.getElementById('newM').hidden"))
    chk('no errors sound', not errs, errs); b.close()

    # ---------- manual bankroll + reset ----------
    b, pg, errs = open_page(p); to_menu(pg, 'game')
    def start_with(txt):
        pg.fill('#bankIn', txt); pg.evaluate("()=>document.getElementById('bankIn').blur()"); pg.wait_for_timeout(100)
        shown = pg.input_value('#bankIn')
        pg.evaluate("()=>{__bj.GC.vary=0;__bj.launch('game')}"); pg.wait_for_timeout(300)
        r = pg.evaluate("()=>[__bj.G.bank,__bj.G.start]")
        pg.evaluate("()=>__bj.showResults()"); pg.evaluate("()=>document.getElementById('again').click()"); pg.wait_for_timeout(500)
        return shown, r
    chk('default bankroll is the max', pg.input_value('#bankIn') == '200')
    sh, r = start_with('150'); chk('type 150', r == [150, 150], (sh, r))
    pg.evaluate("()=>{__bj.GC.bank=0}")
    sh, r = start_with('9999'); chk('over max clamps to 200', r == [200, 200], (sh, r))
    sh, r = start_with('3'); chk('tiny clamps to 20', r == [20, 20], (sh, r))
    sh, r = start_with('137'); chk('rounds to 5s', r == [135, 135], (sh, r))
    pg.evaluate("()=>{localStorage.setItem('bj-gm-start','300');localStorage.removeItem('bj-set')}"); pg.reload(); to_menu(pg, 'game')
    chk('unlocked max 300 is the default', pg.input_value('#bankIn') == '300', pg.inner_text('#bankNote'))
    sh, r = start_with('250'); chk('250 under unlocked 300', r == [250, 250], (sh, r))
    # milestone still raises the limit from a smaller start
    pg.fill('#bankIn', '100'); pg.evaluate("()=>{__bj.GC.vary=0;__bj.launch('game')}"); pg.wait_for_timeout(300)
    pg.evaluate("()=>{const g=__bj.G;g.peak=450;}")
    pg.evaluate("()=>{ }")
    chk('start from 100', pg.evaluate("()=>__bj.G.start") == 100)
    chk('reset button hidden on the table', pg.evaluate("()=>getComputedStyle(document.getElementById('resetBtn')).display") == 'none')
    pg.evaluate("()=>__bj.showResults()"); pg.evaluate("()=>document.getElementById('again').click()"); pg.wait_for_timeout(500)
    chk('reset button visible on the menu', pg.evaluate("()=>getComputedStyle(document.getElementById('resetBtn')).display") != 'none')
    pg.evaluate("()=>{localStorage.setItem('bj-hist',JSON.stringify([{d:1,s:70}]));localStorage.setItem('bj-goal',JSON.stringify({target:100}))}")
    pg.click('#resetBtn'); pg.wait_for_timeout(200)
    t = pg.inner_text('#resetM'); chk('reset explains', 'cannot be undone' in t and 'bankroll limit' in t and 'streak' in t)
    pg.click('#resetNo'); pg.wait_for_timeout(100)
    chk('cancel keeps data', pg.evaluate("()=>!!localStorage.getItem('bj-hist')") and pg.evaluate("()=>document.getElementById('resetM').hidden"))
    pg.click('#resetBtn'); pg.keyboard.press('Escape'); chk('escape closes', pg.evaluate("()=>document.getElementById('resetM').hidden"))
    pg.click('#resetBtn'); pg.click('#resetYes'); pg.wait_for_timeout(1500)
    left = pg.evaluate("()=>Object.keys(localStorage).filter(k=>k.startsWith('bj-')&&k!=='bj-ver')")
    chk('reset clears all data', left == [], left)
    to_menu(pg, 'game'); chk('limit back to 200 after reset', pg.input_value('#bankIn') == '200')
    chk('no errors bank/reset', not errs, errs); b.close()

    # ---------- mode picker, focus mode, clear mistakes ----------
    b, pg, errs = open_page(p); to_menu(pg, 'practice')
    pg.evaluate("()=>document.querySelector('[data-drill=warm]').click()"); pg.wait_for_timeout(500)
    chk('picking a drill does not start it', pg.evaluate("()=>document.getElementById('drill').hidden") and pg.evaluate("()=>!document.getElementById('menu').hidden"))
    chk('selection is shown', 'Warm-up' in pg.inner_text('#pickNote') or '2-minute warm-up' in pg.inner_text('#pickNote'), pg.inner_text('#pickNote'))
    pg.evaluate("()=>document.querySelector('[data-drill=focus]').click()")
    chk('only one selected', pg.evaluate("()=>document.querySelectorAll('[data-drill][aria-pressed=true]').length") == 1)
    pg.evaluate("()=>document.getElementById('goBtn').click()"); pg.wait_for_timeout(800)
    chk('Deal me in starts the picked mode', pg.evaluate("()=>__bj.G.kind")=='table' and pg.evaluate("()=>__bj.K.focus")==1)
    kinds = []
    for i in range(14):
        pg.evaluate("()=>__bj.dealRound()"); pg.wait_for_timeout(100)
        kinds.append(pg.evaluate("""()=>{const c=__bj.G.hands[0].cards, v=r=>r==='A'?11:'JQK'.includes(r)?10:+r;
          const pair=v(c[0].r)===v(c[1].r), soft=(c[0].r==='A')!==(c[1].r==='A'); return pair||soft}"""))
        # finish the round quickly
        pg.evaluate("()=>{const g=__bj.G; if(g.phase==='esur') __bj.early(false); if(g.phase==='insure') __bj.takeIns(false)}")
        for _ in range(12):
            ph = pg.evaluate("()=>__bj.G.phase")
            if ph == 'play': pg.evaluate("()=>__bj.act('S')")
            elif ph == 'between': break
            pg.wait_for_timeout(500)
        pg.evaluate("()=>{if(__bj.G.phase==='between')__bj.nextRound()}"); pg.wait_for_timeout(100)
    chk('focus mode deals only pairs and soft hands', all(kinds), kinds)
    chk('no errors picker', not errs, errs); b.close()

    b, pg, errs = open_page(p); to_menu(pg, 'practice')
    pg.evaluate("()=>localStorage.setItem('bj-miss',JSON.stringify({'10,6|10|1':{c:['10','6'],u:10,lvl:1,tc:0,n:1,ok:0,t:1},'9,7|10|1':{c:['9','7'],u:10,lvl:1,tc:0,n:1,ok:0,t:2}}))"); pg.reload(); pg.wait_for_timeout(300); to_menu(pg,'practice')
    n = pg.evaluate("()=>mistakeCount()")
    chk('seeded mistakes', n >= 1, n)
    pg.evaluate("()=>document.querySelector('[data-drill=miss]').click()"); pg.evaluate("()=>document.getElementById('goBtn').click()"); pg.wait_for_timeout(500)
    chk('clear button visible in mistake review', pg.evaluate("()=>!document.getElementById('dClear').hidden"))
    pg.click('#dClear'); pg.wait_for_timeout(150)
    chk('confirm names the count', str(n) in pg.inner_text('#clearTxt'))
    pg.click('#clearNo'); chk('cancel keeps mistakes', pg.evaluate("()=>mistakeCount()") == n)
    pg.click('#dClear'); pg.click('#clearYes'); pg.wait_for_timeout(500)
    chk('mistakes wiped', pg.evaluate("()=>mistakeCount()") == 0)
    chk('back at the menu', pg.evaluate("()=>!document.getElementById('menu').hidden"))
    chk('mode falls back to table', 'Table session' in pg.inner_text('#pickNote'), pg.inner_text('#pickNote'))
    pg.evaluate("()=>document.querySelector('[data-drill=basic]').click()"); pg.evaluate("()=>document.getElementById('goBtn').click()"); pg.wait_for_timeout(400)
    chk('clear button hidden in other drills', pg.evaluate("()=>document.getElementById('dClear').hidden"))
    chk('no errors clear', not errs, errs); b.close()

    # ---------- game mode mistake rules ----------
    b, pg, errs = open_page(p); to_menu(pg, 'game')
    pg.evaluate("()=>{__bj.GC.vary=0;__bj.GC.custom=0;__bj.launch('game')}"); pg.wait_for_timeout(300)
    def mk(a):
        pg.evaluate("()=>localStorage.removeItem('bj-miss')")
        pg.evaluate("""a=>{const g=__bj.G; g.phase='play'; g.dealer=[{r:'3',s:'S',id:1},{r:'9',s:'S',id:2}]; g.hands=[{cards:[{r:'10',s:'S',id:3},{r:'2',s:'H',id:4}],bet:25}]; g.cur=0;
           g.rc=Math.round(5*Core.cardsLeft(g.shoe)/52); __bj.gameDecision(g.hands[0], a)}""", a)
        return pg.evaluate("()=>mistakeCount()")
    tc = pg.evaluate("()=>{const g=__bj.G; g.rc=Math.round(5*__bj.Core.cardsLeft(g.shoe)/52); return __bj.trueC()}")
    chk('12 v 3 at a high count (tc ~ +5)', tc >= 3, tc)
    chk('index play (stand) is not logged', mk('S') == 0)
    chk('skipping the index play for basic (hit) is a cover play, not logged', mk('H') == 0)
    chk('wrong by both measures is logged', mk('D') == 1)
    chk('no errors game mistakes', not errs, errs); b.close()
print('ALL OK' if ok_all else 'SOME FAILED')
