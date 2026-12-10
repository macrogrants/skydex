"""Streamed transit search of one QLP sector (dwarfs at |b| > 20 deg), CPU-bound, nothing but small CSVs written to disk.
Per batch of 300 TIC IDs (fixed random order): TIC-8.2 lookup at MAST -> keep stars with TIC radius <= 1.5 Rsun and |b| > 20 deg ->
fetch each QLP FITS file in memory (4 connections) -> Transit Least Squares on the real and the mirrored flux plus the single-event
search (4 worker processes) -> one row per star in results.csv. Every star gets a row in meta.csv saying whether and why it was skipped.
Stops if free disk falls below 1.5 GB. Resumable.
Usage: local_run.py <sector> [max_batches]"""
import sys, os, re, io, csv, json, time, random, shutil, threading, queue, warnings
import numpy as np, requests
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor, wait, FIRST_COMPLETED
warnings.filterwarnings("ignore")
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) research-script"}
SECTOR = int(sys.argv[1]); MAXB = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 9
BASE = "https://archive.stsci.edu/hlsps/qlp/"
SCRIPT = BASE + "download_scripts/hlsp_qlp_tess_ffi_s%04d_tess_v01_llc-fits.sh" % SECTOR
RMAX, BMIN, BATCH, MIN_FREE_KB = 1.5, 20.0, 300, 1500000
MCOLS = ["tic", "ra", "dec", "gallat", "tmag", "teff", "rad", "mass", "lumclass", "gaia_dr2", "select"]
RCOLS = ["tic", "status", "npts"] + [p + c for p in ("", "inv_") for c in ("P", "t0", "dur", "depth", "sde", "snr", "ntr", "oe", "sec_sigma", "min_tr", "mean_tr", "dur_ratio", "se_snr", "se_width", "se_t", "se_depth", "se_snr2")]
def path(tic):
    s = "%016d" % tic
    return "s%04d/%s/%s/%s/%s/hlsp_qlp_tess_ffi_s%04d-%s_tess_v01_llc.fits" % (SECTOR, s[0:4], s[4:8], s[8:12], s[12:16], SECTOR, s)
def id_list():
    fn = "tics_s%04d.txt" % SECTOR
    if not os.path.exists(fn):
        ids = []; tail = ""
        with requests.get(SCRIPT, headers=UA, stream=True, timeout=120) as r:
            r.raise_for_status()
            for b in r.iter_content(1 << 20):
                t = tail + b.decode("ascii", "replace"); k = t.rfind("\n"); tail = t[k + 1:]
                ids += [int(x) for x in re.findall(r"--output '[^']*-(\d{16})_tess_v01_llc\.fits'", t[:k + 1])]
        ids += [int(x) for x in re.findall(r"--output '[^']*-(\d{16})_tess_v01_llc\.fits'", tail)]
        n_expected = int(requests.head(SCRIPT, headers=UA, timeout=60).headers["Content-Length"])
        ids = sorted(set(ids)); random.Random(SECTOR).shuffle(ids)
        open(fn + ".tmp", "w").write("\n".join(map(str, ids)) + "\n"); os.rename(fn + ".tmp", fn)
        open("n_listed.txt", "w").write("%d light curves listed in %s (%d bytes)\n" % (len(ids), SCRIPT, n_expected))
    return [int(x) for x in open(fn).read().split()]
def tic_lookup(ids):
    req = {"service": "Mast.Catalogs.Filtered.Tic", "format": "json", "params": {"columns": "*", "filters": [{"paramName": "ID", "values": [str(i) for i in ids]}]}}
    for k in range(4):
        try:
            r = requests.post("https://mast.stsci.edu/api/v0/invoke", data={"request": json.dumps(req)}, headers=UA, timeout=240)
            j = r.json()
            if r.status_code == 200 and j.get("status") == "COMPLETE": return {int(d["ID"]): d for d in j["data"]}
        except Exception as e: pass
        time.sleep(10 * (k + 1))
    return None
_tl = threading.local()
def sess():
    """one keep-alive connection per download thread (4 in all)"""
    if not hasattr(_tl, "s"): _tl.s = requests.Session()
    return _tl.s
def head(tic):
    """Star parameters from the primary header of the QLP file (first 8640 bytes only), used where the TIC service is too slow.
    The header carries the TIC-8 radius, Teff and Tmag; the galactic latitude is computed from RA_OBJ, DEC_OBJ."""
    from astropy.io import fits
    for k in range(3):
        try:
            r = sess().get(BASE + path(tic), headers={**UA, "Range": "bytes=0-8639"}, timeout=60)
            if r.status_code in (200, 206):
                h = fits.Header.fromstring(r.content[:8640].decode("ascii", "replace"))
                ra, dec = float(h["RA_OBJ"]), float(h["DEC_OBJ"])
                a, d_ = np.radians(ra), np.radians(dec)
                gb = float(np.degrees(np.arcsin(np.sin(d_) * np.sin(np.radians(27.12825)) + np.cos(d_) * np.cos(np.radians(27.12825)) * np.cos(a - np.radians(192.85948)))))
                g = lambda key: (float(h[key]) if isinstance(h.get(key), (int, float)) and np.isfinite(h.get(key)) else None)
                return tic, dict(ra=ra, dec=dec, gallat=gb, Tmag=g("TESSMAG"), Teff=g("TEFF"), rad=g("RADIUS"), mass=None, lumclass="", GAIA="")
            if r.status_code == 404: return tic, None
        except Exception as e: _tl.s = requests.Session()
        time.sleep(2 + 3 * k)
    return tic, {"failed": True}
def fetch(tic):
    from astropy.io import fits
    err = None
    for k in range(3):
        try:
            r = sess().get(BASE + path(tic), headers=UA, timeout=90)
            if r.status_code == 200:
                with fits.open(io.BytesIO(r.content)) as h:
                    d = h[1].data; q = np.asarray(d["QUALITY"]) == 0
                    return tic, np.asarray(d["TIME"], "f8")[q], np.asarray(d["DET_FLUX"], "f4")[q], None
            err = "http %d" % r.status_code
            if r.status_code == 404: break
        except Exception as e:
            err = repr(e)[:80]; _tl.s = requests.Session()
        time.sleep(3 + 4 * k)
    return tic, None, None, err
def init_worker():
    os.nice(10)
def analyse(tic, R, t, f):
    import core, tlscore
    row = dict(tic=tic, status="ok", npts=len(t))
    try:
        c = core.clean(t, f)
        if c is None: row["status"] = "short"; return row
        tb, fb = core.binlc(c[0], c[1])
        for tag, sign in (("", 1), ("inv_", -1)):
            row.update({tag + a: b for a, b in tlscore.tls_one(tb, fb, R, sign).items()})
            s = tlscore.single(tb, fb if sign > 0 else 2.0 - fb)
            if s: row.update({tag + a: b for a, b in s.items()})
    except Exception as e:
        row["status"] = "err:" + repr(e)[:80].replace(",", ";")
    return row
if __name__ == "__main__":
    ids = id_list()
    done = set()
    if os.path.exists("meta.csv"): done = {int(r["tic"]) for r in csv.DictReader(open("meta.csv"))}
    have = set()
    if os.path.exists("results.csv"): have = {int(r["tic"]) for r in csv.DictReader(open("results.csv"))}
    mf = open("meta.csv", "a", newline=""); mw = csv.DictWriter(mf, fieldnames=MCOLS, extrasaction="ignore")
    rf = open("results.csv", "a", newline=""); rw = csv.DictWriter(rf, fieldnames=RCOLS, restval="", extrasaction="ignore")
    if not done: mw.writeheader()
    if not have: rw.writeheader()
    # stars selected in an earlier run but never finished are re-done
    redo = []
    if done:
        redo = [(int(r["tic"]), float(r["rad"])) for r in csv.DictReader(open("meta.csv")) if r["select"] == "dwarf" and int(r["tic"]) not in have]
    print("sector %d: %d listed, %d already looked up, %d searched, %d to redo" % (SECTOR, len(ids), len(done), len(have), len(redo)), flush=True)
    t0 = time.time(); nsearched = 0; nfail = 0
    Q = queue.Queue(maxsize=24)
    def producer():
        """TIC lookups and downloads, kept ahead of the workers through a bounded queue (at most 24 light curves waiting in memory)."""
        nb = 0; lookfail = 0; stop = "sector_done"
        try:
            with ThreadPoolExecutor(4) as dl:
                def push(sel):
                    R = dict(sel)
                    for tic, t, f, err in dl.map(fetch, [x[0] for x in sel]):
                        Q.put(("lc", tic, R[tic], t, f, err))
                if redo: push(redo)
                todo = [i for i in ids if i not in done]
                LQ = queue.Queue(maxsize=3)          # TIC lookups run ahead in their own thread so the 4 download connections never wait for them
                def looker():
                    for c in range(0, len(todo), BATCH):
                        b = todo[c:c + BATCH]; LQ.put((b, dict(dl.map(head, b)) if os.environ.get("D6_HEADER") else tic_lookup(b)))
                    LQ.put((None, None))
                threading.Thread(target=looker, daemon=True).start()
                while True:
                    if nb >= MAXB: stop = "max_batches"; break
                    free = shutil.disk_usage(os.environ.get("D6_DISK", "/tmp")).free // 1024
                    if free < MIN_FREE_KB:
                        open("STOPPED_DISK", "w").write("%s free %d KB\n" % (time.strftime("%Y-%m-%dT%H:%M:%S"), free)); stop = "disk"; break
                    b, T = LQ.get()
                    if b is None: break
                    if T is None:
                        lookfail += 1; open("lookup_failed.txt", "a").write(" ".join(map(str, b)) + "\n"); Q.put(("log", "TIC lookup failed for a batch (%d in a row)" % lookfail))
                        if lookfail >= 5: stop = "tic_lookup_failures"; break
                        continue
                    lookfail = 0; sel = []
                    for i in b:
                        d = T.get(i)
                        if d is None: mw.writerow(dict(tic=i, select="not_in_tic")); continue
                        if d.get("failed"): mw.writerow(dict(tic=i, select="header_failed")); continue
                        R, gb = d.get("rad"), d.get("gallat")
                        s = "no_radius" if not R or R <= 0 else ("not_dwarf" if R > RMAX else ("low_lat" if gb is None or abs(gb) <= BMIN else "dwarf"))
                        mw.writerow(dict(tic=i, ra=d.get("ra"), dec=d.get("dec"), gallat=gb, tmag=d.get("Tmag"), teff=d.get("Teff"), rad=R, mass=d.get("mass"), lumclass=d.get("lumclass"), gaia_dr2=d.get("GAIA"), select=s))
                        if s == "dwarf": sel.append((i, float(R)))
                    mf.flush(); push(sel); nb += 1
                    Q.put(("log", "batch %d  dwarfs %d/%d  free %.2f GB" % (nb, len(sel), len(b), free / 1e6)))
        except Exception as e:
            stop = "producer_error: " + repr(e)[:200]
        Q.put(("stop", stop))
    th = threading.Thread(target=producer, daemon=True); th.start()
    stop = None
    with ProcessPoolExecutor(int(os.environ.get("D6_WORKERS", "4")), initializer=init_worker) as pp:
        pend = set()
        def drain(block_until):
            global nsearched
            while len(pend) > block_until:
                d, _ = wait(pend, return_when=FIRST_COMPLETED)
                for fu in d:
                    pend.discard(fu)
                    try: rw.writerow(fu.result())
                    except Exception as e: rw.writerow(dict(tic=getattr(fu, "tic", -1), status="worker_error:" + repr(e)[:60].replace(",", ";")))
                    nsearched += 1
                rf.flush()
        while True:
            it = Q.get()
            if it[0] == "stop": stop = it[1]; break
            if it[0] == "log": print("%s  searched %d  download failures %d  %.0f s" % (it[1], nsearched, nfail, time.time() - t0), flush=True); continue
            _, tic, R, t, f, err = it
            if t is None: rw.writerow(dict(tic=tic, status="download_failed:" + str(err).replace(",", ";"))); nfail += 1; continue
            fu = pp.submit(analyse, tic, R, t, f); fu.tic = tic; pend.add(fu); drain(11)
        drain(0)
    mf.close(); rf.close()
    print("STOP reason:", stop, " searched this run", nsearched, flush=True)
    if stop == "sector_done": open("SECTOR_DONE", "w").write(time.strftime("%Y-%m-%dT%H:%M:%S"))
    print("exit", flush=True)
