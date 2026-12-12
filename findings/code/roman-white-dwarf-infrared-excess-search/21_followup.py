"""Follow-up table of the flagged objects (after unblinding): for each object the per-filter excess, the centroid of the matched source in
each filter relative to the Gaia-predicted position (an unresolved redder companion or blend at separation s moves the centroid towards it by
s x its flux fraction, so the blue-to-red centroid shift bounds the projected separation of the excess source), the model-free locus z
(rule M3), the injection limits, the dossier digest (archival infrared, SIMBAD within 30 arcsec, simplest descriptions of the excess).
usage: 21_followup.py <iwd> [<iwd> ...]   -> work/wd/followup.csv (object x filter), work/wd/followup_summary.json, printed digest"""
import sys; sys.path.insert(0, "code/wd")
from wdlib import *
import pandas as pd, json
from wdexcess import ALLF, IR, RED, rsd
ids = [int(x) for x in sys.argv[1:]]; T = pd.read_csv(W + "/wd_table.csv").set_index("iwd"); FT = pd.read_csv(W + "/wd_filter.csv"); E = pd.read_parquet(W + "/phot_exposure.parquet"); LOC = pd.read_csv(W + "/locus.csv")
LIM = pd.read_csv(W + "/limits.csv").set_index("iwd") if os.path.exists(W + "/limits.csv") else None; rows = []; summ = {}
for i in ids:
    t = T.loc[i]; f = FT[FT.iwd == i].set_index("filt"); e = E[(E.iwd == i) & E.valid]; s = dict(wd=t.wd, gaia=str(t.gaia), ra=float(t.ra), dec=float(t.dec), sample=t["sample"], Pwd=None if not np.isfinite(t.Pwd) else float(t.Pwd), G=float(t.G), bprp=float(t.bprp), plx=float(t.plx), e_plx=float(t.e_plx),
             pm_masyr=float(t.pm), T_used=float(t.T_used), model=t.mkind, prediction=t.pkind, fit_p=None if not np.isfinite(t.fit_p) else float(t.fit_p), progs=str(t.progs), status=t.status, tier_raw=int(t.tier_raw), tier=int(t.tier), f_i=t.f_i, second=t.second, single=bool(t.single), vetoes=t.vetoes if isinstance(t.vetoes, str) else "", P1_red=float(t.P1_red), p_blend=None if not np.isfinite(t.p_blend) else float(t.p_blend), offset_veto_frac=None if not np.isfinite(t.offset_veto_frac) else float(t.offset_veto_frac))
    cen = {}
    for fl, g in e.groupby("filt"):
        n = len(g); cen[fl] = (float(g.dxi.median()), float(g.deta.median()), float(max(rsd(g.dxi), 0.003) / np.sqrt(n)) if n >= 3 else 0.02, float(max(rsd(g.deta), 0.003) / np.sqrt(n)) if n >= 3 else 0.02, n)
    blue = [x for x in ("f062", "f087") if x in cen]
    for fl in ALLF:
        if fl not in f.index: continue
        r = f.loc[fl]; z = LOC[(LOC.iwd == i) & (LOC.filt == fl)].z_locus; c = cen.get(fl, (np.nan,) * 5)
        row = dict(iwd=i, wd=t.wd, filt=fl, ab=r.ab, flux_njy=r.flux, err_njy=r.err, pred_njy=r.pred * np.exp(np.log(r.flux / r.pred) - np.log1p(r.frac_excess)), sig_pred=r.sig_pred, frac_excess=r.frac_excess, A=r.A, B=r.B, anchor=r.anchor, n_exp=r.n_used, n_visit=r.n_visit, z_locus=float(z.iloc[0]) if len(z) else np.nan,
                   q04=r.q04, star_q04=r.star_q04, frac_ext=r.frac_ext, dxi_mas=1000 * c[0], deta_mas=1000 * c[1], e_dxi_mas=1000 * c[2], e_deta_mas=1000 * c[3])
        if blue and fl not in blue:
            b = cen[blue[-1]]; row["shift_vs_%s_mas" % "blue"] = 1000 * float(np.hypot(c[0] - b[0], c[1] - b[1])); row["e_shift_mas"] = 1000 * float(np.sqrt(c[2] ** 2 + c[3] ** 2 + b[2] ** 2 + b[3] ** 2))
            fr = r.frac_excess / (1 + r.frac_excess) if r.frac_excess > 0 else np.nan      # flux fraction of the excess source in this filter
            row["excess_flux_fraction"] = fr; row["sep_limit_3sig_mas"] = (row["shift_vs_blue_mas"] + 3 * row["e_shift_mas"]) / fr if np.isfinite(fr) and fr > 0.05 else np.nan
        rows.append(row)
    rr = pd.DataFrame([x for x in rows if x["iwd"] == i]); s["max_centroid_shift_mas"] = float(rr.get("shift_vs_blue_mas", pd.Series(dtype=float)).max()) if "shift_vs_blue_mas" in rr else None
    s["separation_limit_3sigma_mas"] = float(rr.sep_limit_3sig_mas.min()) if "sep_limit_3sig_mas" in rr and rr.sep_limit_3sig_mas.notna().any() else None
    s["z_locus_excess_filter"] = float(rr.set_index("filt").z_locus.get(t.f_i, np.nan)) if isinstance(t.f_i, str) else None; s["z_locus_max_red"] = float(rr[rr.filt.isin(RED)].z_locus.max()) if rr.filt.isin(RED).any() else None
    s["passes_M3"] = bool(s["z_locus_excess_filter"] is not None and s["z_locus_excess_filter"] > 3)
    if LIM is not None and i in LIM.index: s["injection"] = {k: (None if isinstance(v, float) and not np.isfinite(v) else v) for k, v in LIM.loc[i][["dist_pc", "latest_spt", "tau_min_1000K", "tau_min_1500K", "tau_min_2000K", "base_tier"]].to_dict().items()}
    dj = W + "/dossier/dossier_%d.json" % i
    if os.path.exists(dj):
        d = json.load(open(dj)); s["dist_pc"] = d.get("dist_pc"); s["companion_fit"] = d.get("companion_fit", [])[:3]; s["blackbody_fit"] = d.get("blackbody_fit"); s["excess_njy"] = d.get("excess_njy")
        s["archival"] = {k: dict(status=v["status"], n=None if v["rows"] is None else len(v["rows"]), nearest=None if not v["rows"] else v["rows"][0]) for k, v in d["archival"].items()}
        s["simbad_30arcsec"] = d["simbad_30arcsec"]
    summ[str(i)] = s
R = pd.DataFrame(rows); R.to_csv(W + "/followup.csv", index=False); json.dump(summ, open(W + "/followup_summary.json", "w"), indent=1, default=str)
pd.set_option("display.width", 250)
for i in ids:
    s = summ[str(i)]; print("=" * 30, i, s["wd"], "Gaia DR3", s["gaia"], "ra %.6f dec %.6f" % (s["ra"], s["dec"])); print({k: s[k] for k in ("sample", "Pwd", "G", "bprp", "plx", "e_plx", "pm_masyr", "T_used", "model", "prediction", "fit_p", "progs", "status", "tier_raw", "tier", "f_i", "second", "single", "vetoes", "P1_red", "p_blend", "max_centroid_shift_mas", "separation_limit_3sigma_mas", "z_locus_excess_filter", "passes_M3")})
    print(R[R.iwd == i].drop(columns=["iwd", "wd", "flux_njy", "err_njy", "pred_njy", "anchor"]).round(3).to_string(index=False))
    for k in ("injection", "dist_pc", "companion_fit", "blackbody_fit"): print(k, ":", s.get(k))
    for k, v in s.get("archival", {}).items(): print("archival", k, v["status"], "n =", v["n"], "nearest:", v["nearest"])
    print("SIMBAD within 30 arcsec:", s.get("simbad_30arcsec"))
