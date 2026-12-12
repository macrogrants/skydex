"""Field C step 7: combine the per-exposure matches into one row per first-epoch object: displacement Roman - PS1 in the
Gaia frame (PS1 local tie applied), motion, Roman repeat statistics and quality summaries; the same for injections.
usage: 44_kepler_combine.py      out: work/pm/kepler1087/obj.parquet, inj_obj.parquet, ctl_obj.parquet, ps1_orphans.parquet, det_stats.csv, combine.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import glob
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087")
P = pd.read_parquet(OUT + "/first.parquet"); G = pd.read_parquet(OUT + "/gaia_all.parquet")
D = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT + "/match/det_*.parquet"))], ignore_index=True); D.to_csv(OUT + "/det_stats.csv", index=False)
med_rms = float(np.nanmedian(D.tie_rms_mas[D.tie_deg == 2]))
NX, EDGE = 4088, 15
def reduce(M, key, extra=()):
    """one row per key (already includes PS1 info via M.idx); M rows = per-exposure matches"""
    i = M.idx.values; cd = np.cos(np.radians(P.decMean.values[i]))
    M["dE"] = (M.rra.values - P.raMean.values[i]) * cd * 3.6e6 + P.tieE.values[i] + M.get("shE", 0.0)       # mas, Roman - PS1(corrected)
    M["dN"] = (M.rdec.values - P.decMean.values[i]) * 3.6e6 + P.tieN.values[i] + M.get("shN", 0.0)
    M["good"] = (M.tn >= 10) & (M.trms < 2 * med_rms) & (M.x > EDGE) & (M.x < NX - EDGE) & (M.y > EDGE) & (M.y < NX - EDGE)
    M["edge"] = np.minimum(np.minimum(M.x, NX - M.x), np.minimum(M.y, NX - M.y)); kk = [key] if isinstance(key, str) else list(key)
    M = M.sort_values(kk + ["edge"], ascending=[True] * len(kk) + [False]).reset_index(drop=True)          # first row of each object = exposure farthest from a detector edge
    k = M[key].values if isinstance(key, str) else (M[key[0]].values.astype(np.int64) * 8 + M[key[1]].values)
    st = np.r_[0, np.where(np.diff(k) != 0)[0] + 1]; g = M.good.values.astype(float); n = np.add.reduceat(np.ones(len(M)), st); ng = np.add.reduceat(g, st)
    w = np.where(np.repeat(ng, np.diff(np.r_[st, len(M)])) > 0, g, 1.0)                      # use good rows when any, else all
    sw = np.add.reduceat(w, st); mean = lambda c: np.add.reduceat(M[c].values * w, st) / sw
    O = pd.DataFrame({"idx": M.idx.values[st], "n_exp": n.astype(np.int8), "n_good": ng.astype(np.int8)})
    for c in ("dE", "dN", "tR", "mag", "fwhm", "sharp", "x", "y"): O[c] = mean(c)
    rep = lambda c: np.maximum.reduceat(np.where(w > 0, np.abs(M[c].values - np.repeat(O[c].values, np.diff(np.r_[st, len(M)]))), 0), st)
    O["repE"] = rep("dE"); O["repN"] = rep("dN")
    O["snr"] = np.minimum.reduceat(np.where(w > 0, M.snr.values, 1e9), st); O["rnn"] = np.minimum.reduceat(M.rnn.values, st); O["fr25"] = np.maximum.reduceat(M.fr25.values, st)
    O["ext"] = np.maximum.reduceat(M.ext.values.astype(np.int8), st).astype(bool); O["iflag"] = np.bitwise_or.reduceat(M.iflag.values.astype(np.int64), st); O["pflag"] = np.bitwise_or.reduceat(M.pflag.values.astype(np.int64), st)
    O["trms"] = np.maximum.reduceat(np.nan_to_num(M.trms.values, nan=999.), st); O["tn"] = np.minimum.reduceat(M.tn.values, st); O["det"] = M.det.values[st]; O["ie"] = M.ie.values[st]
    O["ndate"] = np.maximum.reduceat((M.tR.values > 2026.81).astype(np.int8), st) + np.maximum.reduceat((M.tR.values <= 2026.81).astype(np.int8), st)
    for c in extra: O[c] = M[c].values[st]
    i = O.idx.values; dt = O.tR.values - P.epoch.values[i]; O["dt"] = dt; O["pmE"] = O.dE / dt; O["pmN"] = O.dN / dt
    return O
M = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT + "/match/m_*.parquet"))], ignore_index=True)
nrow = len(M); O = reduce(M, "idx"); del M
i = O.idx.values
for c in P.columns: O[c] = P[c].values[i]
gi = np.maximum(O.gidx.values, 0); has = O.gidx.values >= 0
for c, s in (("pmra", "g_pmra"), ("pmdec", "g_pmdec"), ("pmra_error", "g_epmra"), ("pmdec_error", "g_epmdec"), ("ra", "g_ra"), ("dec", "g_dec"), ("ra_error", "g_era"), ("dec_error", "g_edec"),
             ("parallax", "g_plx"), ("parallax_error", "g_eplx"), ("bp_rp", "g_bprp"), ("ruwe", "g_ruwe"), ("astrometric_params_solved", "g_solved"), ("source_id", "g_id"), ("tie", "g_tie"),
             ("astrometric_excess_noise", "g_aen"), ("ipd_frac_multi_peak", "g_multi")):
    O[s] = np.where(has, G[c].values[gi], np.nan if G[c].dtype.kind == "f" else 0)
# Gaia(2016.0 catalogue position) -> Roman motion, for every object with a Gaia source (T1 and its control)
rra = O.raMean.values + (O.dE.values - O.tieE.values) / 3.6e6 / np.cos(np.radians(O.decMean.values)); rdec = O.decMean.values + (O.dN.values - O.tieN.values) / 3.6e6
O["rra"] = rra; O["rdec"] = rdec; dtg = O.tR.values - 2016.0
O["grE"] = np.where(has, (rra - O.g_ra.values) * np.cos(np.radians(rdec)) * 3.6e6 / dtg, np.nan); O["grN"] = np.where(has, (rdec - O.g_dec.values) * 3.6e6 / dtg, np.nan)
O.to_parquet(OUT + "/obj.parquet", compression="zstd")
J = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT + "/match/inj_*.parquet"))], ignore_index=True)
dtj = J.tR.values - P.epoch.values[J.idx.values]; J["shE"] = J.mu.values * dtj * np.sin(J.th.values); J["shN"] = J.mu.values * dtj * np.cos(J.th.values)
J["allm"] = J.matched; J["alls"] = J.same; J["nseed1m"] = J.nseed1; J["crm"] = J.cr; J["cpm"] = J.cp
Jm = J[J.matched].copy(); IO = reduce(Jm, ("idx", "k"), extra=("k", "mu", "th"))
# fast-channel bookkeeping per (idx, k): worst case over exposures, for draws that are unmatched at 1.0" in every exposure
J["key"] = J.idx.values.astype(np.int64) * 8 + J.k.values; A = J.groupby("key").agg(idx=("idx", "first"), k=("k", "first"), mu=("mu", "first"), th=("th", "first"), nexp=("ie", "size"), nmatch=("matched", "sum"), nsame=("same", "sum"),
                                                                                  nseed1=("nseed1", "max"), cr=("cr", "max"), cp=("cp", "max"), tmag=("tmag", "mean"), tsnr=("tsnr", "min")).reset_index(drop=True)
IO = A.merge(IO.drop(columns=["mu", "th"]), on=["idx", "k"], how="left"); IO.to_parquet(OUT + "/inj_obj.parquet", compression="zstd")
# chance-match control (positions displaced 30" north) and the first-epoch orphans
C = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT + "/match/ctl_*.parquet"))], ignore_index=True); C["shE"] = 0.0; C["shN"] = -30000.0
CO = reduce(C, "idx"); del C
for c in P.columns: CO[c] = P[c].values[CO.idx.values]
CO.to_parquet(OUT + "/ctl_obj.parquet", compression="zstd")
PO = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT + "/match/po_*.parquet"))], ignore_index=True)
nexp_po = PO.groupby("idx").size(); po = pd.DataFrame({"idx": nexp_po.index.values, "n_orph": nexp_po.values}); po = po[~po.idx.isin(O.idx.values)]      # orphan in every exposure that covers it
for c in ("objID", "raMean", "decMean", "epoch", "c1", "c2a", "bright", "tie_n", "gclass", "gidx", "G", "nDetections", "iMeanPSFMag", "zMeanPSFMag", "yMeanPSFMag", "rMeanPSFMag", "gMeanPSFMag", "raMeanErr", "decMeanErr"): po[c] = P[c].values[po.idx.values]
po.to_parquet(OUT + "/ps1_orphans.parquet")
txt = ["combine (field C): %d exposure-detector ties, %d with a second-order fit, %d first order, %d none; tie rms median %.1f mas (5-95%%: %.1f-%.1f), tie stars per detector median %d" %
       (len(D), (D.tie_deg == 2).sum(), (D.tie_deg == 1).sum(), (D.tie_deg == 0).sum(), med_rms, D.tie_rms_mas.quantile(0.05), D.tie_rms_mas.quantile(0.95), D.tie_n.median()),
       "exposures: %d; Roman epochs %.3f to %.3f" % (D.ie.nunique(), D.tR.min(), D.tR.max()),
       "match rows %d; first-epoch objects with a Roman counterpart within 1.0\": %d; with 2 or more exposures %d; on two dates %d" % (nrow, len(O), (O.n_exp >= 2).sum(), (O.ndate == 2).sum()),
       "baseline (Roman - PS1 mean epoch): median %.2f yr, 5-95%% %.2f-%.2f" % (O.dt.median(), O.dt.quantile(0.05), O.dt.quantile(0.95)),
       "injection draws %d (objects %d)" % (len(IO), IO.idx.nunique()),
       "first-epoch objects on a detector with no Roman source within 1.0\" in any exposure: %d (passing C1, C2 first part, C5: %d); chance-control objects with a match %d" % (len(po), (po.c1 & po.c2a & ~po.bright).sum(), len(CO))]
open(OUT + "/combine.txt", "w").write("\n".join(txt) + "\n"); print("\n".join(txt))
