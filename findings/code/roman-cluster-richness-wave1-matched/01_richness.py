import os
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
import json, math
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WAVE1 = os.path.join(ROOT, "work", "muse_clusters", "results")
CAT = os.path.join(ROOT, "work", "muse_clusters", "cat")
OUT = os.path.join(ROOT, "work", "muse_clusterrich", "results")
FIG = os.path.join(ROOT, "work", "muse_clusterrich", "figs")
os.makedirs(OUT, exist_ok=True); os.makedirs(FIG, exist_ok=True)

RADII = [30, 60, 90, 120, 180, 240, 300]
BINS = [(0,30),(30,60),(60,90),(90,120),(120,180),(180,240),(240,300),(300,400),(400,500)]
ANN = (500.0, 800.0)
HALF = 0.20

def sectors_cov(dx, dy, rmin, rmax):
    r = np.hypot(dx, dy)
    m = (r >= rmin) & (r < rmax)
    if m.sum() == 0:
        return 0.0, np.zeros(12, dtype=bool), m
    ang = (np.degrees(np.arctan2(dy[m], dx[m])) + 360.0) % 360.0
    sec = np.minimum((ang // 30).astype(int), 11)
    area_sec = math.pi * (rmax**2 - rmin**2) / 12.0
    dens = np.bincount(sec, minlength=12) / area_sec
    med = np.median(dens)
    covered = dens >= 0.25 * med if med > 0 else np.zeros(12, dtype=bool)
    return float(covered.mean()), covered, m

def covered_mask(dx, dy, rmin, rmax, covered):
    r = np.hypot(dx, dy)
    m = (r >= rmin) & (r < rmax)
    ang = (np.degrees(np.arctan2(dy, dx)) + 360.0) % 360.0
    sec = np.minimum((ang // 30).astype(int), 11)
    return m & covered[sec]

def _ann_stats(r, dx, dy, is_slice, rmin, rmax, ref_dens):
    m_ann = (r >= rmin) & (r < rmax)
    if m_ann.sum() > 0 and ref_dens > 0:
        ang = (np.degrees(np.arctan2(dy[m_ann], dx[m_ann])) + 360.0) % 360.0
        sec = np.minimum((ang // 30).astype(int), 11)
        area_sec = math.pi * (rmax**2 - rmin**2) / 12.0
        dens_sec = np.bincount(sec, minlength=12) / area_sec
        cov_sec = dens_sec >= 0.25 * ref_dens
    else:
        cov_sec = np.zeros(12, dtype=bool)
    cov = float(cov_sec.mean())
    ann_eff = math.pi * (rmax**2 - rmin**2) * cov
    ann_m = covered_mask(dx, dy, rmin, rmax, cov_sec)
    ns = int((ann_m & is_slice).sum()); nt = int(ann_m.sum())
    return dict(cov=cov, eff=ann_eff, n_slice=ns, n_total=nt,
                f=ns / nt if nt > 0 else np.nan,
                dens_abs=ns / ann_eff if ann_eff > 0 else np.nan)

def measure(dx, dy, is_slice, radii=None):
    """Primary (A2) = local 180-360 arcsec slice-fraction background (keys richness/
    poisson_err/expected_bg). Secondaries: far 500-800 slice fraction and far absolute
    density (richness_fracfar / richness_abs)."""
    radii = radii or RADII
    r = np.hypot(dx, dy)
    cov180, _, _ = sectors_cov(dx, dy, 0.0, 180.0)
    ref_dens = int((r < 180.0).sum()) / (math.pi * 180.0**2)
    loc = _ann_stats(r, dx, dy, is_slice, 180.0, 360.0, ref_dens)
    far = _ann_stats(r, dx, dy, is_slice, ANN[0], ANN[1], ref_dens)
    out = {"cov_annulus": loc["cov"], "cov_annulus_far": far["cov"], "cov_ap180": cov180,
           "ann_eff_arcsec2": far["eff"], "n_ann_slice_covered": far["n_slice"],
           "n_ann_total_covered": far["n_total"], "f_annulus": far["f"],
           "f_annulus_local": loc["f"], "n_ann_local_total": loc["n_total"],
           "n_ann_local_slice": loc["n_slice"], "bg_density_per_arcsec2": far["dens_abs"]}
    for R in radii:
        m = r < R
        n = int((m & is_slice).sum()); nt = int(m.sum())
        def frac(st):
            if not np.isfinite(st["f"]) or st["n_total"] == 0: return np.nan, np.nan, np.nan
            e = nt * st["f"]; v = n + nt**2 * st["f"] * (1 - st["f"]) / st["n_total"]
            return e, n - e, math.sqrt(v)
        e_loc, r_loc, pe_loc = frac(loc)
        e_far, r_far, pe_far = frac(far)
        exp_abs = far["dens_abs"] * math.pi * R**2 if np.isfinite(far["dens_abs"]) else np.nan
        var_a = n + (math.pi * R**2 / far["eff"])**2 * far["n_slice"] if far["eff"] > 0 else np.nan
        out[R] = {"N_slice": n, "N_total": nt, "expected_bg": e_loc, "richness": r_loc,
                  "poisson_err": pe_loc,
                  "expected_bg_fracfar": e_far, "richness_fracfar": r_far, "poisson_err_fracfar": pe_far,
                  "expected_bg_abs": exp_abs, "richness_abs": n - exp_abs if np.isfinite(exp_abs) else np.nan,
                  "poisson_err_abs": math.sqrt(var_a) if np.isfinite(var_a) else np.nan}
    bins = []
    for (a, b) in BINS:
        m = (r >= a) & (r < b)
        n = int((m & is_slice).sum()); nt = int(m.sum())
        area = math.pi * (b**2 - a**2)
        bins.append({"rmin": a, "rmax": b, "N_slice": n, "N_total": nt,
                     "subtracted": n - nt * loc["f"] if np.isfinite(loc["f"]) else np.nan,
                     "subtracted_fracfar": n - nt * far["f"] if np.isfinite(far["f"]) else np.nan,
                     "subtracted_abs": n - far["dens_abs"] * area if np.isfinite(far["dens_abs"]) else np.nan,
                     "surface_density": (n - nt * loc["f"]) / area if area and np.isfinite(loc["f"]) else np.nan,
                     "area": area})
    out["bins"] = bins
    return out

def load_prog(prog):
    df = pd.read_parquet(os.path.join(CAT, f"sample2_{prog}.parquet"))
    df = df[np.isfinite(df.C1) & np.isfinite(df.m158) & (df.m158 >= 17.0) & (df.m158 <= 26.5)]
    return df

def local(df, ra0, dec0, maxr):
    dx = (df.ra.values - ra0) * math.cos(math.radians(dec0)) * 3600.0
    dy = (df.dec.values - dec0) * 3600.0
    r = np.hypot(dx, dy)
    m = r < maxr
    return dx[m], dy[m], df.C1.values[m]

# ---------- cluster list (frozen grouping) ----------
matched = pd.read_csv(os.path.join(WAVE1, "real_all_matched.csv"))
matched = matched[matched.nearest <= 180.0].copy()
matched["nearest_sorted"] = matched.nearest
clusters = []   # dicts
alternates = {} # key -> list of (ra,dec,label)
groups = {}
for name, g in matched.groupby("nearest_name", sort=False):
    g = g.sort_values(["S", "nearest"], ascending=[False, True])
    rep = g.iloc[0]
    key = f"{rep.prog}_{name}"
    clusters.append(dict(key=key, name=name, prog=str(int(rep.prog)) if str(rep.prog).isdigit() or float(rep.prog)==int(float(rep.prog)) else str(rep.prog),
                         ra=float(rep.ra), dec=float(rep.dec), cen=float(rep.cen),
                         nearest_name=name, nearest_arcsec=float(rep.nearest),
                         rep_S=float(rep.S), rep_excess=float(rep.excess),
                         n_rows=int(len(g)), provenance="real_all_matched rep=maxS"))
    alt = [(float(r.ra), float(r.dec), f"row S={r.S:.3f} cen={r.cen}") for r in g.iloc[1:].itertuples()]
    alternates[key] = alt
    groups[key] = [str(x) for x in g.index.tolist()]

c1061 = pd.read_csv(os.path.join(WAVE1, "candidates3_1061.csv"))
c1061r = c1061[(c1061["mode"] == "real") & (c1061.depth_step_suspect == 0)].sort_values("S", ascending=False)
repA = c1061r.iloc[0]
keyA = "1061_Abell3128"
clusters.append(dict(key=keyA, name="Abell 3128", prog="1061",
                     ra=float(repA.ra), dec=float(repA.dec), cen=float(repA.cen),
                     nearest_name="Abell 3128 (positive control; no wave-1 nearest-name file for 1061)",
                     nearest_arcsec=np.nan, rep_S=float(repA.S), rep_excess=float(repA.excess),
                     n_rows=1, provenance="candidates3_1061 maxS non-suspect real"))
altA = c1061[(c1061["mode"] == "real")].sort_values("S", ascending=False).iloc[0]
alternates[keyA] = [(float(altA.ra), float(altA.dec), f"maxS-any-flag S={altA.S:.3f} cen={altA.cen} suspect={altA.depth_step_suspect}")]
clusters.sort(key=lambda c: (c["prog"], c["name"]))
print(f"clusters: {len(clusters)} (expected 19 = 18 unique nearest_name + Abell 3128)")
for c in clusters:
    print(c["prog"], c["name"], c["ra"], c["dec"], "cen", c["cen"], "n_rows", c["n_rows"])

clist = pd.DataFrame(clusters)
clist.to_csv(os.path.join(OUT, "cluster_list.csv"), index=False)

progs = {}
for p in sorted(set(c["prog"] for c in clusters)):
    progs[p] = load_prog(p)
    sub = progs[p]
    print(p, "sample2 rows after cuts", len(sub), "short", sub.short_filt.unique())

rich_rows, prof_rows, off_rows, sens_rows = [], [], [], []
try:
    with open("/proc/loadavg") as f:
        load1 = float(f.read().split()[0])
except Exception:
    load1 = float("nan")

for c in clusters:
    df = progs[c["prog"]]
    dxl, dyl, c1l = local(df, c["ra"], c["dec"], 2400.0)
    sl = np.abs(c1l - c["cen"]) <= HALF + 1e-12
    base = measure(dxl, dyl, sl)
    # offsets
    offs = []
    for k in range(8):
        th = math.radians(45 * k)
        ox, oy = 1500.0 * math.cos(th), 1500.0 * math.sin(th)
        odx, ody = dxl - ox, dyl - oy
        om = measure(odx, ody, sl, radii=[90, 180, 300])
        valid = (om["cov_ap180"] >= 0.75) and (om["cov_annulus"] >= 0.5)
        offs.append((valid, om))
        off_rows.append(dict(cluster=c["key"], name=c["name"], prog=c["prog"],
                             offset_idx=k, offset_arcsec=1500.0, angle_deg=45*k,
                             valid=bool(valid), cov_ap180=om["cov_ap180"], cov_annulus=om["cov_annulus"],
                             rich90=om[90]["richness"], rich180=om[180]["richness"], rich300=om[300]["richness"]))
    val = [o for v, o in offs if v]
    def scat(R):
        if len(val) >= 3:
            vals = np.array([o[R]["richness"] for o in val], dtype=float)
            vals = vals[np.isfinite(vals)]
            return float(np.std(vals, ddof=1)) if len(vals) >= 3 else np.nan, len(vals)
        return np.nan, len(val)
    for R in RADII:
        sd, nv = scat(R) if R in (90, 180, 300) else (np.nan, len(val))
        pois = base[R]["poisson_err"]
        tot = math.sqrt(pois**2 + sd**2) if np.isfinite(sd) and np.isfinite(pois) else pois
        rich_rows.append(dict(cluster=c["key"], name=c["name"], prog=c["prog"],
                              ra=c["ra"], dec=c["dec"], cen=c["cen"],
                              short_filt=str(df.short_filt.iloc[0]) if len(df) else "",
                              radius_arcsec=R, N_slice=base[R]["N_slice"],
                              expected_bg=base[R]["expected_bg"], richness=base[R]["richness"],
                              poisson_err=pois, offset_std=sd if len(val) >= 3 else np.nan,
                              total_err=tot, n_valid_offsets=len(val),
                              richness_abs=base[R]["richness_abs"], expected_bg_abs=base[R]["expected_bg_abs"],
                              richness_fracfar=base[R]["richness_fracfar"], expected_bg_fracfar=base[R]["expected_bg_fracfar"],
                              N_total=base[R]["N_total"], f_annulus=base["f_annulus"], f_annulus_local=base["f_annulus_local"],
                              n_ann_local_total=base["n_ann_local_total"], cov_annulus_far=base["cov_annulus_far"],
                              n_ann_total_covered=base["n_ann_total_covered"],
                              cov_ap180=base["cov_ap180"], cov_annulus=base["cov_annulus"],
                              bg_density_per_arcsec2=base["bg_density_per_arcsec2"],
                              n_ann_slice_covered=base["n_ann_slice_covered"],
                              coverage_limited=bool(base["cov_ap180"] < 0.75 or base["cov_annulus"] < 0.75),
                              few_offsets=bool(len(val) < 3)))
    for b in base["bins"]:
        prof_rows.append(dict(cluster=c["key"], name=c["name"], prog=c["prog"], **b))
    # centre sensitivity at R=180
    rep180 = base[180]["richness"]; perr180 = base[180]["poisson_err"]
    for (ara, adec, lab) in alternates.get(c["key"], []):
        adx, ady, ac1 = local(df, ara, adec, 900.0)
        asl = np.abs(ac1 - c["cen"]) <= HALF + 1e-12
        am = measure(adx, ady, asl, radii=[90, 180, 300])
        delta = am[180]["richness"] - rep180
        sens_rows.append(dict(cluster=c["key"], name=c["name"], prog=c["prog"],
                              alt_label=lab, alt_ra=ara, alt_dec=adec,
                              rich180_alt=am[180]["richness"], rich180_rep=rep180,
                              delta=delta, poisson_err_rep=perr180,
                              centre_sensitive=bool(np.isfinite(delta) and np.isfinite(perr180) and abs(delta) > perr180),
                              rich90_alt=am[90]["richness"], rich300_alt=am[300]["richness"]))
    if not alternates.get(c["key"]):
        sens_rows.append(dict(cluster=c["key"], name=c["name"], prog=c["prog"], alt_label="none (single matched row)",
                              alt_ra=np.nan, alt_dec=np.nan, rich180_alt=np.nan, rich180_rep=rep180,
                              delta=np.nan, poisson_err_rep=perr180, centre_sensitive=False,
                              rich90_alt=np.nan, rich300_alt=np.nan))
    print(c["key"], "R180 rich", round(rep180, 2), "+/-", round(perr180, 2),
          "cov", round(base["cov_ap180"], 2), round(base["cov_annulus"], 2), "nvalid_off", len(val))

pd.DataFrame(rich_rows).to_csv(os.path.join(OUT, "richness.csv"), index=False)
pd.DataFrame(prof_rows).to_csv(os.path.join(OUT, "radial_profile.csv"), index=False)
pd.DataFrame(off_rows).to_csv(os.path.join(OUT, "offsets.csv"), index=False)
sens = pd.DataFrame(sens_rows)
sens.to_csv(os.path.join(OUT, "centre_sensitivity.csv"), index=False)

rdf = pd.DataFrame(rich_rows)
h = rdf[rdf.radius_arcsec == 180]
summary = dict(n_clusters=int(len(clusters)), load1_at_start=load1,
               n_matched_rows=int(len(matched)),
               headline_R180={r.cluster: dict(richness=float(r.richness), total_err=float(r.total_err),
                                               poisson_err=float(r.poisson_err), offset_std=(None if pd.isna(r.offset_std) else float(r.offset_std)),
                                               coverage_limited=bool(r.coverage_limited), few_offsets=bool(r.few_offsets))
                              for r in h.itertuples()},
               n_centre_sensitive_clusters=int(sens[sens.centre_sensitive].cluster.nunique()) if len(sens) else 0,
               centre_sensitive_list=sorted(sens[sens.centre_sensitive].cluster.unique().tolist()) if len(sens) else [],
               n_coverage_limited_R180=int(h.coverage_limited.sum()),
               n_few_offsets_R180=int(h.few_offsets.sum()),
               median_R180_by_prog={str(p): float(g.richness.median()) for p, g in h.groupby("prog")})
with open(os.path.join(OUT, "summary.json"), "w") as f:
    json.dump(summary, f, indent=1, sort_keys=True)
print(json.dumps({k: summary[k] for k in ["n_clusters", "n_matched_rows", "n_centre_sensitive_clusters", "centre_sensitive_list", "n_coverage_limited_R180", "n_few_offsets_R180", "median_R180_by_prog"]}, indent=1))

# figure: 19 panels differential surface density, plus cumulative headline text box not needed
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
prof = pd.DataFrame(prof_rows)
fig, axes = plt.subplots(5, 4, figsize=(16, 13), squeeze=False)
for ax, c in zip(axes.flat, clusters):
    g = prof[prof.cluster == c["key"]]
    x = 0.5 * (g.rmin + g.rmax).values
    y = g.surface_density.values * 1e6  # per arcmin^2
    eb = np.sqrt(np.maximum(g.N_slice.values, 1)) / g.area.values * 1e6
    ok = np.isfinite(y)
    if ok.sum() >= 2:
        ax.errorbar(x[ok], y[ok], yerr=eb[ok], fmt="o-", ms=3, lw=1)
    ax.axhline(0, color="k", lw=0.6)
    ax.set_title(f"{c['prog']} {c['name'][:28]}", fontsize=7)
    ax.tick_params(labelsize=6)
for ax in axes.flat[len(clusters):]:
    ax.axis("off")
fig.suptitle("Background-subtracted slice surface density vs radius (per arcmin^2); local 180-360 arcsec annulus fraction (A2)", fontsize=11)
fig.supxlabel("radius (arcsec)")
fig.supylabel("subtracted counts per arcmin$^2$")
fig.tight_layout(rect=[0, 0, 1, 0.97])
fig.savefig(os.path.join(FIG, "radial_profiles.png"), dpi=110)
print("wrote", os.path.join(FIG, "radial_profiles.png"))
