#!/usr/bin/env python3
"""Revised vetting of the 21 stars at z >= 5 (after the independent review). Adds what the first vetting left out:
  * secondary-eclipse scan over ALL phases (running-median flattened, boxcar of one primary duration), not only phase 0.5;
  * V-shape veto (b > 1 - rp) and first/second-half and odd/even split of the template score (PREREG vetoes 2 and 4);
  * DV centroid offsets from the NASA Exoplanet Archive cumulative KOI table (koi_dicco_msky, koi_dikco_msky and errors);
  * current archive disposition and stellar-eclipse / not-transit-like / centroid / ephemeris-match flags, and Kepler Eclipsing Binary Catalog membership
    (Kirk et al. 2016, VizieR J/AJ/151/68, KOI period matched at 0.5, 1 or 2 times the catalogue period).
Inputs in inputs/ (koi_cumulative.csv: rows of the 200 target KOIs from the archive TAP table `cumulative`; keb_targets.json: Kepler EB Catalog rows from VizieR J/AJ/151/68 for the 200 KIC ids).
Writes results/revised_vetting.json and re-vets the anomaly records. Not run: running-median detrending variant and rotation-period check (recorded as skipped)."""
import json, os, sys
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
REV = Path(os.environ.get("REVISE_INPUTS", ROOT / "inputs"))
sys.path[:0] = [str(ROOT), os.environ.get("LANEKIT_HOME", "")]
from lane import pipeline as P, transit as T  # noqa: E402
from lanekit import anomaly  # noqa: E402
TH = P.TH
SCAN_SIGMA = 10.0      # own all-phase scan counts as a secondary only above 10 sigma: set AFTER seeing that the scan reaches 9 sigma on planted triangles with no secondary (red noise); see injection_vetting_survival.json


def flatten(t, f, per, t0, dur):
    """Divide by a running median (window max(1 d, 6 durations)) computed with the primary events masked."""
    x = ((t - t0 + per / 2) % per) - per / 2
    g = pd.Series(np.where(np.abs(x) < 1.0 * dur, np.nan, f))
    n = int(max(1.0, 6 * dur) / 0.0204) | 1
    med = g.rolling(n, center=True, min_periods=n // 4).median().to_numpy()
    return f / med


def secondary_scan(t, f, per, t0, dur):
    """Deepest dip (boxcar of one primary duration) at any phase outside +-1.5 durations of the primary. Returns (phase, depth_ppm, sigma)."""
    y = flatten(t, f, per, t0, dur)
    ph = ((t - t0) / per) % 1.0
    ok = np.isfinite(y)
    ph, y = ph[ok], y[ok]
    ex = np.minimum(ph, 1 - ph) * per < 1.5 * dur
    sd = 1.4826 * np.median(np.abs(y[~ex] - np.median(y[~ex])))
    nb = int(min(4000, max(40, np.ceil(per / (0.25 * dur)))))
    w = max(1, int(round(dur / per * nb)))
    idx = np.minimum((ph * nb).astype(int), nb - 1)
    s = np.bincount(idx, weights=y - 1.0, minlength=nb)
    c = np.bincount(idx, minlength=nb).astype(float)
    S = sum(np.roll(s, -k) for k in range(w)); C = sum(np.roll(c, -k) for k in range(w))
    centre = (np.arange(nb) + w / 2.0) / nb
    good = (C >= 10) & (np.minimum(centre % 1, 1 - centre % 1) * per > 1.5 * dur + 0.5 * dur)
    if not good.any():
        return None, None, None
    depth = np.where(good, -S / np.maximum(C, 1), -np.inf)
    sig = np.where(good, depth / (sd / np.sqrt(np.maximum(C, 1))), -np.inf)
    j = int(np.argmax(sig))
    return float(centre[j] % 1), float(depth[j] * 1e6), float(sig[j])


def main():
    koi = pd.read_csv(REV / "koi_cumulative.csv").set_index("kepoi_name")
    keb = {int(k): v for k, v in json.load(open(REV / "keb_targets.json")).items()}
    targets = pd.read_csv(ROOT / "data" / "targets.csv")
    res, recs = {}, anomaly.select(lane="occulter-shapes")
    for r in recs:
        kid = int(r["source_id"].split()[-1])
        ev0 = r.get("evidence") or {}
        per, t0, dur = float(ev0["period"]), float(ev0["t0"]), float(ev0["duration_d"])
        tmpl = ev0["template"]
        t, f, q = T.fetch_star(kid)
        k = koi.loc[ev0["koi"]]
        ph, dep, sg = secondary_scan(t, f, per, t0, dur)
        a = T.analyse(t, f, per, t0, dur, float(ev0["depth"]))
        theta = a["theta"]
        evs = T.events(t, f, per, t0, dur)
        es = np.array([T.shape_scores(e["x"], e["y"], a["sig"], theta, per)[tmpl] for e in evs])
        tc = np.array([e["tc"] for e in evs]); full = a["scores"][tmpl]; sgn = np.sign(full) or 1.0
        def part(m):
            return float(np.sum(es[m]) / np.sqrt(max(m.sum(), 1)) * sgn) if m.sum() >= 3 else None
        half = tc < np.median(tc); par = (np.arange(len(tc)) % 2) == 0
        full_n = float(np.sum(es) / np.sqrt(len(es)) * sgn)
        splits = {"first_half": part(half), "second_half": part(~half), "odd": part(~par), "even": part(par)}
        split_ok = all(v is not None and v > 0 and v >= float(TH["split_keep"]) * full_n / np.sqrt(2) for v in splits.values())
        dist = float(k.koi_dicco_msky) / float(k.koi_dicco_msky_err) if k.koi_dicco_msky_err else None
        dist2 = float(k.koi_dikco_msky) / float(k.koi_dikco_msky_err) if k.koi_dikco_msky_err else None
        cen = max(abs(x) for x in (dist, dist2) if x is not None) if (dist is not None or dist2 is not None) else None
        eb = keb.get(kid)
        eb_match = bool(eb and any(abs(float(k.koi_period) / eb["per"] - m) < 0.02 * m for m in (0.5, 1.0, 2.0)))
        vshape = bool(float(theta[2]) > 1 - float(theta[0]))
        out = {"kepid": kid, "koi": ev0["koi"], "z": float(ev0["stat"]), "template": tmpl, "teff": ev0.get("teff"),
               "archive_disposition": k.koi_disposition, "fpflag_nt": int(k.koi_fpflag_nt), "fpflag_ss": int(k.koi_fpflag_ss), "fpflag_co": int(k.koi_fpflag_co), "fpflag_ec": int(k.koi_fpflag_ec),
               "secondary_phase": ph, "secondary_depth_ppm": dep, "secondary_sigma_allphase": sg,
               "impact_b": float(theta[2]), "rp": float(theta[0]), "v_shape": vshape, "splits_sigma_signed": splits, "splits_ok": bool(split_ok),
               "dicco_sigma": dist, "dikco_sigma": dist2, "dicco_arcsec": [float(k.koi_dicco_msky), float(k.koi_dicco_msky_err)], "dikco_arcsec": [float(k.koi_dikco_msky), float(k.koi_dikco_msky_err)],
               "centroid_shift_sigma": cen, "kepler_eb_catalog": bool(eb), "kepler_eb_period": eb["per"] if eb else None, "kepler_eb_morph": eb["morph"] if eb else None, "kepler_eb_period_match": eb_match}
        # inputs to the checklist: the secondary-eclipse input is true when the all-phase scan finds > SCAN_SIGMA or the Robovetter stellar-eclipse flag (koi_fpflag_ss) is set
        sec_flag = bool((sg is not None and sg > SCAN_SIGMA) or int(k.koi_fpflag_ss) == 1)
        ev = {"secondary_eclipse_detected": sec_flag, "secondary_eclipse_source": ("all-phase scan" if sg is not None and sg > SCAN_SIGMA else "Robovetter stellar-eclipse flag (koi_fpflag_ss)") if sec_flag else "none",
              "secondary_sigma_allphase": sg, "secondary_phase": ph, "centroid_shift_sigma": cen, "known_disposition": k.koi_disposition, "known_eclipsing_binary_catalog": bool(eb_match),
              "v_shape_b_gt_1_minus_rp": vshape, "time_split_ok": bool(split_ok)}
        v = anomaly.vet(r["id"], evidence=ev, by="technosig-search-2 (revision after independent review)")
        out["status"] = v.get("status"); out["rio"] = v.get("rio", {}).get("R") if isinstance(v.get("rio"), dict) else v.get("rio")
        res[r["id"]] = out
        print(kid, out["koi"], out["status"], f"z={out['z']:.1f}", "sec", None if sg is None else (round(ph, 3), round(dep), round(sg, 1)), "fpss", int(k.koi_fpflag_ss), "EB", eb_match, "cen", None if cen is None else round(cen, 1), "V", vshape, "split", split_ok, flush=True)
    (ROOT / "results" / "revised_vetting.json").write_text(json.dumps(res, indent=1, default=str))
    cur = koi.reset_index().drop_duplicates("kepoi_name").set_index("kepoi_name")
    disp = {n: cur.loc[n, "koi_disposition"] for n in targets["koi"] if n in cur.index}
    cnt = pd.Series(disp).value_counts().to_dict()
    old = targets["disposition"].value_counts().to_dict() if "disposition" in targets else {}
    ebc = sum(1 for _, r_ in targets.iterrows() if int(r_["kepid"]) in keb)
    (ROOT / "results" / "dispositions_current.json").write_text(json.dumps({"current_archive": cnt, "targets_csv": old, "n_in_kepler_eb_catalog_any_period": ebc, "changed": [n for n in disp if n in set(targets['koi']) and disp[n] != dict(zip(targets['koi'], targets['disposition'])).get(n)]}, indent=1))
    print(cnt, old, ebc)


if __name__ == "__main__":
    main()
