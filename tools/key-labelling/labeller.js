// The key-labelling page. Plain JavaScript, no libraries, no network beyond the page's own server on this computer.
// It is given each song's id and file only, so it can never show any reader's guess.
"use strict";

const NOTES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"];
const SHOWN = ["C", "C♯ / D♭", "D", "E♭ / D♯", "E", "F", "F♯ / G♭", "G", "A♭ / G♯", "A", "B♭ / A♯", "B"];
const $ = (id) => document.getElementById(id);

let session = null, order = [], at = 0, audio = null, blobUrl = null;
let shownAt = 0, listened = 0, lastT = null, loop = null, dragging = false, fineStart = 0;
const answer = {};

// ---------------------------------------------------------------------------------------------- choice rows
function choiceRow(id, onPick) {
  const row = $(id);
  row.addEventListener("click", (e) => {
    const b = e.target.closest("button"); if (!b) return;
    answer[id] = b.dataset.v; mark(id); if (onPick) onPick(b.dataset.v);
  });
}
function mark(id) { for (const b of $(id).querySelectorAll("button")) b.classList.toggle("on", b.dataset.v === answer[id]); }
function noteRow(id) {
  const row = $(id);
  NOTES.forEach((n, i) => { const b = document.createElement("button"); b.dataset.v = n; b.textContent = SHOWN[i]; row.appendChild(b); });
  choiceRow(id);
}

function showFields() {
  const a = answer.answer;
  $("f-home").classList.toggle("hide", !a || a === "cannot-tell");
  $("f-mode").classList.toggle("hide", a !== "key" && a !== "changes");
  $("f-third").classList.toggle("hide", a !== "other-mode");
  $("f-second").classList.toggle("hide", a !== "changes");
  $("f-reason").classList.toggle("hide", a !== "cannot-tell");
  $("f-conf").classList.toggle("hide", !a);
  $("homelegend").textContent = a === "changes" ? "The first key: its home note" : "Home note (the note the music rests on)";
  $("modelegend").textContent = a === "changes" ? "The first key: major or minor" : "Major or minor";
}

// ---------------------------------------------------------------------------------------------- reference sounds
let ctx = null, refPc = 9, drone = null;
function ac() { if (!ctx) ctx = new (window.AudioContext || window.webkitAudioContext)(); if (ctx.state === "suspended") ctx.resume(); return ctx; }
function freq(pc, octave) { return 440 * Math.pow(2, (12 * (octave + 1) + pc - 69) / 12); }
function tone(f, start, dur, level) {
  const c = ac(), g = c.createGain(), o1 = c.createOscillator(), o2 = c.createOscillator();
  o1.type = "triangle"; o1.frequency.value = f; o2.type = "sine"; o2.frequency.value = f * 2;
  const g2 = c.createGain(); g2.gain.value = 0.25; o2.connect(g2); g2.connect(g); o1.connect(g); g.connect(c.destination);
  const v = level * Number($("refvol").value);
  g.gain.setValueAtTime(0.0001, start); g.gain.exponentialRampToValueAtTime(v, start + 0.015);
  g.gain.exponentialRampToValueAtTime(v * 0.5, start + 0.35); g.gain.setValueAtTime(v * 0.5, start + dur - 0.25);
  g.gain.exponentialRampToValueAtTime(0.0001, start + dur);
  o1.start(start); o2.start(start); o1.stop(start + dur + 0.05); o2.stop(start + dur + 0.05);
}
function octave() { return Number($("octave").value); }
function playNote() { const t = ac().currentTime; tone(freq(refPc, octave()), t, 1.6, 0.35); }
function playChord(third) {
  const t = ac().currentTime, o = octave();
  tone(freq(refPc, o - 1), t, 2.2, 0.22);                    // the home note an octave below
  for (const s of [0, third, 7]) tone(freq((refPc + s) % 12, o + Math.floor((refPc + s) / 12)), t, 2.2, 0.2);
}
function startDrone() {
  const c = ac(), g = c.createGain(), o1 = c.createOscillator(), o2 = c.createOscillator();
  o1.type = "sine"; o2.type = "triangle"; o1.connect(g); o2.connect(g); g.connect(c.destination);
  g.gain.setValueAtTime(0.0001, c.currentTime); g.gain.exponentialRampToValueAtTime(0.25 * Number($("refvol").value) + 0.0001, c.currentTime + 0.3);
  o1.start(); o2.start(); drone = { g, o1, o2 }; tuneDrone();
}
function tuneDrone() { if (!drone) return; const o = octave(); drone.o1.frequency.value = freq(refPc, o - 1); drone.o2.frequency.value = freq(refPc, o); }
function stopDrone() {
  if (!drone) return; const c = ac(), d = drone; drone = null;
  d.g.gain.cancelScheduledValues(c.currentTime); d.g.gain.setValueAtTime(d.g.gain.value, c.currentTime);
  d.g.gain.exponentialRampToValueAtTime(0.0001, c.currentTime + 0.3); d.o1.stop(c.currentTime + 0.35); d.o2.stop(c.currentTime + 0.35);
}
function buildKeys() {
  const box = $("keys"), whites = [0, 2, 4, 5, 7, 9, 11], blacks = { 1: 0, 3: 1, 6: 3, 8: 4, 10: 5 }, w = 100 / 7;
  NOTES.forEach((n, pc) => {
    const b = document.createElement("button"); b.dataset.pc = pc; b.textContent = SHOWN[pc].replace(" / ", "\n");
    b.style.whiteSpace = "pre";
    if (whites.includes(pc)) { b.className = "w"; b.style.left = whites.indexOf(pc) * w + "%"; b.style.width = w + "%"; }
    else { b.className = "b"; b.style.left = (blacks[pc] + 1) * w - w * 0.32 + "%"; b.style.width = w * 0.64 + "%"; }
    b.addEventListener("click", () => { refPc = pc; selKey(); if (drone) tuneDrone(); else playNote(); });
    box.appendChild(b);
  });
  selKey();
}
function selKey() { for (const b of $("keys").querySelectorAll("button")) b.classList.toggle("sel", Number(b.dataset.pc) === refPc); }

// ---------------------------------------------------------------------------------------------- the player
function fmt(t) { t = Math.max(0, t || 0); return Math.floor(t / 60) + ":" + String(Math.floor(t % 60)).padStart(2, "0"); }
function dur() { return audio && isFinite(audio.duration) ? audio.duration : 0; }
function seek(t) { if (!audio || !dur()) return; audio.currentTime = Math.min(Math.max(0, t), dur() - 0.05); lastT = audio.currentTime; }
function togglePlay() { if (!audio) return; if (audio.paused) audio.play(); else audio.pause(); }
function setLoop() {
  if (loop) { loop = null; $("loop").classList.remove("on"); $("loopinfo").textContent = ""; return; }
  const len = Number($("looplen").value), s = audio.currentTime;
  loop = { s, e: Math.min(s + len, dur()) }; $("loop").classList.add("on");
  $("loopinfo").textContent = ` · looping ${fmt(loop.s)} to ${fmt(loop.e)}`; if (audio.paused) audio.play();
}
const FINE = 20;
function draw(canvas, from, to, isFine) {
  const r = canvas.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
  if (canvas.width !== Math.round(r.width * dpr)) { canvas.width = Math.round(r.width * dpr); canvas.height = Math.round(34 * dpr); }
  const c = canvas.getContext("2d"), W = canvas.width, H = canvas.height, css = getComputedStyle(document.documentElement);
  const x = (t) => (t - from) / (to - from) * W;
  c.clearRect(0, 0, W, H);
  const t = audio ? audio.currentTime : 0;
  if (!isFine) { c.fillStyle = css.getPropertyValue("--line"); c.fillRect(0, 0, x(t), H); }
  if (loop) { c.fillStyle = css.getPropertyValue("--accent"); c.globalAlpha = 0.18; c.fillRect(x(loop.s), 0, x(loop.e) - x(loop.s), H); c.globalAlpha = 1; }
  c.fillStyle = css.getPropertyValue("--muted"); c.font = `${10 * dpr}px system-ui`;
  if (isFine) for (let s = Math.ceil(from); s <= to; s++) {
    const big = s % 5 === 0; c.fillRect(x(s), H - (big ? 12 : 6) * dpr, dpr, (big ? 12 : 6) * dpr);
    if (big) c.fillText(fmt(s), x(s) + 3 * dpr, 11 * dpr);
  }
  c.fillStyle = css.getPropertyValue("--accent"); c.fillRect(x(t) - dpr, 0, 2 * dpr, H);
}
function frame() {
  if (audio) {
    const t = audio.currentTime;
    if (!audio.paused && lastT !== null && t > lastT && t - lastT < 1) listened += t - lastT;
    lastT = t;
    if (loop && t >= loop.e) seek(loop.s);
    if (!dragging && (t < fineStart || t > fineStart + FINE)) fineStart = Math.max(0, Math.floor(t / FINE) * FINE);
    $("time").textContent = fmt(t) + " / " + fmt(dur());
    $("play").textContent = audio.paused ? "Play" : "Pause";
    draw($("whole"), 0, dur() || 1, false); draw($("fine"), fineStart, fineStart + FINE, true);
  }
  requestAnimationFrame(frame);
}
function barSeek(canvas, isFine) {
  const at = (e) => { const r = canvas.getBoundingClientRect(), f = Math.min(Math.max((e.clientX - r.left) / r.width, 0), 1);
    seek(isFine ? fineStart + f * FINE : f * dur()); };
  canvas.addEventListener("pointerdown", (e) => { dragging = isFine; canvas.setPointerCapture(e.pointerId); at(e); });
  canvas.addEventListener("pointermove", (e) => { if (canvas.hasPointerCapture(e.pointerId)) at(e); });
  canvas.addEventListener("pointerup", (e) => { canvas.releasePointerCapture(e.pointerId); dragging = false; });
}

// ---------------------------------------------------------------------------------------------- songs
async function load(i) {
  at = i; const song = order[at];
  if (audio) { audio.pause(); audio.removeAttribute("src"); audio.load(); }
  if (blobUrl) URL.revokeObjectURL(blobUrl);
  loop = null; $("loop").classList.remove("on"); $("loopinfo").textContent = ""; listened = 0; lastT = null; fineStart = 0;
  for (const k of Object.keys(answer)) delete answer[k];
  $("note").value = ""; $("style_heard").value = ""; $("mode_name").value = ""; $("err").textContent = "";
  const prior = session.done[song.id];
  if (prior) {
    for (const k of ["answer", "home", "mode", "third", "home2", "mode2", "reason", "confidence"]) if (prior[k]) answer[k] = prior[k];
    $("note").value = prior.note || ""; $("style_heard").value = prior.style_heard || ""; $("mode_name").value = prior.mode_name || "";
  }
  for (const id of ["answer", "home", "mode", "third", "home2", "mode2", "reason", "confidence"]) mark(id);
  showFields();
  $("songtitle").textContent = `Song ${at + 1} of ${order.length}` + (prior ? " (answered; saving again replaces the answer)" : "");
  $("saved").textContent = ""; $("prev").disabled = at === 0;
  progress();
  $("work").classList.remove("hide"); $("finished").classList.add("hide");
  const r = await fetch("/audio/" + encodeURIComponent(song.file));
  if (!r.ok) { $("err").textContent = "This song's file could not be opened. Choose Later, and tell whoever gave you the list."; return; }
  blobUrl = URL.createObjectURL(await r.blob());               // the whole file in memory, so the playhead can go anywhere
  audio = new Audio(blobUrl); audio.volume = Number($("musicvol").value); audio.preload = "auto";
  shownAt = performance.now();
}
function progress() { $("progress").textContent = `${Object.keys(session.done).length} of ${session.songs.length} answered`; }
function nextOpen(from) {
  for (let k = 1; k <= order.length; k++) { const j = (from + k) % order.length; if (!session.done[order[j].id]) return j; }
  return -1;
}
function finish() {
  if (audio) audio.pause(); stopDrone();
  $("work").classList.add("hide"); $("finished").classList.remove("hide"); $("outfile").textContent = session.file; progress();
}

async function save() {
  const a = answer, need = [];
  if (!a.answer) need.push("what you hear");
  else if (a.answer === "cannot-tell") { if (!a.reason) need.push("why not"); }
  else {
    if (!a.home) need.push("the home note");
    if ((a.answer === "key" || a.answer === "changes") && !a.mode) need.push("major or minor");
    if (a.answer === "other-mode" && !a.third) need.push("the third");
    if (a.answer === "changes" && (!a.home2 || !a.mode2)) need.push("the second key");
    if (!a.confidence) need.push("how sure you are");
  }
  if (need.length) { $("err").textContent = "Still needed: " + need.join(", ") + "."; return; }
  const keep = { key: ["home", "mode"], changes: ["home", "mode", "home2", "mode2"], "other-mode": ["home", "third"], "cannot-tell": ["reason"] }[a.answer];
  const song = order[at], row = { id: song.id, answer: a.answer, confidence: a.answer === "cannot-tell" ? (a.confidence || "") : a.confidence,
    mode_name: a.answer === "other-mode" ? $("mode_name").value : "", style_heard: $("style_heard").value, note: $("note").value.trim(),
    seconds: Math.round((performance.now() - shownAt) / 1000), listened_seconds: Math.round(listened), saved_at: new Date().toISOString() };
  for (const k of keep) row[k] = a[k];
  const r = await fetch("/save", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(row) });
  if (!r.ok) { $("err").textContent = "Not saved: " + (await r.text()) + ". Try again."; return; }
  session.done[song.id] = row; stopDrone();
  const j = nextOpen(at);
  if (j < 0) finish(); else load(j);
}

function later() {                                               // to the end of the list, unsaved
  const [s] = order.splice(at, 1); order.push(s);
  const j = session.done[order[at]?.id] ? nextOpen(at - 1 < 0 ? order.length - 1 : at - 1) : at;
  load(j < 0 ? at : j);
}

// ---------------------------------------------------------------------------------------------- start
async function start() {
  session = await (await fetch("/session")).json();
  order = session.songs.slice(); $("who").textContent = session.labeller;
  ["answer", "mode", "third", "mode2", "reason", "confidence"].forEach((id) => choiceRow(id, id === "answer" ? showFields : null));
  noteRow("home"); noteRow("home2"); buildKeys();
  $("play").onclick = togglePlay; $("tostart").onclick = () => seek(0); $("tomiddle").onclick = () => seek(dur() / 2);
  $("back5").onclick = () => seek(audio.currentTime - 5); $("fwd5").onclick = () => seek(audio.currentTime + 5); $("loop").onclick = setLoop;
  $("musicvol").oninput = () => { if (audio) audio.volume = Number($("musicvol").value); };
  $("refnote").onclick = playNote; $("refmaj").onclick = () => playChord(4); $("refmin").onclick = () => playChord(3);
  $("drone").onclick = () => { if (drone) { stopDrone(); $("drone").classList.remove("on"); } else { startDrone(); $("drone").classList.add("on"); } };
  $("octave").onchange = tuneDrone;
  $("save").onclick = save; $("skip").onclick = later; $("prev").onclick = () => { if (at > 0) load(at - 1); };
  barSeek($("whole"), false); barSeek($("fine"), true);
  document.addEventListener("keydown", (e) => {
    const typing = ["INPUT", "SELECT", "TEXTAREA"].includes(document.activeElement.tagName);
    if (e.key === "Enter" && !e.metaKey && !e.ctrlKey) { e.preventDefault(); save(); return; }
    if (typing || e.metaKey || e.ctrlKey || e.altKey) return;
    const k = e.key.toLowerCase();
    if (k === " ") { e.preventDefault(); togglePlay(); }
    else if (k === "s") seek(0); else if (k === "m") seek(dur() / 2); else if (k === "l") setLoop();
    else if (e.key === "ArrowLeft") seek(audio.currentTime - 5); else if (e.key === "ArrowRight") seek(audio.currentTime + 5);
  });
  window.addEventListener("beforeunload", stopDrone);
  requestAnimationFrame(frame);
  const first = order.findIndex((s) => !session.done[s.id]);
  if (first < 0) { order.length ? (load(0), finish()) : finish(); } else load(first);
}
start();
