/* ==========================================================================
   Wiring and start-up
   ========================================================================== */
$('controls').addEventListener('click', e => { const b = e.target.closest('[data-a]'); if (b) act(b.dataset.a); });

/* keyboard: table plays, insurance, flashcards */
document.addEventListener('keydown', e => {
  if (!G || e.metaKey || e.ctrlKey || e.altKey || e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
  const k = e.key.toUpperCase(), one = k.length === 1;
  if (G.kind === 'table') {
    if ((G.phase === 'play' || G.phase === 'esur') && one && 'HSDPR'.includes(k)) act(k);
    else if (G.phase === 'esur' && k === 'N') early(false);
    else if (G.phase === 'insure') { if (k === 'Y') takeIns(1); else if (k === 'N') takeIns(0); }
  } else if (G.kind === 'deckrun') {
    if (G.phase === 'flip' && (e.key === ' ' || e.key === 'Enter' || e.key === 'ArrowRight')) { e.preventDefault(); runNext(); }
  } else if (G.kind === 'quiz') {
    if (G.phase === 'ask') {
      const q = G.q;
      if (q.type === 'pair') {
        if (e.key === '-') G.neg = true; else if (e.key === '+') G.neg = false;
        else if (/^[0-8]$/.test(e.key) && +e.key <= 2 * maxTag()) { const n = (G.neg ? -1 : 1) * +e.key; answerQ(String(n)); }
      } else if (q.type === 'ins') { if (k === 'Y') answerQ('Take'); else if (k === 'N') answerQ('Decline'); }
      else if (one && 'HSDPR'.includes(k) && (k !== 'D' || q.env.canD) && (k !== 'P' || q.env.canS) && (k !== 'R' || q.env.canR)) answerQ(k);
    }
  }
});

$('tCount').onchange = e => { G.showCount = e.target.checked; renderStatus(); };
$('tHint').onchange = e => { G.hintMove = e.target.checked; if (G.hintMove) G.usedHint = true; if (['play', 'esur'].includes(G.phase)) render(); };
$('end').onclick = showResults;

/* test hook (read-only view of internals for the browser tests) */
window.__bj = { runNext, get G() { return G; }, get K() { return K; }, Core, PC, GC, STD, act, dealRound, nextRound, submitCountValue, launch, showResults, takeIns, early, trueC, heatAdd, gameDecision };

/* sound toggle */
$('sndChk').checked = SND_ON;
$('sndChk').onchange = e => { SND_ON = e.target.checked; store.set(KEYS.snd, SND_ON ? 1 : 0); snd('ok'); };

/* reset: clears every saved value (all keys start with "bj-"), then reloads */
$('resetBtn').onclick = () => { $('resetM').hidden = false; $('resetNo').focus(); };
$('resetNo').onclick = () => ($('resetM').hidden = true);
$('resetM').onclick = e => { if (e.target.id === 'resetM') e.target.hidden = true; };
$('resetYes').onclick = () => {
  try { Object.keys(localStorage).filter(k => k.startsWith('bj-')).forEach(k => localStorage.removeItem(k)); } catch (e) {}
  location.reload();
};

/* what's new: shown once per update to people who have used the app before */
const APP_VER = '2026-12-28';
const WHATS_NEW = [
  'Practice: pick a mode, then press Deal me in. Nothing starts until you do.',
  'New table mode: pairs and soft totals only.',
  'Mistake review has a Clear mistakes button. Game Mode no longer logs cover plays or correct index plays as mistakes.',
  'Pop-up: shows heat out of 100, your bankroll while betting, and a New Shoe notice.',
  'Warm-up drill, Surrender and insurance drill, and a Bet sizing drill with your own spread.',
  'Practice: optional surprise count checks in the middle of a hand.',
  'Game Mode: pick a Loose, Standard, Strict or Random pit, and a table that varies its crowd and cut card. Pace and streaks show in the results.',
  'Strategy feedback now says what to do without surrender when surrender is the best play.',
  'Optional sound effects, off by default.',
  'Game Mode: type your own starting bankroll, up to your unlocked limit. New Reset button (top right of the menus) clears your saved data.',
];
function showNew() {
  const seen = store.get(KEYS.ver, null);
  if (seen === APP_VER) return;
  store.set(KEYS.ver, APP_VER);
  if (seen === null && !store.get(KEYS.hist, []).length && !store.get(KEYS.set, null)) return;   /* a first visit has nothing to compare against */
  $('newB').innerHTML = '<ul class="miss">' + WHATS_NEW.map(x => `<li>${x}</li>`).join('') + '</ul>';
  $('newM').hidden = false; $('newX').focus();
}
$('newX').onclick = () => ($('newM').hidden = true);
$('newM').onclick = e => { if (e.target.id === 'newM') e.target.hidden = true; };
setTimeout(showNew, 600);

/* start: restore menu choices, show the intro decks */
loadSettings();
openMenu('practice');
$('intro').className = 's0'; $('menu').hidden = true; $('dk1').classList.remove('sel'); $('dk2').classList.remove('sel'); $('dk2').hidden = true; $('dkt1').textContent = 'The Shoe Room';

/* installable app: works offline once loaded. Skipped where service workers are unavailable (file://, preview viewers). */
try { if ('serviceWorker' in navigator && /^https?:$/.test(location.protocol)) navigator.serviceWorker.register('sw.js').catch(() => {}); } catch (e) {}
