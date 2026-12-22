#!/usr/bin/env python3
"""Key trial X80: a fresh test set, full mixes by many makers who state the key, and the chords read on it. Evaluation
only; nothing here is trained on or tuned on, and nothing that ships changes. Plan written and committed before any label
was settled and before any of this music was fetched or read.

WHY. X79's blend (the chord reader, weighed only by songs that may be trained on) has a look on F and none elsewhere. F has been read
many times, X38 fitted two of its numbers, and the owner's 228 songs were read by X77 and X78. ccMixter holds 33,491
remixes under Creative Commons licenses; some makers write the key in the text. Testing asks nothing of the license but
the right to download, so the NonCommercial ones count too. They must never be used for training.

THE LABELS, by people, settled before any reader hears a song:
  1. `catalog`: every remix whose text answers a search for "key of", minor or major.
  2. `candidates`: those whose text names one home note and no other (rules in `stated`), with the words around it.
  3. Every candidate's words are read by the one who runs this, who sees no reader's answer, and kept only if they state the
     key of this mix. Left out: a key said of something else (a sample, an earlier version in another key, one part), a
     key that changes, "a major" or "a minor" as plain words, any doubt. Kept: x80_labels.tsv (upload id, key, license).
  A label with major or minor is a full key; with none it is a home note. Mixes under 60 seconds, second versions of a
  title by the same maker and X38's producer are left out; no maker gives more than ten (the first ten by upload id).

THE TEST, once. A song is right if the full key matches, or the home note where only that is stated. X79's blend minus
the shipped file, 95 percent interval by bootstrap over MAKERS, not songs (10,000 draws): HELPS above 0, HARMS below 0,
else NOT SHOWN. Beside it: X77's blend (F's numbers); the full keys alone; the home notes alone; a fifth away; and on the
full keys X78's rule and X79's rule: songs answered, and the answer holding the right key.
What it can show: some 200 songs give about four points either way, so it is read together with X77's two tests and
decides nothing alone.

  python kt_x80.py catalog | candidates | read | tables | selftest
"""
import os, sys, re, csv, json, time, collections, urllib.request, urllib.parse
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.environ.get("DECKIE_KT_DATA", ""); D = os.path.join(DATA, "mixes", ""); LABELS = os.path.join(HERE, "x80_labels.tsv")
N = r"([A-G])(#|b|♯|♭|[ -]?[Ss]harp|[ -]?[Ff]lat)?"; MODE = r"([Mm]ajor|[Mm]inor|[Mm]aj|[Mm]in|MAJOR|MINOR|MAJ|MIN)"
K1 = re.compile(r"(?<![A-Za-z#'])" + N + r"[ -]?" + MODE + r"(?![A-Za-z])"); K2 = re.compile(r"(?i:\bkey)(?i:[ -]*signature)?(?i:\s*(?:of|is|was|in|:|=|-))+\s*(?i:the\s+|key\s+|of\s+)*" + N + r"(?:[ -]?" + MODE + r"|(m))?(?![A-Za-z#0-9])")
PC = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)

def get(u, tries=4):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0", "Referer": "http://ccmixter.org/"}), timeout=60).read()
        except Exception: time.sleep(2 + 6 * k)
def page(api, q, off, n):
    time.sleep(1)
    try: return json.loads(get(api + f"f=json&limit={n}&offset={off}&{q}", 1).decode("utf-8", "replace"), strict=False)
    except Exception: return None
def main_catalog():
    """words only, five entries at a time with a pause between; resumes"""
    os.makedirs(D, exist_ok=True); C, dn = D + "catalog.jsonl", D + "pages.json"; P = set(map(tuple, json.load(open(dn)))) if os.path.exists(dn) else set(); api = "http://ccmixter.org/api/query?tags=remix&"
    for nm, q in (("exact", "search=" + urllib.parse.quote('"key of"')), ("minor", "search=minor"), ("major", "search=major"), ("both", "search=" + urllib.parse.quote("key of") + "&search_type=all")):
        tot = int(re.sub(r"\D", "", (get(api + "f=count&" + q) or b"0").decode()) or 0); print(nm, tot, flush=True)
        for off in range(0, tot, 5):
            if (nm, off) in P: continue
            r = page(api, q, off, 5)
            if r is None: r = sum(((page(api, q, k, 1) or []) for k in range(off, min(off + 5, tot))), []); print("one by one", nm, off, len(r), flush=True)      # the site fails a whole page for one bad entry
            with open(C, "a") as fh: fh.writelines(json.dumps(x) + "\n" for x in r)
            P.add((nm, off)); json.dump(sorted(P), open(dn, "w"))
    print("CATALOG DONE", flush=True)

def stated(s):
    """text -> ({home notes named as a key}, {modes}, words around them)"""
    h, m, w = set(), set(), []
    for rx in (K1, K2):
        for x in rx.finditer(s):
            g = x.groups(); before = s[max(0, x.start() - 14):x.start()].lower()
            if rx is K1 and g[0] == "A" and not g[1] and not re.search(r"(\bin|key|of|\(|\[|-|:|/)\s*$", before) and re.match(r"\s*[a-z]", s[x.end():]): continue      # "A minor change"
            acc = (g[1] or "").strip(" -").lower(); h.add((PC[g[0]] + (1 if acc in ("#", "♯", "sharp") else -1 if acc else 0)) % 12); q = (g[2] or (g[3] if len(g) > 3 else "") or "")
            if q: m.add("m" if q == "m" or q.lower().startswith("min") else "M")
            w.append(s[max(0, x.start() - 70):x.end() + 50].replace("\n", " ").replace("\r", " ").replace("\t", " "))
    return h, m, w
def seconds(x):
    out = 0
    for f in x.get("files") or []:
        try: a = [int(v) for v in str((f.get("file_format_info") or {}).get("ps", "0")).split(":")]; out = max(out, sum(v * 60 ** k for k, v in enumerate(reversed(a)))) if str(f.get("file_name", "")).lower().endswith(".mp3") else out
        except Exception: pass
    return out
def entries():
    A = {}
    for l in open(D + "catalog.jsonl"): x = json.loads(l); A[int(x["upload_id"])] = x
    return A
def main_candidates():
    A = entries(); L = []; seen = set()
    for i in sorted(A):
        x = A[i]; name = str(x.get("upload_name") or ""); h, m, w = stated(name + " . " + str(x.get("upload_description_plain") or "")); who = str(x.get("user_name"))
        t = (who, re.sub(r"[^a-z]", "", re.sub(r"\(.*?\)|\b(v|ver|version|mix|remix|edit|instrumental|final|new|remaster\w*)\b\.?\s*\d*", "", name.lower())))
        if len(h) != 1 or seconds(x) < 60 or t in seen: continue
        seen.add(t); L.append((i, h.pop(), m.pop() if len(m) == 1 else "?" if not m else "both", name[:50], " || ".join(dict.fromkeys(w))[:330]))
    with open(D + "candidates.tsv", "w") as fh: fh.writelines("\t".join(map(str, r)) + "\n" for r in L)
    print(len(A), "entries,", len(L), "candidates,", len({A[r[0]]["user_name"] for r in L}), "makers")

def labels():
    """-> [(id, home, 'M'/'m'/'?', maker)], at most ten a maker"""
    A = entries(); n = collections.Counter(); out = []
    for r in sorted(csv.DictReader(open(LABELS), delimiter="\t"), key=lambda r: int(r["upload"])):
        u = A[int(r["upload"])]["user_name"]; n[u] += 1
        if n[u] <= 10: out.append((int(r["upload"]), int(r["home"]), r["mode"], u))
    return out
def _read(i):
    import kt_x79 as X
    p, o = f"{D}audio/{i}.mp3", f"{D}read/{i}.npz"
    if os.path.exists(o) or not os.path.exists(p): return
    r = X._song(p)
    if r is not None: np.savez(o, whole=r[0], chords=r[1])
    os.remove(p)                                                        # this run's own download
def main_read():
    """one mp3 a song, with a pause between; each is read by the shipped file and the chord reader and then deleted"""
    from multiprocessing import Pool
    A = entries(); [os.makedirs(D + d, exist_ok=True) for d in ("audio", "read")]; jobs = []
    with Pool(3) as pool:
        for k, (i, *_) in enumerate(labels(), 1):
            o = f"{D}audio/{i}.mp3"; fs = [f for f in A[i].get("files") or [] if str(f.get("file_name", "")).lower().endswith(".mp3")]
            if os.path.exists(f"{D}read/{i}.npz") or not fs: continue
            if not os.path.exists(o):
                b = get(fs[0]["download_url"].replace(" ", "%20"), 2); time.sleep(1.5)
                if not b or len(b) < 200000: print("not fetched", i, flush=True); continue
                open(o + ".part", "wb").write(b); os.replace(o + ".part", o)
            jobs.append(pool.apply_async(_read, (i,))); print(k, i, flush=True) if k % 20 == 0 else None
        [j.get() for j in jobs]
    print("READ DONE", len(os.listdir(D + "read")), flush=True)

def boot(d, who):
    """mean of d in points, 95 percent interval over makers"""
    u = sorted(set(who)); at = {k: j for j, k in enumerate(u)}; g = np.array([at[w] for w in who]); s = np.bincount(g, d, len(u)); n = np.bincount(g, minlength=len(u)); J = np.random.default_rng(80).integers(0, len(u), (10000, len(u))); b = 100 * s[J].sum(1) / n[J].sum(1); return 100 * np.mean(d), np.percentile(b, 2.5), np.percentile(b, 97.5)
def score(rows, whole, ch, blends, rules):
    """rows (id, home, mode, maker) -> lines"""
    import kt_x79 as X
    h = np.array([r[1] for r in rows]); full = np.array([r[2] in "Mm" for r in rows]); y = h + 12 * np.array([r[2] == "m" for r in rows]); who = np.array([r[3] for r in rows]); hit = lambda a: np.where(full, a == y, a % 12 == h).astype(float); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; P = {"the shipped file": whole, **{k: X.blend(whole, ch, w) for k, w in blends.items()}}; own = hit(whole.argmax(1))
    fifth = lambda a: (a // 12 == y // 12) & np.isin((a - y) % 12, (5, 7)); L = [f"{len(rows)} mixes by {len(set(who))} makers: {full.sum()} with a full key ({pc(y[full] >= 12)} percent minor), {(~full).sum()} with the home note only.", "", "| reading | right on every mix | minus the shipped file | word | full keys | home notes, where only that is stated | a fifth away, full keys |", "|---|---:|---|---|---:|---:|---:|"]
    for k, p in P.items(): a = p.argmax(1); r = boot(hit(a) - own, who); L.append(f"| {k} | {pc(hit(a))} | {'' if p is whole else X.f(r)} | {'' if p is whole else X.word(r)} | {pc(hit(a)[full])} | {pc(hit(a)[~full])} | {pc(fifth(a)[full])} |")
    L += ["", "| on the full keys, what is shown | songs with one key | right | songs with an answer | the answer holds the right key |", "|---|---:|---:|---:|---:|"]
    for nm, k, c in rules: s1, s2, g = X.rule(P[k][full], y[full], *c); s = s1 | s2; L.append(f"| {nm} | {pc(s1)} | {pc(g[s1])} | {pc(s)} | {pc(g[s])} |")
    return L
def main_tables():
    import kt_x77 as G, kt_x79 as X
    R = [r for r in labels() if os.path.exists(f"{D}read/{r[0]}.npz")]; Z = [np.load(f"{D}read/{r[0]}.npz") for r in R]; L = ["# Key trial X80: full mixes by many makers who state the key (written by kt_x80.py tables)", "", "Nothing fitted here. Intervals are over makers.", ""]
    L += score(R, np.array([z["whole"] for z in Z]), np.array([z["chords"] for z in Z]), {"with the chords, X79's blend (the measure)": X.WEIGHTS, "with the chords, X77's blend": tuple(G.bundle()["w/CHORDS"])}, (("the shipped file, one key at 0.71", "the shipped file", (.71, 9)), ("the shipped file, X78's rule", "the shipped file", X.X78), ("with the chords, X79's rule", "with the chords, X79's blend (the measure)", X.CUTS)))
    open(os.path.join(HERE, "x80_mixes_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))
def selftest():
    for s, h, m in (("in the key of A minor", {9}, {"m"}), ("A minor change to the mix", set(), set()), ("Key: F#m, 120 bpm", {6}, {"m"}), ("Eb major groove", {3}, {"M"}), ("key of G", {7}, set()), ("the key is Bb", {10}, set()), ("Dub C# min mix", {1}, {"m"}), ("a major influence", set(), set()), ("key of Everything", set(), set()), ("in A minor with drums", {9}, {"m"}), ("Key of D flat Major", {1}, {"M"})):
        a, b, _ = stated(s); assert (a, b) == (h, m), (s, a, b)
    d = np.array([1., 0, 0, 1]); r = boot(d, ["a", "a", "b", "b"]); assert r[0] == 50 and r[1] == r[2] == 50
    p = np.random.default_rng(0).dirichlet(np.ones(24) * .1, 40); a = p.argmax(1); rows = [(i, int(k % 12), "Mm"[k // 12] if i % 3 else "?", f"u{i % 7}") for i, k in enumerate(a)]; L = score(rows, p, np.log(p + 1e-6), {"b": (1, 0, 0)}, (("r", "b", (.71, .715)),)); assert "| b | 100.0 | +0.0" in "\n".join(L), L; print("selftest passed")
if __name__ == "__main__":
    {"catalog": main_catalog, "candidates": main_candidates, "read": main_read, "tables": main_tables, "selftest": selftest}[(sys.argv[1:] or ["selftest"])[0]]()
