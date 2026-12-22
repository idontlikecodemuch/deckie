#!/usr/bin/env python3
"""Key trial X78: ask the singer. Can the voice, taken out of the mix, settle which of two keys a fifth apart is home?
And idea 4 beside it: two neighboring keys shown when one is unsure. Evaluation only; nothing that ships changes here.
Plan written and committed before any of the full songs below is scored; the clues were shaped on GTZAN only.

WHY. docs/research/finding-home.md. Analysts say voice and band can have different homes ("divorce"); chant scholars
tell the note a tune works on from the note it rests on, usually a fifth apart; musicians hum until a note feels
finished. Every clue tried here so far came from the full mix (X22, X47 and X49 read bass only or left it out).

THE VOICE. Spleeter's two-part model (sherpa-onnx's copy of Deezer's file) splits each song into voice and band; CREPE
tiny follows the voice's pitch 25 times a second where it sounds. Their license terms are unsettled for shipping, so
this can judge the idea and nothing in it can ship as it is.

THE CLUES, per song, each as upper key against lower key.
  VOICE   the shipped file reading the voice alone          BAND   the same file reading the band alone (the control)
  WORK    seconds the tune spends on each home note         REST   the note held before a breath of 0.3 s or more
  START   the note each line starts on
A song counts as SUNG with six seconds of clear tune and three breaths in GTZAN's 30 s clips; a full song with thirty
seconds and ten breaths.

THE SONGS. F's closest calls: the stated key is the shipped file's pick or its likelier fifth, and the two are within
1.5 in log-probability (829 of 4,659; 258 of the 399 fifth mistakes). Other songs cannot be put right by this choice.
The stated key picks the songs, so these numbers speak of the fifth question, never of all songs.

THE MEASURE, fixed here. On the SUNG songs: a logistic fit in ten folds (seed 3) of the shipped file's own lead, and
the same with the singer's clues beside it (VOICE, WORK and REST together); the second minus the first in songs right,
95 percent interval by bootstrap over songs (10,000 draws): HELPS above 0, HARMS below 0, else NOT SHOWN. Beside it: the average log-likelihood
gained with its interval (a finer ruler), each clue alone, and BAND in the singer's place. "The singer knows
something the mix hides" needs the singer to HELP and to gain more log-likelihood than BAND does.

SEEN BEFORE THIS PLAN WAS COMMITTED: 793 GTZAN clips, 408 sung, 318 of them a fifth question the shipped file already
has right on 88.7. The singer's clues beside it +0.6 (+0.0 to +1.6), log-likelihood no better; REST alone 63 percent,
WORK 60, VOICE 74, BAND 89. So a small gain or none is expected; the close calls are where it could show. Known in
advance: about 829 songs, fewer once only the sung ones count, can show a gain of four points or more, not one of one.
Idea 4's table (`pairs`) was looked at on all of F before this was committed: it is a look, not a verdict.

  python kt_x78.py read SRC DST        voice, band and tune of every recording in a folder -> small .npz files
  python kt_x78.py facts DST OUT       the clues of every song read
  python kt_x78.py dev OUT             the GTZAN look the clues were shaped on
  python kt_x78.py tables OUT          the verdict -> x78_singer_results.md
  python kt_x78.py pairs               idea 4 on F, from readings already held
  python kt_x78.py own                 idea 4 on the owner's Mac -> x78_own_library_results.md (totals only, no audio read)

IDEA 4 ON THE LIBRARY, fixed Dec 22 before any library song was looked at this way. X30's strict full-key songs, from the
sheets X30 left on the Mac. Shown: one key where the shipped file gives it 0.71 (X70); else the pick and its likeliest
neighbor (fifth or relative) where the two together reach 0.715, the cut F's half chose for 80; else nothing. It is a
WIN if the answers hold the right key on at least 80 percent of the songs answered and at least ten points more songs
get an answer than with one key alone. The intervals say how sure that is; the cuts are not changed after looking.
"""
import os, sys, glob, types, warnings
import numpy as np
warnings.filterwarnings("ignore"); sys.modules.setdefault("torchaudio", types.ModuleType("torchaudio"))   # torchcrepe imports it and does not use it here
HERE = os.path.dirname(os.path.abspath(__file__)); DATA = os.environ.get("DECKIE_KT_DATA", ""); CACHE = os.environ.get("DECKIE_KT_CACHE", "")
MD = os.path.join(DATA, "spleeter", "sherpa-onnx-spleeter-2stems", ""); N, H, B, T = 4096, 1024, 1024, 512; W = np.hanning(N + 1)[:-1].astype(np.float32); _S = {}
CLEAR, BREATH, FPS, LEAD, SUNG_FULL = 0.6, 0.3, 25, 1.5, (30, 10)
SETS = (("SINGER (the measure)", ("VOICE", "WORK", "REST")), ("VOICE", ("VOICE",)), ("WORK", ("WORK",)), ("REST", ("REST",)), ("START", ("START",)), ("BAND (the control)", ("BAND",)), ("SINGER and BAND", ("VOICE", "WORK", "REST", "BAND")))

def sess(k):
    import onnxruntime as ort
    if k not in _S: o=ort.SessionOptions(); o.intra_op_num_threads=1; o.inter_op_num_threads=1; _S[k]=ort.InferenceSession(MD+k+'.onnx',o,providers=['CPUExecutionProvider'])
    return _S[k]
def split(y):
    """y (samples, 2) -> voice, backing, both mono (sum of the two sides), by Spleeter's ratio mask"""
    L=len(y); y=np.pad(y,((N,N+H),(0,0))); n=1+(len(y)-N)//H; X=np.stack([np.fft.rfft(np.lib.stride_tricks.sliding_window_view(y[:,c],N)[::H][:n]*W,axis=1).astype(np.complex64) for c in (0,1)])
    m=np.abs(X[:,:,:B]).astype(np.float32); k=-(-n//T); m=np.pad(m,((0,0),(0,k*T-n),(0,0))).reshape(2,k,T,B); V=np.empty_like(m); A=np.empty_like(m)
    for i in range(0,k,4): V[:,i:i+4]=sess('vocals').run(None,{'x':m[:,i:i+4]})[0]; A[:,i:i+4]=sess('accompaniment').run(None,{'x':m[:,i:i+4]})[0]
    r=(V**2+5e-11)/(V**2+A**2+1e-10); r=r.reshape(2,k*T,B)[:,:n]; full=np.zeros(X.shape,np.float32); full[:,:,:B]=r; mono=(X*full).mean(0); fr=np.fft.irfft(mono,N,axis=1).astype(np.float32)*W
    v=np.zeros(len(y),np.float32); w=np.zeros(len(y),np.float32)
    for i in range(n): v[i*H:i*H+N]+=fr[i]; w[i*H:i*H+N]+=W*W
    v=(v/np.maximum(w,1e-3))[N:N+L]; return v,y[N:N+L].mean(1)-v
def tune(v):
    """voice -> 25 frames a second: pitch in semitones above A 55 Hz (0 where silent), how clear it is, loudness"""
    import torch,torchcrepe,soxr; torch.set_num_threads(1); x=soxr.resample(v,44100,16000).astype(np.float32); n=len(x)//640; F=np.lib.stride_tricks.sliding_window_view(np.pad(x,512),1024)[::640][:n]; e=np.sqrt((F**2).mean(1)); f=np.zeros(n,np.float16); c=np.zeros(n,np.float16)
    on=np.where(e>0.08*np.percentile(e,95)+1e-5)[0]; G=F[on]-F[on].mean(1,keepdims=True); G=G/np.maximum(G.std(1,keepdims=True),1e-8)
    for k in range(0,len(on),512):
        with torch.no_grad(): P=torchcrepe.infer(torch.from_numpy(G[k:k+512].copy()),'tiny').numpy()
        P[:,:35]=0; P[:,270:]=0; b=P.argmax(1); J=np.clip(b[:,None]+np.arange(-4,5),0,359); w=np.take_along_axis(P,J,1); q=(w*J).sum(1)/np.maximum(w.sum(1),1e-9); hz=10*2**((20*q+1997.3794)/1200); f[on[k:k+512]]=12*np.log2(hz/55); c[on[k:k+512]]=P.max(1)
    return f,c,e.astype(np.float32)
def read(path):
    import soundfile as sf,soxr
    y,sr=sf.read(path,dtype='float32',always_2d=True); y=y[:,:2] if y.shape[1]>1 else np.repeat(y,2,1)
    if sr!=44100: y=soxr.resample(y,sr,44100).astype(np.float32)
    v,a=split(y); f,c,e=tune(v); return dict(V=__import__("kt_extract").logspec(v).astype(np.float16),A=__import__("kt_extract").logspec(a.astype(np.float32)).astype(np.float16),f=f,c=c,e=e,share=np.float32((v**2).sum()/((v**2).sum()+(a**2).sum()+1e-9)))

# the rest of kt_x78.py, appended by build78.py after the voice code
def notes(f, c, lim=CLEAR):
    """clear stretches of steady pitch, in the song's own tuning: (start, end, semitones above A)"""
    ok = c > lim; f = f.astype(np.float32); out = []
    if ok.sum() < 10: return out
    g = f - np.angle(np.exp(2j * np.pi * f[ok]).mean()) / (2 * np.pi); i = 0
    while i < len(f):
        if not ok[i]: i += 1; continue
        j = i + 1; m = g[i]
        while j < len(f) and ok[j] and abs(g[j] - m) < .7: j += 1; m = np.median(g[max(i, j - 7):j])
        if j - i >= 3: out.append((i, j, int(round(float(np.median(g[i:j]))))))
        i = j
    return out

def tune_facts(f, c):
    """WORK, REST, START as twelve numbers each; breaths; seconds of clear tune."""
    N = notes(f, c); W, R, S = np.zeros((3, 12)); breaths = 0
    for k, (i, j, m) in enumerate(N):
        p = (m + 9) % 12; d = (j - i) / FPS; W[p] += d
        if k + 1 == len(N) or (N[k + 1][0] - j) / FPS >= BREATH: R[p] += np.sqrt(d); breaths += 1
        if k == 0 or (i - N[k - 1][1]) / FPS >= BREATH: S[p] += np.sqrt(d)
    return np.stack([W, R, S]), breaths, W.sum()

_F = None
def facts(path):
    """the shipped file's 24 log-probabilities for the voice, the band and the two together, and the tune's facts"""
    global _F
    import torch, kt_x10 as X10, kt_cnn as C, kt_x74 as A
    torch.set_num_threads(1)
    if _F is None: _F = X10.published()
    flat, lean, T = _F; z = np.load(path); fin = lambda s: A.lsm((A.lsm(s) + np.r_[np.zeros(12), np.full(12, lean)]) / T)
    V, B = z["V"].astype(np.float32), z["A"].astype(np.float32); P = np.stack([fin(A.net(C.crop(L)[None], flat)[0])[0] for L in (V, B, np.log1p(np.expm1(V) + np.expm1(B)))])
    t, breaths, sec = tune_facts(z["f"], z["c"]); return P, t, breaths, sec, len(z["f"]) / FPS

def main_facts(src, out, jobs=4):
    from multiprocessing import Pool
    ps = sorted(p for p in glob.glob(os.path.join(src, "*.npz")) if ".tmp" not in p)
    with Pool(jobs) as pool: r = pool.map(facts, ps, chunksize=8)
    np.savez(out, ids=[os.path.basename(p)[:-4] for p in ps], **{k: np.array([x[i] for x in r]) for i, k in enumerate(("P", "N", "breaths", "sec", "dur"))}); print(len(ps), "read")

def neighbors(p):
    """the pick, its likelier fifth, and the pair as (lower, upper): the upper one's home is a fifth above"""
    n = np.arange(len(p)); a = p.argmax(1); up = (a % 12 + 7) % 12 + a // 12 * 12; dn = (a % 12 + 5) % 12 + a // 12 * 12
    b = np.where(p[n, up] >= p[n, dn], up, dn); lo = np.where(b == up, a, b); return a, b, lo, (lo % 12 + 7) % 12 + lo // 12 * 12

def clues(Z, lo, hi):
    n = np.arange(len(lo)); out = {"VOICE": Z["P"][n, 0, hi] - Z["P"][n, 0, lo], "BAND": Z["P"][n, 1, hi] - Z["P"][n, 1, lo]}
    for j, nm in enumerate(("WORK", "REST", "START")):
        q = Z["N"][:, j] / (Z["N"][:, j].sum(1, keepdims=True) + 1e-9); out[nm] = np.log(q[n, hi % 12] + .05) - np.log(q[n, lo % 12] + .05)
    return out

def logit(X, t):
    w = np.zeros(X.shape[1])
    for _ in range(25): m = 1 / (1 + np.exp(-X @ w)); w += np.linalg.solve((X * (m * (1 - m))[:, None]).T @ X + np.eye(len(w)), X.T @ (t - m) - w)
    return w
def folds(cols, minor, t):
    X = np.column_stack([np.ones(len(t)), minor] + cols); X[:, 2:] /= X[:, 2:].std(0) + 1e-9; f = np.random.default_rng(3).integers(0, 10, len(t)); s = np.zeros(len(t))
    for k in range(10): s[f == k] = X[f == k] @ logit(X[f != k], t[f != k])
    return s
def ruler(s, t): return -np.logaddexp(0, -(2 * t - 1) * s)
def ci(d, scale=100, fmt="+.1f"):
    J = np.random.default_rng(1).integers(0, len(d), (10000, len(d))); b = scale * d[J].mean(1); lo, hi = np.percentile(b, [2.5, 97.5])
    return f"{scale * d.mean():{fmt}} ({lo:{fmt}} to {hi:{fmt}})", "HELPS" if lo > 0 else "HARMS" if hi < 0 else "NOT SHOWN"

def table(Z, p, y, sung, say):
    a, b, lo, hi = neighbors(p); I = ((y == a) | (y == b)) & sung; t = (y == hi)[I].astype(float); c = {k: v[I] for k, v in clues(Z, lo, hi).items()}; minor = (lo // 12)[I].astype(float); n = np.arange(len(y)); own = (p[n, hi] - p[n, lo])[I]
    s0 = folds([own], minor, t); ok0 = (s0 > 0) == t; say(f"{I.sum()} sung songs; the shipped file's pick right on {100 * np.mean((a == y)[I]):.1f}, refitted {100 * ok0.mean():.1f}.", "")
    say("| beside the shipped file's lead | right alone | right together | minus the lead alone | verdict | log-likelihood gained, x1000 |", "|---|---:|---:|---|---|---|")
    for nm, ks in SETS:
        cs = [c[k] for k in ks]; s = folds(cs, minor, t); s1 = folds([own] + cs, minor, t); ok = (s1 > 0) == t; d, v = ci(ok.astype(float) - ok0); l, _ = ci(ruler(s1, t) - ruler(s0, t), 1000)
        say(f"| {nm} | {100 * np.mean((s > 0) == t):.1f} | {100 * ok.mean():.1f} | {d} | {v} | {l} |")
    return I, t, c, lo, hi

def main_dev(out):
    import kt_x34 as X34
    Z = np.load(out); lab = {str(i): int(k) for i, k in zip(*X34.outside("gtzan")[:2])}; k = np.array([lab.get(str(i), -1) for i in Z["ids"]]); u = k >= 0; y = k[u]; Z = {x: Z[x][u] for x in Z.files}; sung = (Z["sec"] >= 6) & (Z["breaths"] >= 3)
    P, Nn = Z["P"], Z["N"]; print(len(y), "labeled clips,", sung.sum(), "sung"); print("sung clips, exact key / home note: " + ", ".join(f"{nm} {100 * np.mean((P[:, j].argmax(1) == y)[sung]):.1f} / {100 * np.mean((P[:, j].argmax(1) % 12 == y % 12)[sung]):.1f}" for j, nm in enumerate(("voice", "band", "both"))))
    print("the strongest note is home / is the fifth: " + ", ".join(f"{nm} {100 * np.mean((Nn[:, j].argmax(1) == y % 12)[sung]):.0f} / {100 * np.mean((Nn[:, j].argmax(1) == (y % 12 + 7) % 12)[sung]):.0f}" for j, nm in enumerate(("WORK", "REST", "START"))))
    table(Z, P[:, 2], y, sung, lambda *a: print(*a, sep="\n"))

def held():
    """F as X74 left it: ids, the shipped file's log-probabilities, the corrected stated keys"""
    import kt_x35 as X35, kt_x63 as K63
    v2 = K63.fmakv2(); s = [str(x["id"]) for x in X35.have()]; return s, np.load(os.path.join(CACHE, "x74_F.npz"))["p"], np.array([v2[i] for i in s])

def main_tables(out):
    ids, p, y = held(); a, b, lo, hi = neighbors(p); n = np.arange(len(y)); near = ((y == a) | (y == b)) & (p[n, a] - p[n, b] < LEAD); Z = np.load(out); at = {str(i): k for k, i in enumerate(Z["ids"])}
    use = np.array([k for k in np.where(near)[0] if ids[k] in at]); Z = {x: Z[x][[at[ids[k]] for k in use]] for x in Z.files}; p, y = p[use], y[use]; a, b, lo, hi = neighbors(p); n = np.arange(len(y)); sung = (Z["sec"] >= SUNG_FULL[0]) & (Z["breaths"] >= SUNG_FULL[1])
    L = ["# Key trial X78: ask the singer (written by kt_x78.py tables)", "", f"F's closest calls between a key and its fifth: {near.sum()} songs, {len(use)} of them read, {sung.sum()} sung. The shipped file's pick is right on {100 * np.mean(a == y):.1f} of those read.", "", "## The verdict", ""]
    say = lambda *s: L.extend(s); table(Z, p, y, sung, say); P, Nn = Z["P"], Z["N"]; right = a == y
    say("", "## Do singer and band agree", "", "| on the sung songs | upper or lower key as stated |", "|---|---:|"); t = y == hi
    v = P[n, 0, hi] > P[n, 0, lo]; g = P[n, 1, hi] > P[n, 1, lo]
    for nm, m in (("voice alone", v == t), ("band alone", g == t)): say(f"| {nm} | {100 * m[sung].mean():.1f} |")
    d = sung & (v != g); say(f"| they disagree on {100 * d.sum() / sung.sum():.0f} percent of songs; there the stated key follows the voice | {100 * np.mean((v == t)[d]):.1f} |")
    say("", "## Work and rest", "", "| | the home note is the strongest | its fifth is |", "|---|---:|---:|")
    for j, nm in enumerate(("WORK", "REST", "START")): m = Nn[:, j].argmax(1); say(f"| {nm} | {100 * np.mean((m == y % 12)[sung]):.1f} | {100 * np.mean((m == (y % 12 + 7) % 12)[sung]):.1f} |")
    say("", "The rest of the songs, not counted as sung, the same table:", ""); table(Z, p, y, ~sung, say)
    open(os.path.join(HERE, "x78_singer_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

def main_pairs():
    """idea 4: one key where sure (X70's 0.71); else the pick and its likeliest neighbor (fifth or relative) where the two together are sure enough. The pair's cut is set on a random half of F and read on the other."""
    ids, lp, y = held(); p = np.exp(lp); n = np.arange(len(y)); a, b, _, _ = neighbors(lp); rel = np.where(a < 12, (a + 9) % 12 + 12, (a % 12 + 3) % 12); q = np.where(p[n, rel] > p[n, b], rel, b); one = p[n, a] >= .71; both = p[n, a] + p[n, q]; hit = (a == y) | (q == y)
    half = np.random.default_rng(7).permutation(len(y)) < len(y) // 2; L = ["# Key trial X78, beside it: two neighbors shown when one is unsure (written by kt_x78.py pairs)", "", f"F, {len(y)} songs; the pick right on {100 * np.mean(a == y):.1f}, the pick or its likeliest neighbor on {100 * hit.mean():.1f}. Pair cuts are set on one random half; the table reads the other half.", "", "| what is shown | songs with an answer | the answer holds the right key | pairs among the answers | right key inside the pairs |", "|---|---:|---:|---:|---:|"]
    o = ~half; L += [f"| one key at 0.71, as X70 | {100 * one[o].mean():.1f} | {100 * np.mean((a == y)[one & o]):.1f} | 0 | |"]
    for goal in (75, 80, 85):
        cut = next((c for c in np.arange(.5, .999, .005) if (~one & half & (both >= c)).sum() > 50 and 100 * hit[~one & half & (both >= c)].mean() >= goal), None)
        if cut is None: continue
        m = ~one & o & (both >= cut); k = one & o; L += [f"| and a pair where the two reach {cut:.3f} (aimed at {goal}) | {100 * (m | k).sum() / o.sum():.1f} | {100 * ((a == y)[k].sum() + hit[m].sum()) / (m | k).sum():.1f} | {100 * m.sum() / (m | k).sum():.0f} | {100 * hit[m].mean():.1f} |"]
    r = np.argsort(-p[n, a]); m = r[:int(.747 * len(y))]; L += ["", f"For scale: one key on the surest 75 percent of songs would be right on {100 * np.mean((a == y)[m]):.1f}. A pair says less than a key, so the two are not the same kind of right."]
    open(os.path.join(HERE, "x78_pairs_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

ONE, TWO = .71, .715
def shown(P):
    """24 probabilities a song -> the pick, its likeliest neighbor, one key shown, two keys shown"""
    n = np.arange(len(P)); a, b, _, _ = neighbors(np.log(np.maximum(P, 1e-9))); rel = np.where(a < 12, (a + 9) % 12 + 12, (a % 12 + 3) % 12); q = np.where(P[n, rel] > P[n, b], rel, b); one = P[n, a] >= ONE
    return a, q, one, ~one & (P[n, a] + P[n, q] >= TWO)
def pair_rows(y, P, ap):
    a, q, one, two = shown(P); ans = one | two; hold = np.where(one, a == y, (a == y) | (q == y)); J = np.random.default_rng(1).integers(0, len(y), (10000, len(y))); iv = lambda f: "%.1f to %.1f" % tuple(np.nanpercentile([100 * f(j) for j in J], [2.5, 97.5]))
    pct = lambda m, o: 100 * o[m].mean() if m.any() else float("nan"); r = ap == y; near = np.array([(k == h) or (k // 12 == h // 12 and (k - h) % 12 in (5, 7)) or (k // 12 != h // 12 and (k % 12 + (9 if k < 12 else 3)) % 12 == h % 12) for k, h in zip(ap, y)])
    L = ["| what is shown | songs with an answer | the answer holds the right key | interval | Apple's one key right on those songs |", "|---|---:|---:|---|---:|"]
    for nm, m, o in (("one key at 0.71", one, a == y), ("one key, or two neighbors at 0.715 (the measure)", ans, hold), ("of those, the pairs alone", two, hold)): L.append(f"| {nm} | {100 * m.mean():.1f} | {pct(m, o):.1f} | {iv(lambda j: o[j][m[j]].mean() if m[j].any() else np.nan)} | {pct(m, r):.1f} |")
    L += ["", f"For scale, on every song: Deckie's one key right on {100 * np.mean(a == y):.1f}, Apple's on {100 * r.mean():.1f}; Apple's key is the right one, its fifth or its relative on {100 * near.mean():.1f}."]
    return L, pct(ans, hold) >= 80 and 100 * (ans.mean() - one.mean()) >= 10
def main_own():
    import csv, json, kt_x30 as X30
    own = X30.own(); rd = lambda f: csv.DictReader(open(os.path.join(own, f)), delimiter="\t"); deckie = {r["song"]: [float(r[f"p{k}"]) for k in range(24)] for r in rd("deckie.tsv")}; apple = {r["song"]: r["apple"] for r in rd("apple.tsv")}; style = json.load(open(os.path.join(own, "style.json")))
    songs = [(s[0], s[4], s[5]) for s in X30.scored_songs()]; lists = {k: v[2] for k, v in X30.song_table(X30.load_matches(), "strict").items()}; L = ["# Key trial X78: two neighbors when unsure, on the owner's library (written by kt_x78.py own on the owner's Mac; totals only)", ""]; win = None
    for title, sel in (("A. All the strict full-key songs (the measure)", songs), ("B. The songs with a label other than Hooktheory's", [s for s in songs if lists.get(s[0]) != ["Hooktheory"]])):
        D = X30.table_data(sel, deckie, apple, style); k = D["kind"] == "key"; R, w = pair_rows(D["y"][k], np.asarray(D["P"]["shipped"][k], float), D["apple"][k]); L += [f"## {title}", "", f"{k.sum()} songs.", ""] + R + [""]; win = w if win is None else win
    L.append(f"**By the plan: {'a WIN' if win else 'NOT a win'}** (table A, second row)."); open(os.path.join(HERE, "x78_own_library_results.md"), "w").write("\n".join(L) + "\n"); print("\n".join(L))

def main_read(src, dst, jobs=4):
    from multiprocessing import Pool
    os.makedirs(dst, exist_ok=True); js = [(f, os.path.join(dst, os.path.splitext(os.path.basename(f))[0] + ".npz")) for f in sorted(glob.glob(os.path.join(src, "**", "*"), recursive=True)) if f.lower().endswith((".mp3", ".wav"))]
    with Pool(jobs, maxtasksperchild=60) as pool:
        for f, err in pool.imap_unordered(_read, [j for j in js if not os.path.exists(j[1])]):
            if err: print(os.path.basename(f), err)
def _read(j):
    try: np.savez_compressed(j[1] + ".tmp.npz", **read(j[0])); os.replace(j[1] + ".tmp.npz", j[1]); return j[0], ""
    except Exception as e: return j[0], str(e)[:80]

def selftest():
    # a made tune in C (as A + 3): works on G, rests on C before every breath
    f, c = [], []
    for _ in range(8): f += [10.] * 20 + [3.] * 8 + [0.] * 12; c += [.9] * 28 + [0.] * 12
    t, br, sec = tune_facts(np.array(f), np.array(c)); assert t[0].argmax() == 7 and t[1].argmax() == 0 and br == 8, (t, br)
    p = np.full((2, 24), -9.); p[0, 0], p[0, 7], p[1, 19], p[1, 12] = -.1, -1, -.1, -1; a, b, lo, hi = neighbors(p); assert list(a) == [0, 19] and list(b) == [7, 12] and list(lo) == [0, 12] and list(hi) == [7, 19]
    r = np.random.default_rng(0); t = (r.random(600) < .5).astype(float); x = t * 2 - 1 + r.normal(0, 1, 600); assert np.mean((folds([x], np.zeros(600), t) > 0) == t) > .78
    P = np.full((3, 24), .001); P[0, 0], P[1, 0], P[1, 7], P[2, 0], P[2, 7] = .9, .4, .4, .3, .3; a, q, one, two = shown(P); assert list(one) == [True, False, False] and list(two) == [False, True, False] and q[1] == 7
    R, w = pair_rows(np.array([0, 7, 3]), P, np.array([0, 9 + 12, 3])); assert "| 66.7 | 100.0 |" in R[3] and w and R[-1].endswith("on 66.7."), R
    print("selftest passed")

if __name__ == "__main__":
    a = sys.argv[1:] or ["selftest"]; {"read": main_read, "facts": main_facts, "dev": main_dev, "tables": main_tables, "pairs": main_pairs, "own": main_own, "selftest": selftest}[a[0]](*a[1:])
