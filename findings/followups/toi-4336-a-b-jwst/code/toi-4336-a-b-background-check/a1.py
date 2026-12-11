"""A1 (PREREG.md): band-minus-continuum depth test on a NIRSpec G395H transit.

usage: a1.py CONFIG REDUCTION [--quick]
  CONFIG: toi4336 | k218 | w39   REDUCTION: x1d | own
Writes ~/data/spectra/a1/<config>-<reduction>.json
"""
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lc  # noqa: E402

DATA = os.environ.get("SPECTRA_DATA", os.path.expanduser("~/data/spectra"))
CONF = {
    # P from discovery papers; geometry fitted on the white light
    "toi4336": dict(raw="toi4336", P=16.3364, band=(3.20, 3.50), cont=[(2.90, 3.15), (3.55, 3.70)], ars=(20, 120)),
    "k218": dict(raw="k218", P=32.940, band=(3.20, 3.50), cont=[(2.90, 3.15), (3.55, 3.70)], ars=(40, 140)),
    # WASP-39 b known answer: CO2 against NRS2 flanks
    "k218co2": dict(raw="k218", P=32.940, band=(4.20, 4.45), cont=[(3.90, 4.10), (4.60, 4.85)], ars=(40, 140)),
    "w39": dict(raw="w39", P=4.0552941, band=(4.20, 4.45), cont=[(3.90, 4.10), (4.60, 4.85)], ars=(5, 20)),
}
NRS1 = (2.90, 3.70)
NRS2 = (3.85, 5.10)
NSTEP, NBURN = 2000, 700


def load(cfg, red):
    out = {}
    for det in ("nrs1", "nrs2"):
        if red == "x1d":
            pat = f"{DATA}/raw/{cfg['raw']}/*{det}_x1dints.fits"
            t, w, f, e = lc.load_x1dints(pat)
        else:
            d = np.load(f"{DATA}/reduced/{cfg['raw']}-own{os.environ.get('A1_OWNTAG', '')}-{det}.npz")
            t, w, f, e = d["t"], d["w"], d["f"], d["e"]
        out[det] = lc.clean(t, w, f, e)
    return out


def det_of(wmin):
    return "nrs1" if wmin < 3.75 else "nrs2"


CM = {}  # detector -> common-mode series (white data / white model)


def lcurve(D, ranges, cm=True):
    det = det_of(ranges[0][0])
    t, w, f, e, good = D[det]
    r = lc.band(t, w, f, e, good, ranges, None)
    if r is None:
        return None
    fl, er, n = r
    med = np.median(fl)
    y, ye = fl / med, er / med
    if cm and det in CM:
        y = y / CM[det]
        ye = ye / CM[det]
    return t, y, ye, n


def build_cm(D, cfg, geom, order):
    """D2: per-detector common-mode series from the white light with NRS1 geometry fixed."""
    for det, rng in (("nrs1", NRS1), ("nrs2", NRS2)):
        t, y, ye, n = lcurve(D, [rng], cm=False)
        F = lc.Fit(t, y, ye, order=order, geom=geom, P=cfg["P"])
        best, _ = F.optimize(F.start(k=0.06))
        best, _ = F.optimize(best)
        CM[det] = y / F.model(best)


def fit_white(D, cfg, order):
    t, y, yerr, n = lcurve(D, [NRS1], cm=False)
    # crude T0: minimum of 30-min running mean
    k = max(3, int(30 / (np.median(np.diff(t)) * 1440)))
    sm = np.convolve(y, np.ones(k) / k, mode="same")
    t0g = t[k:-k][np.argmin(sm[k:-k])]
    F = lc.Fit(t, y, yerr, order=order, prior=dict(ars=cfg["ars"], t0=(t0g - 0.1, t0g + 0.1)), P=cfg["P"])
    th0 = F.start(t0=t0g, ars=np.mean(cfg["ars"]), b=0.3, k=np.sqrt(max(1e-5, 1 - sm[k:-k].min())))
    best, lp = F.optimize(th0)
    return F, best, lp


def fit_band(args):
    t, y, yerr, geom, order, P, seed = args
    F = lc.Fit(t, y, yerr, order=order, geom=geom, P=P)
    th0 = F.start(k=0.06)
    # start k from depth estimate
    best, _ = F.optimize(th0)
    ch = F.mcmc(best, nsteps=NSTEP, nburn=NBURN, seed=seed)
    depth = ch[:, 0] ** 2
    resid = y - F.model(np.median(ch, axis=0))
    beta = lc.beta_factor(t, resid)
    return dict(depth_med=float(np.median(depth)), depth_std=float(np.std(depth)), beta=beta,
                rms_ppm=float(np.std(resid) * 1e6), samples=depth[:: max(1, len(depth) // 4000)].tolist())


def delta(rb, rc):
    """Delta = depth(B) - depth(C) with each side's std multiplied by its beta."""
    d = rb["depth_med"] - rc["depth_med"]
    s = np.hypot(rb["depth_std"] * rb["beta"], rc["depth_std"] * rc["beta"])
    return d * 1e6, s * 1e6


def windows():
    out = []
    for lo, hi in (NRS1, NRS2):
        for a in np.arange(lo, hi - 0.30 + 1e-9, 0.02):
            a = round(a, 3)
            w = (a, round(a + 0.30, 3))
            cont = []
            for c0, c1 in ((a - 0.25, a - 0.05), (a + 0.35, a + 0.55)):
                c0, c1 = max(c0, lo), min(c1, hi)
                if c1 - c0 > 0.02:
                    cont.append((round(c0, 3), round(c1, 3)))
            if sum(c1 - c0 for c0, c1 in cont) < 0.15 - 1e-9:
                continue
            null = not (w[0] < 3.55 and w[1] > 3.15) and not (w[0] < 4.45 and w[1] > 4.15)
            out.append(dict(win=w, cont=cont, null=null))
    return out


def unit_shape(F, best):
    """White-light transit normalised to unit depth at mid-transit (no baseline)."""
    t0, ars, b, k, q1, q2, c, _ = F.unpack(best)
    m = F.tm.flux(t0, k, ars, b, q1, q2)
    return (1 - m) / (1 - m).max(), t0


def mock_transits(t, ratio, shape, t0, step_min=15.0):
    """Fit A*shape(t - s) + linear baseline to differential LC at shifted mid-times."""
    inT = shape > 0
    half = 0.5 * (t[inT].max() - t[inT].min())
    res = []
    tt = t - t0
    for s in np.arange(tt.min() + half, tt.max() - half, step_min / 1440.0):
        if abs(s) < 2 * half and s != 0:
            continue
        sh = np.interp(tt - s, tt, shape, left=0, right=0)
        X = np.vstack([np.ones_like(t), tt, -sh]).T
        coef, *_ = np.linalg.lstsq(X, ratio, rcond=None)
        r = ratio - X @ coef
        cov = np.linalg.inv(X.T @ X) * np.var(r)
        res.append(dict(shift_h=float(s * 24), A_ppm=float(coef[2] * 1e6), err_ppm=float(np.sqrt(cov[2, 2]) * 1e6)))
    X = np.vstack([np.ones_like(t), tt, -shape]).T
    coef, *_ = np.linalg.lstsq(X, ratio, rcond=None)
    r = ratio - X @ coef
    cov = np.linalg.inv(X.T @ X) * np.var(r)
    real = dict(shift_h=0.0, A_ppm=float(coef[2] * 1e6), err_ppm=float(np.sqrt(cov[2, 2]) * 1e6),
                beta=lc.beta_factor(t, r))
    return real, res


def main():
    name, red = sys.argv[1], sys.argv[2]
    quick = "--quick" in sys.argv
    raw = None
    if "@" in name:
        name, raw = name.split("@")
    cfg = dict(CONF[name])
    if raw:
        cfg["raw"] = raw
        name = f"{name}@{raw}"
    os.makedirs(f"{DATA}/a1", exist_ok=True)
    out = dict(config=name, reduction=red, started=time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()))
    D = load(cfg, red)
    out["n_int"] = {k: int(len(v[0])) for k, v in D.items()}
    out["n_good_cols"] = {k: int(v[4].sum()) for k, v in D.items()}

    # white light: linear vs quadratic by BIC (>10 needed for quadratic)
    F1, b1, _ = fit_white(D, cfg, 1)
    F2, b2, _ = fit_white(D, cfg, 2)
    bic1, bic2 = F1.bic(b1), F2.bic(b2)
    order = 2 if bic1 - bic2 > 10 else 1
    F, best = (F2, b2) if order == 2 else (F1, b1)
    ch = F.mcmc(best, nsteps=1500 if quick else 4000, nburn=500 if quick else 1500)
    med = np.median(ch, axis=0)
    t0, ars, b = med[0], med[1], med[2]
    out["white"] = dict(order=order, bic_lin=float(bic1), bic_quad=float(bic2), t0=float(t0), ars=float(ars), b=float(b),
                        t0_std=float(np.std(ch[:, 0])), ars_std=float(np.std(ch[:, 1])), b_std=float(np.std(ch[:, 2])),
                        depth_ppm=float(np.median(ch[:, 3] ** 2) * 1e6), depth_std_ppm=float(np.std(ch[:, 3] ** 2) * 1e6),
                        rms_ppm=float(np.std(F.y - F.model(med)) * 1e6))
    geom = (t0, ars, b)
    print(json.dumps(out["white"]), flush=True)
    use_cm = os.environ.get("A1_NOCM") is None
    if use_cm:
        build_cm(D, cfg, geom, order)
    out["common_mode"] = use_cm

    jobs, keys = [], []

    def add(key, ranges, seed, inj=None, cm=True):
        r = lcurve(D, ranges, cm=cm)
        if r is None:
            return
        t, y, yerr, n = r
        if inj is not None:
            y = y * (1 - inj)
        jobs.append((t, y, yerr, geom, order, cfg["P"], seed)); keys.append(key)

    add("band", [cfg["band"]], 11)
    add("cont", cfg["cont"], 12)
    shape, _ = unit_shape(F, med)
    tB = lcurve(D, [cfg["band"]])[0]
    # injection: +98 ppm extra depth into the band (A1 control 3); for w39/k218 same amount
    add("band_inj98", [cfg["band"]], 13, inj=98e-6 * shape)
    add("band_nocm", [cfg["band"]], 14, cm=False)
    add("cont_nocm", cfg["cont"], 15, cm=False)
    W = [] if quick else windows()
    for i, wdef in enumerate(W):
        add(f"w{i}:B", [wdef["win"]], 100 + 2 * i)
        add(f"w{i}:C", wdef["cont"], 101 + 2 * i)

    nproc = int(os.environ.get("A1_PROCS", "3"))
    with ProcessPoolExecutor(nproc) as ex:
        res = dict(zip(keys, ex.map(fit_band, jobs)))

    d, s = delta(res["band"], res["cont"])
    di, si = delta(res["band_inj98"], res["cont"])
    out["primary"] = dict(band=cfg["band"], cont=cfg["cont"], delta_ppm=d, sigma_ppm=s, z=d / s,
                          depth_band_ppm=res["band"]["depth_med"] * 1e6, depth_cont_ppm=res["cont"]["depth_med"] * 1e6,
                          beta_band=res["band"]["beta"], beta_cont=res["cont"]["beta"])
    dn, sn = delta(res["band_nocm"], res["cont_nocm"])
    out["primary_nocm"] = dict(delta_ppm=dn, sigma_ppm=sn, z=dn / sn, beta_band=res["band_nocm"]["beta"], beta_cont=res["cont_nocm"]["beta"])
    out["injection"] = dict(injected_ppm=98.0, delta_ppm=di, sigma_ppm=si, recovered_ppm=di - d)

    scan = []
    for i, wdef in enumerate(W):
        if f"w{i}:B" in res and f"w{i}:C" in res:
            dd, ss = delta(res[f"w{i}:B"], res[f"w{i}:C"])
            scan.append(dict(win=wdef["win"], cont=wdef["cont"], null=wdef["null"], delta_ppm=dd, sigma_ppm=ss, z=dd / ss))
    out["scan"] = scan
    nz = np.array([w["z"] for w in scan if w["null"]])
    if len(nz):
        rms = float(np.sqrt(np.mean(nz ** 2)))
        out["lookelsewhere"] = dict(n_null=int(len(nz)), rms_z_null=rms, z_cal=out["primary"]["z"] / max(1.0, rms),
                                    rank_frac=float(np.mean(nz < out["primary"]["z"])))

    # mock transits on the B/C differential light curve
    rB, rC = lcurve(D, [cfg["band"]], cm=False), lcurve(D, cfg["cont"], cm=False)
    ratio = rB[1] / rC[1]
    real, mocks = mock_transits(rB[0], ratio / np.median(ratio), shape, t0)
    A = np.array([m["A_ppm"] for m in mocks])
    out["mock"] = dict(real=real, n=len(mocks), mocks=mocks,
                       frac_ge_real=float(np.mean(A >= real["A_ppm"])) if len(A) else None,
                       rms_A_ppm=float(np.std(A)) if len(A) else None)
    out["finished"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    fn = f"{DATA}/a1/{name}-{red}{os.environ.get('A1_OWNTAG', '') if red == 'own' else ''}{'-quick' if quick else ''}.json"
    # drop samples from scan fits to keep file small
    json.dump(out, open(fn, "w"), indent=1)
    np.savez_compressed(fn.replace(".json", "-samples.npz"), band=res["band"]["samples"], cont=res["cont"]["samples"])
    print(json.dumps(dict(primary=out["primary"], primary_nocm=out["primary_nocm"], injection=out["injection"], lookelsewhere=out.get("lookelsewhere"),
                          mock={k: v for k, v in out["mock"].items() if k != "mocks"}), indent=1))


if __name__ == "__main__":
    main()
