#!/usr/bin/env python3
"""Coverage and automated-stage recovery for the TESS kilonova null entry (18 closed sectors). No rate limit is
computed: the final visual step has not yet been injection-tested.

Inputs (pipeline outputs copied from the cluster, read-only; not bundled, > 500 KB):
  data/sNNNN_v3_injections_e2e.parquet (field and on-star injections), data/sNNNN_v3_halo_injections_e2e.parquet
  (near-galaxy injections, recovered by the off-nuclear channel), data/sNNNN_v3_vetted_candidates.csv (for orbit
  edges), data/GLADE_D150_TESS_TARGETS.parquet, data/glade_d150_s1_109_hits.parquet.
Outputs: coverage.json, per_sector.csv, efficiency_curves.csv, efficiency_grid.csv, efficiency_grid_offnuclear.csv
  (+ the full galaxy-sector list if WRITE_GALAXY_SECTORS is set).

Method
- Coverage: GLADE+ galaxies at 10-150 Mpc whose position falls on science pixels 1 <= x, y < 2047 (x = col - 45,
  y = row - 1, as in the search code), counted once per (galaxy, sector).
- Recovery = e2e_detected (the pipeline's automated detection, cutout and co-firing stages) AND |t_pk - t_pk_true|
  < 1.5 d AND peak >= 1 d from an orbit edge (the vet's ORBIT_EDGE veto; edges reconstructed from the vetted
  candidates' recorded edge distances). The automated catalogue-match vetoes (VSX, bright Gaia stars, ALeRCE/ANTARES,
  SkyBoT, red stars, Gaia variables) are NOT applied: recovery near catalogued sources is overstated.
  The visual step is not included.
- Curves: 0.25-mag bins in peak T 16.0-19.5 per sector and camera, made monotone non-increasing (pool-adjacent-
  violators); m50 = 50% crossing (reported as a lower limit 19.5 when the faintest bin is still >= 50%).
- Grids: raw counts by sector, camera, 0.5-mag peak-T bin and fade-time bin (field/on-star), or peak-T bin
  (near-galaxy).
"""
import json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")
SECTORS = [1, 2, 3, 4, 5, 6, 9, 10, 11, 12, 27, 28, 29, 30, 67, 68, 69, 96]
BINS = np.arange(16.0, 19.5001, 0.25)
DL_MIN = 10.0          # exclude Local Group / < 10 Mpc (bad GLADE+ rows, e.g. LMC listed as ESO056-115 at 4.4 Mpc with B_est 3e13 Msun)


def pava_decreasing(y, w):
    """Weighted isotonic regression, non-increasing."""
    y, w = list(map(float, y)), list(map(float, w))
    blocks = [[y[i], w[i], 1] for i in range(len(y))]
    i = 0
    while i < len(blocks) - 1:
        if blocks[i][0] < blocks[i + 1][0]:
            a, b = blocks[i], blocks[i + 1]
            wt = a[1] + b[1]
            blocks[i] = [(a[0] * a[1] + b[0] * b[1]) / max(wt, 1e-12), wt, a[2] + b[2]]
            del blocks[i + 1]
            i = max(i - 1, 0)
        else:
            i += 1
    out = []
    for v, _, n in blocks:
        out.extend([v] * n)
    return np.array(out)


def eff_curve(m, rec):
    idx = np.digitize(m, BINS) - 1
    k = len(BINS) - 1
    n = np.array([(idx == j).sum() for j in range(k)])
    r = np.array([rec[idx == j].sum() for j in range(k)])
    raw = np.where(n > 0, r / np.maximum(n, 1), 0.0)
    return pava_decreasing(raw, np.maximum(n, 1)), raw, n


def m50(curve):
    c = BINS[:-1] + 0.125
    if curve[0] < 0.5:
        return None
    for j in range(len(curve) - 1):
        if curve[j] >= 0.5 > curve[j + 1]:
            return float(c[j] + (curve[j] - 0.5) / (curve[j] - curve[j + 1]) * 0.25)
    return float(BINS[-1]) if curve[-1] >= 0.5 else None  # >= 50% even in the faintest bin: lower limit at 19.5


def orbit_edges(s):
    """Orbit edges of a sector, reconstructed from the vetted candidates' recorded distance to the nearest edge
    (d_orbit_edge_d): greedy search for edge times that explain the candidates. Returns edges and explained fraction."""
    c = pd.read_csv(os.path.join(D, f"s{s:04d}_v3_vetted_candidates.csv"), low_memory=False)
    c = c[c.d_orbit_edge_d.notna()].drop_duplicates("t_pk")
    t, d = c.t_pk.values, c.d_orbit_edge_d.values
    grid = np.arange(t.min() - 5, t.max() + 5, 0.01)
    E, unexpl = [], np.ones(len(t), bool)
    for _ in range(8):
        v = np.array([np.sum(unexpl & (np.abs(np.abs(t - g) - d) < 0.015)) for g in grid])
        if v.max() < 3:
            break
        g = grid[v.argmax()]; E.append(g); unexpl &= ~(np.abs(np.abs(t - g) - d) < 0.015)
    E = np.sort(E)
    ok = float(np.mean(np.abs(np.min(np.abs(t[:, None] - E[None, :]), axis=1) - d) < 0.02))
    return E, ok


def main():
    tg = pd.read_parquet(os.path.join(D, "GLADE_D150_TESS_TARGETS.parquet"), columns=["glade_id", "ra", "dec", "dL", "f_dL", "mstar_src"])
    hits = pd.read_parquet(os.path.join(D, "glade_d150_s1_109_hits.parquet"))
    hits = hits[hits.sector.isin(SECTORS)]
    # hits store 1-based full-FFI columns/rows; the search code works in science pixels x = col - 45, y = row - 1
    # and keeps galaxies with 1 <= x, y < 2047
    x, y = hits.col_pix - 45.0, hits.row_pix - 1.0
    hits = hits[(x >= 1) & (x < 2047) & (y >= 1) & (y < 2047)]
    gs = hits.merge(tg, on="glade_id", how="inner")
    n_all = len(gs)
    gs = gs[gs.dL >= DL_MIN]
    n_rows = len(gs)
    gs = gs.drop_duplicates(["glade_id", "sector"]).reset_index(drop=True)   # a galaxy on two cameras in one sector counts once
    rows, cr, grid, hgrid, edges = [], [], [], [], {}
    for s in SECTORS:
        E, ok = orbit_edges(s); edges[s] = dict(edges=[round(float(e), 2) for e in E], explained=round(ok, 3))
        def oe_ok(tpk):
            return np.min(np.abs(np.asarray(tpk)[:, None] - E[None, :]), axis=1) >= 1.0   # vet: ORBIT_EDGE if < 1.0 d
        inj = pd.read_parquet(os.path.join(D, f"s{s:04d}_v3_injections_e2e.parquet"))
        inj["rec_auto"] = inj["e2e_detected"].astype(bool) & ((inj["t_pk"] - inj["t_pk_true"]).abs() < 1.5)
        inj["rec"] = inj.rec_auto & oe_ok(inj.t_pk.fillna(inj.t_pk_true).values)
        h = pd.read_parquet(os.path.join(D, f"s{s:04d}_v3_halo_injections_e2e.parquet"))
        h["rec"] = h["e2e_detected"].astype(bool) & ((h["t_pk"] - h["t_pk_true"]).abs() < 1.5) & oe_ok(h.t_pk.fillna(h.t_pk_true).values)
        h["mbin"] = pd.cut(h.t_mag_true, np.arange(16.0, 19.51, 0.5), right=False)
        for (cam, mb), gg in h.groupby(["cam", "mbin"], observed=True):
            hgrid.append(dict(sector=s, cam=cam, T_lo=mb.left, T_hi=mb.right, n=len(gg), n_rec=int(gg.rec.sum())))
        T = (inj.t_pk_true.max() - inj.t_pk_true.min())
        c_all = eff_curve(inj.t_mag_true.values, inj.rec.values)[0]
        g = gs[gs.sector == s]
        rows.append(dict(sector=s, n_inj=len(inj), n_ccd=int(inj.groupby(["cam", "ccd"]).ngroups), T_days=round(T, 2),
                         m50_all=m50(c_all), m50_all_is_lower_limit=bool(c_all[-1] >= 0.5),
                         n_gal_sectors=len(g), n_gal_le100=int((g.dL < 100).sum()), n_gal_le60=int((g.dL < 60).sum())))
        for cam in range(1, 5):
            ic = inj[inj.cam == cam]
            for kind, sel in (("all", np.ones(len(ic), bool)), ("field", ~ic.on_star.astype(bool).values), ("fast_fade", (ic.tau_fade_true < 3.5).values)):
                cv = eff_curve(ic.t_mag_true.values[sel], ic.rec.values[sel])[0]
                for j, v in enumerate(cv):
                    cr.append(dict(sector=s, cam=cam, kind=kind, T_lo=round(BINS[j], 2), T_hi=round(BINS[j + 1], 2), eff=round(float(v), 4)))
        inj["mbin"] = pd.cut(inj.t_mag_true, np.arange(16.0, 19.51, 0.5), right=False)
        inj["fbin"] = pd.cut(inj.tau_fade_true, [2.0, 3.5, 5.0, 7.5], right=False, include_lowest=True)
        for (cam, mb, fb), gg in inj.groupby(["cam", "mbin", "fbin"], observed=True):
            grid.append(dict(sector=s, cam=cam, T_lo=mb.left, T_hi=mb.right, fade_lo_d=fb.left, fade_hi_d=fb.right, n=len(gg), n_rec=int(gg.rec.sum()),
                             n_rec_no_orbit_edge_veto=int(gg.rec_auto.sum()),
                             n_on_star=int(gg.on_star.sum()), n_rec_on_star=int(gg.loc[gg.on_star.astype(bool), "rec"].sum())))
    ps = pd.DataFrame(rows)
    ug = gs.drop_duplicates("glade_id")
    res = dict(sectors=SECTORS, dl_min=DL_MIN, galaxy_sectors_incl_lt10=n_all, galaxy_sector_rows_before_dedup=n_rows,
               galaxy_sectors=int(len(gs)), unique_galaxies=int(gs.glade_id.nunique()),
               unique_galaxies_by_dist_flag={str(int(k)): int(v) for k, v in ug.f_dL.value_counts().items()},
               orbit_edges=edges, halo_injections=int(sum(r["n"] for r in hgrid)),
               galaxy_sectors_le100=int((gs.dL < 100).sum()), unique_galaxies_le100=int(gs[gs.dL < 100].glade_id.nunique()),
               galaxy_years=round(float(gs.sector.map(dict(zip(ps.sector, ps.T_days))).sum() / 365.25), 1),
               injections=int(ps.n_inj.sum()), m50_median=float(ps.m50_all.median()),
               m50_range=[float(ps.m50_all.min()), float(ps.m50_all.max())], m50_lower_limit_sectors=ps.sector[ps.m50_all_is_lower_limit].tolist())
    ps.to_csv(os.path.join(HERE, "per_sector.csv"), index=False)
    pd.DataFrame(cr).to_csv(os.path.join(HERE, "efficiency_curves.csv"), index=False)
    pd.DataFrame(grid).to_csv(os.path.join(HERE, "efficiency_grid.csv"), index=False)
    pd.DataFrame(hgrid).to_csv(os.path.join(HERE, "efficiency_grid_offnuclear.csv"), index=False)
    json.dump(res, open(os.path.join(HERE, "coverage.json"), "w"), indent=1)
    if os.environ.get("WRITE_GALAXY_SECTORS"):   # full list (> 500 KB): written outside the bundle on request
        gs[["sector", "cam", "ccd", "glade_id", "ra", "dec", "dL", "f_dL"]].to_csv(os.environ["WRITE_GALAXY_SECTORS"], index=False)
    print(ps.to_string()); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
