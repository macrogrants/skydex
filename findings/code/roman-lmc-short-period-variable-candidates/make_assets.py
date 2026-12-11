"""Cutouts, plot series and derived tables for the Skydex entry of the LMC short-period variable-star candidates.
usage (from the project root): python skydex/lmcvar/roman-lmc-short-period-variable-candidates/make_assets.py
Reads work/lmcvar/catalogue/*.csv, work/lmcvar/sel/catalogue_periodic.parquet and the pixel strips of step 6
(work/lmcvar/pix); writes into this directory."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, json, glob, importlib
import numpy as np, pandas as pd
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "code", "lmcvar"))
import vlib as V
pv = importlib.import_module("07_pixverify")
CAT = os.path.join(V.W, "catalogue"); SEL = os.path.join(V.W, "sel"); H = 7
CUT = ["RLMCV 03-062925", "RLMCV 09-051071", "RLMCV 17-017797", "RLMCV 16-014835"]      # the four stars shown as cutouts


def webp(a, name, lo, hi, asinh=False):
    v = np.clip((a - lo) / (hi - lo), 0, 1)
    if asinh: v = np.arcsinh(10 * v) / np.arcsinh(10)
    im = Image.fromarray((255 * v[::-1]).astype("u1")).resize((512, 512), Image.NEAREST).convert("RGB")     # row 0 at the bottom, as in the detector frame
    fn = os.path.join(HERE, name); im.save(fn, "WEBP", quality=90, method=6); return os.path.getsize(fn)


if __name__ == "__main__":
    C = pd.concat([pd.read_csv(f) for f in sorted(glob.glob(os.path.join(CAT, "periodic_*.csv")))], ignore_index=True)
    for c in ("known", "pix", "fl", "near", "note"): C[c] = C[c].fillna("")
    M = pd.read_parquet(os.path.join(SEL, "catalogue_periodic.parquet"), columns=["name", "det", "sid", "Z", "A_Z", "f_ref", "P_d"]).rename(columns={"name": "id", "Z": "Z_full"})
    C = C.merge(M, on="id"); C["zA_expected"] = (C.Z_full * 216 / 646 / 1.69); unc = C.known == ""
    meta = dict(n_periodic=int(len(C)), n_uncatalogued=int(unc.sum()), by_dateA={k: int(v) for k, v in C[unc].dA.value_counts().items()},
                by_class={k: int(v) for k, v in C[unc].cls.value_counts().items()})
    # stars where date A had the sensitivity (expected Z_A >= 20) and did not confirm
    st = C[(C.dA == "N") & (C.zA_expected >= 20)]
    st[["id", "ra", "dec", "f146", "P_h", "amp", "cls", "Z", "zA_expected", "A_Z", "pix", "known"]].round({"A_Z": 1, "zA_expected": 1}).to_csv(os.path.join(HERE, "dateA_expected_but_not_confirmed.csv"), index=False)
    meta["dateA_expected_but_not_confirmed"] = dict(n=int(len(st)), n_uncatalogued=int((st.known == "").sum()), by_class={k: int(v) for k, v in st.cls.value_counts().items()})
    # positions (the delivered positions.csv is just over 500 KB): periodic stars and eclipse-event stars separately
    P = pd.read_csv(os.path.join(CAT, "positions.csv")); print("positions columns", P.columns.tolist(), len(P))
    ev = pd.read_csv(os.path.join(CAT, "eclipse_events.csv"))
    isper = (P.cls != "E").values
    P[isper].to_csv(os.path.join(HERE, "positions_periodic.csv"), index=False); P[~isper].to_csv(os.path.join(HERE, "positions_eclipse_events.csv"), index=False)
    meta["positions"] = dict(periodic=int(isper.sum()), eclipse_events=int((~isper).sum()), bytes=[os.path.getsize(os.path.join(HERE, f)) for f in ("positions_periodic.csv", "positions_eclipse_events.csv")])
    meta["eclipse_events"] = dict(n=int(len(ev)), n_uncatalogued=int((ev.known.fillna("") == "").sum()))
    # plot series: period against magnitude by class; random subsample of the uncatalogued stars, all catalogued ones, and the four cutout stars
    rng = np.random.default_rng(20261211); col = {"DSCT": "#257de0", "EW": "#f47230", "EA": "#00b894", "ROT/ELL": "#f2a600", "UNCL": "#ee7fac", "RRL": "#008a17"}
    lab = {"DSCT": "delta Scuti-like", "EW": "contact binary-like (orbital period)", "EA": "detached eclipsing-like (orbital period)", "ROT/ELL": "rotation or ellipsoidal-like", "UNCL": "unclassified", "RRL": "RR Lyrae-like"}
    nshow = {"DSCT": 1100, "EW": 350, "EA": 200, "ROT/ELL": 300, "UNCL": 350, "RRL": 10}; series = []
    U = C[unc & ~C.id.isin(CUT)]
    for cls in ["DSCT", "EW", "EA", "ROT/ELL", "UNCL", "RRL"]:
        g = U[U.cls == cls]; k = min(nshow[cls], len(g)); s = g.iloc[np.sort(rng.choice(len(g), k, replace=False))]
        series.append(dict(label="%s (%d of %d shown)" % (lab[cls], k, len(g) + int((C[unc].id.isin(CUT) & (C[unc].cls == cls)).sum())), color=col[cls], style="points", points=[[round(float(a), 4), round(float(b), 2)] for a, b in zip(s.P_h, s.f146)]))
    K = C[~unc]; series.append(dict(label="already in a catalogue (all %d)" % len(K), color="#94a3b8", style="points", points=[[round(float(a), 4), round(float(b), 2)] for a, b in zip(K.P_h, K.f146)]))
    S = C[C.id.isin(CUT)].set_index("id").loc[CUT].reset_index(); series.append(dict(label="the four stars in the cutouts", color="#1f2328", style="points", points=[[round(float(a), 4), round(float(b), 2)] for a, b in zip(S.P_h, S.f146)]))
    json.dump(series, open(os.path.join(HERE, "plot_series.json"), "w")); meta["plot_points"] = int(sum(len(s["points"]) for s in series))
    # cutouts: mean image and phase-free amplitude S/N map of the 15x15 pixel stamps, detector frame
    plan = {n: (d, k) for d, k, n in json.load(open(os.path.join(pv.PIX, "highlight_strips.json")))}; imgs = []
    for name in CUT:
        det, k = plan[name]; c = C[C.id == name].iloc[0]; sid = int(c.sid)
        z = dict(np.load(os.path.join(pv.PIX, f"{det}_c{k}.npz"))); inf = pd.read_csv(os.path.join(V.LC, f"{det}_d1_exposures.csv")).iloc[z["use"]].reset_index(drop=True)
        t = inf.mjd_mid.values - inf.mjd_mid.values[0]
        stz = pd.read_parquet(os.path.join(V.W, "s1", f"{det}_d1_stars.parquet")).set_index("sid").loc[z["sid"]].reset_index()
        r, nu, good, quiet, cmexp = pv.strip_lc(z, stz, inf); i = int(np.where(z["sid"] == sid)[0][0]); it = int(np.where(z["tsid"] == sid)[0][0])
        Sx = z["stamps"][it].astype("f8") - z["sky"][i][:, None, None]; Sx = Sx / (1 + cmexp)[:, None, None]; mean_img = np.nanmean(Sx[good], axis=0)
        Pm = Sx[good].reshape(good.sum(), -1); Pm = np.where(np.isfinite(Pm), Pm, 0); Pm = nu.Q @ Pm
        ph = 2 * np.pi * c.f_ref * t[good]; B = nu.Q @ np.c_[np.cos(ph), np.sin(ph)]; co, *_ = np.linalg.lstsq(B, Pm, rcond=None); res = Pm - B @ co
        noise = res.std(0) / np.sqrt((B ** 2).sum() / 2); SN = (np.hypot(co[0], co[1]) / noise).reshape(15, 15)
        tag = name.split()[1]; lo, hi = np.nanpercentile(mean_img, 5), np.nanmax(mean_img)
        b1 = webp(mean_img, f"{tag}_mean.webp", lo, hi, asinh=True); b2 = webp(SN, f"{tag}_amp.webp", 0.0, float(SN.max()))
        offx = float(np.nanmean(z["off"][it, :, 0])); offy = float(np.nanmean(z["off"][it, :, 1]))
        imgs.append(dict(id=name, det=det, ra=float(c.ra), dec=float(c.dec), cls=c.cls, period_h=float(c.P_h), amp=float(c.amp), f146=float(c.f146), n_exposures=int(good.sum()),
                         files=[f"{tag}_mean.webp", f"{tag}_amp.webp"], bytes=[b1, b2], star_offset_from_stamp_centre_px=[round(offx, 2), round(offy, 2)],
                         mean_stretch_nJy_per_pix=[float(lo), float(hi)], amp_map_max_sn=float(SN.max()), amp_map_stretch_sn=[0.0, float(SN.max())]))
        print(name, det, b1, b2, "max S/N %.1f" % SN.max(), "offset", round(offx, 2), round(offy, 2), flush=True)
    meta["cutouts"] = dict(pixels=512, native_pixels=15, arcsec_per_native_pixel=0.11, field_of_view_arcsec=1.65, orientation="detector frame (not north-up), nearest-neighbour enlargement",
                           mean="mean of the sky-subtracted stamps of the good date-B exposures, asinh stretch", amp="amplitude of the sinusoid at the catalogue frequency fitted to each pixel, divided by its noise (phase-free); linear stretch from 0 to the maximum",
                           images=imgs)
    json.dump(meta, open(os.path.join(HERE, "assets.json"), "w"), indent=1); print(json.dumps({k: v for k, v in meta.items() if k != "cutouts"}, indent=0))
