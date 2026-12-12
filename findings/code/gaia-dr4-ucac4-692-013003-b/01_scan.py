"""Scan Gaia DR4 by source_id HEALPix ranges (level 3, splitting on timeout) for
 (pool) faint-companion candidates: 3.5<=plx<=14, plx/err>=3, no DR3 probable match with a parallax
 (prim) primaries: 5<plx<=10, plx/err>10, unreliable_astrometry not true (D15).
usage: python3 01_scan.py pool|prim"""
import sys, os, time, urllib.request, urllib.parse, concurrent.futures as cf
BASE = "https://gea.esac.esa.int/tap-server/tap/sync"
UA = {"User-Agent": "skydex-client"}
KIND = sys.argv[1]
COLS = ("g.source_id, g.ra, g.dec, g.ref_epoch, g.parallax, g.parallax_error, g.pmra, g.pmra_error, g.pmdec, g.pmdec_error, "
        "g.phot_g_mean_mag, g.bp_rp, g.ruwe, g.visibility_periods_used, g.unreliable_astrometry, g.astrometric_excess_noise")
def adql(lo, hi):
    if KIND == "pool":
        return (f"SELECT {COLS}, n.dr3_source_id, n.angular_distance AS nb_dist FROM gaiadr4.gaia_source g "
                "LEFT JOIN gaiadr4.dr3_neighbourhood n ON (n.source_id=g.source_id AND n.probable_match='true') "
                "LEFT JOIN gaiadr3.gaia_source d3 ON d3.source_id=n.dr3_source_id "
                f"WHERE g.source_id>={lo} AND g.source_id<{hi} AND g.parallax>=3.5 AND g.parallax<=14 AND g.parallax_over_error>=3 AND d3.parallax IS NULL")
    return (f"SELECT {COLS} FROM gaiadr4.gaia_source g WHERE g.source_id>={lo} AND g.source_id<{hi} "
            "AND g.parallax>5 AND g.parallax<=10 AND g.parallax_over_error>10 AND (g.unreliable_astrometry IS NULL OR g.unreliable_astrometry='false')")
def fetch(level, pix):
    w = (4 ** (12 - level)) * 34359738368
    out = f"chunks/{KIND}_L{level}_{pix}.csv"
    if os.path.exists(out) or os.path.exists(out + ".gz"): return [out]
    q = adql(pix * w, (pix + 1) * w)
    for attempt in range(2):
        try:
            d = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q, "MAXREC": 2000000}).encode()
            txt = urllib.request.urlopen(urllib.request.Request(BASE, data=d, headers=UA), timeout=200).read().decode()
            if txt.startswith("source_id"):
                open(out + ".tmp", "w").write(txt); os.rename(out + ".tmp", out); return [out]
            err = txt[:300]
        except Exception as e:
            err = str(e)
        if "timeout" in err.lower() or "408" in err or "aborted" in err.lower(): break
        time.sleep(5)
    if level >= 8: print("FAIL", level, pix, err[:200], flush=True); return []
    res = []
    for k in range(4): res += fetch(level + 1, pix * 4 + k)
    return res
def start(p):
    """start level per L3 pixel from primary-source density (pix_lat.csv); dense pixels skip levels that time out"""
    try:
        import pandas as pd
        t = pd.read_csv("pix_lat.csv").set_index("pix")
        n, b = t.nprim.get(p, 0), abs(t.b.get(p, 90))
    except Exception:
        return [(3, p)]
    L = 5 if n > 1700 else 4 if (n > 800 and b < 20) else 3
    return [(L, p * 4 ** (L - 3) + k) for k in range(4 ** (L - 3))]
def fetch_pix(p):
    res = []
    for L, q in start(p):
        # skip children whose parent/ancestor file already exists
        if any(os.path.exists(f"chunks/{KIND}_L{l}_{q // 4 ** (L - l)}.csv{z}") for l in range(3, L) for z in ("", ".gz")): continue
        res += fetch(L, q)
    return res
def order():
    if "sparse" in sys.argv:  # remaining pixels, least dense first
        import pandas as pd
        t = pd.read_csv("pix_lat.csv").sort_values("nprim")
        return [int(p) for p in t.pix]
    return range(767, -1, -1) if "rev" in sys.argv else range(768)
if __name__ == "__main__":
    t0 = time.time(); done = 0
    with cf.ThreadPoolExecutor(int(os.environ.get("NTHR", "4"))) as ex:
        for r in ex.map(fetch_pix, order()):
            done += 1
            if done % 50 == 0: print(done, round(time.time() - t0), flush=True)
    print("finished", round(time.time() - t0), flush=True)
