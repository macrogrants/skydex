"""Pilot summary of the three leads: (a) position of the difference source against the host, combined over filters; (b) colour of the
difference flux as an observed-frame blackbody temperature; (c) for H1062_F18 the distance of the point source from the galaxy nucleus.
Inputs: work/tde/pilot/leads_geometry.csv (p01_leads.py), the transient search's forced photometry tables lc_<id>.csv (copied to
work/tde/pilot/ with their origin stated; not re-measured here), work/tde/pilot/<id>_stacks.npz, Rubin nightly tables (p02_rubin_leads.py).
Output: work/tde/pilot/pilot_summary.txt, pilot_offsets.csv, pilot_blackbody.csv"""
import shutil, tdelib as L, stacklib as K, bblib as B
from tdelib import np, pd, os
OUT = L.WORK + "/pilot"; Lg = []; P = lambda s: (Lg.append(s), print(s))
SRC = {"S1009_F01": "work/transients2/cls/vet4/lc_S1009_F01.csv", "H1062_F18": "work/transients2/cls/vet_h1062/lc_H1062_F18.csv", "C1049_F04": "work/transients2/cls/vet2/lc_C1049_F04.csv"}
for k, f in SRC.items(): shutil.copy(f, "%s/%s_forced_photometry_from_transient_search.csv" % (OUT, k))
Gm = pd.read_csv(OUT + "/leads_geometry.csv"); Gm = Gm[Gm.host_method == "gauss"]
# ---- (a) offsets: weighted mean of (difference - host) over filters and dates with difference S/N >= 4
rows = []
for lid, g in Gm.groupby("id"):
    g = g[(g.diff_sn02 >= 4) & np.isfinite(g.err_diff) & np.isfinite(g.err_host) & (g.sign > 0)].copy()
    if not len(g): continue
    g["dE"] = g.diff_dE - g.host_dE; g["dN"] = g.diff_dN - g.host_dN
    # jackknife errors are per-coordinate-combined; floor of 10 mas per measurement for registration and resampling
    g["e"] = np.sqrt(g.err_diff ** 2 + g.err_host ** 2 + 0.010 ** 2) / np.sqrt(2)
    w = 1 / g.e ** 2; mE = (g.dE * w).sum() / w.sum(); mN = (g.dN * w).sum() / w.sum(); em = 1 / np.sqrt(w.sum())
    chi = (((g.dE - mE) / g.e) ** 2 + ((g.dN - mN) / g.e) ** 2).sum(); sc = max(1.0, np.sqrt(chi / max(1, 2 * len(g) - 2)))
    rows.append(dict(id=lid, n_meas=len(g), filters=",".join(sorted(g.filt.unique())), dE=mE, dN=mN, err_per_axis=em * sc, offset=np.hypot(mE, mN), offset_err=em * sc, chi2=chi, dof=2 * len(g) - 2,
                     median_single_offset=np.median(np.hypot(g.dE, g.dN))))
O = pd.DataFrame(rows); O.to_csv(OUT + "/pilot_offsets.csv", index=False)
P("(a) difference source minus reference-epoch source position, weighted mean over filters/dates with difference S/N >= 4 (errors: jackknife over exposures, 10 mas floor, scaled by sqrt(chi2/dof) if > 1):")
P(O.round(4).to_string(index=False))
# ---- (c) H1062_F18: point source versus galaxy nucleus (reference stack, each filter): mask 0.3 arcsec around the point source, Gaussian fit to the brightest smoothed pixel left
z = np.load(OUT + "/H1062_F18_stacks.npz"); G = 81; S = 0.055; c = G // 2; yy, xx = np.mgrid[0:G, 0:G]; hrows = []
for k in sorted(z.files):
    if "diff" in k or not k.endswith("2026-09-29"): continue
    im = z[k]; gp = K.gauss2d_fit(im, rfit=4); sm = K.ndi.gaussian_filter(np.nan_to_num(im), 1.5)
    m = (np.hypot(xx - gp["x"], yy - gp["y"]) > 0.3 / S) & (np.hypot(xx - c, yy - c) < 1.5 / S); py, px = np.unravel_index(np.argmax(np.where(m, sm, -np.inf)), sm.shape)
    gn = K.gauss2d_fit(im, px, py, rfit=5, sig0=3.0); e1, n1 = K.pix2off(gp["x"], gp["y"], G, S); e2, n2 = K.pix2off(gn["x"], gn["y"], G, S)
    hrows.append(dict(filt=k[:4], point_dE=e1, point_dN=n1, nucleus_dE=e2, nucleus_dN=n2, sep=np.hypot(e1 - e2, n1 - n2), nucleus_sigma=gn["sigma"] * S, point_sigma=gp["sigma"] * S))
Hh = pd.DataFrame(hrows); Hh.to_csv(OUT + "/H1062_F18_nucleus_offset.csv", index=False)
P("\n(c) H1062_F18: the varying point source against the galaxy's own brightness peak (2026-09-29 stacks):"); P(Hh.round(3).to_string(index=False))
# ---- (b) blackbody temperature of the difference flux
brow = []
for lid, f in SRC.items():
    t = pd.read_csv(f); ref = t.ref_epoch.iloc[0]
    for ep, g in t[t.epoch != ref].groupby("epoch"):
        g = g[np.isfinite(g.dflux_nJy) & (g.derr_nJy > 0)]
        if len(g) < 2: continue
        r = B.fit(g.filt.values, g.dflux_nJy.values, g.derr_nJy.values)
        brow.append(dict(id=lid, data="Roman difference vs %s" % ref, epoch=ep, bands=",".join(g.filt), n=len(g), T_obs=r["T_obs"], T_lo=r["T_lo"], T_hi=r["T_hi"], chi2=r["chi2"], dof=r["dof"],
                         chi2_T20000_z0p5=B.chi2_at(g.filt.values, g.dflux_nJy.values, g.derr_nJy.values, 20000 / 1.5), chi2_T20000_z1=B.chi2_at(g.filt.values, g.dflux_nJy.values, g.derr_nJy.values, 20000 / 2.0)))
for lid in ("H1062_F18", "C1049_F04"):
    N = pd.read_csv("%s/rubin/%s_nightly.csv" % (OUT, lid)); N = N[N.source == "forced"]
    if not len(N): continue
    N["blk"] = (N.night_mjd // 8) * 8
    for blk, g in N.groupby("blk"):
        q = g.groupby("band").apply(lambda v: pd.Series(dict(f=(v.flux_njy / v.err_njy ** 2).sum() / (1 / v.err_njy ** 2).sum(), e=1 / np.sqrt((1 / v.err_njy ** 2).sum())))).reset_index()
        if len(q) < 3: continue
        r = B.fit(q.band.values, q.f.values, np.hypot(q.e.values, 0.03 * np.abs(q.f.values)))
        brow.append(dict(id=lid, data="Rubin forced difference flux (ALeRCE), nights MJD %d-%d" % (g.night_mjd.min(), g.night_mjd.max()), epoch=str(int(blk)), bands=",".join(q.band), n=len(q), T_obs=r["T_obs"], T_lo=r["T_lo"], T_hi=r["T_hi"], chi2=r["chi2"], dof=r["dof"],
                         chi2_T20000_z0p5=B.chi2_at(q.band.values, q.f.values, np.hypot(q.e.values, 0.03 * np.abs(q.f.values)), 20000 / 1.5), chi2_T20000_z1=B.chi2_at(q.band.values, q.f.values, np.hypot(q.e.values, 0.03 * np.abs(q.f.values)), 20000 / 2.0)))
Bt = pd.DataFrame(brow); Bt.to_csv(OUT + "/pilot_blackbody.csv", index=False)
P("\n(b) observed-frame blackbody temperature of the DIFFERENCE flux (rest-frame T = T_obs x (1+z)); chi2 of a 20,000 K rest-frame blackbody placed at z = 0.5 and z = 1 for comparison:")
pd.set_option("display.width", 250); pd.set_option("display.max_colwidth", 70); P(Bt.round(1).to_string(index=False))
open(OUT + "/pilot_summary.txt", "w").write("\n".join(Lg) + "\n")
