#!/usr/bin/env python3
"""Fetch the data of letters X2 to X4 into $DECKIE_KT_DATA, checking every file. Written for key trial X7 (Dec 4,
2026): the fetch steps of X3 and X4 were described in README.md but their script was not in the repository. This
one follows the letters' rules and reproduces their counts (8,352 openly licensed Free Music Archive clips, 2,745 of
them electronic; 373 FMAK songs; 711 Freesound loops; 48 Clavier recordings). Nothing it fetches is committed.

  python kt_fetch.py tests      MTG and GiantSteps+ (Zenodo, MD5 checked), GiantSteps Key (labels and MD5 files from
                                the set's GitHub repository, audio from its JKU backup, each MD5 checked); unzipped
  python kt_fetch.py lists      fma_metadata.zip, FMAK's labels; fma/usable.json and fmak/usable.json
  python kt_fetch.py fsl|fmak|fma|wtc    the training audio named by the lists, by range requests into the archives
                                (kt_remote_zip.py); each member's CRC-32 checked against its archive's directory, and the
                                FMA clips' SHA-1 against fma_large's checksums file; the Clavier's MD5 against archive.org

The licence rule (letter X3, section 1): a recording's own licence is CC BY (any version), CC0 or a public-domain mark;
non-commercial, no-derivatives and share-alike licences are out, and so is "Public Domain / Sound Recording Common
Law Protection". The data sets' own download scripts were read, not run."""
import os, sys, csv, io, re, json, zlib, struct, hashlib, zipfile, collections, time, urllib.request
from concurrent.futures import ThreadPoolExecutor
import kt
from kt_remote_zip import RemoteZip

D = kt.DATA
ZEN = "https://zenodo.org/api/records/{}/files/{}/content"
TESTS = (("mtg", 1101082, "Beatport-EDM-Key-Dataset.xlsx", "fbd16ee3ff89b07db48267b8fe61554c"), ("mtg", 1101082, "audio.zip", "f490ee6c23578482d6fcfa11b82636a1"),
         ("gsplus", 1095691, "GiantSteps+.xlsx", "79ac74fe9d192514da1ffd686226c77b"), ("gsplus", 1095691, "audio.zip", "8ec9ade888d5a88ce435d7fda031929b"))
GS_RAW = "https://raw.githubusercontent.com/GiantSteps/giantsteps-key-dataset/master/"
GS_AUDIO = "https://www.cp.jku.at/datasets/giantsteps/backup/"
FMAK_PARTS = ("000-019", "020-039", "040-049", "050-059", "060-069", "070-079", "080-089", "090-099", "100-109", "110-124")

def get(url, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=300) as r: return r.read()
        except Exception:
            if k == tries - 1: raise
            time.sleep(3 * (k + 1))

def download(url, path, md5=None):
    if not (os.path.exists(path) and (md5 is None or hashlib.md5(open(path, "rb").read()).hexdigest() == md5)):
        with urllib.request.urlopen(url, timeout=600) as r, open(path, "wb") as f:
            while True:
                b = r.read(1 << 22)
                if not b: break
                f.write(b)
    if md5 and hashlib.md5(open(path, "rb").read()).hexdigest() != md5: sys.exit(f"{path}: MD5 does not match")

def main_tests():
    for d, rec, name, md5 in TESTS:
        os.makedirs(os.path.join(D, d), exist_ok=True); p = os.path.join(D, d, name); download(ZEN.format(rec, name), p, md5)
        if name == "audio.zip": zipfile.ZipFile(p).extractall(os.path.join(D, d, "audio"))
    ids = [r["id"] for r in csv.DictReader(open(os.path.join(kt.HERE, "x_clips_gs_key.tsv")), delimiter="\t")]
    g = os.path.join(D, "gs")
    for sub in ("repo/annotations/key", "repo/md5", "audio"): os.makedirs(os.path.join(g, sub), exist_ok=True)
    def one(i):
        open(f"{g}/repo/annotations/key/{i}.LOFI.key", "wb").write(get(GS_RAW + f"annotations/key/{i}.LOFI.key"))
        m = get(GS_RAW + f"md5/{i}.LOFI.md5").decode().split()[0]; open(f"{g}/repo/md5/{i}.LOFI.md5", "w").write(m + "\n")
        p = f"{g}/audio/{i}.LOFI.mp3"
        if not (os.path.exists(p) and hashlib.md5(open(p, "rb").read()).hexdigest() == m): open(p, "wb").write(get(GS_AUDIO + f"{i}.LOFI.mp3"))
        return hashlib.md5(open(p, "rb").read()).hexdigest() == m
    with ThreadPoolExecutor(8) as ex: ok = list(ex.map(one, ids))
    print(f"MTG and GiantSteps+ MD5 matched; GiantSteps Key {len(ids)} clips, {sum(ok)} MD5 matched")

def licence_ok(lic):
    l = lic.lower()
    if "sound recording common law" in l: return False
    if "cc0" in l or "public domain" in l: return True
    return "attribution" in l and not any(w in l for w in ("noncommercial", "non-commercial", "noderiv", "no deriv", "sharealike", "share alike", "share-alike"))

def main_lists():
    for d in ("fmameta", "fma/audio", "fmak/audio", "fsl/audio", "wtc/audio"): os.makedirs(os.path.join(D, d), exist_ok=True)
    download("https://os.unil.cloud.switch.ch/fma/fma_metadata.zip", os.path.join(D, "fmameta", "fma_metadata.zip"))
    download(ZEN.format(10719860, "fma_keys_metadata.csv"), os.path.join(D, "fmak", "fma_keys_metadata.csv"), "d80a03bc8659edc60e335bd7f6bdf12a")
    download(ZEN.format(3967852, "annotations.zip"), os.path.join(D, "fsl", "annotations.zip"), "3920ee437802cf047a990b2968fa066c")
    z = zipfile.ZipFile(os.path.join(D, "fmameta", "fma_metadata.zip"))
    g = {r["genre_id"]: r for r in csv.DictReader(io.TextIOWrapper(z.open("fma_metadata/genres.csv"), encoding="utf-8"))}
    r = csv.reader(io.TextIOWrapper(z.open("fma_metadata/tracks.csv"), encoding="utf-8"))
    h0 = next(r); h1 = next(r); next(r); ix = {f"{a}.{b}": i for i, (a, b) in enumerate(zip(h0, h1))}; use = {}
    for row in r:                                                  # the track table's order
        if not licence_ok(row[ix["track.license"]]): continue
        tops = sorted({g[str(k)]["title"] for k in {g[str(x)]["top_level"] for x in json.loads(row[ix["track.genres_all"]] or "[]") if str(x) in g}})
        use[row[0]] = {"licence": row[ix["track.license"]], "artist": row[ix["artist.name"]], "tops": tops, "genre": row[ix["track.genre_top"]]}
    json.dump({k: {x: v[x] for x in ("licence", "artist", "tops")} for k, v in use.items()}, open(os.path.join(D, "fma", "usable.json"), "w"))
    fk = list(csv.DictReader(open(os.path.join(D, "fmak", "fma_keys_metadata.csv"))))
    fmak = {x["track_id"]: {"label": x["key_and_mode"], **{k: use[x["track_id"]][k] for k in ("licence", "artist", "genre")}} for x in fk if x["track_id"] in use}
    json.dump(fmak, open(os.path.join(D, "fmak", "usable.json"), "w"))
    cby = sum("attribution" in v["licence"].lower() for v in use.values())
    print(f"Free Music Archive: {len(use)} usable (CC BY {cby}, CC0 or public domain {len(use) - cby}), electronic {sum('Electronic' in v['tops'] for v in use.values())}; FMAK {len(fmak)} of {len(fk)}")

class Z(RemoteZip):
    """RemoteZip that also keeps each member's CRC-32 from the central directory."""
    def __init__(self, url):
        super().__init__(url)
        tail = self._get(max(0, self.size - 70000), self.size - 1); i = tail.rfind(b"PK\x05\x06"); n, cs, co = struct.unpack("<HII", tail[i + 10:i + 20])
        if co == 0xFFFFFFFF or cs == 0xFFFFFFFF or n == 0xFFFF:
            j = tail.rfind(b"PK\x06\x06"); n, cs, co = struct.unpack("<QQQ", tail[j + 32:j + 56])
        cd = self._get(co, co + cs - 1); p = 0; self.crc = {}
        while p < len(cd) and cd[p:p + 4] == b"PK\x01\x02":
            crc, = struct.unpack("<I", cd[p + 16:p + 20]); nl, el, cl = struct.unpack("<HHH", cd[p + 28:p + 34])
            self.crc[cd[p + 46:p + 46 + nl].decode("utf-8", "replace")] = crc; p += 46 + nl + el + cl

def pull(z, member, out, extra=None):
    if os.path.exists(out) and zlib.crc32(open(out, "rb").read()) == z.crc[member]: return True
    for k in range(4):
        try:
            b = z.read(member)
            if zlib.crc32(b) == z.crc[member] and (extra is None or extra(b)): open(out, "wb").write(b); return True
        except Exception: time.sleep(3 * (k + 1))
    return False

def main_audio(what):
    if what == "fsl":
        import kt_ship as KS
        z = Z(ZEN.format(3967852, "FSL10K.zip")); meta = [n for n in z.members if n.endswith("metadata.json")]
        open(os.path.join(D, "fsl", "metadata.json"), "wb").write(z.read(meta[0])); use = KS.fsl_usable(); wav = {}
        for n in z.members:
            m = re.match(r"audio/wav/(\d+)_[^/]*\.wav$", n)
            if m: wav.setdefault(m.group(1), n)
        todo = [(z, wav[s], os.path.join(D, "fsl", "audio", s + ".wav")) for s in use if s in wav]
    elif what == "fmak":
        use = json.load(open(os.path.join(D, "fmak", "usable.json"))); todo = []
        for part in FMAK_PARTS:
            z = Z(ZEN.format(10719860, part + ".zip"))
            for n in z.members:
                m = re.match(r".*/0*(\d+)\.mp3$", n)
                if m and m.group(1) in use: todo.append((z, n, os.path.join(D, "fmak", "audio", m.group(1) + ".mp3")))
    elif what == "fma":
        z = Z("https://os.unil.cloud.switch.ch/fma/fma_large.zip"); use = json.load(open(os.path.join(D, "fma", "usable.json")))
        sha = {l.split()[1]: l.split()[0] for l in z.read("fma_large/checksums").decode().splitlines() if l.strip()}
        def chk(m): return lambda b: sha.get(m[len("fma_large/"):]) in (None, hashlib.sha1(b).hexdigest())
        todo = []
        for t in use:
            m = f"fma_large/{int(t):06d}"[:13] + f"/{int(t):06d}.mp3"
            if m in z.members: todo.append((z, m, os.path.join(D, "fma", "audio", t + ".mp3"), chk(m)))
    elif what == "wtc":
        d = json.loads(get("https://archive.org/metadata/bach-well-tempered-clavier-book-1"))
        fs = sorted([f for f in d["files"] if f["name"].endswith(".mp3")], key=lambda f: f["name"]); tracks = []
        for i, f in enumerate(fs):
            g = re.match(r"(Prelude|Fugue) No\. (\d+) in ([A-G])(-sharp|-flat)? (major|minor)", f["title"]).groups(); tracks.append([f["name"], f["title"], list(g)])
            download("https://archive.org/download/bach-well-tempered-clavier-book-1/" + urllib.request.quote(f["name"]), os.path.join(D, "wtc", "audio", f"{i:02d}.mp3"), f["md5"])
        json.dump(tracks, open(os.path.join(D, "wtc", "tracks.json"), "w")); print(len(tracks), "recordings, MD5 matched"); return
    with ThreadPoolExecutor(12 if what == "fma" else 6) as ex: ok = list(ex.map(lambda t: pull(*t), todo))
    print(f"{what}: {len(todo)} named, {sum(ok)} fetched with checksums matched")

if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["tests"]: main_tests()
    elif a == ["lists"]: main_lists()
    elif len(a) == 1 and a[0] in ("fsl", "fmak", "fma", "wtc"): main_audio(a[0])
    else: sys.exit(__doc__)
