"""Build joined two-night triggered (and quiet-sample) arrays for one field.
Usage: 01_build.py --field F   (F in 0..5). 1 worker."""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import argparse, glob, json, time
import numpy as np
import pandas as pd
from scipy.spatial import cKDTree

here = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(here, "..", ".."))
sys.path.insert(0, here)
import rr_lib as R

LC = os.path.join(ROOT, "work/bulge/lc")
VI = os.path.join(ROOT, "work/bulge/varindex")
WOUT = os.path.join(ROOT, "work/muse_bulgerrl")


def thresholds():
    p = os.path.join(WOUT, "results/varindex_thresholds.json")
    if os.path.exists(p):
        return json.load(open(p))
    v = []
    d = []
    for f in sorted(glob.glob(os.path.join(VI, "f*_n2_wfi??.csv"))):
        x = pd.read_csv(f, usecols=["vchi2", "sin_dchi"])
        v.append(x.vchi2.values); d.append(x.sin_dchi.values)
    v = np.concatenate(v); d = np.concatenate(d)
    th = dict(T99_vchi2=float(np.nanpercentile(v, 99)),
              T999_sindchi=float(np.nanpercentile(d, 99.9)),
              T999_vchi2=float(np.nanpercentile(v, 99.9)),
              n_varindex=int(np.isfinite(v).sum()))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    json.dump(th, open(p, "w"), indent=1)
    return th


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--field", type=int, required=True)
    args = ap.parse_args()
    t00 = time.time()
    th = thresholds()
    F = args.field
    # ---- load units
    units2 = [R.load_unit(os.path.join(LC, f"f{F}_n2_wfi{dd:02d}.npz")) for dd in range(1, 19)]
    units1 = [R.load_unit(os.path.join(LC, f"f{F}_n1_wfi{dd:02d}.npz"),
                           drop_first_of_visit=True) for dd in range(1, 19)]
    t2 = units2[0]["mjd"]; t1 = units1[0]["mjd"]
    for u in units2[1:]:
        assert np.array_equal(u["mjd"], t2), "n2 exp mismatch within field"
    for u in units1[1:]:
        assert np.array_equal(u["mjd"], t1), "n1 exp mismatch within field"
    t = np.concatenate([t1, t2]); seg = np.array([0] * len(t1) + [1] * len(t2))
    # pool night2
    def pool(units):
        keys = ["ra", "dec", "mag", "nn"]
        out = {k: np.concatenate([u[k] for u in units]) for k in keys}
        out["unit"] = np.concatenate([np.full(len(u["ra"]), i, int) for i, u in enumerate(units)])
        out["sid"] = np.concatenate([np.arange(len(u["ra"])) for u in units])
        return out
    P2 = pool(units2); P1 = pool(units1)
    print(f"field {F} pooled n2={len(P2['ra'])} n1={len(P1['ra'])} t1={len(t1)} t2={len(t2)} "
          f"baseline={t.max()-t.min():.3f}d", flush=True)
    # varindex lookup for night2 stars: per unit csv star->(vchi2,sin_dchi)
    vchi2 = np.full(len(P2["ra"]), np.nan); sind = np.full(len(P2["ra"]), np.nan)
    offs = np.concatenate([[0], np.cumsum([len(u["ra"]) for u in units2])])
    for i, u in enumerate(units2):
        fn = os.path.join(VI, f"f{F}_n2_wfi{i+1:02d}.csv")
        if not os.path.exists(fn):
            continue
        x = pd.read_csv(fn, usecols=["star", "vchi2", "sin_dchi"])
        st = x.star.values.astype(int)
        ok = (st >= 0) & (st < len(u["ra"]))
        vchi2[offs[i] + st[ok]] = x.vchi2.values[ok]
        sind[offs[i] + st[ok]] = x.sin_dchi.values[ok]
    # valid counts
    def valid_counts(units, pooled):
        nv = np.zeros(len(pooled["ra"]), int)
        pos = 0
        for u in units:
            m = np.isfinite(u["r"])
            nv[pos:pos + len(u["ra"])] = m.sum(1); pos += len(u["ra"])
        return nv
    nv2 = valid_counts(units2, P2); nv1 = valid_counts(units1, P1)
    trig = ((vchi2 > th["T99_vchi2"]) | (sind > th["T999_sindchi"])) & \
           (P2["mag"] >= 15.5) & (P2["mag"] <= 19.0) & (nv2 >= 28)
    # match night1 -> night2
    c0 = np.cos(np.radians(-29.4))
    fin1 = np.nonzero(np.isfinite(P1["ra"]) & np.isfinite(P1["dec"]))[0]
    tree1 = cKDTree(np.c_[P1["ra"][fin1] * c0, P1["dec"][fin1]])
    qra = np.where(np.isfinite(P2["ra"]), P2["ra"] * c0, -9999.0)
    qdec = np.where(np.isfinite(P2["dec"]), P2["dec"], -9999.0)
    dd, jsub = tree1.query(np.c_[qra, qdec], distance_upper_bound=0.3 / 3600)
    j1 = np.where(np.isfinite(dd), fin1[np.clip(jsub, 0, len(fin1) - 1)], 0)
    joined_ok = np.isfinite(dd) & (nv1[np.clip(j1, 0, len(nv1) - 1)] >= 4)
    counts = dict(field=F, n2_pooled=int(len(P2["ra"])), n1_pooled=int(len(P1["ra"])),
                  n_trig_mag_nv=int(trig.sum()), n_joined_trig=int((trig & joined_ok).sum()),
                  n_matched_any=float(np.isfinite(dd).sum()), thresholds=th,
                  t1_exp=[str(e) for e in units1[0]["exp"]], t2_nexp=int(len(t2)),
                  baseline_d=float(t.max() - t.min()))
    print(counts, flush=True)

    def gather(sel_mask, max_n=None, seed=20261212):
        idx = np.nonzero(sel_mask)[0]
        if max_n is not None and len(idx) > max_n:
            rng = np.random.default_rng(seed + F)
            idx = np.sort(rng.choice(idx, max_n, replace=False))
        N = len(idx)
        Y = np.full((N, len(t)), np.nan, "f4"); YAP = np.full_like(Y, np.nan)
        DY = np.full_like(Y, np.nan); MASK = np.zeros((N, len(t)), bool)
        for row, gi in enumerate(idx):
            u2 = P2["unit"][gi]; s2 = P2["sid"][gi]
            Y[row, len(t1):] = units2[u2]["r"][s2]
            YAP[row, len(t1):] = units2[u2]["rap"][s2]
            sw2 = units2[u2]["sig_w"][s2]
            DY[row, len(t1):] = sw2 if (np.isfinite(sw2) and sw2 > 0) else units2[u2]["sig"][s2]
            MASK[row, len(t1):] = np.isfinite(units2[u2]["r"][s2]) & np.isfinite(units2[u2]["sig"][s2]) & (units2[u2]["sig"][s2] > 0)
            g1 = j1[gi]
            u1 = P1["unit"][g1]; s1 = P1["sid"][g1]
            Y[row, :len(t1)] = units1[u1]["r"][s1]
            YAP[row, :len(t1)] = units1[u1]["rap"][s1]
            DY[row, :len(t1)] = DY[row, len(t1)]
            MASK[row, :len(t1)] = np.isfinite(units1[u1]["r"][s1]) & np.isfinite(units1[u1]["sig"][s1]) & (units1[u1]["sig"][s1] > 0)
        # aperture sigma: reuse DY scaled by ratio sig_a/sig per star approximated by
        # MAD of rap residuals (computed row-wise is costly); store rap sigma via
        # per-star MAD of rap on valid points.
        return dict(Y=Y, YAP=YAP, DY=DY.astype("f4"), MASK=MASK, idx=idx)

    G = gather(trig & joined_ok)
    meta = dict(ra=P2["ra"][G["idx"]], dec=P2["dec"][G["idx"]], mag=P2["mag"][G["idx"]],
                nn=P2["nn"][G["idx"]], unit2=P2["unit"][G["idx"]], sid2=P2["sid"][G["idx"]],
                unit1=P1["unit"][j1[G["idx"]]], sid1=P1["sid"][j1[G["idx"]]],
                vchi2=vchi2[G["idx"]], sindchi=sind[G["idx"]], sep1=dd[G["idx"]])
    np.savez_compressed(os.path.join(WOUT, "joined", f"f{F}_triggered.npz"),
                        t=t, seg=seg, Y=G["Y"], YAP=G["YAP"], DY=G["DY"], MASK=G["MASK"], **meta)
    quiet_mask = (~trig) & joined_ok & (P2["mag"] >= 15.5) & (P2["mag"] <= 19.0) & (nv2 >= 28)
    Q = gather(quiet_mask, max_n=3000)
    qmeta = dict(ra=P2["ra"][Q["idx"]], dec=P2["dec"][Q["idx"]], mag=P2["mag"][Q["idx"]],
                 nn=P2["nn"][Q["idx"]], unit2=P2["unit"][Q["idx"]], sid2=P2["sid"][Q["idx"]],
                 unit1=P1["unit"][j1[Q["idx"]]], sid1=P1["sid"][j1[Q["idx"]]])
    np.savez_compressed(os.path.join(WOUT, "joined", f"f{F}_quiet.npz"),
                        t=t, seg=seg, Y=Q["Y"], YAP=Q["YAP"], DY=Q["DY"], MASK=Q["MASK"], **qmeta)
    counts["n_quiet_sample"] = int(len(Q["idx"])); counts["seconds"] = float(time.time() - t00)
    json.dump(counts, open(os.path.join(WOUT, "results", f"build_f{F}.json"), "w"), indent=1)
    print(f"field {F} done trig={len(G['idx'])} quiet={len(Q['idx'])} "
          f"{counts['seconds']:.0f}s", flush=True)


if __name__ == "__main__":
    main()
