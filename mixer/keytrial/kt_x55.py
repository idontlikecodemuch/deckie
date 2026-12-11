#!/usr/bin/env python3
"""Key trial X55: open-licensed club music, labelled by the key model itself. Evaluation only: no audio, track
lists, spectrograms or trained numbers are committed, and whether any model of this recipe ships is the owner's
decision. Plan written before any training of this trial.

WHY. X54 let the key model hear 1,058 Beatport clips with no label but its own and scored it on club clips it
had never heard: not shown on the measure fixed there (+1.2 points, -0.4 to +2.8), a lead by the first labels
(+2.2, +0.7 to +3.8), about one point of it home note. Those clips can never be in a model that ships. This
trial asks whether club music a shipped model MAY hear does the same or more.

THE MUSIC. The Internet Archive's mirror of Jamendo (collection jamendo-albums): items whose album licence is
CC BY and that carry a club tag (TAGS below), 2,510 items on Dec 11, 2026. A track is kept only if its own line
in the item's License.txt is plain CC BY (no NC, SA or ND; Jamendo has no CC0) and it lasts a minute or more. At
most CAP tracks of one creator, drawn by a seeded shuffle, so that no one artist sets the pool. Of each track
about two minutes from the middle are fetched (a byte range of the mp3), turned into the trials' spectrogram,
and the audio deleted; the clips the model is scored on are two-minute previews. No label of any kind is read:
the tags only choose the items.

THE TEST. X54's recipe with this pool in place of MTG's clips. The control's four key models (EC, shipped lean
and temperature) label the open clips; those where EC shows a key (0.5 and above) become the third pool with
EC's probabilities as the target. X34's round-1 recipe otherwise: 10 human-labelled, 6 open club clips, 16
teacher-labelled in each batch of 32. Four seeds, read together (EO), with their own lean.

THE MEASURE, fixed here. Both club sets are unheard now, so X53's measure B whole: the experts' sheets as
written, 1,985 clips (GiantSteps Key's 499 revised and all 1,486 of MTG's sheet), any listed key right, a no-key
clip right only when nothing is shown. Both readers carry X53's club lean on the clips Deckie's style tagger
sorts as club (L2), since that lean is the standing candidate and X54's gain overlapped it. Of the keys shown,
percent right, EO at as many keys as EC shows; EO minus EC, 95 percent interval of X45's paired bootstrap of
the ratio over clips (10,000 draws). HELPS if the interval is above zero, HARMS if below, NOT SHOWN otherwise.
Also reported, deciding nothing: the same without the lean; measure A (first labels, 1,874 clips) both ways;
every clip with a key or a home note; the home note by the first labels; each set apart; against Apple on the
same clips with Deckie showing its surest 80 percent of measure B's clips; and, as a guard against harm away
from club music, exact keys on GTZAN and on F (electronic and the rest).

WHAT FOLLOWS. HELPS: a recipe a shipped model may use gains on club music; the owner decides whether to build
and ship it (a CC BY pool needs its artists credited), and more such music (the Archive's netlabels) is the next
dose. NOT SHOWN: open club music in this number does not do it; X54's lead was the Beatport clips themselves or
chance. HARMS: stop.

  python kt_x55.py list                 -> $DECKIE_KT_DATA/openclub/items.json       (the Archive's search)
  python kt_x55.py meta                 -> $DECKIE_KT_DATA/openclub/tracks.jsonl     (files and per-track licences)
  python kt_x55.py feats [--jobs 3]     -> $DECKIE_KT_CACHE/feat_oc/<track id>.npz
  python kt_x55.py label [--jobs 4]     -> $DECKIE_KT_CACHE/x55_pool.npz             (EC's answers on the open clips)
  python kt_x55.py train <400|1|2|3> [--threads 1]  -> $DECKIE_KT_CACHE/x55_<seed>.pt, .json
  python kt_x55.py read [--jobs 4]      -> $DECKIE_KT_CACHE/x55_read.npz
  python kt_x55.py tables               -> x55_open_club_results.md
"""
import os, sys, json, re, time
import numpy as np
import kt, kt_x34 as X

CACHE = X.CACHE; PER_BATCH = 6; CAP = 20; CAP_SEED = 20261211; SECS = 120.0; MIN_SECS = 60.0
TAGS = ["techno", "house", "trance", "dubstep", "drumnbass", "dnb", "breakbeat", "jungle", "minimal", "psytrance",
        "hardstyle", "deephouse", "techhouse", "edm", "club", "electrohouse", "progressivehouse", "hardtechno", "acid"]
def oc(*p): import kt_x53 as X53; return os.path.join(X53.DATA, "openclub", *p)
def pt(seed): return os.path.join(CACHE, f"x55_{seed}")
FEAT = os.path.join(CACHE, "feat_oc")

# ------------------------------------------------------------------------------------------- the music
def _get(u, rng=None, tries=8):
    import urllib.request, urllib.error
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "research-fetch/1.0", **({"Range": rng} if rng else {})}), timeout=120).read()
        except urllib.error.HTTPError as e: err = e; time.sleep(min(120, float(e.headers.get("Retry-After") or 0) or 10 * (k + 1)))
        except Exception as e: err = e; time.sleep(5 * (k + 1))
    raise err

def main_list():
    import urllib.parse
    q = "collection:jamendo-albums AND licenseurl:*creativecommons.org\\/licenses\\/by\\/* AND subject:(" + " OR ".join(TAGS) + ")"; out, cur = [], None
    while True:
        p = {"q": q, "fields": "identifier,licenseurl,subject", "count": "1000", **({"cursor": cur} if cur else {})}
        d = json.loads(_get("https://archive.org/services/search/v1/scrape?" + urllib.parse.urlencode(p))); out += d["items"]; cur = d.get("cursor")
        if not cur: break
    os.makedirs(oc(), exist_ok=True); json.dump(out, open(oc("items.json"), "w")); print(len(out), "items")

def _meta(it):
    i = it["identifier"]
    try:
        d = json.loads(_get("https://archive.org/metadata/" + i)); lic = {}
        for ln in _get(f"https://archive.org/download/{i}/License.txt").decode("utf-8", "replace").splitlines():
            m = re.match(r"^\s*(\d+)\s*\|\s*(\S+)", ln)
            if m: lic[int(m.group(1))] = m.group(2)
        rows = []
        for f in d["files"]:
            m = re.match(r"^(\d+)-(\d+)-", f["name"])
            if f.get("format") == "VBR MP3" and m:
                rows.append({"item": i, "n": int(m.group(1)), "jid": m.group(2), "name": f["name"], "size": int(f.get("size") or 0), "length": float(f.get("length") or 0),
                             "licence": lic.get(int(m.group(1)), ""), "creator": d["metadata"].get("creator", ""), "subject": it.get("subject", []), "source": d["metadata"].get("source", "")})
        return {"item": i, "tracks": rows}
    except Exception as e: print("FAIL", i, e, flush=True); return None

def main_meta():
    from concurrent.futures import ThreadPoolExecutor
    dst = oc("tracks.jsonl"); done = {json.loads(l)["item"] for l in open(dst)} if os.path.exists(dst) else set()
    todo = [i for i in json.load(open(oc("items.json"))) if i["identifier"] not in done]; print(len(done), "done,", len(todo), "to do", flush=True)
    with ThreadPoolExecutor(3) as ex, open(dst, "a") as f:
        for r in ex.map(_meta, todo):
            if r: f.write(json.dumps(r) + "\n"); f.flush()

def plain_by(u): return u.rstrip("/").split("/licenses/")[-1].split("/")[0] == "by" and "creativecommons.org/licenses/" in u

def kept():
    """the tracks of the pool: plain CC BY by their own line of License.txt, a minute or more, one of each track id,
    at most CAP of a creator by a seeded shuffle. Returns (rows, counts)."""
    rows = [t for l in open(oc("tracks.jsonl")) for t in json.loads(l)["tracks"]]; seen, uniq = set(), []
    for r in sorted(rows, key=lambda r: (int(r["jid"]), r["item"])):
        if r["jid"] not in seen: seen.add(r["jid"]); uniq.append(r)
    by = [r for r in uniq if plain_by(r["licence"])]; long = [r for r in by if r["length"] >= MIN_SECS and r["size"] > 0]
    rng = np.random.default_rng(CAP_SEED); n, out = {}, []
    for j in rng.permutation(len(long)):
        r = long[int(j)]; c = r["creator"].strip().lower()
        if n.get(c, 0) < CAP: n[c] = n.get(c, 0) + 1; out.append(r)
    out.sort(key=lambda r: int(r["jid"]))
    return out, {"listed": len(uniq), "plain_by": len(by), "long": len(long), "kept": len(out), "creators": len(n)}

def _feat(r):
    import urllib.parse, key_parity as KP, kt_extract as KE
    o = os.path.join(FEAT, r["jid"] + ".npz")
    if os.path.exists(o): return r["jid"], None
    f = oc("tmp", r["jid"] + ".mp3"); u = f"https://archive.org/download/{r['item']}/{urllib.parse.quote(r['name'])}"
    n = r["size"]; want = int(n * min(1.0, SECS * 1.06 / r["length"])); a = max(0, (n - want) // 2); err = None
    for k in range(3):
        try:
            open(f, "wb").write(_get(u, f"bytes={a}-{a + want - 1}" if want < n else None)); y = KP.load44(f)[0][: int(SECS * 44100)]
            if len(y) < 50 * 44100: raise ValueError(f"short {len(y) / 44100:.1f} s")
            np.savez_compressed(o + ".part.npz", L=KE.logspec(y).astype(np.float16)); os.replace(o + ".part.npz", o); err = None; break
        except Exception as e: err = repr(e)[:160]
        finally:
            if os.path.exists(f): os.remove(f)
    return r["jid"], err

def main_feats(jobs):
    from multiprocessing import Pool
    os.makedirs(FEAT, exist_ok=True); os.makedirs(oc("tmp"), exist_ok=True); rows, cnt = kept(); print(cnt, flush=True); bad = 0; t0 = time.time()
    with Pool(jobs) as p:
        for k, (j, e) in enumerate(p.imap_unordered(_feat, rows)):
            if e: bad += 1; print("FAIL", j, e, flush=True)
            if k % 200 == 0: print(k, "done,", bad, "failed,", int(time.time() - t0), "s", flush=True)
    print("finished:", len(rows), "tracks,", bad, "failed", flush=True)

def have(): return [r["jid"] for r in kept()[0] if os.path.exists(os.path.join(FEAT, r["jid"] + ".npz"))]

# ------------------------------------------------------------------------------------------- EC's labels
def _label(seed):
    import torch, kt_cnn as C, kt_x4 as X4
    torch.set_num_threads(1); m = C.Net(); m.load_state_dict(torch.load(X.pt(1, seed) + ".pt")); m.eval(); flat = X4.folded(m)
    return seed, np.array([X.lsm(X4.shipped_scores(C.crop(np.load(os.path.join(FEAT, i + ".npz"))["L"].astype(np.float32)), flat)) for i in have()])

def main_label(jobs):
    from multiprocessing import Pool
    import kt_x4 as X4
    with Pool(min(jobs, 4)) as p: S = dict(p.imap_unordered(_label, list(X.ORDER)))
    R = np.load(os.path.join(CACHE, "x34_read.npz")); sh = X.share(); va, yv = X.validation()
    def lean(a): b = X.lsm(a).copy(); b[:, 12:] += X.lean_of(1); return b
    T = X4.temperature(lean(np.mean([R[f"r1_{s}/va"] for s in X.ORDER], axis=0)), yv, X4.lean_weights(yv, sh))
    p = np.exp(X.lsm(lean(np.mean([S[s] for s in X.ORDER], axis=0)) / T)).astype(np.float32); ids = np.array(have())
    np.savez_compressed(os.path.join(CACHE, "x55_pool.npz"), ids=ids, p=p)
    s = p.max(1) >= 0.5; print(f"{len(ids)} open clips; EC shows a key on {s.sum()} ({100 * s.mean():.1f} %); of those {100 * (p[s].argmax(1) >= 12).mean():.1f} % minor")

def club_pool():
    Z = np.load(os.path.join(CACHE, "x55_pool.npz")); rows = []
    for i, q in zip(Z["ids"], Z["p"]):
        if q.max() >= 0.5: rows.append({"id": str(i), "L": np.load(os.path.join(FEAT, str(i) + ".npz"))["L"], "target": q.astype(np.float32)})
    return rows, len(Z["ids"])

def main_train(seed, threads):
    import kt_cnn as C, kt_ship as KS, kt_x4 as X4, kt_x37 as X37
    tr_real = [r for r in KS.with_L(KS.load_real()) if r["group"] % 5 != 0]; H = len(tr_real); teach, why = X.teacher_rows(1)
    for r in teach: r["L"] = np.load(r["path"])["L"]
    club, total = club_pool(); h = int(round(C.BATCH * H / (H + X4.PSEUDO_CAP))); m = PER_BATCH; t = C.BATCH - h - m
    minor = lambda rows: float(np.mean([r["target"][12:].sum() for r in rows])); tm = (h * minor(tr_real) + m * minor(club) + t * minor(teach)) / C.BATCH
    print(f"[open seed {seed}] a batch: {h} human-labelled of {H}, {m} of {len(club)} open club clips EC shows a key on (of {total}; {100 * minor(club):.1f} % minor), {t} teacher-labelled of {len(teach)}; training mix {100 * tm:.1f} % minor", flush=True)
    X37.train("open", seed, threads, [tr_real, club, teach], [h, m, t], pt(seed), {"human_per_batch": h, "club_per_batch": m, "club": len(club), "club_of": total, "train_minor": tm})

# ------------------------------------------------------------------------------------------- reading and scoring
def _read(seed):
    import torch, kt_cnn as C, kt_x4 as X4, kt_x35 as X35, kt_x53 as X53
    torch.set_num_threads(1); m = C.Net(); m.load_state_dict(torch.load(pt(seed) + ".pt")); m.eval(); flat = X4.folded(m)
    one = lambda L: X.lsm(X4.shipped_scores(C.crop(L.astype(np.float32)), flat)); ld = lambda d, i: np.load(os.path.join(CACHE, d, i + ".npz"))["L"]
    out = {"va": np.array([one(r["L"]) for r in X.validation()[0]]), "F": np.array([one(np.load(X35.feat(s["id"]))["L"]) for s in X35.have()]),
           "mtgx": np.array([one(ld("feat", i)) for i in X53.extra_ids()])}
    for name in ("gs", "mtg", "gtzan"): out[name] = np.array([one(ld("x7_gtzan" if name == "gtzan" else "feat", str(i))) for i in X.outside(name)[0]])
    return seed, out

def main_read(jobs):
    from multiprocessing import Pool
    res = {}
    with Pool(min(jobs, 4)) as p:
        for seed, out in p.imap_unordered(_read, list(X.ORDER)):
            print("O", seed, "read", flush=True)
            for k, v in out.items(): res[f"O{seed}/{k}"] = v
    np.savez_compressed(os.path.join(CACHE, "x55_read.npz"), **res)

def main_tables():
    import csv, kt_x4 as X4, kt_x35 as X35, kt_x45 as X45, kt_x52 as X52, kt_x53 as X53
    R = np.load(os.path.join(CACHE, "x55_read.npz")); R34 = np.load(os.path.join(CACHE, "x34_read.npz")); R37 = np.load(os.path.join(CACHE, "x37_read.npz")); RX = np.load(os.path.join(CACHE, "x53_read.npz"))
    sh = X.share(); va, yv = X.validation(); wts = X4.lean_weights(yv, sh); info = {s: json.load(open(pt(s) + ".json")) for s in X.ORDER}; ci = {s: json.load(open(X.pt(1, s) + ".json")) for s in X.ORDER}
    tm = info[X.ORDER[0]]["train_minor"]; leans = {"EC": X.lean_of(1), "EO": float(np.log(sh / (1 - sh)) - np.log(tm / (1 - tm)))}
    def raw(q, k, s):
        if q == "EO": return R[f"O{s}/{k}"]
        return RX[f"EC{s}"] if k == "mtgx" else R37[f"C{s}/F"] if k == "F" else R34[f"r1_{s}/{k}"]
    def sc(q, k): a = X.lsm(np.mean([raw(q, k, s) for s in X.ORDER], axis=0)).copy(); a[:, 12:] += leans[q]; return a
    T = {q: X4.temperature(sc(q, "va"), yv, wts) for q in leans}; extra = np.zeros(24); extra[12:] = float(np.log(X53.CLUB_SHARE / (1 - X53.CLUB_SHARE)) - np.log(sh / (1 - sh)))
    gp, bp = X53.sheets(); ex = X53.extra_ids(); ig, yg, ag = X.outside("gs"); im, ym, am = X.outside("mtg"); ig, im = list(map(str, ig)), list(map(str, im))
    sort = {r["id"]: r["kind"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x25_clips.tsv")), delimiter="\t")}; meta = []
    for j, i in enumerate(ig): al, cf, rev = gp.get(i, ([], "", False)); meta.append(("gs", int(yg[j]), al, int(ag[j]), sort.get(i) == "club", True, i in gp and rev))
    for j, i in enumerate(im): al, cf, _ = bp[i]; meta.append(("mtg", int(ym[j]), al, int(am[j]), sort.get(i) == "club", True, True))
    for i in ex: al, cf, _ = bp[i]; meta.append(("mtg", -1, al, -1, False, False, True))
    n = len(meta); isg = np.array([m[0] == "gs" for m in meta]); y1 = np.array([m[1] for m in meta]); alts = [m[2] for m in meta]; apple = np.array([m[3] for m in meta]); club = np.array([m[4] for m in meta])
    inA = np.array([m[5] for m in meta]); inB = np.array([m[6] for m in meta]); nokey = np.array([X52.kind(al) == "no key" for al in alts]); hasap = apple >= 0
    okap = np.array([X52.right(int(a), al) for a, al in zip(apple, alts)]); pc = lambda v: f"{100 * np.mean(v):.1f}" if len(v) else ""; lines = []; say = lines.append
    P0 = {q: np.concatenate([sc(q, "gs"), sc(q, "mtg"), sc(q, "mtgx")]) for q in leans}; i0 = info[X.ORDER[0]]; cnt = kept()[1]
    say("# Key trial X55: results (written by kt_x55.py tables)\n")
    say(f"The pool: {cnt['listed']} tracks listed, {cnt['plain_by']} plain CC BY by their own licence line, {cnt['long']} of a minute or more, {cnt['kept']} kept at no more than {CAP} of a creator "
        f"({cnt['creators']} creators); {i0['club_of']} fetched and read; EC shows a key on {i0['club']}, the pool. EC the control's four together; EO this trial's four. "
        f"Leans on minor: EC {leans['EC']:.4f}, EO {leans['EO']:.4f}; the club lean adds {extra[12]:.3f} on clips sorted club.\n")
    say("| seed | control: validation exact, stopped at pass | EO: validation exact, stopped at pass |\n|---|---|---|")
    for s in X.ORDER: say(f"| {s} | {100 * ci[s]['validation_exact']:.1f}, {ci[s]['stopped_at_pass']} | {100 * info[s]['validation_exact']:.1f}, {info[s]['stopped_at_pass']} |")
    verdict = None
    say("\n## The club sets (neither heard by either reader)\n")
    say("| clips | measure | reader | n | EC | EO | EO minus EC | interval |\n|---|---|---|---:|---:|---:|---:|---|")
    for lname, add in (("club lean on clips sorted club", np.where(club[:, None], extra[None, :], 0.0)), ("as read", np.zeros((n, 24)))):
        pr = {q: np.exp(X.lsm((P0[q] + add) / T[q])) for q in leans}; a = {q: pr[q].argmax(1) for q in leans}; top = {q: pr[q].max(1) for q in leans}
        okB = {q: np.array([X52.right(int(k), al) for k, al in zip(a[q], alts)]) for q in leans}; okA = {q: a[q] == y1 for q in leans}
        for sname, part in (("both sets", np.ones(n, bool)), ("GiantSteps Key", isg), ("MTG", ~isg)):
            for mname, mask, ok in (("B, the experts' sheets", inB & part, okB), ("A, first labels", inA & part, okA)):
                c = (top["EC"] >= 0.5) & mask; idx = np.where(mask)[0]; s = np.zeros(n, bool); s[idx[np.argsort(-top["EO"][idx], kind="stable")[:int(c.sum())]]] = True
                r = X45.boot_ratio((ok["EO"] & s)[mask].astype(float), s[mask].astype(float), (ok["EC"] & c)[mask].astype(float), c[mask].astype(float))
                say(f"| {sname} | {mname}: of the keys shown, as many as EC shows ({pc(c[mask])} percent) | {lname} | {int(c.sum())} | {pc(ok['EC'][c])} | {pc(ok['EO'][s])} | {r[0]:+.1f} | {r[1]:+.1f} to {r[2]:+.1f} |")
                if lname.startswith("club") and sname == "both sets" and mname.startswith("B"): verdict = r
                e = mask & ~nokey if mname.startswith("B") else mask; d = X.boot(ok["EO"][e], ok["EC"][e])
                say(f"| {sname} | {mname}: every clip{' with a key or a home note' if mname.startswith('B') else ''} | {lname} | {int(e.sum())} | {pc(ok['EC'][e])} | {pc(ok['EO'][e])} | {d[0]:+.1f} | {d[1]:+.1f} to {d[2]:+.1f} |")
            e = inA & part; hm = lambda q: a[q] % 12 == y1 % 12; d = X.boot(hm("EO")[e], hm("EC")[e])
            say(f"| {sname} | A, first labels: home note | {lname} | {int(e.sum())} | {pc(hm('EC')[e])} | {pc(hm('EO')[e])} | {d[0]:+.1f} | {d[1]:+.1f} to {d[2]:+.1f} |")
        if lname.startswith("club"):
            ap_rows = []
            for q in leans:
                idx = np.where(inB)[0]; s = np.zeros(n, bool); s[idx[np.argsort(-top[q][idx], kind="stable")[:int(round(0.8 * inB.sum()))]]] = True; e = s & hasap; d = X.boot(okB[q][e], okap[e])
                ap_rows.append(f"| {q}, club lean on clips sorted club | {int(e.sum())} | {pc(okB[q][e])} | {pc(okap[e])} | {d[0]:+.1f} | {d[1]:+.1f} to {d[2]:+.1f} |")
    say("\n## Against Apple: Deckie shows its surest 80 percent of measure B's clips; the shown clips where Apple's key is on hand\n")
    say("| reader | n | Deckie right | Apple right | Deckie minus Apple | interval |\n|---|---:|---:|---:|---:|---|"); lines.extend(ap_rows)
    say("\n## Away from club music: exact keys, each reader as read\n")
    say("| set | n | EC | EO | EO minus EC | interval |\n|---|---:|---:|---:|---:|---|")
    F = X35.have(); yF = np.array([s["y"] for s in F]); el = np.array([s["style"] == "Electronic" for s in F]); ygt = np.asarray(X.outside("gtzan")[1])
    for name, k, y, m in (("GTZAN", "gtzan", ygt, np.ones(len(ygt), bool)), ("F, electronic", "F", yF, el), ("F, the rest", "F", yF, ~el)):
        g = {q: sc(q, k).argmax(1) == y for q in leans}; d = X.boot(g["EO"][m], g["EC"][m]); say(f"| {name} | {int(m.sum())} | {pc(g['EC'][m])} | {pc(g['EO'][m])} | {d[0]:+.1f} | {d[1]:+.1f} to {d[2]:+.1f} |")
    v = "HELPS" if verdict[1] > 0 else "HARMS" if verdict[2] < 0 else "NOT SHOWN"
    say(f"\n**Verdict by the plan: {v}** (measure B, both sets, club lean on clips sorted club, of the keys shown, EO minus EC {verdict[0]:+.1f}, interval {verdict[1]:+.1f} to {verdict[2]:+.1f}).")
    open(os.path.join(kt.HERE, "x55_open_club_results.md"), "w").write("\n".join(lines) + "\n"); print("\n".join(lines))

if __name__ == "__main__":
    a = sys.argv
    def n(flag, d): return int(a[a.index(flag) + 1]) if flag in a else d
    if a[1:2] == ["list"]: main_list()
    elif a[1:2] == ["meta"]: main_meta()
    elif a[1:2] == ["feats"]: main_feats(n("--jobs", 3))
    elif a[1:2] == ["label"]: main_label(n("--jobs", 4))
    elif a[1:2] == ["train"] and a[2:3] and a[2] in X.ORDER: main_train(a[2], n("--threads", 1))
    elif a[1:2] == ["read"]: main_read(n("--jobs", 4))
    elif a[1:2] == ["tables"]: main_tables()
    else: sys.exit(__doc__)
