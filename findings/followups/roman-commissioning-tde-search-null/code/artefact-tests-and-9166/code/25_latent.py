"""Latent-image (persistence) test of AGENTS_COMMON.md (2026-12-12 04:30 UTC) for every object of a field that reached threshold or is listed
as a variable nucleus.  For each exposure of the object (both filters of the search, every date), the one and two exposures taken just before
it on the same detector are found (any filter, any program: the sequence is built from the public file index and the visit start times of the
census; inside a visit the exposure number orders them), the L4 catalogue of the SAME detector of those exposures is read (own cache, the
shared cache, else one file from the public bucket) and the brightest catalogued source within 6 px of the object's pixel is recorded.
A source brighter than AB 18 there that is not the object itself at an undithered pointing (the latent of a saturating star is about 1.2e-4 of its flux, 0.19 of that one exposure later) is a hit.
Also kept: the object's flux in exposure 1 of each visit against exposures 2 and 3 (a latent is absent in the first exposure of a visit).
usage: 25_latent.py <field>     input: work/tde/<field>/recheck_oids.csv, phot.parquet
Output: work/tde/<field>/latent_check.csv (one row per exposure and predecessor), latent_summary.csv (one row per object)"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, io, re, collections, tdelib as L
from tdelib import np, pd
import requests, pyarrow.parquet as pq
f = sys.argv[1]; D = L.field_dir(f); RAD = 6.0; UA = {"User-Agent": "python-requests"}; BK = "https://stpubdata.s3.amazonaws.com/"
oids = list(pd.read_csv(D + "/recheck_oids.csv").oid); P = pd.read_parquet(D + "/phot.parquet"); P = P[P.oid.isin(oids)].copy()
for k in ("exp", "filt", "date"): P[k] = P[k].astype(str)
# ---- every exposure of the release from the file index: visit, number, filter, program
IDX = L.WORK + "/all_exposures.csv"
if not os.path.exists(IDX):
    seen = {}
    for l in open("data/index/keys.tsv"):
        m = re.match(r"roman/public/(\d+)/L4/(r\d{19})_(\d{4})_wfi(\d\d)_(f\d{3})_cat\.parquet", l)
        if m: seen.setdefault((m.group(2), int(m.group(3))), [m.group(1), m.group(5), set()])[2].add(int(m.group(4)))
    pd.DataFrame([dict(visit=k[0], num=k[1], prog=v[0], filt=v[1], dets=";".join(str(d) for d in sorted(v[2]))) for k, v in seen.items()]).sort_values(["visit", "num"]).to_csv(IDX, index=False)
A = pd.read_csv(IDX, dtype={"prog": str}); A["exp"] = A.visit + "_" + A.num.map(lambda n: "%04d" % n)
V = pd.read_csv("work/transients2/census/visits_to_fetch.csv", dtype={"prog": str})[["visit", "mjd"]].drop_duplicates("visit").set_index("visit").mjd
A["vmjd"] = A.visit.map(V); A = A.sort_values(["vmjd", "visit", "num"]).reset_index(drop=True)      # visits without a start time in the census sort last
pos = {e: i for i, e in enumerate(A.exp)}
def cat(prog, exp, det, filt):
    for base in (L.WORK + "/cat", "work/transients2/cat", "work/transients/cat"):
        p = "%s/%s/%s_%s.parquet" % (base, prog, exp, filt)
        if os.path.exists(p):
            c = pd.read_parquet(p, columns=["det", "ra", "dec", "x_psf", "y_psf", "kron_flux", "psf_flux", "aper08_flux"]); return c[c.det == det]
    r = requests.get(BK + "roman/public/%s/L4/%s_wfi%02d_%s_cat.parquet" % (prog, exp, det, filt), headers=UA, timeout=300); r.raise_for_status()
    t = pq.read_table(io.BytesIO(r.content)).to_pandas(); return t
cache = {}; rows = []; SKY = pd.read_parquet(D + "/sample.parquet").set_index("oid")[["ra", "dec"]]
for r in P.itertuples():
    k = pos.get(r.exp)
    if k is None: rows.append(dict(oid=r.oid, exp=r.exp, filt=r.filt, det=int(r.det), status="exposure not in the index")); continue
    for back in (1, 2):
        if k - back < 0: continue
        p = A.iloc[k - back]; same_visit = p.visit == A.visit[k]; gap_d = (A.vmjd[k] - p.vmjd) if not same_visit else 0.0
        d = dict(oid=r.oid, exp=r.exp, filt=r.filt, date=r.date, det=int(r.det), x=round(float(r.x), 1), y=round(float(r.y), 1), back=back, prev=p.exp, prev_filt=p.filt, prev_prog=p.prog, same_visit=bool(same_visit), visit_gap_days=gap_d)
        if not same_visit and not (np.isfinite(gap_d) and 0 <= gap_d < 0.5): d["status"] = "previous visit unknown or more than 12 h earlier: no latent expected"; rows.append(d); continue
        if str(int(r.det)) not in p.dets.split(";"): d["status"] = "detector not in the previous exposure"; rows.append(d); continue
        try:
            key = (p.prog, p.exp, int(r.det), p.filt)
            if key not in cache: cache[key] = cat(*key)
            c = cache[key]; xc = "x_psf" if "x_psf" in c else "x_centroid"; yc = "y_psf" if "y_psf" in c else "y_centroid"; dd = np.hypot(c[xc] - r.x, c[yc] - r.y)
            fl = np.nanmax(np.c_[c["kron_flux"].values, c["psf_flux"].values, c["aper08_flux"].values if "aper08_flux" in c else c["psf_flux"].values], axis=1) if len(c) else np.array([])
            n6 = dd.values < RAD; n40 = dd.values < 40
            d.update(status="ok", n_within6=int(n6.sum()), brightest_ab_within6=float(31.4 - 2.5 * np.log10(max(fl[n6].max(), 1e-3))) if n6.any() else np.nan, brightest_ab_within40=float(31.4 - 2.5 * np.log10(max(fl[n40].max(), 1e-3))) if n40.any() else np.nan)
            # is the brightest source on the pixel the object itself (same sky position: an undithered pointing, possibly in another filter)?
            d["self"] = False
            if n6.any():
                j = np.flatnonzero(n6)[np.argmax(fl[n6])]; sep = 3600 * np.hypot((c["ra"].values[j] - SKY.ra[r.oid]) * np.cos(np.radians(SKY.dec[r.oid])), c["dec"].values[j] - SKY.dec[r.oid]); d["self"] = bool(sep < 0.5); d["brightest_sep_arcsec"] = float(sep)
        except Exception as ex: d["status"] = "FAILED " + repr(ex)[:70]
        rows.append(d)
O = pd.DataFrame(rows); O.to_csv(D + "/latent_check.csv", index=False)
# ---- first exposure of a visit against the later ones (same filter)
P["visit"] = P.exp.str[:20]; P["num"] = P.exp.str[-4:].astype(int); P["first"] = P.groupby(["oid", "visit"]).num.transform("min") == P.num
S = []
for oid, g in O.groupby("oid"):
    ok = g[g.status == "ok"]; hit = ok[(ok.brightest_ab_within6 < 18.0) & ~ok.self.fillna(False).astype(bool)]; selfhit = ok[(ok.brightest_ab_within6 < 18.0) & ok.self.fillna(False).astype(bool)]; p = P[P.oid == oid]
    nfirst = int((g.same_visit == False).sum()) if "same_visit" in g else 0
    S.append(dict(field=f, oid=oid, n_exposures=g.exp.nunique(), n_pairs=len(g), n_read=len(ok), n_failed=int(g.status.astype(str).str.startswith("FAILED").sum()), n_no_predecessor=int(g.status.astype(str).str.startswith("previous visit").sum()),
                  n_source_within6=int((ok.n_within6 > 0).sum()), brightest_ab_within6=ok.brightest_ab_within6.min(), brightest_ab_within40=ok.brightest_ab_within40.min(), n_hits_ab18=len(hit), n_self_brighter_ab18=len(selfhit), n_same_pointing=int(ok.self.fillna(False).astype(bool).sum()),
                  hits=";".join("%s %s back%d AB %.1f" % (h.exp, h.filt, h.back, h.brightest_ab_within6) for h in hit.itertuples())[:400],
                  latent="LATENT POSSIBLE: another source brighter than AB 18 sat on the pixel one or two exposures earlier" if len(hit) else "the object itself is brighter than AB 18 and sat on the same pixel in the preceding exposure" if len(selfhit) else ("no bright source on the pixel in the preceding exposures" if len(ok) else "not checked")))
SU = pd.DataFrame(S); SU.to_csv(D + "/latent_summary.csv", index=False); pd.set_option("display.width", 300); pd.set_option("display.max_columns", 30); pd.set_option("display.max_colwidth", 90); pd.set_option("display.max_rows", 300)
print(O.status.value_counts().to_string()); print(SU.latent.value_counts().to_string()); print(SU[SU.n_hits_ab18 > 0].to_string(index=False)); print("brightest within 6 px over all objects: AB %.2f; within 40 px: AB %.2f" % (SU.brightest_ab_within6.min(), SU.brightest_ab_within40.min()))
