"""D9: latent-image (persistence) check of every detection of the SH-R1020 objects of field r141 (RA 140.84 Dec +26.88; stares of
2026-10-24 and 2026-11-01), including the two 2026-10-24 tracks the parent entry added on 2026-12-12 under SH-R1020-051 and -060.
Same method as A16_latent_check.py (reference code/transients2/21_latent_check.py, read only): for each detection, the one and two
exposures taken before it (the stare's own exposures from data/index/exposures_1020.csv; before a stare's first exposure the last
two rows of the release-wide visit index), the L4 catalogue of the SAME detector for those exposures, sources within 6, 40 and
200 px of the detection's pixel with AB magnitude. A latent needs a saturated star (about AB 17 or brighter) on that pixel.
Signature tests per track: detected in exposure 1 of a visit; shift of the detector position between successive detections.
usage: D9_latent_r141.py [ids ...] (default: all 13 objects) -> work/satellite/D/D9_latent.csv, D9_latent.txt"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
import sys
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
sys.path.insert(0, "code")
import numpy as np, pandas as pd, s3util
from astropy.time import Time
W = "work/satellite/D"; RAD = 6.0; CD = W + "/latent"; os.makedirs(CD, exist_ok=True); pd.set_option("display.width", 250)
out = open(W + "/D9_latent.txt", "w")
def say(*a):
    s = " ".join(str(x) for x in a); print(s, flush=True); out.write(s + "\n")
IDS = ["SH-R1020-%s" % i for i in (sys.argv[1:] or ["048", "049", "050", "051", "053", "054", "055", "056", "057", "058", "059", "060", "061"])]
D = pd.read_csv("skydex_repo/findings/code/roman-1020-kbo-candidates/detections.csv"); D = D[D.id.isin(IDS)].copy()
D["mjd0"] = Time(list(D.exposure_start_utc), scale="utc").mjd; D["date"] = D.exposure_start_utc.str[:10]
X = pd.read_csv("data/index/exposures_1020.csv"); X["mjd0"] = Time(list(X.start), scale="utc").mjd
V = pd.read_csv("work/transients/followup/CT1_third_roman_visits.csv"); V["mjd0"] = Time(list(V.start), scale="utc").mjd
SEQ = {}
for date, g in D.groupby("date"):
    t0, t1 = g.mjd0.min() - 0.2, g.mjd0.max() + 0.2
    E = X[(X.mjd0 > t0) & (X.mjd0 < t1) & (np.abs(X.ra_ref - 140.84) < 1) & (np.abs(X.dec_ref - 26.88) < 1)].copy()
    E = pd.DataFrame(dict(prog="1020", exp=E.exp, filt=E.filt.str.lower(), start=E.mjd0)).sort_values("start")
    P = V[V.mjd0 < E.start.min() - 1e-4].sort_values("mjd0").tail(2)
    S = pd.concat([pd.DataFrame(dict(prog=P.prog.astype(str), exp=P.exp, filt=P.filt.str.lower(), start=P.mjd0)), E], ignore_index=True).sort_values("start").reset_index(drop=True)
    S["k"] = np.arange(len(S)); SEQ[date] = S
    say("%s: %d stare exposures (%s to %s); before the stare: %s" % (date, len(E), Time(E.start.min(), format="mjd").isot[:19], Time(E.start.max(), format="mjd").isot[:19],
        "; ".join("%s %s %s (%.0f min before)" % (r.prog, r.exp, r.filt, (E.start.min() - r.mjd0) * 1440) for r in P.itertuples())))
want = set().union(*[set(S.exp) for S in SEQ.values()]); keys = {}
for line in open("data/index/keys.tsv"):
    k = line.split("\t")[0]
    if k.endswith("_cat.parquet"):
        b = k.split("/")[-1]; e = b.split("_wfi")[0]
        if e in want: keys[(e, int(b.split("_wfi")[1][:2]))] = k
def cat(exp, det):
    k = keys.get((exp, det))
    if k is None: return None
    f = "%s/%s" % (CD, k.split("/")[-1])
    if not os.path.exists(f): s3util.get(k, f)
    return pd.read_parquet(f)
rows = []
for r in D.itertuples():
    S = SEQ[r.date]; j = np.argmin(np.abs(S.start - r.mjd0)); e = S.iloc[j]
    if abs(e.start - r.mjd0) > 30 / 86400.0: rows.append(dict(id=r.id, date=r.date, exp=None, status="exposure not identified")); continue
    for back in (1, 2):
        base = dict(id=r.id, date=r.date, exp=e.exp, filt=e.filt, det=r.detector, x=r.detector_x, y=r.detector_y, kron_ab=r.kron_ab_mag, back=back)
        if j - back < 0: rows.append(dict(base, status="no earlier exposure in the sequence")); continue
        p = S.iloc[j - back]; dt = (e.start - p.start) * 1440; base.update(prev=p.exp, prev_prog=p.prog, prev_filt=p.filt, min_before=round(dt, 1))
        if dt > 120: rows.append(dict(base, status="previous exposure more than 120 min earlier")); continue
        c = cat(p.exp, int(r.detector))
        if c is None: rows.append(dict(base, status="no catalogue for the previous exposure on this detector")); continue
        xc = "x_psf" if "x_psf" in c else "x_centroid"; yc = "y_psf" if "y_psf" in c else "y_centroid"; fl = c["kron_flux"] if "kron_flux" in c else c["psf_flux"]
        rr = np.hypot(c[xc] - r.detector_x, c[yc] - r.detector_y)
        ab = lambda m: round(31.4 - 2.5 * np.log10(max(float(fl[m].max()), 1e-3)), 2) if m.any() else np.nan
        rows.append(dict(base, status="ok", n_cat=len(c), n_within6=int((rr < RAD).sum()), brightest_ab_within6=ab(rr < RAD), nearest_px=round(float(rr.min()), 1),
                         brightest_ab_within40=ab(rr < 40), brightest_ab_within200=ab(rr < 200)))
R = pd.DataFrame(rows); R.to_csv(W + "/D9_latent.csv", index=False); ok = R[R.status == "ok"]
say("\nchecks made: %d (detection, predecessor) pairs for %d detections of %d tracks; not made: %s" % (len(ok), len(ok.groupby(["id", "exp"])), len(ok.groupby(["id", "date"])), R[R.status != "ok"].status.value_counts().to_dict()))
say("\nper track (id, date): detections, pairs checked, pairs with a catalogued source within 6 px, brightest AB within 6 / 40 / 200 px in a preceding exposure")
for (i, d), g in R.groupby(["id", "date"]):
    o = g[g.status == "ok"]
    say("  %s %s: %d detections, %d pairs, %d with a source within 6 px, AB %s / %s / %s" % (i, d, g.exp.nunique(), len(o), (o.n_within6 > 0).sum(), o.brightest_ab_within6.min(), o.brightest_ab_within40.min(), o.brightest_ab_within200.min()))
br = ok[ok.brightest_ab_within40 < 17.5]; say("\npairs with a source brighter than AB 17.5 within 40 px in the preceding exposure: %d" % len(br))
if len(br): say(br[["id", "exp", "filt", "det", "x", "y", "prev", "prev_filt", "back", "nearest_px", "brightest_ab_within6", "brightest_ab_within40"]].to_string(index=False))
n6 = ok[ok.n_within6 > 0]; say("pairs with any catalogued source within 6 px: %d of %d" % (len(n6), len(ok)))
if len(n6): say(n6[["id", "exp", "filt", "det", "prev", "prev_filt", "back", "n_within6", "brightest_ab_within6", "nearest_px"]].to_string(index=False))
say("\nsignature tests per track (a latent stays on the pixel a star held and is absent in the first exposure after a move):")
for (i, d), g in D.sort_values("mjd0").groupby(["id", "date"]):
    S = SEQ[d]; ex = [S.exp.iloc[np.argmin(np.abs(S.start - t))] for t in g.mjd0]; n1 = sum(e.endswith("_0001") for e in ex)
    same = g.detector.values[1:] == g.detector.values[:-1]; st = np.hypot(np.diff(g.detector_x), np.diff(g.detector_y))[same]
    say("  %s %s: %d detections, %d in exposure 1 of a visit; successive same-detector shifts median %s px, smallest %s px, within 10 px: %d" % (
        i, d, len(g), n1, ("%.0f" % np.median(st)) if len(st) else "-", ("%.0f" % st.min()) if len(st) else "-", int((st < 10).sum())))
out.close()
