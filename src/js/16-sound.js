/* ==========================================================================
   Sound: small synthesized tones (no audio files). Off by default.
   ========================================================================== */
let SND_ON = !!store.get(KEYS.snd, 0), AC = null, lastCard = 0;
function tone(f, dur, { type = 'sine', vol = 0.05, at = 0, to = null } = {}) {
  const t = AC.currentTime + at, o = AC.createOscillator(), g = AC.createGain();
  o.type = type; o.frequency.setValueAtTime(f, t); if (to) o.frequency.exponentialRampToValueAtTime(to, t + dur);
  g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.01); g.gain.exponentialRampToValueAtTime(0.0001, t + dur);
  o.connect(g).connect(AC.destination); o.start(t); o.stop(t + dur + 0.02);
}
function tick(at = 0, vol = 0.04, len = 0.04) {
  const t = AC.currentTime + at, n = Math.floor(AC.sampleRate * len), b = AC.createBuffer(1, n, AC.sampleRate), d = b.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n);
  const s = AC.createBufferSource(), f = AC.createBiquadFilter(), g = AC.createGain();
  f.type = 'highpass'; f.frequency.value = 1800; g.gain.value = vol; s.buffer = b; s.connect(f).connect(g).connect(AC.destination); s.start(t);
}
function snd(kind) {
  if (!SND_ON) return;
  try {
    AC = AC || new (window.AudioContext || window.webkitAudioContext)();
    if (AC.state === 'suspended') AC.resume();
    if (kind === 'card') { const n = Date.now(); if (n - lastCard < 70) return; lastCard = n; tick(0, 0.05, 0.05); }
    else if (kind === 'chip') { tone(1900, 0.05, { type: 'triangle', vol: 0.04 }); tone(1400, 0.06, { type: 'triangle', vol: 0.03, at: 0.05 }); }
    else if (kind === 'shoe') { [392, 523, 659].forEach((f, i) => tone(f, 0.18, { vol: 0.045, at: i * 0.11 })); }
    else if (kind === 'ok') { tone(660, 0.1, { vol: 0.04 }); tone(880, 0.16, { vol: 0.04, at: 0.08 }); }
    else if (kind === 'no') { tone(220, 0.22, { type: 'sawtooth', vol: 0.03, to: 150 }); }
  } catch (e) {}
}
