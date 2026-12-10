"""Phase 6, red team: plate-image photometry with plates chosen by date, not by DASCH magnitude.

Written after both agent-run audits (audits/phase-6-agent-audit-*.md) faulted the first version
(pipeline/cutout_photometry.py): its plates were picked by DASCH's own magnitudes (in eclipse =
at least 0.4 deep; baseline = within 0.15 of baseline), its one comparison star sits 81" from the
target inside the target's background annulus on blurred ac plates, its controls were not
colour-matched, and the narrow-field plates that matter were never measured.

For each candidate:
  - event windows: the union of the brackets of every Phase 4 episode (passing or not) within
    EVENT_JOIN_YEARS of a passing episode; EVERY clean plate of the candidate inside is measured,
    whatever DASCH says about it;
  - baseline plates: every clean plate of the same series within BASE_YEARS of the window and
    outside it (again no magnitude selection);
  - stars: up to N_COMP comparison stars (Gaia DR3, G within -0.5..+3 of the target, 150-540"
    away, no Gaia star brighter than G + 2.5 within 60", BP-RP within COMP_DCOLOUR of the
    target's); controls: every other star brighter than CONTROL_G_MAX in the same ring, isolated
    or not (recorded), split into red (BP-RP >= 1.3) and blue;
  - measurement: background-subtracted sum within APER_ARCSEC (and a wider aperture as a check),
    background from the median of an annulus with every Gaia star brighter than G = 14 masked;
    each star's index against each comparison star, -2.5 log10(S_star / S_comp), has that
    comparison's own median over all measured plates removed, and the star's index is the median
    over comparisons (robust to a comparison falling off a cutout). Photographic density is not
    linear in flux, so the index measures change, not depth.
Per series and event: the target's shift (event median minus baseline median), a Mann-Whitney
test, every plate's z-score against the baseline scatter, the same shift for every control, and
the target's index against DASCH's offset over all measured plates. No plate is excluded: medians
and rank tests carry single bad plates (such as a multiple exposure), and every plate is listed.

Also draws, for Sam's inspection (GOAL.md: "a cutout of every in-eclipse point"), every event-window
plate beside the nearest-in-time baseline plate of the same series.

Writes reports/phase-6/cutout_photometry_v2.json, figures/phase-6/<id>_cutout_photometry_v2.png and
figures/phase-6/<id>_event_cutouts_<k>.png.
Run with: make cutout-photometry-v2
"""

import json

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from scipy.stats import mannwhitneyu

from pipeline.config import ROOT, git_commit, load_config
from pipeline.dasch_api import DaschClient
from pipeline.detect import episodes_for_star
from pipeline.gaia import query
from pipeline.phase4 import load as load_ds

CUT = ROOT / "data" / "cutouts" / "phase-6"
OUT = ROOT / "reports" / "phase-6"
FIG = ROOT / "figures" / "phase-6"
EVENT_JOIN_YEARS = 0.1   # episodes this close to a passing episode belong to the same event
BASE_YEARS = 1.0         # baseline plates: same series, within this of the event window
APER_ARCSEC = 30.0
APER_WIDE_ARCSEC = 45.0
ANNULUS_ARCSEC = (100.0, 150.0)
MASK_ARCSEC = 40.0
MASK_G = 14.0
N_COMP = 4
N_CONTROL = 4            # per colour group
COMP_DCOLOUR = 0.8       # comparisons within this of the target's BP-RP (a very red star is nearly invisible on blue plates)
CONTROL_G_MAX = 12.5     # controls: every other star this bright in the 150-540" ring, isolated or not


def mad(x):
    x = np.asarray(x, float)
    x = x[np.isfinite(x)]
    return float(1.4826 * np.median(np.abs(x - np.median(x)))) if len(x) else float("nan")


def cutout(client, t, row):
    fn = CUT / f"{t.gsc_bin_index}_{t.ref_number}_{row['series']}{int(row['plate_number']):05d}_{int(row['solution_number'])}.fits"
    if not fn.is_file():
        data, _ = client.cutout(row["series"], int(row["plate_number"]), int(row["solution_number"]), t.ra_deg, t.dec_deg)
        fn.write_bytes(data)
    return fn


def sums(fn, stars, masks):
    """Background-subtracted sums (two apertures) at each (ra, dec); NaN off the image or if any
    pixel out to the annulus is blank."""
    with fits.open(fn) as h:
        img = h[0].data.astype(float)
        w = WCS(h[0].header)
    img[img == 0] = np.nan
    pix = abs(w.wcs.cd[0, 0]) * 3600 if w.wcs.has_cd() else abs(w.wcs.cdelt[0]) * 3600
    yy, xx = np.indices(img.shape)
    mx, my = w.world_to_pixel_values(masks[:, 0], masks[:, 1]) if len(masks) else (np.array([]), np.array([]))
    out = []
    for ra, dec in stars:
        x, y = w.world_to_pixel_values(ra, dec)
        r = np.hypot(xx - x, yy - y) * pix
        inner = r < ANNULUS_ARCSEC[1]
        if inner.sum() == 0 or not np.isfinite(img[inner]).all():
            out.append((np.nan, np.nan))
            continue
        ann = (r >= ANNULUS_ARCSEC[0]) & (r < ANNULUS_ARCSEC[1])
        for x2, y2 in zip(mx, my):
            if abs(x2 - x) * pix < ANNULUS_ARCSEC[1] + MASK_ARCSEC and abs(y2 - y) * pix < ANNULUS_ARCSEC[1] + MASK_ARCSEC:
                ann &= np.hypot(xx - x2, yy - y2) * pix >= MASK_ARCSEC
        bkg = np.median(img[ann]) if ann.sum() > 20 else np.nan
        out.append(tuple(float(np.nansum(img[r < a] - bkg)) for a in (APER_ARCSEC, APER_WIDE_ARCSEC)))
    return out


def pick_stars(t):
    g = query(f"SELECT source_id, ra, dec, phot_g_mean_mag AS g, bp_rp, DISTANCE(ra, dec, {t.ra_deg}, {t.dec_deg}) * 3600 "
              f"AS sep FROM gaiadr3.gaia_source WHERE 1 = CONTAINS(POINT(ra, dec), CIRCLE({t.ra_deg}, {t.dec_deg}, "
              f"{720 / 3600})) AND phot_g_mean_mag < {MASK_G}")
    g = g[g.source_id != t.gaia_source_id].reset_index(drop=True)
    pos = np.radians(g[["ra", "dec"]].to_numpy())

    def isolated(i):
        d = np.degrees(np.arccos(np.clip(np.sin(pos[:, 1]) * np.sin(pos[i, 1]) + np.cos(pos[:, 1]) * np.cos(pos[i, 1])
                                         * np.cos(pos[:, 0] - pos[i, 0]), -1, 1))) * 3600
        return not ((d > 0.5) & (d < 60) & (g.g < g.g.iloc[i] + 2.5)).any()

    g["isolated"] = [isolated(i) for i in range(len(g))]
    ring = g.sep.between(150, 540)
    comp = g[ring & g.isolated & g.g.between(t.gaia_g - 0.5, t.gaia_g + 3.0)
             & ((g.bp_rp - t.gaia_bp_rp).abs() <= COMP_DCOLOUR)].copy()
    comp = comp.iloc[np.argsort(np.abs(comp.g - (t.gaia_g + 1.0)).to_numpy())[:N_COMP]]
    rest = g[ring & ~g.source_id.isin(comp.source_id) & (g.g < CONTROL_G_MAX)]
    red = rest[rest.bp_rp >= 1.3].sort_values("sep").head(N_CONTROL)
    blue = rest[rest.bp_rp < 1.3].sort_values("sep").head(N_CONTROL)
    masks = np.vstack([g[["ra", "dec"]].to_numpy(), [[t.ra_deg, t.dec_deg]]])
    return comp, red.assign(group="red"), blue.assign(group="blue"), masks


def stamp(ax, fn, t, title, half_arcsec=200):
    with fits.open(fn) as h:
        img = h[0].data.astype(float)
        w = WCS(h[0].header)
    pix = abs(w.wcs.cd[0, 0]) * 3600 if w.wcs.has_cd() else abs(w.wcs.cdelt[0]) * 3600
    x, y = w.world_to_pixel_values(t.ra_deg, t.dec_deg)
    hw = int(half_arcsec / pix)
    sub = img[max(int(y) - hw, 0):int(y) + hw, max(int(x) - hw, 0):int(x) + hw]
    v = sub[np.isfinite(sub) & (sub > 0)]
    if v.size:
        ax.imshow(sub, origin="lower", cmap="gray_r", vmin=np.percentile(v, 5), vmax=np.percentile(v, 99.7))
        ax.plot(min(hw, int(x)), min(hw, int(y)), "o", mfc="none", mec="r", ms=12)
    ax.set_title(title, fontsize=6)
    ax.set_xticks([])
    ax.set_yticks([])


def event_mosaics(t, M, events):
    """Every event-window plate (left of each pair) beside the nearest baseline plate of its series."""
    paths = []
    for k in range(len(events)):
        ev = M[(M.event == k) & (M.role == "event")].sort_values("year")
        if ev.empty:
            continue
        ncol = 4
        nrow = int(np.ceil(len(ev) / ncol))
        fig, axs = plt.subplots(nrow, 2 * ncol, figsize=(2 * ncol * 1.6, nrow * 1.75), constrained_layout=True)
        axs = np.atleast_2d(axs)
        for a in axs.flat:
            a.axis("off")
        for n, r in enumerate(ev.itertuples()):
            base = M[(M.event == k) & (M.role == "baseline") & (M.series == r.series)]
            ax_e, ax_b = axs[n // ncol, 2 * (n % ncol)], axs[n // ncol, 2 * (n % ncol) + 1]
            ax_e.axis("on")
            fe = CUT / f"{t.gsc_bin_index}_{t.ref_number}_{r.series}{int(r.plate_number):05d}_{int(r.solution_number)}.fits"
            stamp(ax_e, fe, t, f"{r.series}{int(r.plate_number)} {r.year:.3f}\nDASCH {r.off:+.2f}, image {r.target:+.2f}")
            if len(base):
                b = base.iloc[int(np.argmin(np.abs(base.year.to_numpy() - r.year)))]
                ax_b.axis("on")
                fb = CUT / f"{t.gsc_bin_index}_{t.ref_number}_{b.series}{int(b.plate_number):05d}_{int(b.solution_number)}.fits"
                stamp(ax_b, fb, t, f"baseline {b.series}{int(b.plate_number)} {b.year:.3f}\nDASCH {b.off:+.2f}, image {b.target:+.2f}")
        fig.suptitle(f"{t.ref_text}: every plate in event window {events[k][0]:.3f}-{events[k][1]:.3f} (left of each pair), "
                     f"beside the nearest baseline plate of its series (right). Red circle: the star. Image index: "
                     f"larger = fainter.", fontsize=7)
        path = FIG / f"{t.gsc_bin_index}_{t.ref_number}_event_cutouts_{k}.png"
        fig.savefig(path, dpi=120)
        plt.close(fig)
        paths.append(str(path.relative_to(ROOT)))
    return paths


def main():
    cfg = load_config()
    v = json.loads((OUT / "vetting.json").read_text())
    ds = load_ds(cfg, False)
    key = pd.MultiIndex.from_frame(ds.targets[["gsc_bin_index", "ref_number"]])
    client = DaschClient(cfg)
    results = []
    for c in v["candidates"]:
        i = int(key.get_loc((c["gsc_bin_index"], c["ref_number"])))
        t = ds.targets.iloc[i]
        eps = sorted(episodes_for_star(ds, i, cfg=cfg), key=lambda e: e["center_year"])
        events = []
        for e in [e for e in eps if e["passed"]]:
            near = [x for x in eps if x["end_year"] >= e["start_year"] - EVENT_JOIN_YEARS and x["start_year"] <= e["end_year"] + EVENT_JOIN_YEARS]
            events.append((min(x["bound_before"] for x in near), max(x["bound_after"] for x in near)))
        det = pd.read_parquet(ROOT / "data" / "reduced" / "detections",
                              filters=[("gsc_bin_index", "==", int(t.gsc_bin_index)), ("ref_number", "==", int(t.ref_number))])
        det["series"] = det.series.astype(str)
        det["off"] = det.mag - t.baseline_mag
        comp, red, blue, masks = pick_stars(t)
        ctl = pd.concat([red, blue], ignore_index=True)
        stars = [(t.ra_deg, t.dec_deg)] + list(zip(comp.ra, comp.dec)) + list(zip(ctl.ra, ctl.dec))
        rows = []
        for k, (lo, hi) in enumerate(events):
            inside = det[(det.year > lo) & (det.year < hi)]
            for s in sorted(inside.series.unique()):
                base = det[(det.series == s) & (det.year >= lo - BASE_YEARS) & (det.year <= hi + BASE_YEARS)
                           & ~((det.year > lo) & (det.year < hi))]
                for role, df in (("event", inside[inside.series == s]), ("baseline", base)):
                    for r in df.to_dict("records"):
                        rows.append({"event": k, "role": role, **{q: r[q] for q in ("series", "plate_number", "solution_number",
                                                                                      "year", "off")}})
        R = pd.DataFrame(rows).drop_duplicates(subset=["event", "series", "plate_number", "solution_number"])
        raw_rows = []
        for r in R.to_dict("records"):
            fn = cutout(client, t, r)
            raw_rows.append((r, sums(fn, stars, masks)))
        nc = len(comp)
        lg = lambda x, y: -2.5 * np.log10(x / y) if x > 0 and y > 0 else np.nan
        # index of star k against comparison j on every plate, aperture a
        I = np.array([[[lg(sm[k][a], sm[1 + j][a]) for j in range(nc)] for k in range(len(stars))] for _, sm in raw_rows
                      for a in (0, 1)]).reshape(len(raw_rows), 2, len(stars), nc)
        I = I - np.nanmedian(I, axis=0, keepdims=True)
        idx = np.nanmedian(I, axis=3)
        meas = []
        for n, (r, _) in enumerate(raw_rows):
            m = {**r, "target": float(idx[n, 0, 0]), "target_wide": float(idx[n, 1, 0])}
            for j, sid in enumerate(ctl.source_id):
                m[f"control_{int(sid)}"] = float(idx[n, 0, 1 + nc + j])
            meas.append(m)
        M = pd.DataFrame(meas)
        use = M
        tests = []
        for (k, s), g in use.groupby(["event", "series"]):
            a, b = g[g.role == "event"], g[g.role == "baseline"]
            row = {"event": [float(events[k][0]), float(events[k][1])], "series": s, "n_event": int(a.target.notna().sum()),
                   "n_baseline": int(b.target.notna().sum())}
            if row["n_event"] and row["n_baseline"] >= 3:
                sc = mad(b.target)
                row.update({"target_shift": float(a.target.median() - b.target.median()), "baseline_scatter": sc,
                            "plate_z": [{"plate": f"{s}{int(p)}", "year": float(y), "dasch_offset": float(o),
                                         "z": float((x - b.target.median()) / sc) if sc > 0 else None}
                                        for p, y, o, x in zip(a.plate_number, a.year, a.off, a.target)],
                            "wide_aperture_shift": float(a.target_wide.median() - b.target_wide.median())})
                if len(a.target.dropna()) >= 2:
                    row["mann_whitney_p"] = float(mannwhitneyu(a.target.dropna(), b.target.dropna(), alternative="greater").pvalue)
                row["controls"] = {}
                for col in [x for x in M.columns if x.startswith("control_")]:
                    sid = int(col.split("_")[1])
                    grp = ctl[ctl.source_id == sid].iloc[0]
                    aa, bb = a[col].dropna(), b[col].dropna()
                    row["controls"][col] = {"group": grp.group, "g": float(grp.g), "bp_rp": float(grp.bp_rp),
                                            "sep_arcsec": float(grp.sep), "isolated": bool(grp.isolated),
                                            "shift": float(aa.median() - bb.median()) if len(aa) and len(bb) else None,
                                            "baseline_scatter": mad(bb)}
            tests.append(row)
        ok = use.target.notna() & use.off.notna()
        slope = np.polyfit(use.off[ok], use.target[ok], 1).tolist() if ok.sum() > 5 else None
        FIG.mkdir(parents=True, exist_ok=True)
        fig, axs = plt.subplots(1, len(events) + 1, figsize=(5.2 * (len(events) + 1), 4.2), constrained_layout=True)
        for k, (lo, hi) in enumerate(events):
            a = axs[k]
            g = M[M.event == k]
            for s, mk in zip(sorted(g.series.unique()), "osD^v"):
                gs = g[g.series == s]
                a.scatter(gs.year, gs.target, marker=mk, facecolors=np.where(gs.role == "event", "tab:red", "none"),
                          edgecolors="k", s=22, label=s)
            a.axvspan(lo, hi, color="tab:red", alpha=0.12)
            a.invert_yaxis()
            a.set_xlim(lo - 0.6, hi + 0.6)
            a.set_xlabel("year")
            a.set_ylabel("target index vs comparison stars")
            a.legend(fontsize=7)
        a = axs[-1]
        a.scatter(use.off, use.target, s=10, c=np.where(use.role == "event", "tab:red", "0.5"))
        a.set_xlabel("DASCH offset from baseline (mag)")
        a.set_ylabel("target image index")
        a.invert_xaxis()
        a.invert_yaxis()
        a.set_title("image index vs DASCH magnitude, every measured plate", fontsize=8)
        path = FIG / f"{t.gsc_bin_index}_{t.ref_number}_cutout_photometry_v2.png"
        fig.savefig(path, dpi=110)
        plt.close(fig)
        mosaics = event_mosaics(t, M, events)
        results.append({"ref_text": t.ref_text, "events": [list(map(float, e)) for e in events],
                        "event_plates": [f"{s}{int(p)}_{int(so)}" for s, p, so in
                                         M[M.role == "event"][["series", "plate_number", "solution_number"]].itertuples(index=False)],
                        "event_cutout_figures": mosaics,
                        "comparisons": comp.round(5).to_dict("records"), "controls": ctl.round(5).to_dict("records"),
                        "aperture_arcsec": [APER_ARCSEC, APER_WIDE_ARCSEC], "annulus_arcsec": list(ANNULUS_ARCSEC),
                        "tests": tests, "index_vs_dasch_offset_slope_intercept": slope,
                        "plates": M.round(4).to_dict("records"), "figure": str(path.relative_to(ROOT))})
        for row in tests:
            print(t.ref_text, row["event"], row["series"], row.get("n_event"), row.get("n_baseline"),
                  round(row.get("target_shift", np.nan), 3), row.get("mann_whitney_p"),
                  {k: round(v["shift"], 3) if v["shift"] is not None else None for k, v in row.get("controls", {}).items()})
    client.close()
    (OUT / "cutout_photometry_v2.json").write_text(json.dumps({"generated_by": "pipeline/cutout_photometry_v2.py",
                                                               "git_commit": git_commit(), "results": results},
                                                              indent=2, default=float) + "\n")


if __name__ == "__main__":
    main()
