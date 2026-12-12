"""Task 8: index of every prism/grism exposure that has Level-2 products in the public bucket, with per-detector footprints.
MAST CAOM is NOT complete for these (programs 1012, 1015, 1084, 1061 dispersed exposures are missing there), so the coverage
search needs its own index.  For each dispersed exposure ONE _wcs.asdf is read (lowest-numbered detector: start time, exposure
time, pointing, s_region).  The footprints of the other 17 detectors are predicted by rotating a rigid 18-detector template
(the s_regions of one complete imaging exposure of program 1062) on the sphere so that the template polygon of the read detector
lands on its actual polygon (Kabsch fit of the 4 corner unit vectors).  The prediction is tested here on complete exposures at
other rolls (printed: worst corner error in arcsec) and every hit is later confirmed with the detector's own WCS by spec_coverage.py.
Output: work/transients2/spec/dispersed_index.csv   (exposure, program, element, start, exptime, pointing, det, s_region_pred)
usage: spec_build_index.py"""
import re, io, os, sys, warnings, numpy as np, pandas as pd, requests, asdf
warnings.simplefilter("ignore")
W = "work/transients2/spec"; B = "https://stpubdata.s3.amazonaws.com/"; UA = {"User-Agent": "python-requests"}

def vec(ra, dec):
    ra, dec = np.radians(ra), np.radians(dec); return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
def radec(v):
    return np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360, np.degrees(np.arcsin(v[:, 2] / np.linalg.norm(v, axis=1)))
def poly(s):
    return np.array(re.findall(r"[-+]?\d+\.\d+(?:[eE][-+]?\d+)?", s), float).reshape(-1, 2)
def kabsch(P, Q):
    """rotation R with R @ P_i ~ Q_i (unit vectors; includes the origin implicitly, so a proper rotation about the sphere centre)"""
    H = P.T @ Q; U, S, Vt = np.linalg.svd(H); d = np.sign(np.linalg.det(Vt.T @ U.T)); return Vt.T @ np.diag([1, 1, d]) @ U.T

fp = pd.read_csv("work/transients/cat/1062/footprints.csv")
texp = "r0106201001001005001_0001"; T = {int(r.det): vec(*poly(r.s_region).T) for r in fp[fp.exp == texp].itertuples()}
assert len(T) == 18
def predict(det, s_region):
    R = kabsch(T[det], vec(*poly(s_region).T)); return {d: np.c_[radec((R @ v.T).T)] for d, v in T.items()}
# test on other complete exposures (other rolls / pointings / epochs)
worst = 0
for e in ("r0106202002001005002_0001", "r0106202001001001001_0001", "r0106201002001007002_0002"):
    f = fp[fp.exp == e]; a = f[f.det == f.det.min()].iloc[0]; P = predict(int(a.det), a.s_region)
    for r in f.itertuples():
        q = poly(r.s_region); d = np.hypot((P[int(r.det)][:, 0] - q[:, 0]) * np.cos(np.radians(q[:, 1])), P[int(r.det)][:, 1] - q[:, 1]).max() * 3600; worst = max(worst, d)
print("template test on 3 complete imaging exposures of program 1062: worst corner error %.2f arcsec" % worst, flush=True)

rows = []
for l in open("data/index/keys.tsv"):
    k = l.split("\t", 1)[0]; m = re.match(r"roman/public/(\d+)/L2/(r\d{19}_\d{4})_wfi(\d\d)_(prism|grism)_wcs\.asdf$", k)
    if m: rows.append((m.group(1), m.group(2), int(m.group(3)), m.group(4), k))
K = pd.DataFrame(rows, columns=["prog", "exp", "det", "el", "key"]); E = K.sort_values("det").groupby(["exp", "el"]).agg(prog=("prog", "first"), det=("det", "first"), key=("key", "first"), ndet=("det", "nunique"), dets=("det", lambda v: ",".join(map(str, sorted(v))))).reset_index()
print("dispersed exposures with L2 products in the bucket: %d (%d detector files); per program:" % (len(E), len(K)), E.groupby(["prog", "el"]).size().to_dict(), flush=True)
OUT = W + "/dispersed_index.csv"; cache = W + "/dispersed_index_hdr.csv"
H = pd.read_csv(cache, dtype={"prog": str}) if os.path.exists(cache) else pd.DataFrame(columns=["exp", "el"])
done = set(zip(H.exp, H.el)); new = []
s = requests.Session(); s.headers.update(UA)
for i, r in enumerate(E.itertuples()):
    if (r.exp, r.el) in done: continue
    for attempt in range(4):
        try:
            x = s.get(B + r.key, timeout=120); x.raise_for_status()
            with asdf.open(io.BytesIO(x.content)) as af:
                m = af["roman"]["meta"]
                new.append(dict(exp=r.exp, el=r.el, prog=r.prog, det=r.det, start=str(m["exposure"]["start_time"]), exptime=float(m["exposure"]["effective_exposure_time"]),
                                ra_ref=float(m["wcsinfo"]["ra_ref"]), dec_ref=float(m["wcsinfo"]["dec_ref"]), roll_ref=float(m["wcsinfo"]["roll_ref"]), s_region=str(m["wcsinfo"]["s_region"]), dets=r.dets))
            break
        except Exception as e:
            if attempt == 3: print("FAILED", r.key, repr(e)[:100], flush=True)
    if len(new) % 200 == 0 and new:
        pd.concat([H, pd.DataFrame(new)], ignore_index=True).to_csv(cache, index=False); print("  %d / %d" % (i + 1, len(E)), flush=True)
H = pd.concat([H, pd.DataFrame(new)], ignore_index=True); H.to_csv(cache, index=False)
out = []
for r in H.itertuples():
    try: P = predict(int(r.det), r.s_region)
    except Exception as e: print("bad s_region", r.exp, r.s_region[:60]); continue
    have = set(map(int, str(r.dets).split(",")))
    for d, q in P.items():
        if d in have: out.append(dict(exposure="%s_wfi%02d_%s" % (r.exp, d, r.el), program=int(r.prog), detector="WFI%02d" % d, element=r.el.upper(), start_utc=r.start[:19], exptime_s=r.exptime,
                                      ra_ref=r.ra_ref, dec_ref=r.dec_ref, roll_ref=r.roll_ref, s_region_pred="POLYGON ICRS " + " ".join("%.7f %.7f" % (a, b) for a, b in q)))
pd.DataFrame(out).to_csv(OUT, index=False); print("index written: %d detector-exposures of %d exposures" % (len(out), len(H)))
