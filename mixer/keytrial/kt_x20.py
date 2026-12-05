#!/usr/bin/env python3
"""Key trial X20: songs for people to label, the two lists, and the comparison of two labellers.

  python kt_x20.py survey <data>             the three catalogues, as they stand today, into <data>/catalogue/
                                             (the Free Music Archive's track table, the Internet Archive's netlabels),
                                             and the shipped model's credit list (SHA-256 checked); prints what each
                                             holds by style and licence
  python kt_x20.py lists <data>              the sealed test batch and the training batch, from the catalogues and
                                             fixed seeds -> x20_test.tsv, x20_train.tsv (beside this script);
                                             also <data>/x20_pool.tsv (every eligible song not in the test batch,
                                             not committed) and <data>/x20_check.tsv (check songs with known keys,
                                             kept out of the repository so no labeller can look them up)
  python kt_x20.py fetch <data> <list.tsv> [--n 30] [--with-checks 3] [--seed 1]
                                             the first n songs of a list, each into <data>/audio/<id>.mp3; each
                                             song's credit into <data>/x20_credits.tsv; and the page's list of songs,
                                             shuffled, into <data>/<list name>_labelling.csv
  python kt_x20.py pick <pool.tsv> <probs_a.tsv> [<probs_b.tsv>] --n 2000 [--share 0.5]
                                             OPTIONAL, training batch only: half the batch where the readers are
                                             least sure or disagree, the other half at random -> x20_train_picked.tsv
  python kt_x20.py compare <labels_a.csv> <labels_b.csv> [--checks <data>/x20_check.tsv] [--out agreed.csv]
                                             agreement on the home note, on the mode, on both; the agreed labels;
                                             the songs for a third listener; each labeller's score on the check songs

Standard library only. No audio, no catalogue and no artist or title is written into the repository: the committed
lists hold an id, the source, the licence and the style. Internet Archive ids are a hash of the release's identifier
(identifiers often carry an artist's name); the catalogue turns a hash back into the release.

FIXED ON DEC 5, 2026, BEFORE ANY SONG WAS LABELLED.

WHICH RECORDINGS. Only recordings whose own licence, published by the source for that recording or its release,
  is CC BY (any version), CC0 or a public-domain mark or dedication (DEPENDENCIES.md, section 13). Non-commercial,
  no-derivatives and share-alike licences are out, and so is the Free Music Archive's "Public Domain / Sound
  Recording Common Law Protection". Sources:
    fma  the Free Music Archive's research archive (tracks.csv of fma_metadata.zip; the audio whole from
         fma_full.zip, by range requests). Licence: the track's own field.
    ia   the Internet Archive's netlabels collection (its search API; the audio from the release's files). Licence:
         the release's licenseurl, which covers every file in it. One song per release.
  Not used: ccMixter (about 1,700 CC BY uploads in these styles), because its robots.txt asks programs to keep out of
  its API and its file links refuse a script (HTTP 403); Jamendo, because its catalogue's terms restrict commercial
  use and its API needs an account (x20-labelling-plan.md, section 1).
STYLES, from each source's own genre field or tags (the rarest style wins when a song has several): r-and-b,
  disco-funk, reggae-latin-afro, drum-and-bass (with jungle, breaks and dubstep), house, techno, hip-hop, pop,
  other-club (dance, electro, trance, downtempo, trip-hop), untagged (a netlabel release with no style tag; training
  only). Tags are the uploaders' and are often wrong; the labeller records the style heard as well.
THE SEALED TEST BATCH (TEST_QUOTA below, 500 songs) is chosen first, at random within each style, seed TEST_SEED, from
  catalogue fields only. NO MODEL OUTPUT IS READ to choose it, and nothing about it may be used to choose, train or
  tune anything. Left out of it: every recording the shipped model was trained on and every recording by those
  recordings' artists (the credit list of deckie-key-2b4fe8fa), and every recording with a human key label already
  (FMAK). At most TEST_PER_ARTIST songs per artist.
THE TRAINING BATCH (TRAIN_QUOTA, 2,000 songs) comes from what is left after every artist of the test batch is taken
  out, at random within each style, seed TRAIN_SEED, at most TRAIN_PER_ARTIST songs per artist and, for the netlabel
  releases, up to TRAIN_PER_RELEASE songs of one release (ids ia-<hash>, ia-<hash>.2, ia-<hash>.3: the release's
  first, second and third song in a fixed order). A style that runs
  short is filled from FILL_ORDER and the shortfall is printed. `pick` may replace the random choice (see its help).
CHECK SONGS. CHECKS songs whose key is already known (FMAK's human label, a plain major or minor key; label licence CC
  BY 4.0, FMAK, Zenodo record 10719860), mixed into a labeller's list so that each labeller's accuracy is known."""
import os, sys, re, csv, ast, json, random, hashlib, collections, time, urllib.request, urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
UA = {"User-Agent": "deckie-key-labelling/1.0 (research; one connection at a time)"}
FMA_META = "https://os.unil.cloud.switch.ch/fma/fma_metadata.zip"
FMA_FULL = "https://os.unil.cloud.switch.ch/fma/fma_full.zip"
FMAK_LABELS = "https://zenodo.org/api/records/10719860/files/fma_keys_metadata.csv/content"
FMAK_MD5 = "d80a03bc8659edc60e335bd7f6bdf12a"
CREDITS = "https://github.com/idontlikecodemuch/deckie/releases/download/models-1/deckie-key-2b4fe8fa-credits.tsv"
CREDITS_SHA256 = "8769b179fc1c09ba39ba9d84fdb03d57f67359be32cbb30771797e43d14c87f5"

STYLES = ("r-and-b", "disco-funk", "reggae-latin-afro", "drum-and-bass", "house", "techno", "hip-hop", "pop", "other-club", "untagged")
TEST_QUOTA = {"r-and-b": 10, "disco-funk": 40, "reggae-latin-afro": 40, "drum-and-bass": 60, "house": 60, "techno": 80,
              "hip-hop": 80, "pop": 40, "other-club": 90, "untagged": 0}
TRAIN_QUOTA = {"r-and-b": 30, "disco-funk": 90, "reggae-latin-afro": 100, "drum-and-bass": 160, "house": 220, "techno": 400,
               "hip-hop": 500, "pop": 250, "other-club": 250, "untagged": 0}
FILL_ORDER = ("techno", "hip-hop", "house", "other-club", "pop", "untagged")
TEST_SEED, TRAIN_SEED, CHECK_SEED = 20261205, 20261206, 20261207
TEST_PER_ARTIST, TRAIN_PER_ARTIST, TRAIN_PER_RELEASE, CHECKS = 2, 8, 3, 40
assert sum(TEST_QUOTA.values()) == 500 and sum(TRAIN_QUOTA.values()) == 2000

# ------------------------------------------------------------------------------------------------ licences, styles
def licence_of_url(u):
    u = (u or "").lower()
    if "publicdomain/zero" in u: return "CC0"
    if "publicdomain/mark" in u or u.rstrip("/").endswith("licenses/publicdomain"): return "PD"
    if re.search(r"/licenses/by/(\d|$)", u): return "CC BY"
    return None

def licence_of_fma(t):
    t = t.strip()
    if t == "CC0 1.0 Universal": return "CC0"
    if t in ("Public Domain", "Public Domain Mark 1.0"): return "PD"
    if "Attribution" in t and not re.search(r"(?i)non.?commercial|share|deriv", t): return "CC BY"
    return None

TAG_RX = (   # the Internet Archive's subject tags, lower case, rarest style first
    ("r-and-b", r"\br ?(&|and|n|_) ?b\b|\brnb\b|neo.?soul|\bsoul\b"),
    ("disco-funk", r"disco|funk|boogie"),
    ("reggae-latin-afro", r"reggae|dancehall|\bska\b|latin|cumbia|salsa|afro|baile|kuduro|reggaeton|\bdub\b"),
    ("drum-and-bass", r"drum[ _]?(and|&|n|'n'|n')?[ _]?bass|\bdnb\b|\bd&b\b|jungle|breakbeat|\bbreaks\b|dubstep|footwork|\bjuke\b"),
    ("house", r"\bhouse\b|garage|\bukg\b"),
    ("techno", r"techno|\bminimal\b"),
    ("hip-hop", r"hip[ _-]?hop|\brap\b|boom[ _]?bap|\btrap\b|beat[ _]?tape"),
    ("pop", r"\bpop\b|synth[ _-]?pop|electro[ _-]?pop|dance[ _-]?pop|indie[ _-]?pop"),
    ("other-club", r"\belectro\b|trance|\bedm\b|\bclub\b|\bdance\b|downtempo|trip[ _-]?hop|chill[ _-]?out"),
)
FMA_GENRES = (   # the track's own genres (track.genres), rarest style first
    ("r-and-b", {"Soul-RnB"}), ("disco-funk", {"Disco", "Funk", "Deep Funk"}),
    ("reggae-latin-afro", {"Reggae - Dub", "Reggae - Dancehall", "Latin", "Latin America", "Cumbia", "Afrobeat", "African"}),
    ("drum-and-bass", {"Drum & Bass", "Jungle", "Breakbeat", "Dubstep", "Bigbeat"}), ("house", {"House", "Garage"}),
    ("techno", {"Techno", "Minimal Electronic"}), ("hip-hop", {"Hip-Hop", "Rap", "Hip-Hop Beats", "Abstract Hip-Hop", "Alternative Hip-Hop"}),
    ("pop", {"Pop", "Synth Pop", "Power-Pop"}), ("other-club", {"Dance", "Downtempo", "Chill-out", "Trip-Hop", "Electro-Punk", "Glitch", "IDM"}),
)

def style_of_tags(text):
    t = text.lower()
    for s, rx in TAG_RX:
        if re.search(rx, t): return s
    return None

def ia_hash(identifier): return "ia-" + hashlib.sha1(identifier.encode()).hexdigest()[:12]

# ------------------------------------------------------------------------------------------------ fetching
def get(url, tries=5, timeout=300):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r: return r.read()
        except Exception:
            if k == tries - 1: raise
            time.sleep(3 * (k + 1))

def main_survey(data):
    cat = os.path.join(data, "catalogue"); os.makedirs(cat, exist_ok=True)
    sys.path.insert(0, HERE); from kt_remote_zip import RemoteZip
    # the shipped model's credit list: what it was trained on
    p = os.path.join(cat, "credits.tsv")
    if not os.path.exists(p): open(p, "wb").write(get(CREDITS))
    if hashlib.sha256(open(p, "rb").read()).hexdigest() != CREDITS_SHA256: sys.exit("the credit list is not the pinned file")
    # the Free Music Archive's track table, and FMAK's labels (for check songs)
    for m in ("tracks.csv", "genres.csv"):
        if not os.path.exists(os.path.join(cat, m)):
            z = RemoteZip(FMA_META); open(os.path.join(cat, m), "wb").write(z.read("fma_metadata/" + m))
    p = os.path.join(cat, "fma_keys_metadata.csv")
    if not os.path.exists(p): open(p, "wb").write(get(FMAK_LABELS))
    if hashlib.md5(open(p, "rb").read()).hexdigest() != FMAK_MD5: sys.exit("FMAK's labels are not the published file")
    # the Internet Archive's netlabels: every release, its licence, subjects and creator
    p = os.path.join(cat, "ia_netlabels.json")
    if not os.path.exists(p):
        out, cursor = [], None
        while True:
            q = {"q": "collection:netlabels AND mediatype:audio", "fields": "identifier,licenseurl,subject,creator,date", "count": 10000}
            if cursor: q["cursor"] = cursor
            d = json.loads(get("https://archive.org/services/search/v1/scrape?" + urllib.parse.urlencode(q)))
            out += d.get("items", []); cursor = d.get("cursor")
            if not cursor: break
        json.dump(out, open(p, "w"))
    for name in sorted(os.listdir(cat)): print(f"{name}\t{hashlib.sha256(open(os.path.join(cat, name), 'rb').read()).hexdigest()}")
    songs = catalogue(data)
    table = collections.defaultdict(collections.Counter)
    for s in songs: table[(s["source"], s["style"])][s["licence"]] += 1
    print("\nsource\tstyle\tCC BY\tCC0\tPD\tall\tafter leaving out the shipped training and its artists")
    for (src, sty), c in sorted(table.items()):
        n2 = sum(1 for s in songs if s["source"] == src and s["style"] == sty and not s["shipped"])
        print(f"{src}\t{sty}\t{c['CC BY']}\t{c['CC0']}\t{c['PD']}\t{sum(c.values())}\t{n2}")

# ------------------------------------------------------------------------------------------------ the catalogue
def catalogue(data):
    """Every eligible song: id, source, licence, style, artist (kept in memory only), shipped (the shipped model was
    trained on it or on its artist), fmak (has FMAK's human label)."""
    cat = os.path.join(data, "catalogue"); songs = []
    g = {r["genre_id"]: r["title"] for r in csv.DictReader(open(os.path.join(cat, "genres.csv"), encoding="utf-8"))}
    r = csv.reader(open(os.path.join(cat, "tracks.csv"), encoding="utf-8"))
    h0, h1, _ = next(r), next(r), next(r); ix = {f"{a}.{b}": i for i, (a, b) in enumerate(zip(h0, h1))}
    fma_artist = {}
    for row in r:
        tid = str(int(row[0])); fma_artist[tid] = row[ix["artist.name"]]
        lic = licence_of_fma(row[ix["track.license"]])
        if not lic: continue
        gs = {g.get(str(x)) for x in ast.literal_eval(row[ix["track.genres"]] or "[]")}
        style = next((s for s, names in FMA_GENRES if gs & names), None)
        if style: songs.append({"id": "fma-" + tid, "source": "fma", "licence": lic, "style": style, "artist": "fma:" + row[ix["artist.name"]]})
    fmak = {str(int(x["track_id"])) for x in csv.DictReader(open(os.path.join(cat, "fma_keys_metadata.csv")))}
    shipped_ids, shipped_artists = set(), set()
    for x in csv.DictReader(open(os.path.join(cat, "credits.tsv")), delimiter="\t"):
        if x["source"].startswith("Free Music Archive"):
            shipped_ids.add("fma-" + str(int(x["id"]))); shipped_artists.add("fma:" + fma_artist.get(str(int(x["id"])), ""))
    for it in json.load(open(os.path.join(cat, "ia_netlabels.json"))):
        u = it.get("licenseurl"); u = u[0] if isinstance(u, list) else u; lic = licence_of_url(u)
        if not lic: continue
        subj = it.get("subject", ""); subj = " ; ".join(subj) if isinstance(subj, list) else (subj or "")
        cr = it.get("creator", ""); cr = cr[0] if isinstance(cr, list) else (cr or it["identifier"])
        songs.append({"id": ia_hash(it["identifier"]), "source": "ia", "licence": lic, "style": style_of_tags(subj) or "untagged",
                      "artist": "ia:" + cr.strip().lower(), "ref": it["identifier"]})
    seen = set(); out = []
    for s in songs:
        if s["id"] in seen: continue
        seen.add(s["id"]); s["shipped"] = s["id"] in shipped_ids or s["artist"] in shipped_artists; s["fmak"] = s["id"][4:] in fmak and s["source"] == "fma"
        out.append(s)
    return out

def draw(pool, quota, seed, per_artist, taken_artists=None):
    """At random within each style (a seeded shuffle of the id-sorted pool), at most per_artist songs per artist."""
    rng = random.Random(seed); chosen, count = [], collections.Counter(taken_artists or {})
    short = {}
    by = collections.defaultdict(list)
    for s in sorted(pool, key=lambda s: s["id"]): by[s["style"]].append(s)
    for style in STYLES: rng.shuffle(by[style])
    left = {}
    for style in STYLES:
        got = []
        for s in by[style]:
            if len(got) >= quota[style]: break
            if count[s["artist"]] >= per_artist: continue
            got.append(s); count[s["artist"]] += 1
        chosen += got; left[style] = [s for s in by[style] if s not in got]
        if len(got) < quota[style]: short[style] = quota[style] - len(got)
    need = sum(short.values())
    for style in FILL_ORDER:
        for s in left[style]:
            if need <= 0: break
            if count[s["artist"]] >= per_artist: continue
            chosen.append(s); count[s["artist"]] += 1; need -= 1
    return chosen, short, need

def write_list(path, rows):
    with open(path, "w", newline="") as f:
        f.write("id\tsource\tlicence\tstyle\n")
        for s in sorted(rows, key=lambda s: (STYLES.index(s["style"]), s["id"])): f.write(f"{s['id']}\t{s['source']}\t{s['licence']}\t{s['style']}\n")

def main_lists(data):
    songs = catalogue(data)
    test_pool = [s for s in songs if not s["shipped"] and not s["fmak"] and s["style"] != "untagged"]
    test, short_t, unfilled_t = draw(test_pool, TEST_QUOTA, TEST_SEED, TEST_PER_ARTIST)
    test_artists = {s["artist"] for s in test}; test_ids = {s["id"] for s in test}
    pool = [s for s in songs if s["id"] not in test_ids and s["artist"] not in test_artists and not s["fmak"]]
    pool += [dict(s, id=f"{s['id']}.{k}") for s in pool if s["source"] == "ia" for k in range(2, TRAIN_PER_RELEASE + 1)]
    train, short_r, unfilled_r = draw(pool, TRAIN_QUOTA, TRAIN_SEED, TRAIN_PER_ARTIST)
    write_list(os.path.join(HERE, "x20_test.tsv"), test); write_list(os.path.join(HERE, "x20_train.tsv"), train)
    write_list(os.path.join(data, "x20_pool.tsv"), pool)
    # check songs: FMAK songs with a plain key under an open licence that the shipped model was NOT trained on are
    # rare (the open ones are all in its training), so the checks are open FMAK songs: their key is known to the
    # model, which does not matter for checking a person.
    cat = os.path.join(data, "catalogue"); sys.path.insert(0, HERE)
    lic = {s["id"]: s["licence"] for s in catalogue_all_fma(data)}
    ck = [x for x in csv.DictReader(open(os.path.join(cat, "fma_keys_metadata.csv")))
          if "fma-" + str(int(x["track_id"])) in lic and re.fullmatch(r"[A-G][#b]? (major|minor)", x["key_and_mode"].strip())]
    ck.sort(key=lambda x: int(x["track_id"])); random.Random(CHECK_SEED).shuffle(ck)
    with open(os.path.join(data, "x20_check.tsv"), "w") as f:
        f.write("id\tsource\tlicence\tstyle\tkey\n")
        for x in ck[:CHECKS]: f.write(f"fma-{int(x['track_id'])}\tfma\t{lic['fma-' + str(int(x['track_id']))]}\tcheck\t{x['key_and_mode'].strip()}\n")
    for name, rows, short, unfilled in (("sealed test", test, short_t, unfilled_t), ("training", train, short_r, unfilled_r)):
        c = collections.Counter(s["style"] for s in rows); src = collections.Counter((s["style"], s["source"]) for s in rows)
        print(f"{name}: {len(rows)} songs; short before filling {short or 'none'}; not filled {unfilled}")
        for style in STYLES:
            if c[style]: print(f"  {style}\t{c[style]}\t" + ", ".join(f"{k[1]} {v}" for k, v in sorted(src.items()) if k[0] == style))
        print("  licences " + str(dict(collections.Counter(s["licence"] for s in rows))) + f"; artists {len({s['artist'] for s in rows})}")
    print(f"pool left for training (not committed): {len(pool)}; check songs: {min(CHECKS, len(ck))} of {len(ck)}")

def catalogue_all_fma(data):
    """Every open Free Music Archive track, whatever its genre (for the check songs)."""
    cat = os.path.join(data, "catalogue"); r = csv.reader(open(os.path.join(cat, "tracks.csv"), encoding="utf-8"))
    h0, h1, _ = next(r), next(r), next(r); ix = {f"{a}.{b}": i for i, (a, b) in enumerate(zip(h0, h1))}
    return [{"id": "fma-" + str(int(row[0])), "licence": licence_of_fma(row[ix["track.license"]])} for row in r if licence_of_fma(row[ix["track.license"]])]

# ------------------------------------------------------------------------------------------------ fetch a sample
def read_list(path):
    return list(csv.DictReader(open(path), delimiter="\t"))

def secs(length):
    try: return float(length) if ":" not in str(length) else sum(float(x) * 60 ** i for i, x in enumerate(reversed(str(length).split(":"))))
    except ValueError: return 0.0

def fetch_one(data, row, fz):
    sid = row["id"]; dst = os.path.join(data, "audio", sid + ".mp3")
    if row["source"] == "fma":
        tid = int(sid[4:]); member = f"fma_full/{tid // 1000:03d}/{tid:06d}.mp3"
        if member not in fz[0].members: return None, "not in fma_full.zip"
        t = fma_names(data).get(str(tid), ("", "", ""))
        meta = {"page": f"https://freemusicarchive.org/track/{tid}", "licence": t[2] or row["licence"], "title": t[0], "author": t[1]}
        if not os.path.exists(dst): open(dst, "wb").write(fz[0].read(member))
        return meta, None
    base, _, nth = sid.partition("."); nth = int(nth or 1)
    ident = ia_ident(data)[base]; m = json.loads(get("https://archive.org/metadata/" + urllib.parse.quote(ident)))
    lic = (m.get("metadata", {}).get("licenseurl") or ""); lic = lic[0] if isinstance(lic, list) else lic
    if licence_of_url(lic) != row["licence"]: return None, "licence changed"
    mp3 = [f for f in m.get("files", []) if f.get("name", "").lower().endswith(".mp3")]
    def fits(f):      # 1.5 to 12 minutes; where the length is not given, 1.5 to 30 MB
        t, b = secs(f.get("length", 0)), int(f.get("size", 0) or 0)
        return 90 <= t <= 720 if t else 1_500_000 <= b <= 30_000_000
    files = sorted(f["name"] for f in mp3 if fits(f) and f.get("source") == "original") or sorted(f["name"] for f in mp3 if fits(f))
    if not files: return None, "no mp3 of 1.5 to 12 minutes"
    files.sort(key=lambda n: hashlib.sha1((ident + "/" + n + "x20").encode()).hexdigest())      # a fixed order of the release's songs
    if nth > len(files): return None, f"the release has fewer than {nth} songs"
    name = files[nth - 1]
    if not os.path.exists(dst): open(dst, "wb").write(get(f"https://archive.org/download/{urllib.parse.quote(ident)}/{urllib.parse.quote(name)}"))
    cr = m["metadata"].get("creator", ""); cr = cr[0] if isinstance(cr, list) else cr
    return {"page": f"https://archive.org/details/{ident}", "licence": lic, "title": name, "author": cr}, None

_fma = None
def fma_names(data):
    """track id -> (title, artist, licence title), for the credit list (kept outside the repository)."""
    global _fma
    if _fma is None:
        r = csv.reader(open(os.path.join(data, "catalogue", "tracks.csv"), encoding="utf-8"))
        h0, h1, _ = next(r), next(r), next(r); ix = {f"{a}.{b}": i for i, (a, b) in enumerate(zip(h0, h1))}
        _fma = {str(int(x[0])): (x[ix["track.title"]], x[ix["artist.name"]], x[ix["track.license"]]) for x in r}
    return _fma

_ia = None
def ia_ident(data):
    global _ia
    if _ia is None: _ia = {ia_hash(it["identifier"]): it["identifier"] for it in json.load(open(os.path.join(data, "catalogue", "ia_netlabels.json")))}
    return _ia

def main_fetch(data, list_path, n, checks, seed):
    os.makedirs(os.path.join(data, "audio"), exist_ok=True); sys.path.insert(0, HERE)
    rows = read_list(list_path)[:n] if n else read_list(list_path)
    if checks: rows += read_list(os.path.join(data, "x20_check.tsv"))[:checks]
    fz = []
    if any(r["source"] == "fma" for r in rows):
        from kt_remote_zip import RemoteZip
        fz.append(RemoteZip(FMA_FULL))
    cred_path = os.path.join(data, "x20_credits.tsv"); have = {}
    if os.path.exists(cred_path): have = {r["id"]: r for r in csv.DictReader(open(cred_path), delimiter="\t")}
    got, bad = [], []
    for r in rows:
        try:
            meta, why = fetch_one(data, r, fz)
        except Exception as ex:
            meta, why = None, str(ex)[:80]
        if meta: have[r["id"]] = {"id": r["id"], **meta}; got.append(r["id"])
        else: bad.append((r["id"], why))
        print(f"{r['id']}\t{'ok' if meta else why}", flush=True)
    with open(cred_path, "w", newline="") as f:
        w = csv.DictWriter(f, ["id", "title", "author", "page", "licence"], delimiter="\t", extrasaction="ignore"); w.writeheader(); w.writerows(have.values())
    order = list(got); random.Random(seed).shuffle(order)
    out = os.path.join(data, os.path.splitext(os.path.basename(list_path))[0] + "_labelling.csv")
    with open(out, "w", newline="") as f:
        f.write("id,file\n")
        for i in order: f.write(f"{i},{i}.mp3\n")
    print(f"fetched {len(got)}, not fetched {len(bad)}; the page's list: {out}")

# ------------------------------------------------------------------------------------------------ pick (training only)
def read_probs(path):
    out = {}
    for r in csv.DictReader(open(path), delimiter="\t"):
        out[r["id"]] = [float(r[f"p_{i}"]) for i in range(24)]
    return out

def main_pick(pool_path, probs, n, share):
    """Training batch only. Half (share) of each style's quota goes to the songs where the readers are least sure
    (the top probability, lowest first) or, with two readers, where their top keys differ (those first); the rest is
    drawn at random from the songs left, as `lists` draws. Never run on the test batch."""
    pool = read_list(pool_path); P = [read_probs(p) for p in probs]
    test = {r["id"] for r in read_list(os.path.join(HERE, "x20_test.tsv"))}
    if test & {r["id"] for r in pool}: sys.exit("the pool holds songs of the sealed test batch")
    scale = n / sum(TRAIN_QUOTA.values()); rng = random.Random(TRAIN_SEED); chosen = []
    for style in STYLES:
        rows = sorted([r for r in pool if r["style"] == style and all(r["id"] in p for p in P)], key=lambda r: r["id"])
        q = round(TRAIN_QUOTA[style] * scale); k = round(q * share)
        def hard(r):
            tops = [max(range(24), key=lambda i: p[r["id"]][i]) for p in P]
            return (-(len(set(tops)) > 1), min(max(p[r["id"]]) for p in P))
        first = sorted(rows, key=hard)[:k]; rest = [r for r in rows if r not in first]; rng.shuffle(rest)
        chosen += first + rest[:q - k]
    with open(os.path.join(HERE, "x20_train_picked.tsv"), "w") as f:
        f.write("id\tsource\tlicence\tstyle\n")
        for r in chosen: f.write(f"{r['id']}\t{r['source']}\t{r['licence']}\t{r['style']}\n")
    print(f"picked {len(chosen)} ({share:.0%} by the readers' doubt, the rest at random)")

# ------------------------------------------------------------------------------------------------ compare two labellers
NOTE = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
PC = {n: i for i, n in enumerate(NOTE)} | {"Db": 1, "Eb": 3, "Gb": 6, "Ab": 8, "Bb": 10, "Cb": 11, "Fb": 4, "E#": 5, "B#": 0}

def read_labels(path):
    """The page's CSV -> id -> the last answer saved for it (a labeller may go back and change one)."""
    out = {}
    for r in csv.DictReader(open(path, newline="", encoding="utf-8")): out[r["id"]] = r
    return out

def home_of(r):
    return PC.get(r.get("home", "")) if r["answer"] in ("key", "other-mode", "changes") else None

def mode_of(r):
    """major or minor: the mode of a key answer, or the third of an other-mode answer; for a key change, the first key's."""
    if r["answer"] in ("key", "changes"): return r.get("mode") or None
    if r["answer"] == "other-mode": return {"major third": "major", "minor third": "minor"}.get(r.get("third", ""))
    return None

def relation(h1, m1, h2, m2):
    if h1 == h2 and m1 == m2: return "same"
    if h1 == h2: return "parallel (same home note, other mode)"
    if m1 != m2 and ((m1 == "major" and (h1 - h2) % 12 == 3) or (m1 == "minor" and (h2 - h1) % 12 == 3)): return "relative (same notes, other home)"
    if m1 == m2 and (h1 - h2) % 12 in (5, 7): return "a fifth apart"
    return "other"

def main_compare(a_path, b_path, checks, out_path):
    A, B = read_labels(a_path), read_labels(b_path); both = sorted(set(A) & set(B))
    ck = {r["id"]: r["key"] for r in read_list(checks)} if checks else {}
    songs = [i for i in both if i not in ck]
    n = len(songs); kinds = collections.Counter((A[i]["answer"], B[i]["answer"]) for i in songs)
    hs = [i for i in songs if home_of(A[i]) is not None and home_of(B[i]) is not None]
    h_same = [i for i in hs if home_of(A[i]) == home_of(B[i])]
    m_both = [i for i in h_same if mode_of(A[i]) and mode_of(B[i])]
    m_same = [i for i in m_both if mode_of(A[i]) == mode_of(B[i])]
    keys = [i for i in songs if A[i]["answer"] == "key" and B[i]["answer"] == "key"]
    k_same = [i for i in keys if home_of(A[i]) == home_of(B[i]) and A[i]["mode"] == B[i]["mode"]]
    rel = collections.Counter(relation(home_of(A[i]), A[i]["mode"], home_of(B[i]), B[i]["mode"]) for i in keys)
    pct = lambda a, b: f"{100 * a / b:.1f} percent ({a} of {b})" if b else "none"
    print(f"songs labelled by both: {n} (check songs left out: {len(set(both) & set(ck))})")
    print(f"same kind of answer: {pct(sum(v for (x, y), v in kinds.items() if x == y), n)}")
    print(f"home note: {pct(len(h_same), len(hs))} of the songs both gave a home note")
    print(f"mode, where the home note agrees: {pct(len(m_same), len(m_both))}")
    print(f"both, where both named a plain key: {pct(len(k_same), len(keys))}")
    print("where both named a plain key, how the two keys relate: " + ", ".join(f"{k} {v}" for k, v in rel.most_common()))
    print("answers (first labeller, second): " + ", ".join(f"{x}/{y} {v}" for (x, y), v in kinds.most_common()))
    if ck:
        for name, L in (("first", A), ("second", B)):
            for who, lab in ((name, L),):
                rows = [i for i in ck if i in lab]
                right = [i for i in rows if lab[i]["answer"] == "key" and home_of(lab[i]) == PC[ck[i].split()[0]] and lab[i]["mode"] == ck[i].split()[1]]
                home = [i for i in rows if home_of(lab[i]) == PC[ck[i].split()[0]]]
                print(f"check songs, {who} labeller: key right {pct(len(right), len(rows))}; home note right {pct(len(home), len(rows))}")
    agreed, third = [], []
    for i in songs:
        a, b = A[i], B[i]
        if a["answer"] == b["answer"] == "key" and home_of(a) == home_of(b) and a["mode"] == b["mode"]:
            agreed.append((i, "key", NOTE[home_of(a)], a["mode"], "", lower(a, b)))
        elif a["answer"] == b["answer"] == "other-mode" and home_of(a) == home_of(b) and a.get("third") == b.get("third"):
            agreed.append((i, "other-mode", NOTE[home_of(a)], mode_of(a) or "", a.get("third", ""), lower(a, b)))
        elif a["answer"] == b["answer"] and a["answer"] in ("changes", "cannot-tell"):
            agreed.append((i, a["answer"], "", "", "", lower(a, b)))
        else: third.append(i)
    out_path = out_path or "agreed.csv"
    with open(out_path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "answer", "home", "mode", "third", "confidence"]); w.writerows(agreed)
    tp = os.path.splitext(out_path)[0] + "_third_listener.csv"
    with open(tp, "w", newline="") as f:
        f.write("id,file\n")
        for i in third: f.write(f"{i},{i}.mp3\n")
    print(f"agreed: {len(agreed)} -> {out_path}; for a third listener: {len(third)} -> {tp}")

CONF = ["", "guess", "fairly sure", "sure"]
def lower(a, b):
    """the lower of two confidences (none given counts lowest)"""
    return min(a.get("confidence") or "", b.get("confidence") or "", key=lambda c: CONF.index(c) if c in CONF else 0)

if __name__ == "__main__":
    a = sys.argv[1:]
    def opt(flag, d, cast=str):
        return cast(a[a.index(flag) + 1]) if flag in a else d
    if not a: sys.exit(__doc__)
    if a[0] == "survey": main_survey(a[1])
    elif a[0] == "lists": main_lists(a[1])
    elif a[0] == "fetch": main_fetch(a[1], a[2], opt("--n", 30, int), opt("--with-checks", 0, int), opt("--seed", 1, int))
    elif a[0] == "pick":
        pos = [x for x in a[1:] if not x.startswith("--") and a[a.index(x) - 1] not in ("--n", "--share")]
        main_pick(pos[0], pos[1:], opt("--n", 2000, int), opt("--share", 0.5, float))
    elif a[0] == "compare": main_compare(a[1], a[2], opt("--checks", None), opt("--out", None))
    else: sys.exit(__doc__)
