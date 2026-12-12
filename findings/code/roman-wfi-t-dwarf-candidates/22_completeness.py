"""Completeness of the two-stage selection for T dwarfs, by injection into the forced photometry at blank positions (control e).
Aperture photometry is linear in the image, so a point source of known flux added to the image changes the forced aperture
flux (already on the PSF-flux scale) by exactly that flux: the measured blank-sky fluxes carry the real noise, background
structure and coverage of each exposure, and the template flux is added to them.
Catalogue detection (needed by stage A, which works on the L4 catalogue rows) is emulated: the probability that the L4
catalogue has a row for an object, as a function of its forced S/N in that exposure, is measured on real master-catalogue
objects in the same images (objects whose presence in the master catalogue does not depend on the filter in question: >= 2
detections in other filters). The catalogue flux of a detected exposure is taken as the forced flux, its error as the forced
error times the measured median ratio (catalogue error / forced error) for that filter.
Stage A rules P1-P3, K1, K2, V1-V3, C1 and stage B rules B1-B6 are then applied with the same code as for the candidates
(stageb.assess); the injected template itself is excluded from the template set in the fit. Not emulated: P4 (two rows in one
exposure), P5 (detector edge; positions are >= 30 px inside), B7 (visual check), blending with neighbours (blank positions are
> 2 arcsec from every catalogue object, so the result is for isolated objects; the crowding loss is the fraction of sky within
1 arcsec of a catalogue object, reported).
usage: 22_completeness.py <field> <tag> [n_per_cell=300]
Output: work/ucd/<field>/completeness_<tag>.csv (field, sptn, m_lo, m_hi, n, comp_A, comp), pdet_<tag>.csv, completeness_<tag>.png"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from ucdlib import *
import json, glob, sedfit
from stageb import assess
field, tag = sys.argv[1:3]; NPC = int(sys.argv[3]) if len(sys.argv) > 3 else 300
D = W + "/" + field; RA = json.load(open(W + "/RULES.json"))["stageA"]
F = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(D + "/forced_%s*.parquet" % tag))], ignore_index=True).drop_duplicates(["name", "ie", "det"])
F = F[np.isfinite(F.f02) & np.isfinite(F.e02) & (F.e02 > 0)]
FILT = [f for f in RFILT if f in set(F.filt)]
rng = np.random.default_rng(11)
# ---------- detection probability against forced S/N ----------
cal = F[F.kind == "calib"].copy(); cal["rid"] = cal.name.str[3:].astype(int)
M = pd.read_parquet(D + "/master.parquet", columns=["rid", "nexp"] + ["n_" + f for f in FILT]).set_index("rid")
cal = cal.join(M, on="rid")
cal["n_other"] = cal.nexp - np.choose(cal.filt.map({f: i for i, f in enumerate(FILT)}).values, [cal["n_" + f].values for f in FILT])
cal = cal[cal.n_other >= 2]; cal["snr"] = cal.f02 / cal.e02; cal["detd"] = np.isfinite(cal.cat_psf)
edges = np.r_[-3, np.arange(0, 12.01, 0.5), 15, 20, 1e9]; pd_rows = []; PDET = {}; ERAT = {}; FRAT = {}
for f in FILT:
    q = cal[cal.filt == f]; xs = []; ys = []
    for a, b in zip(edges[:-1], edges[1:]):
        k = (q.snr >= a) & (q.snr < b)
        if k.sum() >= 20: xs.append(float(q.snr[k].median())); ys.append(float(q.detd[k].mean())); pd_rows.append(dict(filt=f, snr_lo=a, snr_hi=b, n=int(k.sum()), snr_med=xs[-1], p_det=ys[-1]))
    ys = np.maximum.accumulate(np.array(ys)) if len(ys) else np.array([])
    PDET[f] = (np.array(xs), ys)
    dd = q[q.detd & (q.snr > 5) & (q.snr < 30)]
    ERAT[f] = float(np.median(dd.cat_err / dd.e02)) if len(dd) > 20 else 1.0; FRAT[f] = float(np.median(dd.cat_psf / dd.f02)) if len(dd) > 20 else 1.0
pd.DataFrame(pd_rows, columns=["filt", "snr_lo", "snr_hi", "n", "snr_med", "p_det"]).to_csv(D + "/pdet_%s.csv" % tag, index=False)
# Fields with few stage-A candidates have few calibration objects, and their own curve is then undefined at low S/N (found
# on 2026-12-12 in s1020_p10: six candidates, P(det) = 0.5 only at S/N 47, against 4.9 to 5.6 in every other field). For a
# filter whose own curve has fewer than 8 bins below S/N 12, the curve pooled over all other fields that have at least 15
# bins for that filter is used instead (median of p_det per S/N bin). This changes the completeness emulation only.
POOLED = []
for f in FILT:
    own = [r for r in pd_rows if r["filt"] == f and r["snr_hi"] <= 12]
    if len(own) >= 8: continue
    oth = []
    for g in sorted(glob.glob(W + "/*/pdet_%s.csv" % tag)):
        if os.path.dirname(g) == D: continue
        q = pd.read_csv(g); q = q[q.filt == f]
        if len(q) >= 15: oth.append(q)
    if not oth: continue
    q = pd.concat(oth).groupby(["snr_lo", "snr_hi"]).agg(snr_med=("snr_med", "median"), p_det=("p_det", "median"), nf=("p_det", "size")).reset_index().sort_values("snr_lo")
    q = q[q.nf >= max(2, len(oth) // 2)]; PDET[f] = (q.snr_med.values, np.maximum.accumulate(q.p_det.values)); POOLED.append("%s (own bins below S/N 12: %d; pooled over %d fields)" % (f, len(own), len(oth)))
print("pooled detection curve used for:", "; ".join(POOLED) if POOLED else "no filter")
print("catalogue-error / forced-error ratio:", {k: round(v, 2) for k, v in ERAT.items()}, " catalogue-flux / forced-flux:", {k: round(v, 3) for k, v in FRAT.items()})
for f in FILT:
    xs, ys = PDET[f]
    if len(xs): print(f, "P(det) = 0.5 at forced S/N %.1f, 0.9 at %.1f" % (np.interp(0.5, ys, xs), np.interp(0.9, ys, xs)))


def pdet(f, snr):
    xs, ys = PDET[f]
    return np.interp(snr, xs, ys, left=0.0) if len(xs) else np.zeros_like(snr)


# ---------- blank positions ----------
B = F[F.kind.isin(["blank", "disp"])]
hascat = B.groupby("name").cat_psf.apply(lambda s: np.isfinite(s).any()); B = B[B.name.isin(hascat.index[~hascat.values])]
# coverage requirement of the search (rule C1 and the area definition): all of F087, F106, F129, F158, F184 observed
need = [f for f in ("f087", "f106", "f129", "f158", "f184") if f in FILT]
cov = B.groupby("name").filt.agg(lambda s: all(f in set(s) for f in need)); names = list(cov.index[cov.values])
groups = {n: g for n, g in B[B.name.isin(names)].groupby("name")}
print("blank positions with full filter coverage and no catalogue object:", len(names))
T = sedfit.templates(); isT = (T.cls.values == "TY") & (T.kind.values == "spex")
mags = np.arange(21.0, 27.01, 0.25); rows = []
for t in range(24, 29):
    idx = np.where(isT & (np.floor(T.sptn.values) == t))[0]
    if not len(idx): continue
    for m in mags:
        nA = nB = n = 0
        for _ in range(NPC):
            g = groups[names[rng.integers(len(names))]].copy(); ti = int(idx[rng.integers(len(idx))])
            tm = T.loc[ti, FILT].values.astype(float); fl = 10 ** (-0.4 * (tm - tm[FILT.index("f129")] + m - 31.4)); fl[~np.isfinite(fl)] = 0.0
            add = g.filt.map(dict(zip(FILT, fl))).values
            g["f02"] = g.f02.values + add; g["f04"] = g.f04.values + add
            snr = g.f02.values / g.e02.values
            det = rng.random(len(g)) < np.array([pdet(f, s) for f, s in zip(g.filt.values, snr)])
            n += 1
            # ---- stage A on the emulated catalogue ----
            cf = {}; ce = {}; nd = {}
            for f in FILT:
                k = det & (g.filt.values == f); nd[f] = int(k.sum())
                if nd[f]:
                    e = g.e02.values[k] * ERAT[f]; w = 1 / e ** 2; cf[f] = float((w * g.f02.values[k] * FRAT[f]).sum() / w.sum()); ce[f] = float(1 / np.sqrt(w.sum()))
            if not (nd.get("f106", 0) and nd.get("f129", 0) and nd.get("f158", 0)): continue
            dk = g[det]; cells = set(zip(dk.det, (dk.x // 16).astype(int), (dk.y // 16).astype(int)))
            if len(cells) < RA["ndpos_min"] or cf["f129"] / ce["f129"] < RA["sn129_min"]: continue
            col = lambda a, b: -2.5 * np.log10(cf[a] / cf[b]) if cf.get(a, 0) > 0 and cf.get(b, 0) > 0 else np.nan
            c1 = col("f129", "f158"); c2 = col("f106", "f129")
            if not (c1 < RA["c_129_158_max"] and RA["c_106_129_min"] < c2 < RA["c_106_129_max"]): continue
            if nd.get("f087", 0) and col("f087", "f106") < RA["c_087_106_min"]: continue
            if nd.get("f062", 0) and col("f062", "f106") < RA["c_062_106_min"]: continue
            if nd.get("f184", 0) and col("f129", "f184") > RA["c_129_184_max"]: continue
            nA += 1
            # ---- stage B with the same code as the candidates ----
            ex = np.ones(len(T), bool); ex[ti] = False
            rec, _, _ = assess(g, FILT, exclude=ex)
            nB += int(rec["pass_B"])
        rows.append(dict(field=field, sptn=t, m_lo=m - 0.125, m_hi=m + 0.125, n=n, comp_A=nA / n, comp=nB / n))
    q = pd.DataFrame([r for r in rows if r["sptn"] == t]); print("T%d" % (t - 20), " ".join("%.2f:%.2f" % (0.5 * (a + b), c) for a, b, c in zip(q.m_lo, q.m_hi, q.comp)), flush=True)
    pd.DataFrame(rows).to_csv(D + "/completeness_%s.csv" % tag, index=False)
Cc = pd.DataFrame(rows); Cc.to_csv(D + "/completeness_%s.csv" % tag, index=False)
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(6, 3.8))
for t, q in Cc.groupby("sptn"):
    ax.plot(0.5 * (q.m_lo + q.m_hi), q.comp, label="T%d" % (t - 20)); ax.plot(0.5 * (q.m_lo + q.m_hi), q.comp_A, ":", color=ax.lines[-1].get_color(), lw=0.8)
ax.set_xlabel("F129 (AB mag)"); ax.set_ylabel("fraction recovered"); ax.set_title("%s: injected T dwarfs; solid = stages A+B, dotted = stage A" % field, fontsize=9); ax.legend(fontsize=7); ax.grid(alpha=0.3)
fig.tight_layout(); fig.savefig(D + "/completeness_%s.png" % tag, dpi=120)
for t, q in Cc.groupby("sptn"):
    mm = 0.5 * (q.m_lo + q.m_hi).values; c = q.comp.values; pk = c.max()
    k = np.where(c >= 0.5 * pk)[0]; print("T%d: plateau %.2f, 50%%-of-plateau magnitude F129 = %.2f" % (t - 20, pk, mm[k.max()] if len(k) else np.nan))
