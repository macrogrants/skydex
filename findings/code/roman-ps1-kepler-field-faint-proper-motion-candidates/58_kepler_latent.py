"""Field C: latent-image (persistence) test of the Roman detections (common rule of 2026-12-12 04:30 UTC; rules A11f).
A saturated star leaves a latent at the same detector pixel in the next one or two exposures. For every Roman detection of
every listed object (slow channel: the matched detections of 43; fast channel: the Roman orphan rows within 0.3" of the
Roman position) the one and two exposures taken before it by program 1087 (within 120 min, any pointing) are read on the
SAME detector and the brightest source within 6 px and within 40 px of the detection's pixel is recorded, from two lists:
the exposure's own catalogue, and Gaia DR3 stars projected onto the detector with a second-order fit of pixel against sky
made from that exposure's catalogue (saturated stars are poorly represented in the catalogue; Gaia is the complete list).
Controls with the same code: (a) a random sample of Roman orphans (sources without a PS1 or Gaia object within 1.0", the
population in which latents would be found), (b) Roman detections of Gaia stars, (c) the listed detections tested against
the two FOLLOWING exposures (a latent cannot come from a later exposure: chance rate).
usage: 58_kepler_latent.py [n_control=20000]
out: work/pm/kepler1087/latent_check.csv (per detection and predecessor), latent_objects.csv (per object), latent.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import glob
from scipy.spatial import cKDTree
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087"); NC = int(sys.argv[1]) if len(sys.argv) > 1 else 20000; RAD, RAD2, BR, TMAX = 6.0, 40.0, 17.0, 120.0
L = []; say = lambda s: (L.append(s), print(s, flush=True))
files = sorted(glob.glob(W + "/kepler1087/roman/r*_f146.parquet"), key=os.path.basename); exps = [os.path.basename(f).replace("_f146.parquet", "") for f in files]
FP = pd.read_csv(W + "/kepler1087/footprint_det.csv").drop_duplicates("exp").set_index("exp"); mjd = np.array([FP.mjd.get(e, np.nan) for e in exps]); order = np.argsort(mjd); rank = np.empty(len(exps), int); rank[order] = np.arange(len(exps))
say("exposures %d; with a start time %d; gaps to the preceding exposure: median %.1f s, %d above 120 min" % (len(exps), np.isfinite(mjd).sum(), np.median(np.diff(mjd[order])) * 86400, (np.diff(mjd[order]) * 1440 > TMAX).sum()))
C = pd.read_csv(OUT + "/products/kepler_candidates.csv"); slow = C[C.channel == "slow"] if "channel" in C else C; fast = C[C.channel == "fast"] if "channel" in C else C.iloc[:0]
# ---------- detections ----------
mf = sorted(glob.glob(OUT + "/match/m_*.parquet")); D = pd.concat([pd.read_parquet(f, columns=["idx", "ie", "det", "x", "y", "mag"], filters=[("idx", "in", slow.idx.tolist())]) for f in mf], ignore_index=True); D["grp"] = "list"
S = pd.read_parquet(OUT + "/sel_all.parquet", columns=["idx", "clean", "gclass", "mag"]); gs = S[S.clean & (S.gclass == 2) & (S.mag > 18)].idx.sample(NC, random_state=3).tolist()
G = pd.concat([pd.read_parquet(f, columns=["idx", "ie", "det", "x", "y", "mag"], filters=[("idx", "in", gs)]) for f in mf], ignore_index=True); G["grp"] = "gaia"
rf = sorted(glob.glob(OUT + "/match/ro_*.parquet")); R = pd.concat([pd.read_parquet(f, columns=["ie", "det", "rra", "rdec", "x", "y", "mag", "snr"]) for f in rf], ignore_index=True)
if len(fast):
    AS = np.radians(1 / 3600.); xyz = lambda ra, dec: np.c_[np.cos(np.radians(dec)) * np.cos(np.radians(ra)), np.cos(np.radians(dec)) * np.sin(np.radians(ra)), np.sin(np.radians(dec))]
    d, j = cKDTree(xyz(fast.rra.values, fast.rdec.values)).query(xyz(R.rra.values, R.rdec.values), distance_upper_bound=0.3 * AS); k = np.isfinite(d)
    Fd = R[k][["ie", "det", "x", "y", "mag"]].copy(); Fd["idx"] = fast.idx.values[j[k]]; Fd["grp"] = "list"; D = pd.concat([D, Fd], ignore_index=True)
Ro = R.sample(min(NC, len(R)), random_state=4)[["ie", "det", "x", "y", "mag"]].copy(); Ro["idx"] = -1 - np.arange(len(Ro)); Ro["grp"] = "orphan"; del R
A = pd.concat([D, G, Ro], ignore_index=True); A["k"] = rank[A.ie.values]
say("detections to test: list %d (of %d objects), Gaia-star control %d, Roman-orphan control %d" % ((A.grp == "list").sum(), A[A.grp == "list"].idx.nunique(), (A.grp == "gaia").sum(), (A.grp == "orphan").sum()))
# ---------- Gaia stars brighter than G 17 at the Roman epoch, and the sky-to-pixel fit of one detector ----------
GA = pd.read_parquet(OUT + "/gaia_all.parquet", columns=["ra", "dec", "pmra", "pmdec", "phot_g_mean_mag"]); GA = GA[GA.phot_g_mean_mag < BR].reset_index(drop=True)
gra = GA.ra.values + np.nan_to_num(GA.pmra.values) * 10.8 / 3.6e6 / np.cos(np.radians(GA.dec.values)); gdec = GA.dec.values + np.nan_to_num(GA.pmdec.values) * 10.8 / 3.6e6; gG = GA.phot_g_mean_mag.values; del GA
_x3 = lambda ra, dec: np.c_[np.cos(np.radians(dec)) * np.cos(np.radians(ra)), np.cos(np.radians(dec)) * np.sin(np.radians(ra)), np.sin(np.radians(dec))]
gtree = cKDTree(_x3(gra, gdec)); say("Gaia DR3 stars brighter than G %.0f in the cones: %d" % (BR, len(gG)))
def gaia_on_det(c, s):
    """pixel positions and G of the Gaia stars on one detector; c = catalogue, s = rows of that detector used for the fit"""
    r0, d0 = np.median(c.ra_psf.values[s]), np.median(c.dec_psf.values[s]); cd = np.cos(np.radians(d0))
    xi, et = (c.ra_psf.values[s] - r0) * cd, c.dec_psf.values[s] - d0; A = np.c_[np.ones(len(s)), xi, et, xi * xi, xi * et, et * et]
    cx, cy = np.linalg.lstsq(A, c.x_psf.values[s], rcond=None)[0], np.linalg.lstsq(A, c.y_psf.values[s], rcond=None)[0]
    k = np.array(gtree.query_ball_point(_x3(np.array([r0]), np.array([d0]))[0], np.radians(0.11)), int)
    if not len(k): return np.zeros((0, 2)), np.zeros(0)
    xi, et = (gra[k] - r0) * cd, gdec[k] - d0; B = np.c_[np.ones(len(k)), xi, et, xi * xi, xi * et, et * et]; px, py = B @ cx, B @ cy; on = (px > -20) & (px < 4108) & (py > -20) & (py < 4108)
    return np.c_[px[on], py[on]], gG[k][on]
# ---------- predecessor (and, as the chance control, successor) lookups, one catalogue read per exposure ----------
jobs = []
for back in (1, 2, -1, -2):
    kk = A.k.values - back; ok = (kk >= 0) & (kk < len(exps)); pe = np.where(ok, order[np.clip(kk, 0, len(exps) - 1)], -1)
    dtm = np.where(ok, (mjd[A.ie.values] - mjd[np.maximum(pe, 0)]) * 1440, np.nan); ok &= np.abs(dtm) <= TMAX
    jobs.append(pd.DataFrame(dict(row=np.arange(len(A)), back=back, pe=pe, dtm=dtm, ok=ok)))
J = pd.concat(jobs, ignore_index=True); Jo = J[J.ok]; b6a = np.full(len(J), np.nan); b40a = np.full(len(J), np.nan); g6a = np.full(len(J), np.nan); g40a = np.full(len(J), np.nan)
CC = ["det", "ra_psf", "dec_psf", "x_psf", "y_psf", "psf_flux", "kron_flux", "aper08_flux"]
def abmag(c):
    fl = np.nanmax(np.c_[c.psf_flux.values, c.kron_flux.values, c.aper08_flux.values], axis=1); return 31.4 - 2.5 * np.log10(np.maximum(np.nan_to_num(fl, nan=1e-3), 1e-3))
def best(tree, vals, p, rad): return np.array([vals[l].min() if len(l) else 99.0 for l in tree.query_ball_point(p, rad)])
for pe, g in Jo.groupby("pe"):
    c = pd.read_parquet(files[pe], columns=CC); ab = abmag(c); r = g.row.values; dd = A.det.values[r]; fin = np.isfinite(c.x_psf.values) & np.isfinite(c.ra_psf.values)
    for de in np.unique(dd):
        sd = np.where((c.det.values == de) & fin)[0]; s = sd[ab[sd] < 21]; ix = g.index.values[dd == de]; p = np.c_[A.x.values[r[dd == de]], A.y.values[r[dd == de]]]
        b6a[ix] = 99.0; b40a[ix] = 99.0; g6a[ix] = 99.0; g40a[ix] = 99.0
        if len(s): t = cKDTree(np.c_[c.x_psf.values[s], c.y_psf.values[s]]); b6a[ix] = best(t, ab[s], p, RAD); b40a[ix] = best(t, ab[s], p, RAD2)
        fit = sd[(ab[sd] > 17.5) & (ab[sd] < 21.5)]
        if len(fit) >= 50:
            gp, gm = gaia_on_det(c, fit)
            if len(gm): t = cKDTree(gp); g6a[ix] = best(t, gm, p, RAD); g40a[ix] = best(t, gm, p, RAD2)
        else: g6a[ix] = np.nan; g40a[ix] = np.nan
J["b6"] = b6a; J["b40"] = b40a; J["g6"] = g6a; J["g40"] = g40a
J["grp"] = A.grp.values[J.row.values]; J["idx"] = A.idx.values[J.row.values]; J["ie"] = A.ie.values[J.row.values]; J["det"] = A.det.values[J.row.values]; J["x"] = A.x.values[J.row.values]; J["y"] = A.y.values[J.row.values]; J["mag"] = A.mag.values[J.row.values]
J["exp"] = np.array(exps)[J.ie.values]; J["prev"] = np.where(J.pe >= 0, np.array(exps)[np.maximum(J.pe.values, 0)], "")
J["hit6"] = J.ok & ((J.b6 < BR) | (J.g6 < BR)); J["hit40"] = J.ok & ((J.b40 < 13.0) | (J.g40 < 13.0)); J["ok"] = J.ok & np.isfinite(J.g6)
def rate(g, sign):
    s = J[(J.grp == g) & J.ok & (np.sign(J.back) == sign)]; per = s.groupby("row").agg(h6=("hit6", "max"), h40=("hit40", "max"))
    return len(per), int(per.h6.sum()), int(per.h40.sum())
for g, lab in (("list", "listed objects"), ("gaia", "Gaia-star control"), ("orphan", "Roman-orphan control")):
    n, h6, h40 = rate(g, 1); m, c6, c40 = rate(g, -1)
    say("%s: detections with a preceding exposure within %.0f min: %d; catalogue source or Gaia star brighter than magnitude %.0f within %.0f px in one of the two preceding exposures: %d (%.4f); brighter than 13 within %.0f px: %d (%.4f) | same against the two FOLLOWING exposures (chance): %d of %d (%.4f) and %d (%.4f)" %
        (lab, TMAX, n, BR, RAD, h6, h6 / max(n, 1), RAD2, h40, h40 / max(n, 1), c6, m, c6 / max(m, 1), c40, c40 / max(m, 1)))
# ---------- per object ----------
P = J[(J.grp == "list") & (J.back > 0)]; P = P.assign(m6=np.fmin(P.b6, P.g6), m40=np.fmin(P.b40, P.g40))
per_det = P.groupby(["idx", "row"]).agg(tested=("ok", "max"), hit6=("hit6", "max"), hit40=("hit40", "max"), b6=("m6", "min"), b40=("m40", "min")).reset_index()
ob = per_det.groupby("idx").agg(n_det=("row", "size"), n_tested=("tested", "sum"), n_hit6=("hit6", "sum"), n_hit40=("hit40", "sum"), brightest_ab_within6=("b6", "min"), brightest_ab_within40=("b40", "min")).reset_index()
ob = C[["name", "idx"]].merge(ob, on="idx", how="left"); ob[["n_det", "n_tested", "n_hit6", "n_hit40"]] = ob[["n_det", "n_tested", "n_hit6", "n_hit40"]].fillna(0).astype(int)
# A11f: removed when every tested detection has a source brighter than AB 17 within 6 px in a preceding exposure (and at least one detection was tested)
ob["latent_fail"] = (ob.n_tested > 0) & (ob.n_hit6 == ob.n_tested); ob["latent_note"] = np.where(ob.latent_fail, "all tested detections follow a bright source at the same pixel", np.where(ob.n_hit6 > 0, "some detections follow a bright source at the same pixel",
                                                                 np.where(ob.n_tested == 0, "not testable (no preceding exposure of this program within 120 min)", "clear")))
ob.round(2).to_csv(OUT + "/latent_objects.csv", index=False)
J[(J.grp == "list")][["idx", "exp", "det", "x", "y", "mag", "back", "prev", "dtm", "ok", "b6", "b40", "g6", "g40", "hit6", "hit40"]].round({"x": 1, "y": 1, "mag": 2, "dtm": 2, "b6": 2, "b40": 2, "g6": 2, "g40": 2}).to_csv(OUT + "/latent_check.csv", index=False)
say("objects: %d; clear %d; some detections flagged %d; all tested detections flagged (removed by A11f) %d; not testable %d; tested detections per object: median %d" %
    (len(ob), (ob.latent_note == "clear").sum(), (ob.latent_note.str.startswith("some")).sum(), ob.latent_fail.sum(), (ob.n_tested == 0).sum(), ob.n_tested.median()))
for _, r in ob[ob.n_hit6 > 0].iterrows(): say("   %s: %d detections, %d tested, %d follow a source brighter than magnitude 17 within 6 px (brightest %.2f)" % (r["name"], r.n_det, r.n_tested, r.n_hit6, r.brightest_ab_within6))
# ---------- can the pixel logic find latents at all? Start from the bright stars: for Gaia stars on a detector in one exposure, count catalogued
# sources of the NEXT exposure within 4 px of the same detector pixel, against the same count 60 px away in four directions (chance) ----------
rs = np.random.RandomState(8); ks = rs.choice(np.arange(len(exps) - 1), 80, replace=False); bins = ((0, 9), (9, 11), (11, 13), (13, 15), (15, 17)); cnt = {b: [0, 0, 0, []] for b in bins}
for k in ks:
    if (mjd[order[k + 1]] - mjd[order[k]]) * 1440 > TMAX: continue
    a = pd.read_parquet(files[order[k]], columns=CC); b = pd.read_parquet(files[order[k + 1]], columns=CC); aba, abb = abmag(a), abmag(b); fa = np.isfinite(a.x_psf.values) & np.isfinite(a.ra_psf.values)
    for de in range(1, 19):
        fit = np.where((a.det.values == de) & fa & (aba > 17.5) & (aba < 21.5))[0]; sb = np.where((b.det.values == de) & np.isfinite(b.x_psf.values))[0]
        if len(fit) < 50 or not len(sb): continue
        gp, gm = gaia_on_det(a, fit); ins = (gp[:, 0] > 80) & (gp[:, 0] < 4008) & (gp[:, 1] > 80) & (gp[:, 1] < 4008); gp, gm = gp[ins], gm[ins]; t = cKDTree(np.c_[b.x_psf.values[sb], b.y_psf.values[sb]])
        for lo, hi in bins:
            q = (gm >= lo) & (gm < hi)
            if not q.any(): continue
            cnt[(lo, hi)][0] += int(q.sum())
            for l in t.query_ball_point(gp[q], 4.0):
                if len(l): cnt[(lo, hi)][1] += 1; cnt[(lo, hi)][3].append(abb[sb[l]].min())
            for ox, oy in ((60, 0), (-60, 0), (0, 60), (0, -60)): cnt[(lo, hi)][2] += sum(1 for l in t.query_ball_point(gp[q] + np.array([ox, oy]), 4.0) if len(l))
say("positive control of the pixel logic, 80 random consecutive exposure pairs: Gaia stars on a detector in the first exposure; catalogued source of the next exposure within 4 px of the same pixel, against the mean of four positions 60 px away (chance)")
for bn in bins:
    n, h, c4, m = cnt[bn]; say("   G %d-%d: stars %d; same pixel %d (%.4f); chance %.1f (%.4f)%s" % (bn[0], bn[1], n, h, h / max(n, 1), c4 / 4., c4 / 4. / max(n, 1), "; F146 of those sources: median %.2f (5-95%% %.2f to %.2f)" % (np.median(m), np.percentile(m, 5), np.percentile(m, 95)) if len(m) >= 5 else ""))
open(OUT + "/latent.txt", "w").write("\n".join(L) + "\n")
