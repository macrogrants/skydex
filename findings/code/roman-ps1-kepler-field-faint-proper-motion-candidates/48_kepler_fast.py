"""Field C step 11: fast channel (about 67 to 300 mas/yr), rules A11: pairs of a first-epoch orphan and a Roman orphan
1.0" to 4.5" apart, unique both ways, inside the magnitude window; control with the Roman orphans displaced 30" north and
south; Gaia movers as the positive control; injection efficiency from the bookkeeping of 43.
usage: 48_kepler_fast.py      out: work/pm/kepler1087/fast_pairs.csv, fast.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
import glob
from scipy.spatial import cKDTree
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087"); AS = np.radians(1 / 3600.)
def xyz(ra, dec):
    a, d = np.radians(ra), np.radians(dec); return np.c_[np.cos(d) * np.cos(a), np.cos(d) * np.sin(a), np.sin(d)]
L = []; say = lambda s: (L.append(s), print(s, flush=True))
P = pd.read_parquet(OUT + "/first.parquet"); PO = pd.read_parquet(OUT + "/ps1_orphans.parquet"); LOC = pd.read_csv(OUT + "/loci.csv")
R = pd.concat([pd.read_parquet(f) for f in sorted(glob.glob(OUT + "/match/ro_*.parquet"))], ignore_index=True)
R = R[(R.tn >= 10) & (R.x > 15) & (R.x < 4073) & (R.y > 15) & (R.y < 4073) & (R.rnn >= 1.5)].reset_index(drop=True)
# compact by the loci of 45
b = np.clip(((R.mag.values - 13.0) / 0.5).astype(int), 0, 21); lim = {int(round((r.mag_lo - 13.0) / 0.5)): r for _, r in LOC.iterrows()}
A = np.array([[lim[k].fwhm_lo, lim[k].fwhm_hi, lim[k].sharp_lo, lim[k].sharp_hi] if k in lim else [np.nan] * 4 for k in range(22)])[b]
R = R[(R.fwhm.values >= A[:, 0]) & (R.fwhm.values <= A[:, 1]) & (R.sharp.values >= A[:, 2]) & (R.sharp.values <= A[:, 3])].reset_index(drop=True)
# one row per Roman object: friends within 0.2" across exposures
rx = xyz(R.rra.values, R.rdec.values); t = cKDTree(rx); pairs = t.query_pairs(0.2 * AS, output_type="ndarray"); lab = np.arange(len(R))
for it in range(6):
    if len(pairs): m = np.minimum(lab[pairs[:, 0]], lab[pairs[:, 1]]); np.minimum.at(lab, pairs[:, 0], m); np.minimum.at(lab, pairs[:, 1], m)
R["lab"] = lab; RU = R.groupby("lab").agg(rra=("rra", "mean"), rdec=("rdec", "mean"), mag=("mag", "mean"), n=("ie", "size"), tR=("tR", "mean"), snr=("snr", "min")).reset_index(drop=True)
po = PO[PO.c1 & ~PO.bright & (PO.tie_n >= 15)].reset_index(drop=True); i = po.idx.values
y, ye, z, ii = P.yMeanPSFMag.values[i], P.yMeanPSFMagErr.values[i], P.zMeanPSFMag.values[i], P.iMeanPSFMag.values[i]
po["mref"] = np.where((y > 0) & (ye < 0.3), y, np.where(z > 0, z, np.where(ii > 0, ii, np.where(P.rMeanPSFMag.values[i] > 0, P.rMeanPSFMag.values[i], P.gMeanPSFMag.values[i]))))
po["tieE"] = P.tieE.values[i]; po["tieN"] = P.tieN.values[i]
say("first-epoch orphans passing C1, C5 with a tie: %d (target class %d, Gaia with motion %d); Roman orphans (compact, isolated, tied, F146 < 21.5): %d rows, %d objects" %
    (len(po), po.gclass.isin([0, 1]).sum(), (po.gclass == 2).sum(), len(R), len(RU)))
pxz = xyz(po.raMean.values, po.decMean.values); pt = cKDTree(pxz)
def pair(dshift):
    ux = xyz(RU.rra.values, RU.rdec.values + dshift / 3600.); ut = cKDTree(ux); out = []
    near_r = ut.query_ball_point(pxz, 4.5 * AS)
    for a, lst in enumerate(near_r):
        if len(lst) != 1: continue
        k = lst[0]
        if len(pt.query_ball_point(ux[k], 4.5 * AS)) != 1: continue
        dE = (RU.rra.values[k] - po.raMean.values[a]) * np.cos(np.radians(po.decMean.values[a])) * 3.6e6 + po.tieE.values[a]; dN = (RU.rdec.values[k] + dshift / 3600. - po.decMean.values[a]) * 3.6e6 + po.tieN.values[a]
        sep = np.hypot(dE, dN) / 1000.; dm = RU.mag.values[k] - po.mref.values[a]
        if sep < 1.0 or sep > 4.5 or dm < -2.0 or dm > 0.8: continue
        dt = RU.tR.values[k] - po.epoch.values[a]; out.append((po.idx.values[a], po.objID.values[a], po.gclass.values[a], po.raMean.values[a], po.decMean.values[a], RU.rra.values[k], RU.rdec.values[k] + dshift / 3600., RU.mag.values[k], dm, RU.n.values[k], sep, dE / dt, dN / dt, dt, po.epoch.values[a], dE, dN, po.tieE.values[a], po.tieN.values[a]))
    return pd.DataFrame(out, columns=["idx", "objID", "gclass", "raMean", "decMean", "rra", "rdec", "mag", "dmag", "n_exp", "sep", "pmE", "pmN", "dt", "epoch", "dE", "dN", "tieE", "tieN"])
real = pair(0.0); cN = pair(30.0); cS = pair(-30.0); real["mu"] = np.hypot(real.pmE, real.pmN)
tg = real.gclass.isin([0, 1]); nc = 0.5 * (cN.gclass.isin([0, 1]).sum() + cS.gclass.isin([0, 1]).sum())
say("PAIRS: real %d (target class %d, Gaia with motion %d); control displaced north %d, south %d (target class %d, %d); mean control / real for targets = %.2f" %
    (len(real), tg.sum(), (real.gclass == 2).sum(), len(cN), len(cS), cN.gclass.isin([0, 1]).sum(), cS.gclass.isin([0, 1]).sum(), nc / max(tg.sum(), 1)))
say("RULE: the channel is %s (control more than half the real count: %s)" % ("DROPPED" if nc > 0.5 * tg.sum() else "kept", nc > 0.5 * tg.sum()))
# third epoch on the track: Gaia 2016.0 position (two-parameter sources) or a UHS J source at its own epoch within 0.25" of the
# position predicted by the straight line from the PS1 position (epochMean) to the Roman position; same test on the control pairs
import glob as _g
Gs = pd.read_parquet(OUT + "/gaia_all.parquet", columns=["ra", "dec", "haspm"]); uf = sorted(_g.glob(OUT + "/uhs/cell_*.parquet"))
U = pd.concat([pd.read_parquet(f, columns=["sourceID", "ra", "dec", "epoch", "jAperMag3", "priOrSec", "frameSetID"]) for f in uf], ignore_index=True) if uf else None
if U is not None: U = U[((U.priOrSec == 0) | (U.priOrSec == U.frameSetID)) & (U.jAperMag3 > 0) & (U.epoch > 2005)].drop_duplicates("sourceID").reset_index(drop=True); utree = cKDTree(xyz(U.ra.values, U.dec.values))
def track(D):
    t1 = np.zeros(len(D), bool); t2 = np.zeros(len(D), bool); t2n = np.zeros(len(D), bool); gi = P.gidx.values[D.idx.values]; cd = np.cos(np.radians(D.decMean.values))
    uJ = np.full(len(D), np.nan); uep = np.full(len(D), np.nan); urE = np.full(len(D), np.nan); urN = np.full(len(D), np.nan); uoff = np.full(len(D), np.nan); goff = np.full(len(D), np.nan)
    for a in range(len(D)):
        if D.gclass.values[a] == 1 and gi[a] >= 0:
            f = (2016.0 - D.epoch.values[a]) / D.dt.values[a]; x = (Gs.ra.values[gi[a]] - D.raMean.values[a]) * cd[a] * 3.6e6 - f * D.dE.values[a]; y = (Gs.dec.values[gi[a]] - D.decMean.values[a]) * 3.6e6 + D.tieN.values[a] - f * D.dN.values[a]; x += D.tieE.values[a]; t1[a] = np.hypot(x, y) < 150; goff[a] = np.hypot(x, y)
        if U is not None:
            for k in utree.query_ball_point(xyz(np.array([D.raMean.values[a]]), np.array([D.decMean.values[a]]))[0], 5.5 * AS):
                f = (U.epoch.values[k] - D.epoch.values[a]) / D.dt.values[a]; x = (U.ra.values[k] - D.raMean.values[a]) * cd[a] * 3.6e6 - 37 - f * D.dE.values[a]; y = (U.dec.values[k] - D.decMean.values[a]) * 3.6e6 - 93 - f * D.dN.values[a]
                inf = f * D.sep.values[a] >= 0.4; t2n[a] |= inf; on = bool(inf and np.hypot(x, y) < 250); t2[a] |= on        # A11c: only where the track has moved 0.4" or more by the UHS epoch
                if on and not (np.hypot(x, y) > uoff[a]):       # keep the on-track source closest to the prediction; its motion to the Roman position uses the field-median UHS frame offset
                    uoff[a] = np.hypot(x, y); uJ[a] = U.jAperMag3.values[k]; uep[a] = U.epoch.values[k]; dtu = D.epoch.values[a] + D.dt.values[a] - U.epoch.values[k]
                    urE[a] = ((D.rra.values[a] - U.ra.values[k]) * cd[a] * 3.6e6 + 37) / dtu; urN[a] = ((D.rdec.values[a] - U.dec.values[k]) * 3.6e6 + 93) / dtu
    D["t1_track"] = t1; D["t2_track"] = t2; D["uhs_near"] = t2n; D["J"] = uJ; D["u_ep"] = uep; D["urE"] = urE; D["urN"] = urN; D["uhs_off_mas"] = uoff; D["gaia_off_mas"] = goff; return D
real = track(real); cN = track(cN); cS = track(cS); tgr = real.gclass.isin([0, 1])
say("THIRD EPOCH ON THE TRACK (targets): real pairs %d: Gaia 2016.0 on track %d, UHS on track %d, either %d; control pairs north+south %d: Gaia %d, UHS %d" %
    (tgr.sum(), (tgr & real.t1_track).sum(), (tgr & real.t2_track).sum(), (tgr & (real.t1_track | real.t2_track)).sum(), cN.gclass.isin([0, 1]).sum() + cS.gclass.isin([0, 1]).sum(),
     (cN.t1_track & cN.gclass.isin([0, 1])).sum() + (cS.t1_track & cS.gclass.isin([0, 1])).sum(), (cN.t2_track & cN.gclass.isin([0, 1])).sum() + (cS.t2_track & cS.gclass.isin([0, 1])).sum()))
gg = real.gclass == 2; say("   Gaia stars with motions among the pairs: %d, UHS on track %d (positive control of the track test)" % (gg.sum(), (gg & real.t2_track).sum()))
# Gaia positive control
G = pd.read_parquet(OUT + "/gaia_all.parquet", columns=["source_id", "pmra", "pmdec", "phot_g_mean_mag"]); g = real[real.gclass == 2].copy(); gi = P.gidx.values[g.idx.values]; g["g_pmra"] = G.pmra.values[gi]; g["g_pmdec"] = G.pmdec.values[gi]
g["ok"] = np.hypot(g.pmE - g.g_pmra, g.pmN - g.g_pmdec) < 0.2 * np.hypot(g.g_pmra, g.g_pmdec)
say("Gaia stars paired: %d; pair motion within 20%% of the Gaia motion: %d" % (len(g), g.ok.sum()))
allg = P[(P.gclass == 2) & P.c1 & ~P.bright]; gmu = np.hypot(G.pmra.values[allg.gidx.values], G.pmdec.values[allg.gidx.values]); gG = G.phot_g_mean_mag.values[allg.gidx.values]
inpo = np.isin(allg.idx.values if "idx" in allg else allg.index.values, po.idx.values); inpair = np.isin(allg.index.values, g.idx.values[g.ok.values])
# a Gaia star below about 93 mas/yr is still within 1.0" of its own Gaia 2016.0 position in 2026.8, so its Roman source is not an orphan (43):
# the bin 67-93 measures that hole, which also applies to targets with a Gaia two-parameter source; the bins above it are the control
for a, c in ((67, 93), (93, 150), (150, 300)):
    s = (gmu >= a) & (gmu < c) & (gG >= 17); say("   Gaia stars G >= 17 with Gaia motion %d-%d mas/yr and a clean PS1 object (in the cones, not only the footprint): %d; first-epoch orphans on a detector %d; recovered as a pair with the right motion %d" % (a, c, s.sum(), (s & inpo).sum(), (s & inpair).sum()))
J = pd.read_parquet(OUT + "/inj_eval.parquet"); f = J.par_clean & (J.nmatch == 0)
el = f & (J.tmag < 21.5) & (J.tsnr >= 20) & (J.nseed1 == 0) & (J.cr == 0) & (J.cp == 0)
for a, c in ((67, 80), (80, 100), (100, 150), (150, 200), (200, 300)):
    s = J.par_clean & (J.mu_in >= a) & (J.mu_in < c); say("   injection %d-%d mas/yr: %d draws on clean parents; unmatched at 1.0\" %d; would pair uniquely %d (%.2f)" % (a, c, s.sum(), (s & f).sum(), (s & el).sum(), (s & el).sum() / max(s.sum(), 1)))
fc = real[tgr & (real.t1_track | real.t2_track)].copy(); i = fc.idx.values
for c in ("gMeanPSFMag", "rMeanPSFMag", "iMeanPSFMag", "zMeanPSFMag", "yMeanPSFMag", "gMeanPSFMagErr", "rMeanPSFMagErr", "iMeanPSFMagErr", "zMeanPSFMagErr", "yMeanPSFMagErr", "nDetections", "G", "raMeanErr", "decMeanErr"): fc[c] = P[c].values[i]
fc["g_id"] = np.where(P.gidx.values[i] >= 0, G.source_id.values[np.maximum(P.gidx.values[i], 0)], 0)
fc.sort_values("mu", ascending=False).to_csv(OUT + "/fast_confirmed.csv", index=False); say("fast-channel pairs with a third epoch on the track: %d (motion %.0f to %.0f mas/yr)" % (len(fc), fc.mu.min() if len(fc) else 0, fc.mu.max() if len(fc) else 0))
real.to_csv(OUT + "/fast_pairs.csv", index=False); cN.to_csv(OUT + "/fast_pairs_control_north.csv", index=False); cS.to_csv(OUT + "/fast_pairs_control_south.csv", index=False)
open(OUT + "/fast.txt", "w").write("\n".join(L) + "\n")
