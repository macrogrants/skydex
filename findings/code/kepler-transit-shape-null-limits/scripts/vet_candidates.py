#!/usr/bin/env python3
"""After ./run.sh: vet every anomaly this lane emitted with lanekit's `transit_shape` checklist and Rio 2.0 (PREREG vetoes 1-7).
Per candidate (the star's cached light curve in ~/data/occulter-shapes/lc is re-analysed):
  * detrend veto: z recomputed with a +-4 duration cubic baseline (kept if >= detrend_keep x z);
  * split veto: z-sign of the template score in odd/even events and in the first/second half of the mission;
  * spots: per-event template scores; event-to-event scatter against the expected error (ratio > spot_scatter => event-specific, spot-like);
  * grazing binary: secondary eclipse at phase 0.5 (sigma) and odd-even depth difference (sigma);
  * systematics: independent seasons (Kepler quarter mod 4) where the score keeps its sign (|S| > 1.5 sigma_pseudo), and whether events sit at data gaps;
  * gravity darkening / oblateness: Teff > teff_gravity_k recorded (natural cause, noted in evidence);
  * blends: centroid shift untestable (not in the public tables used) -> left out, never a pass.
Writes results/vetting.json."""
import os
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), os.environ.get("LANEKIT_HOME", "")]
from lane import pipeline as P, transit as T  # noqa: E402
from lanekit import anomaly  # noqa: E402

TH = P.TH


def event_scores(evs, theta, per, sig, tmpl):
    out = []
    for e in evs:
        s = T.shape_scores(e["x"], e["y"], sig, theta, per)
        out.append(s[tmpl])
    return np.array(out)


def main():
    recs = anomaly.select(lane="occulter-shapes")
    res = {}
    for r in recs:
        kid = int(r["source_id"].split()[-1])
        ev0 = r.get("evidence") or {}
        per, t0, dur, depth = float(ev0["period"]), float(ev0["t0"]), float(ev0["duration_d"]), float(ev0["depth"])
        z, tmpl = float(ev0["stat"]), ev0["template"]
        sigd = ev0.get("sigma", {})
        t, f, q = T.fetch_star(kid)
        out = {"kepid": kid, "z": z, "template": tmpl}
        a = T.analyse(t, f, per, t0, dur, depth)
        theta, sig = a["theta"], a["sig"]
        evs = T.events(t, f, per, t0, dur)
        # per-event scores (the template is fixed by the full fit)
        es = event_scores(evs, theta, per, sig, tmpl)
        tc = np.array([e["tc"] for e in evs])
        S_tot = a["scores"][tmpl]
        sgn = np.sign(S_tot) or 1.0
        # expected per-event error: the full-fit score error is ~1 (S is a unit-variance matched filter), per event it scales with sqrt(n_events)
        ratio = float(np.std(es) / (np.sqrt(len(evs)) * 1.0 + 1e-12) / max(abs(np.mean(es)) / np.sqrt(len(evs)) + 1.0, 1.0)) if len(evs) > 2 else None
        # simpler and explicit: chi-square of the per-event scores about their mean (unit variance each), reduced
        chi2r = float(np.sum((es - np.mean(es)) ** 2) / max(len(es) - 1, 1)) if len(es) > 2 else None
        out.update(n_events=len(evs), per_event_chi2_red=chi2r, frac_events_same_sign=float(np.mean(np.sign(es) == sgn)) if len(es) else None)
        # secondary eclipse at phase 0.5
        x2 = ((t - (t0 + 0.5 * per) + per / 2) % per) - per / 2
        inn = np.abs(x2) < 0.4 * dur
        ref = (np.abs(x2) > 0.8 * dur) & (np.abs(x2) < 2.5 * dur)
        sec_sigma = float((np.mean(f[ref]) - np.mean(f[inn])) / (np.std(f[ref]) / np.sqrt(max(inn.sum(), 1)))) if inn.sum() > 5 and ref.sum() > 20 else None
        # odd-even depth
        d_oe = []
        for par in (0, 1):
            m = np.zeros(len(t), bool)
            ev_t = tc[np.arange(len(tc)) % 2 == par] if len(tc) else []
            n0 = np.round((t - t0) / per).astype(int)
            xx = t - (t0 + n0 * per)
            m = (np.abs(xx) < 0.25 * dur) & (n0 % 2 == par)
            m2 = (np.abs(xx) > 0.8 * dur) & (np.abs(xx) < 2.0 * dur) & (n0 % 2 == par)
            if m.sum() < 5 or m2.sum() < 20:
                d_oe.append((np.nan, np.nan)); continue
            d_oe.append((np.mean(f[m2]) - np.mean(f[m]), np.hypot(np.std(f[m]) / np.sqrt(m.sum()), np.std(f[m2]) / np.sqrt(m2.sum()))))
        oe = float((d_oe[0][0] - d_oe[1][0]) / np.hypot(d_oe[0][1], d_oe[1][1])) if np.all(np.isfinite(d_oe)) else None
        # seasons
        qs = np.interp(tc, t, q.astype(float)).round().astype(int) if len(tc) else np.array([])
        n_seasons = 0
        for sea in range(4):
            sel = (qs % 4) == sea
            if sel.sum() >= 3 and np.sign(np.mean(es[sel])) == sgn and abs(np.mean(es[sel])) * np.sqrt(sel.sum()) > 1.5:
                n_seasons += 1
        # events at gaps
        gaps = np.diff(t) > 0.3
        gap_t = np.concatenate([t[:-1][gaps], t[1:][gaps]]) if gaps.any() else np.array([])
        at_gap = float(np.mean([np.min(np.abs(gap_t - c)) < 1.5 * dur for c in tc])) if len(tc) and len(gap_t) else 0.0
        # detrend veto: cubic +-4 duration baseline
        z_cubic = None
        try:
            old = T.events.__defaults__
            T.events.__defaults__ = (4.0, 6)
            a2 = T.analyse(t, f, per, t0, dur, depth)
            T.events.__defaults__ = old
            if a2 is not None:
                z_cubic = abs(a2["scores"][tmpl]) / sigd.get(tmpl, np.nan)
        except Exception:
            T.events.__defaults__ = old
        out.update(secondary_sigma=sec_sigma, odd_even_sigma=oe, n_seasons_same_sign=n_seasons, frac_events_at_gaps=at_gap, z_wide_baseline=z_cubic,
                   teff=ev0.get("teff"), disposition=ev0.get("disposition"), koi=ev0.get("koi"), impact_b=float(theta[2]), rp=float(theta[0]))
        spot = bool(chi2r is not None and chi2r > float(TH["spot_scatter"]) ** 2)
        ev = {"spot_crossing_explains": spot, "secondary_eclipse_detected": bool(sec_sigma is not None and sec_sigma > float(TH["secondary_sigma"])),
              "n_independent_sectors": n_seasons, "at_momentum_dump_or_gap": bool(at_gap > 0.5), "stat": z, "template": tmpl,
              "gravity_darkening_class_teff": bool(ev0.get("teff") and ev0["teff"] > float(TH["teff_gravity_k"])), "known_disposition": ev0.get("disposition")}
        if oe is not None:
            ev["odd_even_depth_diff_sigma"] = oe
        ev.update({k: v for k, v in out.items() if k not in ev and v is not None})
        v = anomaly.vet(r["id"], evidence=ev, by="technosig-search-2")
        out["status"] = v.get("status"); out["rio"] = v.get("rio", {}).get("R") if isinstance(v.get("rio"), dict) else v.get("rio"); out["vetting"] = v.get("vetting")
        out["gravity_darkening_class"] = ev["gravity_darkening_class_teff"]
        res[r["id"]] = out
        print(r["id"], kid, out["status"], f"z={z:.1f} {tmpl}", {k: (round(out[k], 2) if isinstance(out.get(k), float) else out.get(k)) for k in ("secondary_sigma", "odd_even_sigma", "per_event_chi2_red", "n_seasons_same_sign", "frac_events_at_gaps", "z_wide_baseline", "teff", "disposition")}, flush=True)
    (ROOT / "results" / "vetting.json").write_text(json.dumps(res, indent=1, default=str))


if __name__ == "__main__":
    main()
