#!/usr/bin/env python3
"""Key trial X41: a model that has only ever heard notes. Evaluation only. No audio, spectrograms or trained
numbers are committed. Plan written before the model was trained or any song read by it.

WHY. On dance music the right home note is among the key model's three likeliest on 89 percent of clips and its
likeliest on 69. A second model choosing among them (X28) was flat: it had learned from the same recordings and
heard the same thing. A second opinion has to come from somewhere else. The owner's idea: a model taught on single
recorded notes, each with its pitch named, and nothing else; no songs, no keys.

THE NOTES. NSynth (Google, CC BY 4.0): its validation and test parts, 16,774 four-second notes of 53 instruments
(bass, keyboard, organ, guitar, string, brass, reed, mallet, flute, voice), each with its pitch. The 13,229 notes with
pitch 33 to 96 are used (the model hears 55 to 2,093 Hz). Ten of the instruments are held out to check the note model.
A training example is four seconds of one to four notes at once (any instruments, any pitches, each at its own
loudness and start, the whole tuned up to 30 cents off), under half of them a stretch of an open Freesound drum
loop (drums only, no key; 807 loops, CC0 or CC BY). No scale, chord or key is used to choose the notes. The answer
to learn: which of the twelve notes are sounding. 16,000 such examples for training, 2,000 from the held-out
instruments.

THE NOTE MODEL N. The key model's own shape (kt_cnn.Net), twelve of its outputs used, one per note, each a yes or
no. 6,000 steps of 64 examples, the key recipe's optimiser and rate, the examples moved up and down by -4 to +7
semitones as in the key recipe. Kept: the step with the best score on the held-out instruments.

FROM NOTES TO A KEY. N hears a recording four seconds at a time; the twelve yes-or-no answers are averaged over the
recording: how much of each note it holds. Two ways to a key, both fixed here:
  T  the textbook way, no learning: the profile set against Krumhansl and Kessler's major and minor profiles at
     each of the twelve homes; the best fit is the key.
  H  26 numbers learned on the 941 human-labelled training recordings: one weight per note for major and for
     minor, the same at every home, and a constant for each.
THE SECOND OPINION. EC (X34's four round-1 students together, with their lean) and H's answer multiplied, H raised
to a power w. w is the one of 0, 0.25, 0.5, 1, 1.5, 2, 3 with the most exact keys on the 188 validation recordings
(the smallest on a tie). If w is 0 the verdict is NOT SHOWN without further reading.

THE MEASURE, fixed here. Home note right on the 1,836 dance clips (GiantSteps Key 604 and F's 1,232 electronic
songs), EC with N against EC alone, 95 percent interval of a paired bootstrap over clips (10,000 draws): HELPS if
above zero, HARMS if below, NOT SHOWN otherwise.
Also reported, deciding nothing: T and H alone; the same join with the published file S; exact key; the 2,711
pooled clips; GiantSteps+; the clips that are not dance; the producer's electronic tracks if X38 has read them; how
often EC's wrong home is put right and its right home put wrong; the note model's score on held-out instruments.

LIMITS, known now. 53 instruments is a small orchestra; NSynth's training part has 953 and was not fetched (about
30 GB). Random notes over drums are not music. A song's note profile is what template methods have always used,
and the key model was built because they fall short; what is new here is only who reads the notes.

ADDED AFTER THE PLAN, at the owner's word and before any result of either was seen: N1, the plainest form. The
same model, steps and reading, taught on single notes only: one note at a time, alone, from its start, no drums
(16,000 examples, 2,000 from the held-out instruments). Every step takes --single; its tables are a second file,
read by the same measure. The verdict of the plan stays N's; N1's is given beside it and named as added.

  python kt_x41.py pool [--jobs 2]      -> $DECKIE_KT_CACHE/x41_pool.npz     (needs $DECKIE_KT_DATA/nsynth, fsl)
  python kt_x41.py train [--threads 1]  -> $DECKIE_KT_CACHE/x41_n.pt, .json
  python kt_x41.py read [--jobs 2]      -> $DECKIE_KT_CACHE/x41_read.npz
  python kt_x41.py tables               -> x41_notes_only_results.md
"""
import os, sys, json, hashlib, zipfile, collections
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; NS = os.path.join(kt.DATA, "nsynth"); SR = 44100
N_TRAIN, N_HELD, WIN, STEPS, BATCH = 16000, 2000, 20, 6000, 64
LO, HI = 33, 96
POWERS = (0, 0.25, 0.5, 1, 1.5, 2, 3)
KK = (np.array([6.35, 2.23, 3.48, 2.33, 4.38, 4.09, 2.52, 5.19, 2.39, 3.66, 2.29, 2.88]),
      np.array([6.33, 2.68, 3.52, 5.38, 2.60, 3.53, 2.54, 4.75, 3.98, 2.69, 3.34, 3.17]))

# ------------------------------------------------------------------------------------------------ the notes
def held_out(instrument): return int(hashlib.md5(instrument.encode()).hexdigest(), 16) % 7 == 0

def notes():
    """NSynth's validation and test notes with pitch LO..HI: path, pitch, instrument."""
    out = []
    for part in ("nsynth-valid", "nsynth-test"):
        for name, v in json.load(open(os.path.join(NS, part, "examples.json"))).items():
            if LO <= v["pitch"] <= HI: out.append({"path": os.path.join(NS, part, "audio", name + ".wav"), "pitch": v["pitch"], "instrument": v["instrument_str"]})
    return sorted(out, key=lambda r: r["path"])

def drum_loops():
    """Freesound Loop Dataset loops every annotator calls drums only, with no key, CC0 or CC BY, on disk."""
    import kt_ship as KS
    z = zipfile.ZipFile(os.path.join(KS.FSL, "annotations.zip")); meta = json.load(open(os.path.join(KS.FSL, "metadata.json"))); ann = collections.defaultdict(list)
    for n in z.namelist():
        if n.endswith(".json"): ann[n.split("sound-")[1][:-5]].append(json.loads(z.read(n)))
    out = []
    for sid, L in sorted(ann.items(), key=lambda x: int(x[0])):
        L = [a for a in L if not a.get("discard")]; lic = meta.get(sid, {}).get("license", ""); p = os.path.join(KS.FSL, "audio", sid + ".wav")
        if L and ("/licenses/by/" in lic or "publicdomain/zero" in lic) and os.path.exists(p) and all(
                a["instrumentation"]["percussion"] and not any(a["instrumentation"][k] for k in ("bass", "chords", "melody", "vocal")) and a["key"] == "none" for a in L): out.append(p)
    return out

_G = {}
def _mix(job):
    """one example: (20 frames, 148 bins) and the twelve yes-or-no answers."""
    import soundfile as sf, soxr, kt_extract as KE
    seed, held, single = job
    if not _G: _G["notes"] = notes(); _G["drums"] = drum_loops()
    rng = np.random.default_rng(seed); pool = [r for r in _G["notes"] if held_out(r["instrument"]) == held]
    n = 4 * SR; y = np.zeros(n); lab = np.zeros(12, np.float32); tune = 2 ** (rng.uniform(-30, 30) / 1200)
    for _ in range(1 if single else int(rng.integers(1, 5))):
        r = pool[int(rng.integers(len(pool)))]; x, sr = sf.read(r["path"], dtype="float32"); x = soxr.resample(x, sr * tune, SR)
        at = 0 if single else int(rng.uniform(0, 1.0) * SR); m = min(len(x), n - at); y[at:at + m] += x[:m] / (np.abs(x).max() + 1e-9) * 10 ** (-rng.uniform(0, 12) / 20); lab[r["pitch"] % 12] = 1
    if not single and rng.random() < 0.5 and _G["drums"]:
        d, sr = sf.read(_G["drums"][int(rng.integers(len(_G["drums"])))], dtype="float32", always_2d=True); d = soxr.resample(d.mean(axis=1), sr, SR)
        if len(d) > SR // 2 and np.abs(d).max() > 0:
            d = np.resize(np.roll(d, -int(rng.integers(len(d)))), n); y += d * (np.sqrt((y ** 2).mean()) / (np.sqrt((d ** 2).mean()) + 1e-9)) * rng.uniform(0.3, 1.5)
    y = (0.9 * y / (np.abs(y).max() + 1e-9)).astype(np.float32)
    return KE.logspec(y)[:WIN].astype(np.float16), lab

def main_pool(jobs, tag=""):
    from multiprocessing import Pool
    todo = [(1000 + i, False, tag == "1") for i in range(N_TRAIN)] + [(900000 + i, True, tag == "1") for i in range(N_HELD)]
    with Pool(jobs) as pool: res = pool.map(_mix, todo, chunksize=64)
    L = np.stack([r[0] for r in res]); Y = np.stack([r[1] for r in res])
    np.savez_compressed(os.path.join(CACHE, f"x41_pool{tag}.npz"), L=L, Y=Y, held=np.array([j[1] for j in todo]))
    ns = notes(); print(f"{len(L)} examples; notes used {len(ns)} of {len({r['instrument'] for r in ns})} instruments, {len({r['instrument'] for r in ns if held_out(r['instrument'])})} held out; drum loops {len(drum_loops())}; notes per example {Y.sum(1).mean():.2f}")

# ------------------------------------------------------------------------------------------------ the note model
def main_train(threads, tag="", seed=41, pool=None):
    import torch, time, kt_cnn as C
    torch.set_num_threads(threads); torch.manual_seed(seed); rng = np.random.default_rng(seed)
    P = np.load(os.path.join(CACHE, f"x41_pool{pool or tag}.npz")); L, Y, held = P["L"], P["Y"], P["held"]; D = Y.shape[1]; tr = np.where(~held)[0]; va = np.where(held)[0]
    model = C.Net(); opt = torch.optim.Adam(model.parameters(), lr=C.LR, weight_decay=C.WD); sched = torch.optim.lr_scheduler.OneCycleLR(opt, max_lr=C.LR, total_steps=STEPS)
    Xv = torch.from_numpy(np.stack([C.crop(L[i].astype(np.float32)) for i in va])[:, None]); Yv = Y[va][:, :12]; best = (-1, None, 0); t0 = time.time()
    def score():
        model.eval()
        with torch.no_grad(): p = np.concatenate([model(Xv[a:a + 256])[:, :12].numpy() for a in range(0, len(va), 256)]) > 0
        model.train(); tp = (p & (Yv > 0)).sum(); return float(2 * tp / (p.sum() + Yv.sum() + 1e-9)), float((p == (Yv > 0)).all(1).mean())
    for step in range(1, STEPS + 1):
        idx = tr[rng.integers(0, len(tr), BATCH)]; xb = np.zeros((BATCH, 1, WIN, C.NB_MODEL), np.float32); yb = np.zeros((BATCH, D), np.float32)
        for j, i in enumerate(idx):
            s = int(rng.integers(C.SHIFT_LO, C.SHIFT_HI + 1)); xb[j, 0] = C.crop(L[i].astype(np.float32), s); yb[j] = np.concatenate([np.roll(Y[i][q:q + 12], s) for q in range(0, D, 12)])
        loss = torch.nn.functional.binary_cross_entropy_with_logits(model(torch.from_numpy(xb))[:, :D], torch.from_numpy(yb)); opt.zero_grad(); loss.backward(); opt.step(); sched.step()
        if step % 500 == 0:
            f1, allr = score(); print(f"step {step} loss {loss.item():.3f} held-out instruments: F1 {100 * f1:.1f}, every note right {100 * allr:.1f} {time.time() - t0:.0f}s", flush=True)
            if f1 > best[0]: best = (f1, {k: v.clone() for k, v in model.state_dict().items()}, step, allr)
    torch.save(best[1], os.path.join(CACHE, f"x41_n{tag}.pt")); json.dump({"held_f1": best[0], "held_all_right": best[3], "step": best[2], "seconds": time.time() - t0, "outs": int(D)}, open(os.path.join(CACHE, f"x41_n{tag}.json"), "w"))

# ------------------------------------------------------------------------------------------------ reading
_M = {}; TAG = [""]; RESULT = {}
def profile(L):
    """how much of each of the twelve notes a recording holds: N's yes-or-no answers, four seconds at a time, averaged."""
    import torch, kt_cnn as C
    if not _M:
        torch.set_num_threads(1); m = C.Net(); m.load_state_dict(torch.load(os.path.join(CACHE, f"x41_n{TAG[0]}.pt"))); m.eval(); _M["m"] = m; _M["outs"] = json.load(open(os.path.join(CACHE, f"x41_n{TAG[0]}.json"))).get("outs", 12)
    A = C.crop(L.astype(np.float32)); n = max(1, A.shape[0] // WIN); A = np.resize(A, (WIN, A.shape[1]))[None] if A.shape[0] < WIN else A[:n * WIN].reshape(n, WIN, -1)
    with torch.no_grad(): p = torch.cat([torch.sigmoid(_M["m"](torch.from_numpy(A[a:a + 64, None].copy()))[:, :_M["outs"]]) for a in range(0, len(A), 64)])
    return p.mean(0).numpy()

def _read(job):
    name, paths, TAG[0] = job; return name, np.array([profile(np.load(p)["L"]) for p in paths])

def main_read(jobs, tag=""):
    TAG[0] = tag
    from multiprocessing import Pool
    import kt_ship as KS, kt_x35 as X35, kt_x38 as X38
    real = KS.with_L(KS.load_real()); tr = [r for r in real if r["group"] % 5 != 0]; va = X.validation()[0]
    res = {"tr": np.array([profile(r["L"]) for r in tr]), "tr_y": np.array([int(r["target"].argmax()) for r in tr]), "va": np.array([profile(r["L"]) for r in va])}
    todo = [(s, [os.path.join(CACHE, "x7_gtzan" if s == "gtzan" else "feat", i + ".npz") for i in X.outside(s)[0]], tag) for s, _ in X.SETS]
    F = X35.have(); k = (len(F) + 3) // 4; todo += [(f"F{j}", [X35.feat(s["id"]) for s in F[j * k:(j + 1) * k]], tag) for j in range(4)]
    if os.path.isdir(os.path.join(CACHE, "x38")): todo.append(("tracks", [X38.feat(r["id"]) for r in X38.tracks()], tag))
    with Pool(jobs) as pool:
        for name, a in pool.imap_unordered(_read, todo): res[name] = a; print(name, "read", flush=True)
    res["F"] = np.concatenate([res.pop(f"F{j}") for j in range(4)]); np.savez_compressed(os.path.join(CACHE, f"x41_read{tag}.npz"), **res)

# ------------------------------------------------------------------------------------------------ tables
def _z(h):
    """each profile of twelve (the notes; with X42, the lowest notes too) set to mean 0 and spread 1 within a recording."""
    return np.concatenate([(h[:, q:q + 12] - h[:, q:q + 12].mean(1, keepdims=True)) / (h[:, q:q + 12].std(1, keepdims=True) + 1e-9) for q in range(0, h.shape[1], 12)], axis=1)

def _rolled(w, k): return np.concatenate([np.roll(w[q:q + 12], k) for q in range(0, len(w), 12)])

def template(h):
    """(N, 24) Krumhansl and Kessler fit of each profile at every home, major then minor."""
    z = _z(h[:, :12])
    return np.stack([z @ np.roll((t - t.mean()) / t.std(), k) / 12 for t in KK for k in range(12)], axis=1)

def learn_head(h, y):
    """the 26 numbers: (2, 12) weights and (2,) constants (50 with X42's second profile)."""
    import torch
    torch.manual_seed(41); z = torch.from_numpy(_z(h).astype(np.float32)); t = torch.from_numpy(y.astype(np.int64)); D = h.shape[1]
    W = torch.zeros(2, D, requires_grad=True); b = torch.zeros(2, requires_grad=True); opt = torch.optim.LBFGS([W, b], max_iter=500)
    def f(z): return torch.stack([z @ torch.cat([torch.roll(W[m][q:q + 12], k) for q in range(0, D, 12)]) + b[m] for m in range(2) for k in range(12)], dim=1)
    def closure(): opt.zero_grad(); l = torch.nn.functional.cross_entropy(f(z), t) + 1e-3 * (W ** 2).sum(); l.backward(); return l
    opt.step(closure); return W.detach().numpy(), b.detach().numpy()

def head(h, W, b):
    z = _z(h)
    return X.lsm(np.stack([z @ _rolled(W[m], k) + b[m] for m in range(2) for k in range(12)], axis=1))

def main_tables(tag="", title=None, out=None):
    import kt_x10 as X10, kt_x35 as X35, kt_x37 as X37
    R = np.load(os.path.join(CACHE, f"x41_read{tag}.npz")); R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R35 = np.load(os.path.join(CACHE, "x35_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz"))
    info = json.load(open(os.path.join(CACHE, f"x41_n{tag}.json"))); sets = [s for s, _ in X.SETS]; lc = X.lean_of(1); ls = X10.published()[1]
    W, b = learn_head(R["tr"], R["tr_y"]); yva = X.validation()[1]
    def leaned(a, lean): a = a.copy(); a[:, 12:] += lean; return a
    ec = lambda k: leaned(X.lsm(np.mean([(R37[f"C{s}/{k}"] if k == "F" else R34[f"r1_{s}/{k}"]) for s in X.ORDER], axis=0)), lc)
    sp = lambda k: leaned(R35["S"] if k == "F" else R34[f"S/{k}"], ls)
    acc = {w: float(np.mean((ec("va") + w * head(R["va"], W, b)).argmax(1) == yva)) for w in POWERS}; w = max(POWERS, key=lambda q: (acc[q], -q))
    Y = {s: X.outside(s)[1] for s in sets}; F = X35.have(); Y["F"] = np.array([s["y"] for s in F]); el = np.array([s["style"] == "Electronic" for s in F])
    G = {"dance, GiantSteps Key and F electronic": [("gs", None), ("F", el)], "pooled 2,711": [("mtg", None), ("gs", None), ("gtzan", None)], "GiantSteps+": [("gsplus", None)],
         "not dance (MTG, GTZAN, the rest of F)": [("mtg", None), ("gtzan", None), ("F", ~el)]}
    P = {"T": {k: template(R[k]).argmax(1) for k in sets + ["F"]}, "H": {k: head(R[k], W, b).argmax(1) for k in sets + ["F"]},
         "EC": {k: ec(k).argmax(1) for k in sets + ["F"]}, "EC with N": {k: (ec(k) + w * head(R[k], W, b)).argmax(1) for k in sets + ["F"]},
         "S": {k: sp(k).argmax(1) for k in sets + ["F"]}, "S with N": {k: (sp(k) + w * head(R[k], W, b)).argmax(1) for k in sets + ["F"]}}
    p38 = os.path.join(CACHE, "x38_read.npz")
    if "tracks" in R.files and os.path.exists(p38):
        import kt_x38 as X38
        R38 = np.load(p38); T = X38.tracks(); Y["tracks"] = np.array([r["key"] for r in T]); te = np.array([r["kind"] == "electronic" for r in T]); G["the producer's electronic tracks"] = [("tracks", te)]
        e = leaned(X.lsm(np.mean([R38[f"C{s}/tracks"] for s in X.ORDER], axis=0)), lc); s_ = leaned(R38["SS/tracks"], ls); hh = head(R["tracks"], W, b)
        for nm, v in (("T", template(R["tracks"])), ("H", hh), ("EC", e), ("EC with N", e + w * hh), ("S", s_), ("S with N", s_ + w * hh)): P[nm]["tracks"] = v.argmax(1)
    cat = lambda d, parts: np.concatenate([d[s] if m is None else d[s][m] for s, m in parts]); pc = lambda v: f"{100 * np.mean(v):.1f}"; lines = []; say = lines.append
    say(title or ("# Key trial X41: results" + (", single notes only (written by kt_x41.py tables --single; added after the plan, before any result)\n" if tag else " (written by kt_x41.py tables)\n")))
    say(f"The note model N: on the held-out instruments, F1 {100 * info['held_f1']:.1f}, every note of an example right {100 * info['held_all_right']:.1f} percent (step {info['step']}).\n")
    say("The power w, by exact key on the 188 validation recordings: " + ", ".join(f"{q}: {100 * a:.1f}" for q, a in acc.items()) + f". Chosen: **{w}**.\n")
    say("The 26 learned numbers, weight per note counted from the home (major; minor): " + "; ".join(" ".join(f"{v:+.2f}" for v in W[m]) for m in range(2)) + ".\n")
    say("| clips | n | measure | T | H | S | S with N | EC | EC with N | EC with N minus EC | interval |\n|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---|")
    verdict = None
    for g, parts in G.items():
        y = cat(Y, parts)
        for nm, f in (("home note", lambda t: t % 12 == y % 12), ("exact key", lambda t: t == y)):
            v = {r: f(cat(P[r], parts)) for r in P}; d, lo, hi = X.boot(v["EC with N"], v["EC"])
            if verdict is None: verdict = ("NOT SHOWN" if w == 0 else "HELPS" if lo > 0 else "HARMS" if hi < 0 else "NOT SHOWN", d, lo, hi, int((v["EC with N"] & ~v["EC"]).sum()), int((~v["EC with N"] & v["EC"]).sum()), int((~v["EC"]).sum()))
            say(f"| {g} | {len(y)} | {nm} | " + " | ".join(pc(v[r]) for r in ("T", "H", "S", "S with N", "EC", "EC with N")) + f" | {d:+.1f} | {lo:+.1f} to {hi:+.1f} |")
    v, d, lo, hi, fixed, broken, wrong = verdict; RESULT[tag] = verdict + (w, info)
    say(f"\n**Verdict by the plan: {v}** (home note on the 1,836 dance clips, EC with N minus EC {d:+.1f}, interval {lo:+.1f} to {hi:+.1f}). Of EC's {wrong} wrong homes N puts {fixed} right; it puts {broken} of EC's right homes wrong.")
    open(os.path.join(kt.HERE, out or ("x41_single_notes_results.md" if tag else "x41_notes_only_results.md")), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    tag = "1" if "--single" in a else ""
    if a[1:2] == ["pool"]: main_pool(n("--jobs", 2), tag)
    elif a[1:2] == ["train"]: main_train(n("--threads", 1), tag)
    elif a[1:2] == ["read"]: main_read(n("--jobs", 2), tag)
    elif a[1:2] == ["tables"]: main_tables(tag)
    else: sys.exit(__doc__)
