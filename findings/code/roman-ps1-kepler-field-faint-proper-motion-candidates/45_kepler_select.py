"""Field C step 8: cleaning, noise model, significance, two-epoch selection, Gaia third epoch (T1), controls, injections
(rules A11, A11a).   usage: 45_kepler_select.py
out: work/pm/kepler1087/sel_all.parquet (clean objects + all targets, with flags and S), survivors.csv, noise_bins.csv,
     loci.csv, gaia_recovery.csv, false_movers.csv, inj_eval.parquet, select.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087")
O = pd.read_parquet(OUT + "/obj.parquet"); IO = pd.read_parquet(OUT + "/inj_obj.parquet")
EB = np.array([0, 1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64, 96, 150.]); MB = np.arange(13.0, 24.01, 0.5); S_MIN, MU_MIN = 6.0, 20.0
L = []; say = lambda s: (L.append(s), print(s, flush=True))
def prep(O):
    O["e"] = 1000 * np.sqrt((O.raMeanErr.values.astype(float) ** 2 + O.decMeanErr.values.astype(float) ** 2) / 2); O["mu"] = np.hypot(O.pmE, O.pmN)
    pk = np.where(O.iMeanPSFMag.values > 0, O.iMeanPSFMag.values - O.iMeanKronMag.values, np.where(O.rMeanPSFMag.values > 0, O.rMeanPSFMag.values - O.rMeanKronMag.values, np.nan))
    kr = np.where(O.iMeanPSFMag.values > 0, O.iMeanKronMag.values, O.rMeanKronMag.values); O["psfkron"] = np.where(kr > 0, pk, np.nan)
    mref = np.where((O.yMeanPSFMag.values > 0) & (O.yMeanPSFMagErr.values < 0.3), O.yMeanPSFMag.values, np.where(O.zMeanPSFMag.values > 0, O.zMeanPSFMag.values, np.where(O.iMeanPSFMag.values > 0, O.iMeanPSFMag.values,
                    np.where(O.rMeanPSFMag.values > 0, O.rMeanPSFMag.values, O.gMeanPSFMag.values))))
    O["dmag"] = O.mag.values - mref; O["magwin"] = (O.dmag >= -2.0) & (O.dmag <= 0.8)        # A11b: Roman counterpart consistent in brightness with the PS1 object
    O["base"] = O.c1 & O.c2a & ~O.bright & (O.tie_n >= 15) & (O.n_good >= 1) & (O.rnn >= 1.5) & (O.fr25 <= 0.05) & (O.snr >= 20)
    O["mb"] = np.clip(np.digitize(O.mag.values, MB) - 1, 0, len(MB) - 2); O["eb"] = np.clip(np.digitize(O.e.values, EB) - 1, 0, len(EB) - 2)
    return O
O = prep(O); gm = (O.gclass == 2); tiestar = O.base & gm & (O.g_tie == 1)
# m_sat from the Roman-minus-Gaia residual of tie stars (mas at the Roman epoch)
dtg = O.tR - 2016.0; rE = (O.grE - O.g_pmra) * dtg; rN = (O.grN - O.g_pmdec) * dtg
sc = np.array([0.5 * (mad_sigma(rE[tiestar & (O.mb == b)]) + mad_sigma(rN[tiestar & (O.mb == b)])) if (tiestar & (O.mb == b)).sum() >= 50 else np.nan for b in range(len(MB) - 1)])
plateau = np.nanmedian(sc[(MB[:-1] >= 17.5) & (MB[:-1] < 19.5)]); bad = [b for b in range(len(MB) - 1) if MB[b] < 17.5 and (sc[b] > 1.5 * plateau or not np.isfinite(sc[b]))]
m_sat = MB[max(bad) + 1] if bad else MB[0]
say("Roman-minus-Gaia residual of tie stars by F146 half-magnitude bin (mas): " + ", ".join("%.1f:%.1f" % (MB[b], sc[b]) for b in range(len(MB) - 1) if np.isfinite(sc[b])))
say("plateau %.2f mas; m_sat = %.1f" % (plateau, m_sat))
# loci: compactness (fwhm, sharpness) and repeat scatter per magnitude bin
ref2 = O.base & (O.psfkron < 0.05); rows = []; lim = {}
for b in range(len(MB) - 1):
    r = tiestar & (O.mb == b); src = "tie"
    if r.sum() < 300: r = ref2 & (O.mb == b); src = "ps1-point"
    if r.sum() < 100: lim[b] = None; continue
    rr = r & (O.n_good >= 2); srep = 1.4826 * np.median(np.r_[O.repE[rr], O.repN[rr]]) if rr.sum() >= 50 else np.nan
    lim[b] = (np.nanpercentile(O.fwhm[r], 1), np.nanpercentile(O.fwhm[r], 99), np.nanpercentile(O.sharp[r], 1), np.nanpercentile(O.sharp[r], 99), srep)
    rows.append((MB[b], src, int(r.sum())) + lim[b])
pd.DataFrame(rows, columns=["mag_lo", "source", "n", "fwhm_lo", "fwhm_hi", "sharp_lo", "sharp_hi", "rep_sigma_mas"]).to_csv(OUT + "/loci.csv", index=False)
def clean(O):
    A = np.array([lim[b] if lim.get(b) else (np.nan,) * 5 for b in range(len(MB) - 1)])[O.mb.values]
    O["compact"] = (O.fwhm.values >= A[:, 0]) & (O.fwhm.values <= A[:, 1]) & (O.sharp.values >= A[:, 2]) & (O.sharp.values <= A[:, 3])
    O["rep_ok"] = (O.n_good.values < 2) | ((O.repE.values <= 4 * A[:, 4]) & (O.repN.values <= 4 * A[:, 4]))
    O["clean"] = O.base & (O.mag >= m_sat) & O.compact & O.rep_ok & O.magwin; O["single"] = O.n_good < 2
    return O
O = clean(O); gm = (O.gclass == 2); tgt = O.gclass.isin([0, 1])
say("objects with a Roman counterpart %d; base-clean %d; clean %d; clean targets %d (no Gaia source %d, two-parameter %d); clean Gaia stars with motions %d" %
    (len(O), O.base.sum(), O.clean.sum(), (O.clean & tgt).sum(), (O.clean & (O.gclass == 0)).sum(), (O.clean & (O.gclass == 1)).sum(), (O.clean & gm).sum()))
# noise model
ctl = O.clean & gm & (O.g_epmra < 0.5) & (O.g_epmdec < 0.5); dE = O.pmE - O.g_pmra; dN = O.pmN - O.g_pmdec; nb = len(EB) - 1; T = []
for b in range(nb):
    c = ctl & (O.eb == b); t = O.clean & tgt & (O.eb == b)
    T.append(dict(e_lo=EB[b], e_hi=EB[b + 1], n_gaia=int(c.sum()), sE_gaia=mad_sigma(dE[c]) if c.sum() >= 30 else np.nan, sN_gaia=mad_sigma(dN[c]) if c.sum() >= 30 else np.nan,
                  x=float(np.median((O.e / O.dt)[c | t])) if (c | t).sum() else np.nan, n_tgt=int(t.sum()), sE_tgt=mad_sigma(O.pmE[t]) if t.sum() >= 30 else np.nan, sN_tgt=mad_sigma(O.pmN[t]) if t.sum() >= 30 else np.nan,
                  F146_tgt=float(O.mag[t].median()) if t.sum() else np.nan))
T = pd.DataFrame(T); ok = T.n_gaia >= 300
for ax in "EN":
    A = np.c_[np.ones(ok.sum()), T.x[ok] ** 2]; co = np.linalg.lstsq(A, T["s%s_gaia" % ax][ok] ** 2, rcond=None)[0]; co = np.maximum(co, 0)
    T["s%s_model" % ax] = np.sqrt(co[0] + co[1] * T.x ** 2); T["s" + ax] = np.where(ok, T["s%s_gaia" % ax], np.fmax(T["s%s_model" % ax], T["s%s_tgt" % ax]))
    say("noise model %s: sigma^2 = %.3f^2 + (%.3f e/dt)^2 (mas/yr; e in mas)" % (ax, np.sqrt(co[0]), np.sqrt(co[1])))
T.to_csv(OUT + "/noise_bins.csv", index=False); say(T.round(2).to_string(index=False))
def signif(O):
    O["sE"] = T.sE.values[O.eb.values]; O["sN"] = T.sN.values[O.eb.values]; O["S"] = np.hypot(O.pmE / O.sE, O.pmN / O.sN); O["thr"] = np.maximum(MU_MIN, S_MIN * np.hypot(O.sE, O.sN) / np.sqrt(2)); return O
O = signif(O); O["sel"] = O.clean & (O.S >= S_MIN) & (O.mu >= MU_MIN)
# T1: Gaia 2016.0 position as an independent epoch; noise from Gaia stars with motions treated the same way
sgr = np.array([0.5 * (mad_sigma((O.grE - O.g_pmra)[ctl & (O.mb == b)]) + mad_sigma((O.grN - O.g_pmdec)[ctl & (O.mb == b)])) if (ctl & (O.mb == b)).sum() >= 100 else np.nan for b in range(len(MB) - 1)])
last = np.nanmax(np.where(np.isfinite(sgr))[0]); sgr[last + 1:] = sgr[last]; sgr = pd.Series(sgr).bfill().values
def t1(O):
    s = np.sqrt(sgr[O.mb.values] ** 2 + ((O.g_era ** 2 + O.g_edec ** 2) / 2) / (O.tR - 2016.0) ** 2); u = np.c_[O.pmE / O.mu, O.pmN / O.mu]
    al = O.grE * u[:, 0] + O.grN * u[:, 1]; sw = -O.grE * u[:, 1] + O.grN * u[:, 0]
    O["gr_sig"] = s; O["t1_ratio"] = al / O.mu; O["t1_side"] = sw; O["t1"] = (O.t1_ratio >= 0.6) & (O.t1_ratio <= 1.4) & (np.abs(sw) < np.maximum(3 * s, 0.3 * O.mu)); return O
O = t1(O)
say("Gaia(2016.0 position)-to-Roman motion against Gaia motion, clean stars: scatter by F146 bin (mas/yr): " + ", ".join("%.1f:%.2f" % (MB[b], sgr[b]) for b in range(len(MB) - 1) if MB[b] >= 15 and MB[b] <= 21))
# ---- controls
stat = ctl & (np.hypot(O.g_pmra, O.g_pmdec) < 3); F = O[stat & O.sel]
say("FALSE MOVERS, two-epoch: clean Gaia stars with Gaia motion < 3 mas/yr: %d; reaching the threshold: %d (%.2e); single-exposure subset %d of %d; of the false ones, T1 run as if no Gaia motion passes %d" %
    (stat.sum(), len(F), len(F) / max(stat.sum(), 1), (F.single).sum(), (stat & O.single).sum(), F.t1.sum()))
for lo, hi in ((0, 8), (8, 16), (16, 32), (32, 150)):
    s = stat & (O.e >= lo) & (O.e < hi); say("   PS1 error %d-%d mas: %d static, %d false" % (lo, hi, s.sum(), (s & O.sel).sum()))
F[["objID", "raMean", "decMean", "mag", "G", "e", "pmE", "pmN", "S", "g_pmra", "g_pmdec", "n_good", "t1", "t1_ratio", "nDetections"]].to_csv(OUT + "/false_movers.csv", index=False)
gal = O.c1 & O.c2a & ~O.bright & (O.tie_n >= 15) & (O.n_good >= 1) & (O.rnn >= 1.5) & (O.fr25 <= 0.05) & (O.snr >= 20) & O.ext & (O.psfkron > 0.05) & (O.gclass == 0) & O.rep_ok
say("FALSE MOVERS, extended static sample (Roman is_extended and PS1 PSF-Kron > 0.05, not compact): %d; S >= 6 and >= 20 mas/yr: %d; robust motion scatter (%.1f, %.1f) mas/yr against model (%.1f, %.1f)" %
    (gal.sum(), (gal & (O.S >= S_MIN) & (O.mu >= MU_MIN)).sum(), mad_sigma(O.pmE[gal]), mad_sigma(O.pmN[gal]), np.median(O.sE[gal]), np.median(O.sN[gal])))
gmu = np.hypot(O.g_pmra, O.g_pmdec); mov = gm & (O.G >= 19) & (gmu >= O.thr) & (O.g_epmra < 1.5)
say("BLIND RECOVERY: Gaia stars with G >= 19 and Gaia motion above the threshold (and < 67 mas/yr, the limit of this channel) that have a Roman counterpart: %d; clean %d; recovered %d (%.2f of clean, %.2f of all)" %
    ((mov & (gmu < 67)).sum(), (mov & O.clean & (gmu < 67)).sum(), (mov & O.sel & (gmu < 67)).sum(), (mov & O.sel & (gmu < 67)).sum() / max((mov & O.clean & (gmu < 67)).sum(), 1), (mov & O.sel & (gmu < 67)).sum() / max((mov & (gmu < 67)).sum(), 1)))
r = O[mov & O.sel]; say("   recovered: slope E %.4f, N %.4f; scatter of measured minus Gaia (%.2f, %.2f) mas/yr; |diff| median %.2f, max %.2f mas/yr" %
                        (np.polyfit(r.g_pmra, r.pmE, 1)[0], np.polyfit(r.g_pmdec, r.pmN, 1)[0], mad_sigma(r.pmE - r.g_pmra), mad_sigma(r.pmN - r.g_pmdec), np.median(np.hypot(r.pmE - r.g_pmra, r.pmN - r.g_pmdec)), np.max(np.hypot(r.pmE - r.g_pmra, r.pmN - r.g_pmdec))))
say("   T1 on recovered Gaia movers (as if no Gaia motion): %d of %d pass; clean misses: %s" % (r.t1.sum(), len(r), O[mov & O.clean & ~O.sel & (gmu < 67)][["S", "mu"]].describe().loc[["count", "50%"]].round(1).to_dict()))
O[mov][["objID", "g_id", "raMean", "decMean", "G", "mag", "e", "g_pmra", "g_pmdec", "pmE", "pmN", "S", "clean", "sel", "t1", "n_good"]].to_csv(OUT + "/gaia_recovery.csv", index=False)
# ---- injections
i = pd.Series(np.arange(len(O)), index=O.idx.values); par = O.iloc[i.reindex(IO.idx.values).values].reset_index(drop=True)
J = IO.copy(); keep = [c for c in O.columns if c not in J.columns and c not in ("compact", "rep_ok", "clean", "single", "sel", "S", "sE", "sN", "thr", "base", "mb", "eb", "e", "mu", "psfkron")]
for c in keep: J[c] = par[c].values
J["mu_in"] = IO.mu.values; J["par_clean"] = par.clean.values; J["par_S"] = par.S.values; J["par_tgt"] = par.gclass.isin([0, 1]).values; J["par_mag"] = par.mag.values
m = J.nmatch > 0; Jm = clean(prep(J[m].copy())); Jm = signif(Jm); J["rec"] = False; J.loc[m, "rec"] = (Jm.clean & (Jm.S >= S_MIN) & (Jm.mu >= MU_MIN)).values & (J.nsame[m] == J.nmatch[m]).values; J["mis"] = False; J.loc[m, "mis"] = (Jm.clean & (Jm.S >= S_MIN) & (Jm.mu >= MU_MIN)).values & (J.nsame[m] < J.nmatch[m]).values
J["pm_err"] = np.nan; J.loc[m, "pm_err"] = np.hypot(Jm.pmE - par.pmE.values[m] - J.mu_in[m] * np.sin(J.th[m]), Jm.pmN - par.pmN.values[m] - J.mu_in[m] * np.cos(J.th[m])).values
J[["idx", "k", "mu_in", "th", "nexp", "nmatch", "nsame", "nseed1", "cr", "cp", "tmag", "tsnr", "rec", "pm_err", "par_clean", "par_S", "par_tgt", "par_mag", "gclass"]].to_parquet(OUT + "/inj_eval.parquet")
st = J.par_clean & (J.par_S < 3)
say("INJECTIONS (slow channel): %d draws on %d parents; parents clean and static (S < 3): %d draws; clean fraction of all parents with a counterpart %.2f, of target-class parents %.2f" %
    (len(J), J.idx.nunique(), st.sum(), J.par_clean.mean(), J.par_clean[J.par_tgt].mean()))
for lo, hi in ((3, 10), (10, 15), (15, 20), (20, 25), (25, 30), (30, 40), (40, 55), (55, 67), (67, 100), (100, 300)):
    b = st & (J.mu_in >= lo) & (J.mu_in < hi); bt = b & J.par_tgt
    say("   %3d-%3d mas/yr: %5d draws, recovered %.3f; target-class parents %5d, recovered %.3f; by F146 <20 / 20-21 / 21-22 / >22: %s; selected on a wrong counterpart %d" %
        (lo, hi, b.sum(), J.rec[b].mean(), bt.sum(), J.rec[bt].mean() if bt.sum() else np.nan,
         " / ".join("%.2f" % J.rec[b & (J.par_mag >= a) & (J.par_mag < c)].mean() for a, c in ((0, 20), (20, 21), (21, 22), (22, 30))), int(J.mis[b].sum())))
# ---- chance-match control (A11b): first-epoch positions displaced 30" north, same matching, cleaning and threshold
CO = pd.read_parquet(OUT + "/ctl_obj.parquet"); CO = signif(clean(prep(CO))); csel = CO.clean & (CO.S >= S_MIN) & (CO.mu >= MU_MIN); ctg = CO.gclass.isin([0, 1])
PO = pd.read_parquet(OUT + "/ps1_orphans.parquet"); pc = PO.c1 & PO.c2a & ~PO.bright & (PO.tie_n >= 15); ptg = PO.gclass.isin([0, 1])
first_ok = lambda D: D.c1 & D.c2a & ~D.bright & (D.tie_n >= 15)
n_disp = int((first_ok(O) & tgt).sum() + (pc & ptg).sum()); p_ch = (csel & ctg).sum() / max(n_disp, 1); p_nw = (csel | (CO.base & (CO.mag >= m_sat) & CO.compact & CO.rep_ok & (CO.S >= S_MIN) & (CO.mu >= MU_MIN)))
say("CHANCE-MATCH CONTROL: %d target-class first-epoch objects displaced 30\"; %d found a Roman source within 1.0\"; %d pass every cut and the threshold (%.2e per object; %d without the magnitude window)" %
    (n_disp, ctg.sum(), (csel & ctg).sum(), p_ch, (p_nw & ctg).sum()))
say("   first-epoch target-class objects passing C1, C2a, C5 with no Roman source within 1.0\" in any exposure: %d; expected chance survivors in the real list: %.1f (orphans / 0.93 x rate per object)" % ((pc & ptg).sum(), (pc & ptg).sum() / 0.93 * p_ch))
say("   magnitude window on the real data: clean-but-for-window targets above the threshold %d, inside the window %d; Gaia control stars inside the window %.4f" %
    ((tgt & O.base & (O.mag >= m_sat) & O.compact & O.rep_ok & (O.S >= S_MIN) & (O.mu >= MU_MIN)).sum(), (tgt & O.sel).sum(), O.magwin[O.base & gm & O.compact].mean()))
# ---- two-epoch survivors
sv = O.sel & tgt; say("TWO-EPOCH SURVIVORS: %d targets (no Gaia source %d, Gaia two-parameter %d); single-exposure %d" % (sv.sum(), (sv & (O.gclass == 0)).sum(), (sv & (O.gclass == 1)).sum(), (sv & O.single).sum()))
g1 = sv & (O.gclass == 1); say("   T1 (Gaia 2016.0 position) available for %d: pass %d, fail %d" % (g1.sum(), (g1 & O.t1).sum(), (g1 & ~O.t1).sum()))
for lo, hi in ((20, 25), (25, 30), (30, 40), (40, 50), (50, 67.1)): say("   %d-%d mas/yr: %d (T1 pass %d of %d)" % (lo, hi, (sv & (O.mu >= lo) & (O.mu < hi)).sum(), (g1 & O.t1 & (O.mu >= lo) & (O.mu < hi)).sum(), (g1 & (O.mu >= lo) & (O.mu < hi)).sum()))
# cleaning flags of every object with a Roman counterpart (small table), so that the cost of each rule can be measured on known objects
O[["idx", "gclass", "mag", "dmag", "base", "compact", "rep_ok", "magwin", "clean", "n_good"]].to_parquet(OUT + "/flags_all.parquet", compression="zstd")
gm_ = O.gclass == 2; bl = gm_ & O.base & (O.mag >= m_sat) & O.compact & O.rep_ok; gi_ = np.where((O.gMeanPSFMag > 0) & (O.iMeanPSFMag > 0), O.gMeanPSFMag - O.iMeanPSFMag, np.nan)
say("COST OF THE MAGNITUDE WINDOW (A11b) by colour, Gaia stars passing every other cleaning rule: " + "; ".join("g-i %s: %d, inside %.3f" % (lab, (bl & (gi_ >= a) & (gi_ < b)).sum(), O.magwin[bl & (gi_ >= a) & (gi_ < b)].mean())
                                                                                                          for a, b, lab in ((-2, 0.0, "< 0"), (0.0, 0.3, "0-0.3"), (0.3, 0.6, "0.3-0.6"), (0.6, 1.0, "0.6-1"), (1.0, 2.0, "1-2"), (2.0, 6.0, "> 2"))))
O[O.clean | tgt].to_parquet(OUT + "/sel_all.parquet", compression="zstd"); O[sv].to_csv(OUT + "/survivors.csv", index=False)
open(OUT + "/select.txt", "w").write("\n".join(L) + "\n")
