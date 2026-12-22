#!/usr/bin/env python3
"""Key trial X82: a second photo of the same house. Do other versions of a song tell Deckie its key? Evaluation only;
nothing is trained or tuned here and nothing that ships changes. Plan written and committed before any other version was
fetched or read.

WHY. X81: no second reader of the SAME recording breaks a tie between two keys, because all of them see one photo and make
one mistake. Another version (a remix, an instrumental) keeps the tune and changes what is around it. The DJ is asked
nothing. It would also be the ground under a new way of teaching (one voice over many bands): if versions of one song
do not point at one home, they cannot teach it.

THE RULE, fixed here. Every version is read by X79's blend (weights unchanged). A song's own 24 log-probabilities plus the mean
of its other versions', equal say; the likeliest key wins. No number is fitted.

TEST 1, open mixes (`sources`, `read`, `tables`). X80's 135 labelled mixes. For each: the voice-only uploads it names as its
sources, then the other mixes made from those voices, of 60 seconds or more, by other makers than its own, one a maker, the
first four by upload id. Any license: this is testing. Measure: right on the mixes that have one or more other versions,
the rule minus the mix read alone (X79's blend); 95 percent interval by bootstrap over makers. HELPS, HARMS or NOT SHOWN. Beside it:
how often another version's key is the labelled one, a fifth away, the relative; the voices' own readings in
place of the mixes'; and the pairs X79's rule shows.
Known beforehand: a remixer may move the voice to another pitch or put another home under it. That is part of what is
asked.

TEST 2, the owner's library (`count`, `own`, on the owner's Mac; totals only). For each of the 228 songs of X77 to X79: the
other files in the crates with the same main artist and title (kt_x30's rules), another SHA-256, the three whose length
differs most. Same rule, same measure, over songs. The same run answers two more questions, looks without a
verdict: (a) one key against Apple's at every share of songs shown, with and without the chords; (b) the songs
added on Dec 10, with the chords. Added Dec 22 before the run: (c) where the gap to Apple's keys lies, by how sure the
blend is and by kind of music.

THE GATE. Teaching by versions (the next trial) starts only if in test 1 another version's key is the labelled one on
half of them or more; below that the versions disagree too often to be each other's teacher.

  python kt_x82.py sources | read | tables                 test 1 -> x82_other_versions_results.md
  python kt_x82.py count                                   how many library songs have another version (no drive)
  python kt_x82.py own                                     test 2, needs the drive -> x82_own_library_results.md
  python kt_x82.py selftest
"""
import os, sys, csv, io, json, time, contextlib
import numpy as np
import kt_x74 as A, kt_x75 as D75, kt_x77 as G, kt_x78 as K, kt_x79 as X, kt_x80 as T
HERE = os.path.dirname(os.path.abspath(__file__)); V = os.path.join(T.DATA, "rooms", ""); MOST, MOST_OWN = 4, 3; API = "http://ccmixter.org/api/query?"
SHARES = (.3, .4, .5, .6, .7, .8, .9, 1); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; lsm = G.lsm

def together(own, others):
    """own (24,) and others (k, 24), probabilities -> (24,) probabilities: equal say to the song and to its other versions"""
    return np.exp(lsm(np.log(own + 1e-9) + (np.log(np.asarray(others) + 1e-9).mean(0) if len(others) else 0)))
def relation(a, y):
    d = (a % 12 - y % 12) % 12; same = a // 12 == y // 12
    return "the same key" if a == y else "a fifth away" if same and d in (5, 7) else "the relative" if not same and (a % 12) == ((y % 12 + 9) % 12 if y < 12 else (y % 12 + 3) % 12) else "the other mode" if d == 0 else "elsewhere"
def quiet(p):
    with contextlib.redirect_stdout(io.StringIO()): return X._song(p)

# ---- test 1: open mixes ---------------------------------------------------------------------------------------
def ask(q):
    time.sleep(1); b = T.get(API + "f=json&" + q, 2)
    try: return json.loads(b.decode("utf-8", "replace"), strict=False)
    except Exception: return None
def listed(q, most):
    """entries ten at a time; one by one where the site fails a page. `remixes=` is the mixes made from an upload; `remixesof=`, used by mistake on the first try, is a person's"""
    out = []
    for off in range(0, most, 10):
        r = ask(f"{q}&limit=10&offset={off}"); r = sum(((ask(f"{q}&limit=1&offset={k}") or []) for k in range(off, off + 10)), []) if r is None else r; out += r
        if len(r) < 10: break
    return out
def main_sources():
    os.makedirs(V, exist_ok=True); p = V + "x82_versions.jsonl"; done = {json.loads(l)["mix"] for l in open(p)} if os.path.exists(p) else set(); small = lambda x: {"id": int(x["upload_id"]), "user": x["user_name"], "secs": T.seconds(x), "url": next((f["download_url"] for f in x.get("files") or [] if str(f.get("file_name", "")).lower().endswith(".mp3")), None)}
    for n, (i, _, _, who) in enumerate(T.labels(), 1):
        if i in done: continue
        voices = [x for x in listed(f"sources={i}", 20) if "acappella" in str(x.get("upload_tags")) or "acapella" in str(x.get("upload_tags"))]; sib = {}
        for v in voices[:3]:
            for x in listed(f"remixes={v['upload_id']}", 40):
                s = small(x)
                if s["user"] != who and s["id"] != i and s["secs"] >= 60 and s["url"]: sib[s["id"]] = s
        one = {}
        for k in sorted(sib): one.setdefault(sib[k]["user"], sib[k])
        open(p, "a").write(json.dumps({"mix": i, "voices": [small(v) for v in voices[:3]], "others": sorted(one.values(), key=lambda s: s["id"])[:MOST], "found": len(sib)}) + "\n"); print(n, i, len(voices), len(sib), flush=True) if n % 10 == 0 else None
    print("SOURCES DONE", flush=True)
def versions(): return {r["mix"]: r for r in map(json.loads, open(V + "x82_versions.jsonl"))}
def _read(i):
    p, o = f"{V}audio/{i}.mp3", f"{V}read/{i}.npz"; r = quiet(p); os.remove(p)                       # this run's own download
    if r is not None: np.savez(o, whole=r[0], chords=r[1])
def main_read():
    from multiprocessing import Pool
    [os.makedirs(V + d, exist_ok=True) for d in ("audio", "read")]; R = versions(); want = {s["id"]: s for r in R.values() for s in r["others"] + r["voices"] if s["url"]}; jobs = []; print(len(want), "versions wanted", flush=True)
    with Pool(3) as pool:
        for n, i in enumerate(sorted(want), 1):
            o = f"{V}audio/{i}.mp3"
            if os.path.exists(f"{V}read/{i}.npz"): continue
            b = T.get(want[i]["url"].replace(" ", "%20"), 2); time.sleep(1)
            if not b or len(b) < 200000: print("not fetched", i, flush=True); continue
            open(o, "wb").write(b); jobs.append(pool.apply_async(_read, (i,))); print(n, i, flush=True) if n % 25 == 0 else None
            while sum(not j.ready() for j in jobs) > 12: time.sleep(1)
        [j.get() for j in jobs]
    print("READ DONE", len(os.listdir(V + "read")), flush=True)
def main_tables():
    R = versions(); rd = lambda d, i: np.load(f"{d}read/{i}.npz") if os.path.exists(f"{d}read/{i}.npz") else None; key = lambda z: X.blend(z["whole"][None], z["chords"][None], X.WEIGHTS)[0]; rows = []
    for i, h, m, who in T.labels():
        z = rd(T.D, i)
        if z is None or i not in R: continue
        o = [key(q) for q in (rd(V, s["id"]) for s in R[i]["others"]) if q is not None]; v = [key(q) for q in (rd(V, s["id"]) for s in R[i]["voices"]) if q is not None]; rows.append((h, m, who, key(z), o, v))
    L = ["# Key trial X82, test 1: other versions of the same song, open mixes (written by kt_x82.py tables)", "", "No number is fitted here. Intervals are over makers.", ""]; hit = lambda p, r: float(p.argmax() == r[0] + 12 * (r[1] == "m")) if r[1] in "Mm" else float(p.argmax() % 12 == r[0])
    L += ["| what is added to the mix | mixes that have it | the mix read alone, right | together, right | together minus alone | word |", "|---|---:|---:|---:|---|---|"]
    for nm, c in (("other mixes of the same voice (the measure)", 4), ("the voice alone", 5)):
        S = [r for r in rows if r[c]]; a = np.array([hit(r[3], r) for r in S]); b = np.array([hit(together(r[3], r[c]), r) for r in S]); q = T.boot(b - a, [r[2] for r in S]); L.append(f"| {nm} | {len(S)} | {pc(a)} | {pc(b)} | {X.f(q)} | {X.word(q)} |")
    full = [r for r in rows if r[1] in "Mm"]; L += ["", "Where the other version's own key stands against the label (mixes with a full key):", "", "| | versions | the same key | a fifth away | the relative | the other mode | elsewhere | the same home note |", "|---|---:|---:|---:|---:|---:|---:|---:|"]; gate = 0
    for nm, c in (("other mixes", 4), ("voices", 5)):
        w = [(p.argmax(), r[0] + 12 * (r[1] == "m")) for r in full for p in r[c]]; s = [relation(a, y) for a, y in w]; gate = gate or np.mean([x == "the same key" for x in s]); L.append(f"| {nm} | {len(s)} | " + " | ".join(pc([x == k for x in s]) for k in ("the same key", "a fifth away", "the relative", "the other mode", "elsewhere")) + f" | {pc([a % 12 == y % 12 for a, y in w])} |")
    S = [r for r in full if r[4]]; y = np.array([r[0] + 12 * (r[1] == "m") for r in S]); P = np.array([r[3] for r in S]); a, q, _, _ = K.shown(P); n = np.arange(len(y)); two = (P[n, a] < X.CUTS[0]) & (P[n, a] + P[n, q] >= X.CUTS[1]) & ((y == a) | (y == q))
    O = np.array([np.log(np.array(r[4]) + 1e-9).mean(0) for r in S]); t = np.log(P + 1e-9) + O; ch = np.where(t[n, a] >= t[n, q], a, q); L += ["", f"Pairs that hold the right key and have another version: {two.sum()}; the first of the two is right on {int((a == y)[two].sum())}, the one the versions choose on {int((ch == y)[two].sum())}.", "", f"**The gate: another version has the labelled key on {100 * gate:.1f} percent, so teaching by versions {'starts' if gate >= .5 else 'does not start'}.**"]
    open(os.path.join(HERE, "x82_other_versions_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

# ---- test 2: the owner's Mac ------------------------------------------------------------------------------------
def pairs_own():
    """{scored song id: [its other versions' crate rows]}, the most different in length first"""
    import kt_x30 as X30
    every = X30.songs_of(X30.config()["crates"]); at = {s["id"]: s for s in every}; by = {}
    for s in every: by.setdefault((X30.main_artist(s["artist"]), X30.title_parts(s["title"])[0]), []).append(s)
    out = {}
    for i in (s[0] for s in X30.scored_songs()):
        if i not in at: continue
        s = at[i]; k = (X30.main_artist(s["artist"]), X30.title_parts(s["title"])[0]); o = [q for q in by[k] if q["sha256"] and q["sha256"] != s["sha256"]] if all(k) else []; o.sort(key=lambda q: -abs((q["seconds"] or 0) - (s["seconds"] or 0))); out[i] = [(q, abs((q["seconds"] or 0) - (s["seconds"] or 0))) for q in o[:MOST_OWN]]
    return out
def main_count():
    P = pairs_own(); n = [len(v) for v in P.values()]; print(f"{len(P)} scored songs; with another version {sum(k > 0 for k in n)}; one whose length differs by 10 s or more {sum(any(d >= 10 for _, d in v) for v in P.values())}; files to read {sum(n)}")
def levels(y, whole, P, ap):
    n = len(y); ok, own, a = P.argmax(1) == y, whole.argmax(1) == y, ap == y; J = np.random.default_rng(82).integers(0, n, (2000, n)); L = [f"{n} songs; Apple gives every song a key and is right on {pc(a)}.", "", "| songs shown a key, percent | Deckie now, right | with the chords, right | Apple on the songs the chords show | with the chords minus Apple on the same songs | minus all of Apple's keys |", "|---:|---:|---:|---:|---|---|"]
    for s in SHARES:
        k = max(int(round(s * n)), 1); t = P.max(1); m0, m = D75.surest(whole.max(1), k), D75.surest(t, k); d1, d2 = [], []
        for j in J: q = D75.surest(t[j], k); d1.append(ok[j][q].mean() - a[j][q].mean()); d2.append(ok[j][q].mean() - a[j].mean())
        g = lambda v, d: X.f((100 * v, 100 * np.percentile(d, 2.5), 100 * np.percentile(d, 97.5))); L.append(f"| {100 * s:.0f} | {pc(own[m0])} | {pc(ok[m])} | {pc(a[m])} | {g(ok[m].mean() - a[m].mean(), d1)} | {g(ok[m].mean() - a.mean(), d2)} |")
    return L + [""]
def where(y, P, ap, kind):
    ok, a, t = P.argmax(1) == y, ap == y, P.max(1); L = ["Where the gap lies, one key on every song, with the chords:", "", "| the songs | how many | Deckie | Apple | only Deckie right | only Apple right |", "|---|---:|---:|---:|---:|---:|"]
    for nm, m in (("Deckie under 0.5 sure", t < .5), ("0.5 to 0.65", (t >= .5) & (t < .65)), ("0.65 and over", t >= .65), ("club music", kind == "club"), ("other music", kind == "other"), ("kind unclear", kind == "unclear")):
        if m.any(): L.append(f"| {nm} | {m.sum()} | {pc(ok[m])} | {pc(a[m])} | {(ok & ~a & m).sum()} | {(a & ~ok & m).sum()} |")
    m = a & ~ok; w = [relation(int(p), int(k)) for p, k in zip(P.argmax(1)[m], y[m])]; return L + ["", f"On the {m.sum()} songs only Apple has right, Deckie's key is: " + ", ".join(f"{k} {sum(x == k for x in w)}" for k in ("a fifth away", "the relative", "the other mode", "elsewhere")) + ".", ""]
def sheet(p): return {r["song"]: r for r in csv.DictReader(open(p), delimiter="\t")} if os.path.exists(p) else {}
def vec(r, h=""): return [float(r[f"{h}p{k}"]) for k in range(24)]
def read_into(p, todo):
    """[(name, path)] -> a private sheet with both readers' answers; resumes"""
    done = sheet(p); new = not os.path.exists(p); bad = 0
    with open(p, "a", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        if new: w.writerow(["song"] + [f"p{k}" for k in range(24)] + [f"cp{k}" for k in range(24)])
        for n, (i, q) in enumerate(todo, 1):
            if i in done: continue
            r = quiet(q) if os.path.exists(q) else None
            if r is None: bad += 1; continue
            w.writerow([i] + [f"{v:.6g}" for v in r[0]] + [f"{v:.5f}" for v in r[1]]); fh.flush()
            if n % 25 == 0: print(f"{n}/{len(todo)}", flush=True)
    print(f"{bad} of {len(todo)} files not read or not found"); return sheet(p), bad
def main_own():
    X30, deckie, apple, style, _ = G.own_songs(); d = G.own_dir(); ch = sheet(os.path.join(d, "chords.tsv")); roots = [r for r in X30.config()["roots"] if os.path.isdir(r)]; songs = [(s[0], s[5]) for s in X30.scored_songs() if s[4] == "key" and s[0] in ch and s[0] in deckie and X30.key_of_name(apple.get(s[0])) is not None]
    ids = [i for i, _ in songs]; y = np.array([k for _, k in songs]); whole = np.array([deckie[i] for i in ids]); P = X.blend(whole, np.array([vec(ch[i]) for i in ids]), X.WEIGHTS); ap = np.array([X30.key_of_name(apple[i]) for i in ids]); L = ["# Key trial X82, test 2: the owner's library (written by kt_x82.py own on the owner's Mac; totals only)", "", "No number is fitted here.", "", "## A. One key against Apple's, at every share of songs shown (a look)", ""] + levels(y, whole, P, ap) + where(y, P, ap, np.array([X30.kind_of(*style[i]) if i in style else 'unclear' for i in ids]))
    if not roots: sys.exit("no audio root is connected (OWN/config.json, roots)")
    O = pairs_own(); find = lambda q: next((os.path.join(r, q["rel"]) for r in roots if os.path.exists(os.path.join(r, q["rel"]))), ""); todo = {q["sha256"][:16]: find(q) for i in ids for q, _ in O.get(i, [])}; S, bad = read_into(os.path.join(d, "x82_versions.tsv"), sorted(todo.items())); key = lambda r: X.blend(np.array([vec(r)]), np.array([vec(r, "c")]), X.WEIGHTS)[0]
    got = [[(key(S[q["sha256"][:16]]), far) for q, far in O.get(i, []) if q["sha256"][:16] in S] for i in ids]; L += ["## B. Another version of the same song (the measure)", "", f"{len(todo)} other versions wanted, {bad} not read or not found.", "", "| the songs | how many | the song alone, right | with its other versions, right | together minus alone | word | Apple |", "|---|---:|---:|---:|---|---|---:|"]
    for nm, far in (("with another version (the measure)", 0), ("with one whose length differs by 10 s or more", 10)):
        o = [[p for p, f in g if f >= far] for g in got]; m = np.array([len(g) > 0 for g in o])
        if not m.any(): L.append(f"| {nm} | 0 | | | | | |"); continue
        a = (P.argmax(1) == y)[m]; b = np.array([together(P[j], o[j]).argmax() == y[j] for j in np.flatnonzero(m)]); r = A.boot(b.astype(float) - a); L.append(f"| {nm} | {m.sum()} | {pc(a)} | {pc(b)} | {X.f(r)} | {X.word(r)} | {pc((ap == y)[m])} |")
    w = [relation(int(p.argmax()), int(k)) for g, k in zip(got, y) for p, _ in g]; L += ["", f"The {len(w)} other versions' own keys against the label: " + ", ".join(f"{k} {pc([x == k for x in w])}" for k in ("the same key", "a fifth away", "the relative", "the other mode", "elsewhere")) + ".", ""] if w else [""]
    ad = os.path.join(X30.own(), "added"); lab = sheet(os.path.join(ad, "songs.tsv")); loc = sheet(os.path.join(ad, "located.tsv")); da, aa = sheet(os.path.join(ad, "deckie.tsv")), sheet(os.path.join(ad, "apple.tsv")); L += ["## C. The songs added on Dec 10 (a look)", ""]
    if lab:
        Z, bad = read_into(os.path.join(d, "x82_added.tsv"), [(i, loc[i]["path"]) for i in lab if i in loc]); I = [i for i in lab if i in Z and i in da and lab[i]["kind"] == "key"]; yy = np.array([int(lab[i]["label"]) for i in I]); w0 = np.array([vec(da[i]) for i in I]); p1 = X.blend(w0, np.array([vec(Z[i], "c") for i in I]), X.WEIGHTS); aq = [X30.key_of_name((aa.get(i) or {}).get("apple")) for i in I]
        s1, s2, g = X.rule(p1, yy, *X.CUTS); L += [f"{len(I)} songs with a full key ({bad} files not read). Right with one key on every song: Deckie now {int((w0.argmax(1) == yy).sum())}, with the chords {int((p1.argmax(1) == yy).sum())}, Apple {sum(a == b for a, b in zip(aq, yy))}. X79's rule answers on {int((s1 | s2).sum())} and holds the right key on {int(g.sum())}."] if I else ["None could be read."]
    else: L += ["The sheets of kt_own_added.py are not there."]
    open(os.path.join(HERE, "x82_own_library_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

def selftest():
    assert relation(0, 0) == "the same key" and relation(7, 0) == "a fifth away" and relation(21, 0) == "the relative" and relation(0, 21) == "the relative" and relation(12, 0) == "the other mode" and relation(2, 0) == "elsewhere"
    e = np.full(24, .01); a, b = e.copy(), e.copy(); a[[0, 7]] = .42, .36; b[[0, 7]] = .2, .58; assert a.argmax() == 0 and together(a, [b]).argmax() == 7 and np.allclose(together(a, []), a / a.sum()) and abs(together(a, [b, a]).sum() - 1) < 1e-9
    rng = np.random.default_rng(1); y = rng.integers(0, 24, 120); mk = lambda q: np.array([(lambda p, k: (p + 2 * rng.random() * np.eye(24)[k]) / (p + 0).sum())(rng.dirichlet(np.ones(24)), k if rng.random() < q else (k + 7) % 12) for k in y]); L = levels(y, mk(.6), mk(.8), np.where(rng.random(120) < .7, y, 0)); assert "how many" in where(y, mk(.8), y.copy(), np.array(["club", "other"] * 60))[2]; assert len(L) == 5 + len(SHARES) and len({l.count("|") for l in L if l.startswith("|")}) == 1; print("\n".join(L)); print("selftest passes")
if __name__ == "__main__": {"sources": main_sources, "read": main_read, "tables": main_tables, "count": main_count, "own": main_own, "selftest": selftest}[(sys.argv[1:] or ["selftest"])[0]]()
