"""Chromatic test of S00200 with controls, so that the test can be seen to fail.
 (a) catalogue level: change between 09-15/16 and 09-29/30 in F146 and in F213 for S00200, for the catalogued variables
     (VSX / VIVACE) among the two-epoch selections that pass the night-2 stability cut and have an F213 measurement,
     and for the non-selected control stars measured by the same script (12_multiband.py).
 (b) pixel level, same code as for S00200 (24_forced_phot.py + 25_s00200_lightcurve.py epochs): a handful of catalogued
     variables in the same field (RR Lyrae, type-II Cepheids, long-period variables), in F146, F213 and F184;
     the null distribution of every colour-change statistic comes from the constant comparison stars in the S00200 stamps.
Usage: 26_chromatic_control.py [build|run|report]   (default: all three)
Output: work/bulge/s00200/chromatic_catalog.csv, chromatic_pixel.csv, chromatic_null.csv, chromatic_control.png"""
import os, sys, json, subprocess, importlib, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import lcproc as L
OUT = os.path.join(WORK, "s00200")
CTRL = ["S00223", "S00134", "S00176", "S00872", "S00858", "S00052", "S00012", "S00689", "S00357", "S00301"]
if os.environ.get("CTRL"):
    CTRL = os.environ["CTRL"].split(",")
# second control set (CTRL2): chosen by 26's "pick" step = every catalogued variable of field 0 that passes the night-2
# stability cut, has an F213 catalogue measurement fainter than 15.5 AB (not saturated) and complete coverage of the
# brightening interval; only the exposures of 09-15/16 and 09-29/30 are fetched for these (RISE_ONLY)
RISE_ONLY = bool(os.environ.get("RISE_ONLY"))
C2F = os.path.join(OUT, "chromatic_controls2.txt")
STEP = sys.argv[1] if len(sys.argv) > 1 else "all"
if STEP == "pick":
    Vk = pd.read_csv(os.path.join(WORK, "twoepoch", "vetted.csv")); Vk = Vk[Vk.known & Vk.V1 & Vk.dm_F213.notna() & (Vk.field == 0) & ~Vk.id.isin(CTRL)]
    F213c = pd.read_csv(os.path.join(WORK, "twoepoch", "multiband_F213.csv")); mk = F213c[F213c.matched].groupby("id").mag.median()
    Vk = Vk[[mk.get(i, 0) > 15.5 for i in Vk.id]]
    keep = list(Vk.id)
    open(C2F, "w").write(",".join(keep)); print(len(keep), "candidates for the second control set:", keep); sys.exit()
if os.environ.get("CTRL2") and os.path.exists(C2F):
    CTRL = open(C2F).read().strip().split(","); RISE_ONLY = True
V = pd.read_csv(os.path.join(WORK, "twoepoch", "vetted.csv"))
PY = os.path.join(ROOT, ".venv/bin/python"); HERE = os.path.dirname(os.path.abspath(__file__))


def inside(poly, ra, dec):
    nums = [float(v) for v in str(poly).replace("POLYGON", "").replace("ICRS", "").split()]
    px = (np.array(nums[0::2]) - ra) * np.cos(np.radians(dec)) * 3600; py = (np.array(nums[1::2]) - dec) * 3600
    n = len(px); d = np.array([(px[i] * py[(i + 1) % n] - px[(i + 1) % n] * py[i]) / np.hypot(px[(i + 1) % n] - px[i], py[(i + 1) % n] - py[i]) for i in range(n)])
    return float(min(d) if d.sum() > 0 else min(-d))


def coverage(r):
    P10 = importlib.import_module("10_pixel"); F01 = importlib.import_module("01_fetch")
    rows = []
    for night, det, i, nmax in ((1, r.det1, int(r.i1), 3), (2, r.det2, int(r.i2), 2)):
        z = np.load(os.path.join(LC, f"f{int(r.field)}_n{night}_{det}.npz")); g = np.nonzero(L.good_exposures(z))[0]
        pick = g[:nmax] if night == 1 else g[[0, len(g) // 2]]
        for k in pick:
            x, y = P10.exp_xy(z["affine"][k], np.array([z["x"][i], z["y"][i]], float))[0]
            rows.append(dict(exp=str(z["exp"][k]), det=det, filt="F146", program=1054, mjd=float(z["mjd"][k]), x=float(x), y=float(y), inside=True))
    F01.FILT = "F146"
    for q in rows:
        F01.one((q["exp"], q["det"]))
    for filt, nmax in (("F213", 2), ("F184", 2)):
        if RISE_ONLY and filt == "F184":
            continue
        I = pd.read_csv(os.path.join(CAT, f"index_{filt.lower()}.csv"))
        if RISE_ONLY:
            I = I[I.mjd < 61315]
        I["margin"] = [inside(p, r.ra, r.dec) for p in I.poly]
        I = I[I.margin > 4].copy(); I["night"] = np.floor(I.mjd + 0.3).astype(int)
        for _, g in I.sort_values("mjd").groupby("night"):
            for c in g.head(nmax).itertuples():
                z = np.load(c.file); xi = (z["ra_psf"] - r.ra) * np.cos(np.radians(r.dec)) * 3600; eta = (z["dec_psf"] - r.dec) * 3600
                near = np.nonzero(np.hypot(xi, eta) < 60)[0]
                if len(near) < 20:
                    continue
                A = np.c_[np.ones(len(near)), xi[near], eta[near]]
                x = float(np.linalg.lstsq(A, z["x_psf"][near].astype(float), rcond=None)[0][0]); y = float(np.linalg.lstsq(A, z["y_psf"][near].astype(float), rcond=None)[0][0])
                if 170 < x < 3918 and 170 < y < 3918:
                    rows.append(dict(exp=c.exp, det=c.det, filt=filt, program=1054, mjd=float(c.mjd), x=x, y=y, inside=True))
    C = pd.DataFrame(rows); C = C[(C.x > 170) & (C.x < 3918) & (C.y > 170) & (C.y < 3918)]
    C.to_csv(os.path.join(OUT, f"coverage_{r.id}.csv"), index=False)
    return C


if STEP in ("build", "all"):
    for cid in CTRL:
        r = V[V.id == cid].iloc[0]; C = coverage(r)
        print(cid, r.vivace if isinstance(r.vivace, str) else r.vsx, "exposures:", C.groupby("filt").size().to_dict(), flush=True)
if STEP in ("run", "all"):
    for cid in CTRL:
        r = V[V.id == cid].iloc[0]
        if not os.path.exists(os.path.join(OUT, f"forced_{cid}.csv")):
            subprocess.run([PY, os.path.join(HERE, "24_forced_phot.py"), cid, f"{r.ra:.6f}", f"{r.dec:.6f}", os.path.join(OUT, f"coverage_{cid}.csv")], stdout=open(os.path.join(WORK, "logs", f"24_forced_{cid}.log"), "w"), stderr=subprocess.STDOUT)
        subprocess.run([PY, os.path.join(HERE, "25_s00200_lightcurve.py"), cid], stdout=open(os.path.join(WORK, "logs", f"25_epochs_{cid}.log"), "w"), stderr=subprocess.STDOUT)
        print("done", cid, flush=True)
if STEP not in ("report", "all"):
    sys.exit()

# ---------------------------------------------------------------- (a) catalogue level
MB = pd.read_csv(os.path.join(WORK, "twoepoch", "multiband_targets.csv")) if os.path.exists(os.path.join(WORK, "twoepoch", "multiband_targets.csv")) else None
k = V[V.V1 & V.dm_F213.notna()].copy()
k["cls"] = np.where(k.known, "catalogued variable", "uncatalogued")
k["type"] = [(str(a) if isinstance(a, str) else str(b)).split("[")[-1].split("]")[0] if (isinstance(a, str) or isinstance(b, str)) else "" for a, b in zip(k.vivace, k.vsx)]
k["d_colour"] = k.dm_F213 - k.dm_aper04
k["ratio"] = k.dm_F213 / k.dm_aper04
k[["id", "ra", "dec", "field", "m2_aper04", "dm_aper04", "sig_dm", "dm_F213", "d_colour", "ratio", "cls", "type", "tier"]].to_csv(os.path.join(OUT, "chromatic_catalog.csv"), index=False)
# null: control (non-selected) stars measured by 12_multiband.py; F146 change from the two-epoch tables
F213 = pd.read_csv(os.path.join(WORK, "twoepoch", "multiband_F213.csv"))
sig_null = np.nan
if MB is not None and "dm_aper04" in MB.columns:
    c = MB[MB.id.str.startswith("C")].set_index("id")
    f = F213[F213.id.str.startswith("C") & F213.matched].copy(); f["night"] = np.floor(f.mjd + 0.3).astype(int)
    a = f[f.night == 61299].groupby("id").mag.median(); b = f[f.night == 61313].groupby("id").mag.median()
    d = (a - b).dropna(); cc = (d - c.loc[d.index, "dm_aper04"]).dropna()
    sig_null = float(1.4826 * np.median(np.abs(cc - np.median(cc))))
    print(f"(a) catalogue level, null: {len(cc)} non-selected control stars: median of [dm(F213) - dm(F146)] = {np.median(cc):+.3f}, robust sigma = {sig_null:.3f}")
s = k[k.id == "S00200"].iloc[0]
kv = k[k.known]
print(f"(a) S00200: dm(F146) = {s.dm_aper04:+.3f}, dm(F213) = {s.dm_F213:+.3f}, difference {s.d_colour:+.3f}, ratio {s.ratio:.2f}")
print(f"(a) {len(kv)} catalogued variables (V1 + F213): ratio dm(F213)/dm(F146) median {kv.ratio.median():.2f}, 16-84% {kv.ratio.quantile(.16):.2f}..{kv.ratio.quantile(.84):.2f};"
      f" |difference| > 0.10 mag: {(kv.d_colour.abs() > 0.10).sum()} of {len(kv)}; > 0.05: {(kv.d_colour.abs() > 0.05).sum()};"
      f" |difference| > 3 sigma_null: {(kv.d_colour.abs() > 3 * sig_null).sum() if np.isfinite(sig_null) else 'n/a'}; ratio within 0.9-1.1: {((kv.ratio > 0.9) & (kv.ratio < 1.1)).sum()}")
print(kv.groupby("type").agg(n=("ratio", "size"), ratio_median=("ratio", "median"), absdiff_median=("d_colour", lambda v: np.median(np.abs(v)))).round(3).to_string())
uk = k[~k.known]
print(f"(a) {len(uk)} uncatalogued V1 sources with F213: ratio within 0.9-1.1: {((uk.ratio > 0.9) & (uk.ratio < 1.1)).sum()}; |difference| < 0.05: {(uk.d_colour.abs() < 0.05).sum()}")

# ---------------------------------------------------------------- (b) pixel level


def epochs(tid):
    p = os.path.join(OUT, f"epochs_{tid}.csv")
    return pd.read_csv(p) if os.path.exists(p) else None


def night_mag(E, filt, lo, hi):
    g = E[(E.filt == filt) & (E.mjd > lo) & (E.mjd < hi) & E.detected]
    return (float(g.dmag_vs_ref.iloc[0]), float(g.err.iloc[0])) if len(g) else (np.nan, np.nan)


W = dict(sep15=(61298.5, 61300.0), sep30=(61312.5, 61314.0), oct08=(61320.0, 61322.0), oct19=(61331.0, 61333.5))
rows = []
ALLC = CTRL + [c for c in (open(C2F).read().strip().split(",") if os.path.exists(C2F) else []) if c not in CTRL]
for tid in ["S00200"] + ALLC:
    E = epochs(tid)
    if E is None:
        continue
    r = V[V.id == tid].iloc[0]
    d = dict(id=tid, type="candidate" if tid == "S00200" else ((r.vivace if isinstance(r.vivace, str) else r.vsx) or ""))
    for filt in ("F146", "F213", "F184"):
        for w, (lo, hi) in W.items():
            d[f"{filt}_{w}"], d[f"e_{filt}_{w}"] = night_mag(E, filt, lo, hi)
    # brightening sep15 -> sep30 (positive = brighter at sep30) and fading oct08 -> oct19/20 (positive = fainter later)
    for filt in ("F146", "F213"):
        d[f"rise_{filt}"] = d[f"{filt}_sep15"] - d[f"{filt}_sep30"]; d[f"e_rise_{filt}"] = np.hypot(d[f"e_{filt}_sep15"], d[f"e_{filt}_sep30"])
    for filt in ("F184", "F213"):
        d[f"fall_{filt}"] = d[f"{filt}_oct19"] - d[f"{filt}_oct08"]; d[f"e_fall_{filt}"] = np.hypot(d[f"e_{filt}_oct19"], d[f"e_{filt}_oct08"])
    d["rise_diff"] = d["rise_F146"] - d["rise_F213"]; d["e_rise_diff"] = np.hypot(d["e_rise_F146"], d["e_rise_F213"])
    d["fall_diff"] = d["fall_F184"] - d["fall_F213"]; d["e_fall_diff"] = np.hypot(d["e_fall_F184"], d["e_fall_F213"])
    rows.append(d)
P = pd.DataFrame(rows); P.to_csv(os.path.join(OUT, "chromatic_pixel.csv"), index=False)
pd.set_option("display.width", 250)
print("\n(b) pixel level (mag; rise = 09-15/16 minus 09-29/30, fall = 10-19/20 minus 10-07/08; diff = first filter minus F213)")
print(P[["id", "type", "rise_F146", "rise_F213", "rise_diff", "e_rise_diff", "fall_F184", "fall_F213", "fall_diff", "e_fall_diff"]].round(3).to_string(index=False))
# null distribution from the constant comparison stars in the S00200 stamps (same grouping of exposures)
Z = np.load(os.path.join(OUT, "forced_S00200.npz"), allow_pickle=True); KZ = Z["keep"].item(); O = pd.read_csv(os.path.join(OUT, "forced_S00200.csv"))
z1 = np.load(os.path.join(LC, "f0_n1_wfi03.npz")); badexp = {e for e, g in zip(z1["exp"], L.good_exposures(z1)) if not g}


def comp_nights(filt):
    kz = KZ[filt]; Eidx = list(kz["E"]); out = {}
    for w, (lo, hi) in W.items():
        q = [k_ for k_, e in enumerate(Eidx) if lo < Z["mjd"][e] < hi and not (filt == "F146" and Z["exp"][e] in badexp) and kz["zp"][k_] < 0.75]      # trailed frames excluded as in 25
        if q:
            out[w] = pd.Series(-2.5 * np.log10(np.mean(10 ** (-0.4 * kz["res"][q]), 0)), index=kz["comp"])
    return out, pd.Series(kz["fref"], index=kz["comp"])


N = {f: comp_nights(f) for f in ("F146", "F213", "F184") if f in KZ}
null = {}
if "F146" in N and "F213" in N:
    a = (N["F146"][0]["sep15"] - N["F146"][0]["sep30"]); b = (N["F213"][0]["sep15"] - N["F213"][0]["sep30"]); d = (a - b).dropna()
    s1, s2 = N["F146"][1], N["F213"][1]; t1 = float(O[(O.filt == "F146") & O.is_ref].flux04.iloc[0]); t2 = float(O[(O.filt == "F213") & O.is_ref].flux04.iloc[0])
    simb = [i for i in d.index if t1 / 2.5 < s1[i] < t1 * 2.5 and t2 / 2.5 < s2[i] < t2 * 2.5]
    print(f"null restricted to comparison stars within a factor 2.5 of the target flux in both filters: n = {len(simb)}, robust sigma {1.4826*np.median(np.abs(d[simb]-d[simb].median())) if len(simb) > 3 else np.nan:.3f}, values {np.round(sorted(d[simb].values), 3).tolist()}")
    null["rise_diff"] = d; print(f"\nnull (constant comparison stars in the S00200 stamps): rise_diff n = {len(d)}, median {d.median():+.3f}, robust sigma {1.4826*np.median(np.abs(d-d.median())):.3f}, 2.5-97.5% {d.quantile(.025):+.3f}..{d.quantile(.975):+.3f}")
if "F184" in N and "F213" in N and "oct19" in N["F184"][0] and "oct08" in N["F184"][0]:
    a = (N["F184"][0]["oct19"] - N["F184"][0]["oct08"]); b = (N["F213"][0]["oct19"] - N["F213"][0]["oct08"]); d = (a - b).dropna()
    null["fall_diff"] = d; print(f"null: fall_diff n = {len(d)}, median {d.median():+.3f}, robust sigma {1.4826*np.median(np.abs(d-d.median())):.3f}, 2.5-97.5% {d.quantile(.025):+.3f}..{d.quantile(.975):+.3f}")
pd.DataFrame({k_: v for k_, v in null.items()}).to_csv(os.path.join(OUT, "chromatic_null.csv"))
for key in ("rise_diff", "fall_diff"):
    if key in null:
        sg = 1.4826 * np.median(np.abs(null[key] - null[key].median()))
        t = P[P.id == "S00200"][key].iloc[0]
        c = P[(P.id != "S00200") & P[key].notna()]
        print(f"{key}: S00200 {t:+.3f} = {abs(t - null[key].median())/sg:.1f} sigma_null; controls beyond 3 sigma_null: {(np.abs(c[key] - null[key].median()) > 3*sg).sum()} of {len(c)} "
              f"(with |change| > 0.15 mag in either filter: {((np.abs(c[key] - null[key].median()) > 3*sg) & ((c[key.replace('diff','F213')].abs() > 0.15))).sum()} of {(c[key.replace('diff','F213')].abs() > 0.15).sum()})")
# controls against their own errors
for key, big in (("rise", "rise_F146"), ("fall", "fall_F184")):
    c = P[(P.id != "S00200") & P[key + "_diff"].notna()].copy(); c["z"] = c[key + "_diff"] / c["e_" + key + "_diff"]
    c["ratio"] = c[key + "_F213"] / c[big]
    t = P[P.id == "S00200"].iloc[0]
    cb = c[c[big].abs() > 0.2]
    print(f"{key}: {len(c)} controls measured in both filters; |diff| > 2 sigma (own errors): {(c.z.abs() > 2).sum()}, > 3 sigma: {(c.z.abs() > 3).sum()}; "
          f"with |change| > 0.2 mag in the first filter: {len(cb)}, of which > 2 sigma: {(cb.z.abs() > 2).sum()}, > 3 sigma: {(cb.z.abs() > 3).sum()}; ratio F213/first filter for those: median {cb.ratio.median():.2f}, range {cb.ratio.min():.2f}..{cb.ratio.max():.2f}; "
          f"S00200: diff {t[key + '_diff']:+.3f} +- {t['e_' + key + '_diff']:.3f} ({t[key + '_diff']/t['e_' + key + '_diff']:+.1f} sigma), ratio {t[key + '_F213']/t[big]:.3f}")
    rt, ert = t[key + "_F213"] / t[big], t["e_" + key + "_diff"] / abs(t[big])
    print(f"   S00200 ratio {rt:.3f} +- {ert:.3f}; controls with |change| > 0.2 mag whose ratio lies within 2 sigma of 1 at the precision of S00200 ({1-2*ert:.2f}..{1+2*ert:.2f}): {((cb.ratio > 1 - 2*ert) & (cb.ratio < 1 + 2*ert)).sum()} of {len(cb)}")
    print("   by type:", c.assign(type=c.type.str.extract(r"\[(.*?)\]")[0]).groupby("type").agg(n=("z", "size"), n_gt2=("z", lambda v: int((v.abs() > 2).sum())), ratio_median=("ratio", "median")).round(2).to_dict("index"))
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
a = ax[0]
a.plot(kv.dm_aper04, kv.dm_F213, "o", color="C1", ms=4, label=f"catalogued variables ({len(kv)})"); a.plot(uk.dm_aper04, uk.dm_F213, ".", color="0.6", label=f"uncatalogued, stable on night 2 ({len(uk)})")
a.plot([s.dm_aper04], [s.dm_F213], "*", color="C3", ms=14, label="S00200"); a.plot([-1, 1.2], [-1, 1.2], "k-", lw=0.7)
a.set_xlabel("F146 change 09-15 -> 09-29/30 [mag, + = brighter]"); a.set_ylabel("F213 change 09-16 -> 09-30 [mag]"); a.set_title("(a) catalogue level", fontsize=9); a.legend(fontsize=7)
for a, (kx, ky, key, ttl) in zip(ax[1:], (("rise_F146", "rise_F213", "rise_diff", "(b) pixel level: brightening 09-15/16 -> 09-29/30"), ("fall_F184", "fall_F213", "fall_diff", "(b) pixel level: fading 10-07/08 -> 10-19/20"))):
    c = P[P.id != "S00200"]
    a.errorbar(c[kx], c[ky], xerr=c["e_" + kx], yerr=c["e_" + ky], fmt="o", color="C1", ms=4, label="catalogued variables (controls)")
    for r in c.itertuples():
        if np.isfinite(getattr(r, kx)) and np.isfinite(getattr(r, ky)):
            a.annotate(r.type.split("[")[-1].split("]")[0], (getattr(r, kx), getattr(r, ky)), fontsize=6)
    t = P[P.id == "S00200"]
    a.errorbar(t[kx], t[ky], xerr=t["e_" + kx], yerr=t["e_" + ky], fmt="*", color="C3", ms=14, label="S00200")
    lim = [np.nanmin([c[kx].min(), c[ky].min(), -0.2]) - 0.1, np.nanmax([c[kx].max(), c[ky].max(), float(t[kx].iloc[0]) if len(t) else 1]) + 0.2]
    a.plot(lim, lim, "k-", lw=0.7); a.set_xlabel(kx + " [mag]"); a.set_ylabel(ky + " [mag]"); a.set_title(ttl, fontsize=9); a.legend(fontsize=7)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "chromatic_control.png"), dpi=90)

# ---------------------------------------------------------------- (c) S00200: nearest neighbours and centroid of the target, per epoch
S = list(np.load(os.path.join(OUT, "stamps_S00200.npz"), allow_pickle=True)["S"])
M = Z["M"]; inner = Z["inner"]; it = int(Z["it"]); XY = Z["XY"]; F04 = Z["F04"]; kt = int(np.nonzero(inner == it)[0][0])
dist = np.hypot(*(M[inner] - M[it]).T); nbr = [k for k in np.argsort(dist)[1:6] if dist[k] < 2.0]
rows = []
for filt in ("F146", "F213", "F184"):
    kz = KZ[filt]; Eidx = list(kz["E"]); o = O[(O.filt == filt)].reset_index(drop=True)
    e0 = int(np.nonzero((Z["exp"] == o[o.is_ref].exp.iloc[0]) & (Z["det"] == o[o.is_ref].det.iloc[0]) & (Z["filt"] == filt))[0][0])
    for q, e in enumerate(Eidx):
        if kz["zp"][q] > 0.75 or (filt == "F146" and 61312 < Z["mjd"][e] < 61314 and e != e0 and q % 6):      # skip trailed frames; thin the 35 F146 night-2 frames
            continue
        img = S[e]["data"].astype(float); x, y = XY[e, kt]
        yy, xx = np.indices(img.shape); rr = np.hypot(xx - x, yy - y)
        bkg = np.nanpercentile(img[(rr > 12) & (rr < 18)], 20); w = np.where(rr <= 2.5, np.nan_to_num(img - bkg), 0)
        d = dict(filt=filt, exp=Z["exp"][e], det=Z["det"][e], mjd=float(Z["mjd"][e]), cen_dx_mas=float(((w * xx).sum() / w.sum() - x) * 110), cen_dy_mas=float(((w * yy).sum() / w.sum() - y) * 110))
        for n_, k in enumerate(nbr):
            with np.errstate(all="ignore"):
                d[f"nb{n_+1}_dmag"] = float(-2.5 * np.log10(F04[e, k] / F04[e0, k]) - kz["zp"][q])
        rows.append(d)
NB = pd.DataFrame(rows); NB.to_csv(os.path.join(OUT, "neighbours_centroid_S00200.csv"), index=False)
print("\n(c) S00200 neighbours within 2 arcsec (master-list offsets E, N in arcsec; flux relative to the target in the F213 reference exposure):")
e213 = int(np.nonzero((Z["filt"] == "F213") & (Z["mjd"] > 61312) & (Z["mjd"] < 61314))[0][0])
for n_, k in enumerate(nbr):
    print(f"  nb{n_+1}: dE = {M[inner[k]][0]-M[it][0]:+.2f}, dN = {M[inner[k]][1]-M[it][1]:+.2f}, sep = {dist[k]:.2f}, F213 flux ratio to target (09-30) = {F04[e213, k]/F04[e213, kt]:.3f}")
print(NB.round(3).to_string(index=False))
g = NB[NB.filt == "F213"]
print(f"F213 centroid of the target relative to the position predicted from the comparison stars: dx range {g.cen_dx_mas.min():+.1f}..{g.cen_dx_mas.max():+.1f} mas, dy range {g.cen_dy_mas.min():+.1f}..{g.cen_dy_mas.max():+.1f} mas (detector axes; detectors and roll differ between dates)")
