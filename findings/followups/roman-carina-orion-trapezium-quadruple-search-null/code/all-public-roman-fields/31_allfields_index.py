"""All-fields extension, step 1: one row per calibrated (L2) Roman exposure of the public release, with the sky position
and roll of its reference detector, so that the 18 detector outlines of every exposure can be laid down from a fixed
focal-plane template (32_allfields_footprints.py).

Sources, in this order: (1) the project's visit index work/transients/followup/CT1_third_roman_visits.csv (at most two
exposures per visit, detector WFI01); (2) the L2 indices of programs 1059 and 1083 made earlier (04_l2_index.py);
(3) for every other exposure in the bucket listing data/index/keys.tsv, the 51 KB `_wcs.asdf` companion of its first
detector is downloaded from the public bucket, read, and deleted (a row is kept, not the file).

Inputs : data/index/keys.tsv, the visit index, work/trapezium/l2_index_1059.csv, l2_index_1083.csv
Outputs: work/trapezium/allfields/exposures.csv, wcs_download_log.csv, focal_plane_template.json
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/31_allfields_index.py
"""
import os, sys, json, time, collections, warnings, tempfile
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tlib import *
import pandas as pd, requests, asdf
import qlog
from concurrent.futures import ThreadPoolExecutor
warnings.simplefilter("ignore")
AF = os.path.join(W, "allfields"); os.makedirs(AF, exist_ok=True)
B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "astro-research-script/1.0"}
SPEC = ("grism", "prism")


def polys(s): return np.array([float(x) for x in s.replace("POLYGON ICRS", "").split()]).reshape(-1, 2)
def rot(X, Y, roll):
    t = np.radians(roll); return X * np.cos(t) - Y * np.sin(t), X * np.sin(t) + Y * np.cos(t)


# ---- focal-plane template: corners of the 18 detectors in the roll-rotated tangent plane of each possible reference detector
d = pd.read_csv(os.path.join(W, "l2_index_1083.csv")); d["exp"] = d.file.str[:25]
g = d[d.exp == "r0108301001001001001_0001"]; assert len(g) == 18
TEMPLATE = {}
for r in g.itertuples():
    T = {}
    for q in g.itertuples():
        P = polys(q.s_region); X, Y = local_xy(P[:, 0], P[:, 1], r.ra_ref, r.dec_ref); T[q.det] = np.c_[rot(X, Y, r.roll_ref)].tolist()
    TEMPLATE[r.det] = T
json.dump(dict(source_exposure="r0108301001001001001_0001", frame="tangent plane at the reference detector's (ra_ref, dec_ref), rotated by roll_ref; arcsec",
               template=TEMPLATE), open(os.path.join(AF, "focal_plane_template.json"), "w"))

# ---- every L2 exposure in the bucket listing
E = collections.OrderedDict()
for line in open(os.path.join(ROOT, "data/index/keys.tsv")):
    k = line.split("\t", 1)[0]
    if "/L2/" in k and k.endswith("_cal.asdf"):
        b = os.path.basename(k); p = b.split("_")          # r<visit>_<exp>_wfiNN_<filter>_cal.asdf
        e = E.setdefault(b[:25], dict(prog=int(k.split("/")[2]), exp=b[:25], visit=b[:20], filt=p[3].lower(), dets=[], key0=None))
        e["dets"].append(p[2])
for e in E.values():
    e["dets"] = sorted(e["dets"]); e["ndet"] = len(e["dets"])
print(len(E), "L2 exposures in the listing;", sum(e["filt"] not in SPEC for e in E.values()), "with an imaging element", flush=True)

known = {}
v = pd.read_csv(os.path.join(ROOT, "work/transients/followup/CT1_third_roman_visits.csv"))
for r in v.itertuples():
    known[r.exp] = dict(refdet="wfi01", ra_ref=r.ra_ref, dec_ref=r.dec_ref, roll_ref=r.roll_ref, exposure_type=r.exposure_type, start=r.start, exptime=r.exptime, source="visit index")
for prog in (1059, 1083):
    d = pd.read_csv(os.path.join(W, "l2_index_%d.csv" % prog)); d["exp"] = d.file.str[:25]
    for r in d[d.det == "wfi01"].itertuples():
        if r.exp not in known:
            known[r.exp] = dict(refdet="wfi01", ra_ref=r.ra_ref, dec_ref=r.dec_ref, roll_ref=r.roll_ref, exposure_type="WFI_IMAGE", start=r.start, exptime=r.exptime, source="l2_index_%d" % prog)
prev = os.path.join(AF, "exposures.csv")
if os.path.exists(prev):
    for r in pd.read_csv(prev).itertuples():
        if r.exp not in known and r.source == "wcs.asdf" and np.isfinite(r.ra_ref):
            known[r.exp] = dict(refdet=r.refdet, ra_ref=r.ra_ref, dec_ref=r.dec_ref, roll_ref=r.roll_ref, exposure_type=r.exposure_type, start=r.start, exptime=r.exptime, source="wcs.asdf")
todo = [e for e in E.values() if e["exp"] not in known and e["filt"] not in SPEC]
print(len(known), "exposures already have a reference pointing;", len(todo), "wcs files to fetch", flush=True)
TMP = tempfile.mkdtemp(prefix="wcs_", dir=AF); dl = []


def one(e):
    det = e["dets"][0]
    k = "roman/public/%d/L2/%s_%s_%s_wcs.asdf" % (e["prog"], e["exp"], det, e["filt"])
    dest = os.path.join(TMP, os.path.basename(k))
    for a in range(5):
        try:
            r = requests.get(B + k, headers=UA, timeout=120); r.raise_for_status()
            open(dest, "wb").write(r.content); break
        except Exception as ex:
            if a == 4: return e["exp"], None, (k, 0, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), repr(ex)[:80])
            time.sleep(2)
    try:
        with asdf.open(dest) as af:
            m = af["roman"]["meta"]
            out = dict(refdet=str(m["instrument"]["detector"]).lower(), ra_ref=float(m["wcsinfo"]["ra_ref"]), dec_ref=float(m["wcsinfo"]["dec_ref"]), roll_ref=float(m["wcsinfo"]["roll_ref"]),
                       exposure_type=str(m["exposure"]["type"]), start=str(m["exposure"]["start_time"]), exptime=float(m["exposure"]["effective_exposure_time"]), source="wcs.asdf")
    except Exception as ex:
        out = None
    n = os.path.getsize(dest); os.remove(dest)
    return e["exp"], out, (k, n, time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "" if out else "unreadable")


t0 = time.time()
with ThreadPoolExecutor(10) as ex:
    for n, (exp, out, rec) in enumerate(ex.map(one, todo)):
        dl.append(rec)
        if out: known[exp] = out
        if n % 1000 == 0: print(n, "%.0fs" % (time.time() - t0), flush=True)
os.rmdir(TMP)
if dl:
    old = pd.read_csv(os.path.join(AF, "wcs_download_log.csv")) if os.path.exists(os.path.join(AF, "wcs_download_log.csv")) else None
    new = pd.DataFrame(dl, columns=["key", "bytes", "utc", "error"])
    pd.concat([old, new], ignore_index=True).to_csv(os.path.join(AF, "wcs_download_log.csv"), index=False)
    qlog.note("allfields_wcs_index", "GET of %d public `_wcs.asdf` files (51 KB each, one per exposure, first detector) from %sroman/public/<program>/L2/ to read the reference pointing; %d failed; "
              "files not kept; list in work/trapezium/allfields/wcs_download_log.csv" % (len(dl), B, sum(1 for x in dl if x[3])))
rows = []
for e in E.values():
    k = known.get(e["exp"], {})
    rows.append(dict(prog=e["prog"], visit=e["visit"], exp=e["exp"], filt=e["filt"], ndet=e["ndet"], dets=" ".join(x[3:] for x in e["dets"]), refdet=k.get("refdet"), ra_ref=k.get("ra_ref"), dec_ref=k.get("dec_ref"),
                     roll_ref=k.get("roll_ref"), exposure_type=k.get("exposure_type", "spectral element, not fetched" if e["filt"] in SPEC else None), start=k.get("start"), exptime=k.get("exptime"), source=k.get("source")))
X = pd.DataFrame(rows); X.to_csv(prev, index=False)
print(len(X), "rows;", X.exposure_type.value_counts(dropna=False).to_dict(), "| no pointing:", int(X.ra_ref.isna().sum()), "| sources:", X.source.value_counts(dropna=False).to_dict())
