/* ==========================================================================
   Warm-up (flashcards, then one short burst) and the bet-sizing drill
   ========================================================================== */
function warmBurst() {
  const prev = { ok: G.ok, n: G.n, times: G.times, miss: G.miss };
  K = { ...K, len: WARM_LEN, speed: 600 };
  startBurst(); G.warm = prev; renderBurst();
}
function warmResults() {
  const p = G.warm, qp = p.n ? Math.round(p.ok / p.n * 100) : 0, c = G.checks[0];
  const avg = p.times.length ? p.times.reduce((a, b) => a + b, 0) / p.times.length / 1000 : null;
  $('results').innerHTML = `<div class="grade"><div class="g">${gradeOf(Math.round(((qp) + (c && c.ok ? 100 : 0)) / 2))}</div><div><h2>Warm-up done</h2><div class="small">${p.n} flashcards and one ${WARM_LEN}-card count burst</div></div></div>
    <div class="grid">${tile('Flashcards', `${p.ok} of ${p.n}`, avg ? `Average ${avg.toFixed(1)}s` : '')}${tile('Count burst', c ? (c.ok ? 'Right' : 'Off') : '–', c ? `Said ${fmt(c.guess)}, actual ${fmt(c.actual)} · ${(c.dt / 1000).toFixed(1)}s` : 'Not answered')}</div>
    ${p.miss.length ? miniTitle('Missed') + `<ul class="miss">${p.miss.slice(-10).map(x => `<li>${x}</li>`).join('')}</ul>` : ''}
    <p style="margin-top:16px"><button class="btn" id="again">Back to menu</button></p>`;
  $('again').onclick = showIntro;
}

/* ---------- bet sizing: you set a spread, then size a bet at each true count ---------- */
const SPREAD_U = [10, 25, 50, 100], SPREAD_S = [4, 8, 12, 16];
const spreadPref = () => { const s = store.get(KEYS.spread, null) || {}; return { u: SPREAD_U.includes(s.u) ? s.u : 25, s: SPREAD_S.includes(s.s) ? s.s : 8 }; };
const rampUnits = (tc, S) => Math.max(1, Math.min(S, Math.floor(tc) - 1));
function startBetDrill() {
  G = { kind: 'bet', gm: 'practice', alive: true, phase: 'setup', sp: spreadPref(), rows: [], n: 0, ok: 0, near: 0, left: 0, saved: false, checks: [], strat: { ok: 0, n: 0, miss: [] } };
  streak = 0; showDrill(); renderBet();
}
function renderBet() {
  const sp = G.sp, p = G.phase, seg = (k, arr, f) => `<div class="seg" data-bs="${k}" style="margin:6px 0">${arr.map(v => `<button data-v="${v}" aria-pressed="${sp[k] === v}">${f(v)}</button>`).join('')}</div>`;
  $('dStat').textContent = p === 'setup' ? 'Bet sizing · set your spread' : `Bet sizing · ${G.ok} exact, ${G.near} within one unit of ${G.n} · about ${usd(G.left)} of edge left`;
  if (p === 'setup') {
    $('dStage').innerHTML = `<div style="max-width:420px"><div class="small">Base bet</div>${seg('u', SPREAD_U, v => '$' + v)}<div class="small">Biggest spread (units)</div>${seg('s', SPREAD_S, v => '1 to ' + v)}
      <div class="small" style="margin-top:8px">You will see a true count and size your bet. The answer is the true count minus 1, capped at your biggest spread: 1 unit at +2 or lower.</div></div>`;
    $('dMsg').innerHTML = ''; $('dCtl').innerHTML = '<div class="acts"><button class="btn" id="betStart">Start</button></div>';
    document.querySelectorAll('[data-bs]').forEach(g => (g.onclick = e => { const b = e.target.closest('button'); if (!b) return; sp[g.dataset.bs] = +b.dataset.v; store.set(KEYS.spread, sp); renderBet(); }));
    $('betStart').onclick = nextBet; focusSoon('betStart');
    return;
  }
  const q = G.q;
  $('dStage').innerHTML = `<div class="q"><div class="small">True count</div><div class="qtc" style="font-size:2.4rem">${tcFmt(q.tc)}</div><div class="small">Your spread: 1 to ${sp.s} units of ${usd(sp.u)}</div></div>`;
  $('dMsg').innerHTML = G.fbk ? `<div class="${G.fbk.ok ? 'ok' : 'no'}">${G.fbk.t}</div>` : '<div class="small">How many units do you bet?</div>';
  if (p === 'ask') {
    const us = []; for (let u = 1; u <= sp.s; u++) us.push(u);
    $('dCtl').innerHTML = `<div class="acts" style="max-width:560px">${us.map(u => `<button class="btn ghost" data-u="${u}">${u}<br><small>${usd(u * sp.u)}</small></button>`).join('')}</div>`;
    $('dCtl').querySelectorAll('[data-u]').forEach(b => (b.onclick = () => answerBet(+b.dataset.u)));
  } else { $('dCtl').innerHTML = '<div class="acts"><button class="btn" id="qNext">Next</button></div>'; $('qNext').onclick = nextBet; focusSoon('qNext'); }
}
function nextBet() { G.q = { tc: Math.round(rand(-3, 8)) }; G.phase = 'ask'; G.fbk = null; renderBet(); }
function answerBet(u) {
  if (G.phase !== 'ask') return;
  const { s, u: unit } = G.sp, tc = G.q.tc, right = rampUnits(tc, s), edge = Core.edgePct(K.rules, tc) / 100;
  const under = Math.max(0, right - u) * unit * Math.max(edge, 0), over = Math.max(0, u - right) * unit * Math.max(-edge, 0), loss = under + over;
  const exact = u === right, near = Math.abs(u - right) <= 1;
  G.n++; if (exact) G.ok++; else if (near) G.near++; G.left += loss;
  G.rows.push({ tc, u, right, loss });
  if (!exact && !near) G.strat.miss.push(`True count ${tcFmt(tc)}: ${right} unit${right === 1 ? '' : 's'} (you bet ${u})`);
  const why = exact ? '' : u < right ? ` Too small: about ${usd(loss)} of edge left on the table.` : edge < 0 ? ` Too big for a count this low: about ${usd(loss)} of expected loss.` : ' Bigger than the ramp: more risk and more pit attention, not less edge.';
  G.fbk = { ok: exact || near, t: `${exact ? 'Right: ' : near ? 'Close: ' : ''}at ${tcFmt(tc)} the ramp bets ${right} unit${right === 1 ? '' : 's'} (${usd(right * unit)}). You bet ${u}.${why}` };
  G.phase = 'done'; renderBet(); pop(exact || near);
}
function betResults() {
  const n = G.n, sp = G.sp, avgErr = n ? G.rows.reduce((a, r) => a + Math.abs(r.u - r.right), 0) / n : 0;
  $('results').innerHTML = !n ? '<div class="grade"><div><h2>No bets yet</h2></div></div><p><button class="btn" id="again">Back to menu</button></p>' :
    `<div class="grade"><div class="g">${Math.round((G.ok + G.near) / n * 100)}%</div><div><h2>Bet sizing</h2><div class="small">Within one unit of the ramp · 1 to ${sp.s} spread of ${usd(sp.u)}</div></div></div>
    <div class="grid">${tile('Exact', `${G.ok} of ${n}`, 'Matched the true count minus 1 ramp')}${tile('Average miss', avgErr.toFixed(1) + ' units', 'Distance from the ramp')}${tile('Edge left on the table', usd(G.left), 'Estimate: undersized bets at a positive count, and bets above one unit at a negative edge')}</div>
    ${G.strat.miss.length ? miniTitle('Missed by more than one unit') + `<ul class="miss">${G.strat.miss.slice(-10).map(x => `<li>${x}</li>`).join('')}</ul>` : ''}
    <p style="margin-top:16px"><button class="btn" id="again">Back to menu</button></p>`;
  $('again').onclick = showIntro;
}
