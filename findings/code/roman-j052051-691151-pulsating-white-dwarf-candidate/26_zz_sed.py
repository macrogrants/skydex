#!/usr/bin/env python
"""ZZ Ceti candidate RLMCV 09-011245: energy distribution and placement against published ZZ Ceti samples.

 1. Roman eight-band AB magnitudes (program 1006, 60 exposures per filter; work/lmcvar/zz/sed_roman.csv).
 2. Pure-hydrogen white dwarf model magnitudes: Table_DA of Bergeron et al.
    (https://www.astro.umontreal.ca/~bergeron/CoolingModels/, fetched 2026-12-11; Holberg & Bergeron 2006, Tremblay et al.
    2011, Bedard et al. 2020).  The table has no Roman bands: for each model the AB magnitudes in Pan-STARRS grizy and
    2MASS JHKs and WISE W1 (Vega zero points from the SVO Filter Profile Service) are interpolated in log flux against
    log wavelength and integrated through the Roman WFI transmission curves (SVO).  This is an approximation.
 3. Fit of (Teff, log g) with the Gaia parallax as a prior; fit of Teff from colours alone; blackbody for comparison.
 4. The same colours for field stars: fraction of stars of the same F146 with indistinguishable colours.
 5. Published photometric ZZ Ceti sample of Vincent, Bergeron & Lafreniere (2020, AJ 160, 252; arXiv:2010.02376; tables read
    from the ar5iv HTML): Teff and mass of 38 new pulsators + 5 possible, and of 63 stars not observed to vary, with their
    in-strip flag; Gaia DR3 absolute magnitudes, colours and effective wavenumbers of those stars (ESA archive).
Output: work/lmcvar/zz/sed_fit.json, sed_model.csv, vincent2020_gaia.csv
usage (project root): python code/lmcvar/26_zz_sed.py
"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[k] = "1"
import sys, re, io, json, time, requests
import numpy as np, pandas as pd
from scipy.interpolate import CubicSpline, RegularGridInterpolator
sys.path.insert(0, os.path.dirname(__file__))
import vlib as V
ZZ = os.path.join(V.W, "zz"); MOD = os.path.join(ZZ, "models"); FILTS = ["F062", "F087", "F106", "F129", "F146", "F158", "F184", "F213"]
PLX, EPLX, G, SYS = 3.745744, 0.285918, 18.943047, 0.03          # Gaia DR3; SYS = adopted zero-point floor per band (mag)


def svo(name):
    s = open(os.path.join(MOD, "svo_%s.xml" % name.replace("/", "_"))).read()
    par = lambda k: float(re.search(r'name="%s"[^>]*value="([^"]*)"' % k, s).group(1))
    d = np.array([[float(a), float(b)] for a, b in re.findall(r"<TR>\s*<TD>([^<]+)</TD>\s*<TD>([^<]+)</TD>\s*</TR>", s)])
    return dict(pivot=par("WavelengthPivot") / 1e4, zp=par("ZeroPoint"), lam=d[:, 0] / 1e4, T=d[:, 1])


if __name__ == "__main__":
    out = {}
    S = pd.read_csv(os.path.join(ZZ, "sed_roman.csv")); S = S[S.program == 1006].set_index("filt").loc[FILTS]
    mobs = S.ab.values; eobs = np.hypot(S.ab_err.values, SYS); R = {f: svo("Roman/WFI." + f) for f in FILTS}
    out["roman_ab"] = {f: dict(ab=float(S.ab[f]), stat_err=float(S.ab_err[f]), n=int(S.n[f]), rms_frac=float(S.rms_nJy[f] / S.flux_nJy[f]), pivot_um=R[f]["pivot"]) for f in FILTS}
    # ---- model grid
    lines = open(os.path.join(MOD, "Table_DA")).read().splitlines(); rows = [l.split() for l in lines[2:] if len(l.split()) > 40]
    T = np.array([[float(x) for x in r] for r in rows]); ncol = T.shape[1]
    hdr = lines[1].split(); hdr = hdr[:1] + ["logg"] + hdr[3:]      # 'log g' is two tokens
    assert len(hdr) == ncol, (len(hdr), ncol)
    ci = {n: [i for i, h in enumerate(hdr) if h == n] for n in set(hdr)}
    ips = hdr.index("y"); ps1 = [ips - 4, ips - 3, ips - 2, ips - 1, ips]      # Pan-STARRS g r i z y precede the only 'y'
    i2m = [hdr.index("J"), hdr.index("H"), hdr.index("Ks")]; iw1 = hdr.index("W1"); ig3 = hdr.index("G3"); imass = hdr.index("M/Mo"); ibp, irp = hdr.index("G3_BP"), hdr.index("G3_RP")
    bands = [("PAN-STARRS/PS1.g", ps1[0], None), ("PAN-STARRS/PS1.r", ps1[1], None), ("PAN-STARRS/PS1.i", ps1[2], None), ("PAN-STARRS/PS1.z", ps1[3], None), ("PAN-STARRS/PS1.y", ps1[4], None),
             ("2MASS/2MASS.J", i2m[0], "vega"), ("2MASS/2MASS.H", i2m[1], "vega"), ("2MASS/2MASS.Ks", i2m[2], "vega"), ("WISE/WISE.W1", iw1, "vega")]
    lam_b = []; conv = []
    for n, i, sysm in bands:
        f = svo(n); lam_b.append(f["pivot"]); conv.append(2.5 * np.log10(3631.0 / f["zp"]) if sysm else 0.0)
    lam_b = np.array(lam_b); conv = np.array(conv); out["vega_to_ab"] = {b[0]: float(c) for b, c in zip(bands, conv) if b[2]}
    def roman_abs(row):
        ab = row[[b[1] for b in bands]] + conv; cs = CubicSpline(np.log(lam_b), ab)
        m = []
        for f in FILTS:
            lam, Tr = R[f]["lam"], R[f]["T"]; fnu = 10 ** (-0.4 * cs(np.log(lam))); w = Tr / lam
            m.append(-2.5 * np.log10(np.trapz(fnu * w, lam) / np.trapz(w, lam)))
        return np.array(m)
    Mr = np.array([roman_abs(r) for r in T]); teff = np.unique(T[:, 0]); logg = np.unique(T[:, 1])
    sel = (teff >= 6000) & (teff <= 40000); grid = {}
    def cube(vals):
        c = np.full((len(logg), len(teff)), np.nan)
        for v, r in zip(vals, T): c[np.searchsorted(logg, r[1]), np.searchsorted(teff, r[0])] = v
        return RegularGridInterpolator((logg, np.log10(teff[sel])), c[:, sel])
    I = [cube(Mr[:, k]) for k in range(8)]; IG = cube(T[:, ig3]); IM = cube(T[:, imass]); IBR = cube(T[:, ibp] - T[:, irp])
    tg = np.arange(7000, 30001, 50.0); gg = np.arange(7.0, 9.001, 0.02)
    TT, GG = np.meshgrid(tg, gg); pts = np.c_[GG.ravel(), np.log10(TT.ravel())]
    Mmod = np.array([i(pts) for i in I]).T; Gmod = IG(pts); mass = IM(pts); bprp = IBR(pts)
    # (a) colours only: free offset
    d = mobs[None] - Mmod; wgt = 1 / eobs ** 2; off = (d * wgt).sum(1) / wgt.sum(); chi_c = (((d - off[:, None]) / eobs) ** 2).sum(1)
    k = np.argmin(chi_c); ok = chi_c <= chi_c.min() + 1.0
    out["fit_colours_only"] = dict(teff=float(TT.ravel()[k]), teff_lo=float(TT.ravel()[ok].min()), teff_hi=float(TT.ravel()[ok].max()), chi2=float(chi_c[k]), dof=6, note="8 Roman bands, free distance; log g not constrained by colours")
    # (b) with the Gaia parallax as a prior (distance modulus analytically marginalised by a 1-d scan) and Gaia G
    plx = np.linspace(PLX - 4 * EPLX, PLX + 4 * EPLX, 161)[:, None]; dm = 5 * np.log10(100.0 / plx)
    def fit_with_plx(use_g):
        best = np.full(len(pts), np.inf); bp = np.zeros(len(pts))
        for j in range(len(plx)):
            c = (((mobs[None] - Mmod - dm[j]) / eobs) ** 2).sum(1) + ((plx[j, 0] - PLX) / EPLX) ** 2
            if use_g: c = c + ((G - Gmod - dm[j]) / 0.03) ** 2
            up = c < best; best[up] = c[up]; bp[up] = plx[j, 0]
        k = np.argmin(best); ok = best <= best.min() + 1.0; ok2 = best <= best.min() + 4.0
        return dict(teff=float(TT.ravel()[k]), teff_1sig=[float(TT.ravel()[ok].min()), float(TT.ravel()[ok].max())], logg=float(GG.ravel()[k]), logg_1sig=[float(GG.ravel()[ok].min()), float(GG.ravel()[ok].max())],
                    mass=float(mass[k]), mass_1sig=[float(mass[ok].min()), float(mass[ok].max())], mass_2sig=[float(mass[ok2].min()), float(mass[ok2].max())], teff_2sig=[float(TT.ravel()[ok2].min()), float(TT.ravel()[ok2].max())],
                    parallax_at_best=float(bp[k]), chi2=float(best[k]), dof=(9 if use_g else 8) + 1 - 3, model_G=float(Gmod[k] + 5 * np.log10(100 / bp[k])), model_bp_rp=float(bprp[k]), model_MG=float(Gmod[k])), k
    fb, kb = fit_with_plx(False); fg_, kg = fit_with_plx(True); out["fit_with_parallax"] = fb; out["fit_with_parallax_and_gaia_G"] = fg_
    best_model = Mmod[kb] + 5 * np.log10(100 / fb["parallax_at_best"])
    # (c) blackbody, colours only
    hc_k = 14387.77; chi_bb = []
    tb = np.arange(6000, 40001, 100.0)
    for tbb in tb:
        m = []
        for f in FILTS:
            lam, Tr = R[f]["lam"], R[f]["T"]; x = hc_k / (lam * tbb); fnu = lam ** -3 / np.expm1(x); w = Tr / lam; m.append(-2.5 * np.log10(np.trapz(fnu * w, lam) / np.trapz(w, lam)))
        dd = mobs - np.array(m); o = (dd * wgt).sum() / wgt.sum(); chi_bb.append((((dd - o) / eobs) ** 2).sum())
    chi_bb = np.array(chi_bb); kk = np.argmin(chi_bb); okb = chi_bb <= chi_bb.min() + 1
    out["fit_blackbody"] = dict(teff=float(tb[kk]), teff_lo=float(tb[okb].min()), teff_hi=float(tb[okb].max()), chi2=float(chi_bb[kk]), dof=6)
    pd.DataFrame(dict(filt=FILTS, pivot_um=[R[f]["pivot"] for f in FILTS], ab_obs=mobs, err_stat=S.ab_err.values, err_used=eobs, ab_model_DA=best_model, resid=mobs - best_model)).round(4).to_csv(os.path.join(ZZ, "sed_model.csv"), index=False)
    # absolute magnitudes and radius
    MGobs = G + 5 * np.log10(PLX / 100.0); out["M_G"] = dict(value=float(MGobs), err=float(2.1715 * EPLX / PLX))
    # (d) field stars with the same colours
    C = pd.read_parquet(os.path.join(V.W, "colors.parquet")); t = C[(C.det == "wfi09") & (C.sid == 11245)].iloc[0]
    m = C.m_f146.between(t.m_f146 - 0.15, t.m_f146 + 0.15) & np.isfinite(C.m_f062) & np.isfinite(C.m_f213) & np.isfinite(C.m_f087) & np.isfinite(C.m_f129)
    dcol = np.sqrt(((C.m_f062 - C.m_f087) - (t.m_f062 - t.m_f087)) ** 2 + ((C.m_f087 - C.m_f129) - (t.m_f087 - t.m_f129)) ** 2 + ((C.m_f129 - C.m_f213) - (t.m_f129 - t.m_f213)) ** 2)
    out["field_stars_same_colours"] = dict(n_same_F146_within_0p15=int(m.sum()), n_within_0p1_mag_in_three_colours=int((m & (dcol < 0.1)).sum()), fraction=float((m & (dcol < 0.1)).sum() / m.sum()),
                                           fraction_bluer_in_F062_F158=float(((C.m_f062 - C.m_f158)[m] < (t.m_f062 - t.m_f158)).mean()), note="three exposures per filter (step 3 colours), all 18 detectors")
    # ---- (e) Vincent et al. 2020 tables
    txt = re.sub(r"\s+", " ", open(os.path.join(MOD, "vincent2020_ar5iv.txt")).read()); a = txt.find("Table 2: New ZZ Ceti White Dwarfs"); b = txt.find("NOV tar", a)
    t2 = re.findall(r"(J\d{4} \$[+-]\$ \d{4}:?) (\d{18,19}) (\S+) \$?([+-])\$? ?(\S+) ([\d.]+) ([\d.]+) ([\d.]+) (\S+) (\d{4,5}) \$\\pm\$ (\d+) (\d\.\d+) \$\\pm\$ (\d\.\d+) (\d+\.\d+)", txt[a:b])
    t3 = re.findall(r"(J\d{4} \$[+-]\$ \d{4}:?) (\d{18,19}) (\S+) \$?([+-])\$? ?(\S+) (Yes|No) (\d{4,5}) \$\\pm\$ (\d+) (\d\.\d+) \$\\pm\$ (\d\.\d+) (\d+\.\d+)", txt)
    P2 = pd.DataFrame([dict(wd=r[0].replace(" $", "").replace("$ ", ""), dr2=int(r[1]), period_s=float(r[5]), amp_pct=float(r[6]), teff=float(r[9]), mass=float(r[11]), G=float(r[13]), kind="possible" if r[0].endswith(":") else "pulsator") for r in t2])
    P3 = pd.DataFrame([dict(wd=r[0].replace(" $", "").replace("$ ", ""), dr2=int(r[1]), teff=float(r[6]), mass=float(r[8]), G=float(r[10]), kind="not observed to vary, in strip" if r[5] == "Yes" else "not observed to vary, above blue edge") for r in t3])
    VV = pd.concat([P2, P3], ignore_index=True); print("Vincent 2020 rows:", VV.kind.value_counts().to_dict())
    q = ("SELECT n.dr2_source_id, n.angular_distance, g.source_id, g.parallax, g.parallax_error, g.phot_g_mean_mag, g.bp_rp, g.nu_eff_used_in_astrometry, g.pseudocolour, g.pseudocolour_error, g.astrometric_params_solved "
         "FROM gaiadr3.dr2_neighbourhood AS n JOIN gaiadr3.gaia_source AS g ON g.source_id = n.dr3_source_id WHERE n.dr2_source_id IN (%s)" % ",".join(str(i) for i in VV.dr2))
    r = requests.post("https://gea.esac.esa.int/tap-server/tap/sync", data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q), headers={"User-Agent": "python-catalog-client"}, timeout=300)
    open(os.path.join(ZZ, "query_log.csv"), "a").write("%s,vincent2020_dr2_to_dr3,gea.esac.esa.int,%d,%d\n" % (time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), r.status_code, r.text.count("\n") - 1))
    gq = pd.read_csv(io.StringIO(r.text)).sort_values("angular_distance").drop_duplicates("dr2_source_id")
    VV = VV.merge(gq, left_on="dr2", right_on="dr2_source_id", how="left"); VV["M_G"] = VV.phot_g_mean_mag + 5 * np.log10(VV.parallax / 100.0); VV["nu_eff"] = VV.nu_eff_used_in_astrometry.fillna(VV.pseudocolour)
    VV.to_csv(os.path.join(ZZ, "vincent2020_gaia.csv"), index=False)
    pu = VV[VV.kind == "pulsator"]; nov_in = VV[VV.kind.str.contains("in strip")]; hot = VV[VV.kind.str.contains("above")]
    mlo, mhi = fb["mass_2sig"]; near = lambda d: d[(d.mass > max(mlo - 0.1, 0.4)) & (d.mass < mhi + 0.1)]
    out["vincent2020"] = dict(n_pulsators=int(len(pu)), n_matched_gaia=int(pu.parallax.notna().sum()),
        pulsators=dict(teff_min=float(pu.teff.min()), teff_max=float(pu.teff.max()), teff_p10_p90=[float(pu.teff.quantile(.1)), float(pu.teff.quantile(.9))], mass_min=float(pu.mass.min()), mass_max=float(pu.mass.max()),
                       M_G_min=float(pu.M_G.min()), M_G_max=float(pu.M_G.max()), M_G_p10_p90=[float(pu.M_G.quantile(.1)), float(pu.M_G.quantile(.9))], bp_rp_min=float(pu.bp_rp.min()), bp_rp_max=float(pu.bp_rp.max()),
                       nu_eff_min=float(pu.nu_eff.min()), nu_eff_max=float(pu.nu_eff.max()), period_min_s=float(pu.period_s.min()), period_max_s=float(pu.period_s.max())),
        pulsators_similar_mass=dict(mass_range=[float(max(mlo - 0.1, 0.4)), float(mhi + 0.1)], n=int(len(near(pu))), teff_min=float(near(pu).teff.min()) if len(near(pu)) else None, teff_max=float(near(pu).teff.max()) if len(near(pu)) else None,
                                    periods_s=sorted(near(pu).period_s.tolist())),
        above_blue_edge=dict(n=int(len(hot)), teff_min=float(hot.teff.min()), teff_max=float(hot.teff.max()), M_G_min=float(hot.M_G.min()), M_G_max=float(hot.M_G.max())),
        not_varying_in_strip=dict(n=int(len(nov_in)), teff_min=float(nov_in.teff.min()), teff_max=float(nov_in.teff.max())))
    # empirical relation effective wavenumber -> BP-RP among these white dwarfs, to place the pseudocolour of the target
    ok = VV.nu_eff.notna() & VV.bp_rp.notna(); pf = np.polyfit(VV.nu_eff[ok], VV.bp_rp[ok], 1); sc = float(np.std(VV.bp_rp[ok] - np.polyval(pf, VV.nu_eff[ok])))
    out["pseudocolour"] = dict(target=1.6231804, err=0.08019677, relation_bp_rp=dict(slope=float(pf[0]), intercept=float(pf[1]), scatter=sc, n=int(ok.sum()), nu_eff_range=[float(VV.nu_eff[ok].min()), float(VV.nu_eff[ok].max())]),
                               implied_bp_rp=float(np.polyval(pf, 1.6231804)), implied_bp_rp_err=float(abs(pf[0]) * 0.08019677))
    json.dump(out, open(os.path.join(ZZ, "sed_fit.json"), "w"), indent=1)
    for k_ in ("roman_ab", "vega_to_ab", "fit_colours_only", "fit_with_parallax", "fit_with_parallax_and_gaia_G", "fit_blackbody", "M_G", "field_stars_same_colours", "vincent2020", "pseudocolour"): print(k_, json.dumps(out[k_]))
    print(pd.read_csv(os.path.join(ZZ, "sed_model.csv")).to_string(index=False))
    # period against temperature among the published pulsators (context for a 420 s period)
    cool = pu[pu.teff < 10900]; hotp = pu[pu.teff >= 11300]
    ctx = dict(n_cool=int(len(cool)), cool_periods_s=sorted(cool.period_s.tolist()), n_hot=int(len(hotp)), hot_periods_s=sorted(hotp.period_s.tolist()),
               n_with_period_300_500=int(pu.period_s.between(300, 500).sum()), teff_of_period_300_500=sorted(pu[pu.period_s.between(300, 500)].teff.tolist()), mass_of_period_300_500=sorted(pu[pu.period_s.between(300, 500)].mass.tolist()))
    out["vincent2020"]["period_context"] = ctx; print("period context", json.dumps(ctx)); print("above blue edge", json.dumps(out["vincent2020"]["above_blue_edge"]), "NOV in strip", json.dumps(out["vincent2020"]["not_varying_in_strip"]))
    json.dump(out, open(os.path.join(ZZ, "sed_fit.json"), "w"), indent=1)
