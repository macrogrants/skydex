"""Field C step 13: final table. Joins the two-epoch selection with the third-epoch tests (T1 Gaia 2016.0 position, T2 UHS J),
the band test and the known-object checks where present, applies the listing rule of A11 (and the later removal rules given
on the command line), and assigns the classes fixed in A11.
usage: 50_kepler_final.py [mu_pub=20] [require_two_exposures=1] [keep_white_dwarf_candidates_below_mu_pub=0]
out: work/pm/kepler1087/products/kepler_candidates.csv, kepler_two_epoch_only.csv, kepler_rejected.csv, ms_relation.csv, final.txt"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
OUT = W + "/" + os.environ.get("PM_FIELD", "kepler1087"); PR = OUT + "/products"; os.makedirs(PR, exist_ok=True)
MU_PUB = float(sys.argv[1]) if len(sys.argv) > 1 else 20.0; TWO = (sys.argv[2] != "0") if len(sys.argv) > 2 else True
L = []; say = lambda s: (L.append(s), print(s, flush=True))
O = pd.read_parquet(OUT + "/sel_all.parquet")
if os.path.exists(OUT + "/uhs_match.parquet"): O = O.merge(pd.read_parquet(OUT + "/uhs_match.parquet").drop(columns=["objID"]), on="idx", how="left")
else:
    for c in ("J", "eJ", "urE", "urN", "ur_sig", "u_ep", "t2_ratio"): O[c] = np.nan
    O["t2_avail"] = False; O["t2"] = False
O["t2_avail"] = O.t2_avail.fillna(False).astype(bool); O["t2"] = O.t2.fillna(False).astype(bool)
# ---------- fast channel (48): pairs with a third epoch on the track join the table as extra rows ----------
O["channel"] = "slow"
if os.path.exists(OUT + "/fast_confirmed.csv") and len(pd.read_csv(OUT + "/fast_confirmed.csv")):
    F = pd.read_csv(OUT + "/fast_confirmed.csv"); F["channel"] = "fast"; F["tR"] = F.epoch + F.dt; F["n_good"] = F.n_exp; F["e"] = 1000 * np.hypot(F.raMeanErr, F.decMeanErr) / np.sqrt(2)
    # formal error: PS1 mean-position error and 20 mas for the tie and the Roman position, over the baseline (the third epoch on the track is the real test)
    F["sE"] = np.hypot(1000 * F.raMeanErr, 20.0) / F.dt; F["sN"] = np.hypot(1000 * F.decMeanErr, 20.0) / F.dt; F["S"] = F.mu / (np.hypot(F.sE, F.sN) / np.sqrt(2))
    F["third"] = np.where(F.t1_track & F.t2_track, "T1+T2 track", np.where(F.t1_track, "T1 track", "T2 track")); F = F.drop(columns=["t1_track", "t2_track", "uhs_near", "dmag", "sep", "n_exp", "tieE", "tieN", "raMeanErr", "decMeanErr"])
    bl = [c for c in O.columns if O[c].dtype == bool]; O = pd.concat([O, F], ignore_index=True)
    for c in bl: O[c] = O[c].fillna(False).astype(bool)
fast = (O.channel == "fast").values
# ---------- main-sequence reference from Gaia stars of the field with good parallaxes (no dereddening) ----------
def col(a, b, lim=0.2):
    ok = (O[a + "MeanPSFMag"] > 0) & (O[b + "MeanPSFMag"] > 0) & (O[a + "MeanPSFMagErr"] < lim) & (O[b + "MeanPSFMagErr"] < lim) & (O[a + "MeanPSFMagErr"] > 0) & (O[b + "MeanPSFMagErr"] > 0)
    return np.where(ok, O[a + "MeanPSFMag"] - O[b + "MeanPSFMag"], np.nan)
O["g_i"] = col("g", "i"); O["r_i"] = col("r", "i"); O["i_z"] = col("i", "z"); O["z_y"] = col("z", "y"); O["i_F146"] = np.where(O.iMeanPSFMag > 0, O.iMeanPSFMag - O.mag, np.nan); O["y_F146"] = np.where(O.yMeanPSFMag > 0, O.yMeanPSFMag - O.mag, np.nan)
ref = O.clean & (O.gclass == 2) & (O.g_plx / O.g_eplx > 10) & (O.g_ruwe < 1.4); REL = {}; rows = []
for cname, band in (("i_z", "i"), ("r_i", "i"), ("z_y", "z")):
    c = O[cname].values; M = O[band + "MeanPSFMag"].values + 5 * np.log10(np.where(ref, O.g_plx.values, np.nan)) - 10; xs, ys = [], []
    for lo in np.arange(-0.4, 3.0, 0.1):
        s = ref & (c >= lo) & (c < lo + 0.1) & np.isfinite(M)
        if s.sum() >= 30: xs.append(lo + 0.05); ys.append(np.median(M[s])); rows.append((cname, band, lo + 0.05, int(s.sum()), ys[-1]))
    REL[cname] = (band, np.array(xs), np.array(ys))
pd.DataFrame(rows, columns=["colour", "band", "colour_mid", "n", "M_median"]).to_csv(PR + "/ms_relation.csv", index=False)
def mabs(cname, c):
    band, xs, ys = REL[cname]; m = np.interp(c, xs, ys); lo = c < xs[0]; hi = c > xs[-1]
    m = np.where(lo, ys[0] + (c - xs[0]) * (ys[1] - ys[0]) / (xs[1] - xs[0]), m); m = np.where(hi, ys[-1] + (c - xs[-1]) * (ys[-1] - ys[-2]) / (xs[-1] - xs[-2]), m); return m
MS = np.full(len(O), np.nan); app = np.full(len(O), np.nan); used = np.full(len(O), "", object)
for cname in ("z_y", "r_i", "i_z"):       # later entries take priority: i-z, then r-i, then z-y
    c = O[cname].values; ok = np.isfinite(c); band = REL[cname][0]; MS[ok] = mabs(cname, c[ok]); app[ok] = O[band + "MeanPSFMag"].values[ok]; used[ok] = cname
O["ms_colour"] = used; O["M_ms"] = MS; O["d_ms"] = 10 ** (0.2 * (app - MS) + 1); e_mu = np.hypot(O.sE, O.sN) / np.sqrt(2); O["e_mu"] = e_mu
O["v_ms"] = 4.74 * O.mu / 1000. * O.d_ms; O["v_ms_low"] = 4.74 * np.maximum(O.mu - 3 * e_mu, 0) / 1000. * O.d_ms
lg = 5 * np.log10(O.mu / 1000.) + 5; O["H_r"] = np.where(O.rMeanPSFMag > 0, O.rMeanPSFMag + lg, np.nan); O["H_i"] = np.where(O.iMeanPSFMag > 0, O.iMeanPSFMag + lg, np.nan); O["H_g"] = np.where(O.gMeanPSFMag > 0, O.gMeanPSFMag + lg, np.nan)
O["kilic_wd"] = np.where(np.isfinite(O.g_i), (O.H_g > 15.136 + 2.727 * O.g_i).astype(float), np.nan)
ucd = (O.z_y >= 0.7) | (O.i_z >= 1.2) | ((O.iMeanPSFMag <= 0) & (O.z_y >= 0.7))
cls = np.where(O.v_ms_low >= 1200, "white dwarf candidate", np.where(O.v_ms_low >= 600, "white dwarf or extreme subdwarf candidate", np.where(O.v_ms >= 200, "halo subdwarf candidate", np.where(np.isfinite(O.v_ms), "disc dwarf", "unclassified (no colour)"))))
O["class"] = np.where(ucd, "ultracool dwarf candidate", cls); O["wd_rule"] = (O.v_ms_low >= 600) & ~ucd; O["wd_note"] = np.where(O.wd_rule, np.where(O.kilic_wd == 1, "also below the Kilic et al. line", np.where(O.kilic_wd == 0, "above the Kilic et al. line", "no g: line not testable")), "")
# ---------- listing ----------
tgt = O.gclass.isin([0, 1]); sv = O.sel & tgt
B = None
if os.path.exists(OUT + "/band_survivors_band.csv"): B = pd.read_csv(OUT + "/band_survivors_band.csv")[["idx", "nband", "band_fail", "detail"]]; O = O.merge(B, on="idx", how="left")
else: O["nband"] = np.nan; O["band_fail"] = False; O["detail"] = ""
O["band_fail"] = O.band_fail.fillna(False).astype(bool)
# latent-image test (58, rule A11f): objects whose every tested Roman detection follows a bright source at the same detector pixel
if os.path.exists(OUT + "/latent_objects.csv"): O["latent_fail"] = O.idx.isin(pd.read_csv(OUT + "/latent_objects.csv").query("latent_fail").idx)
else: O["latent_fail"] = False
t1a = (O.gclass == 1); O["third"] = np.where(fast, O["third"] if "third" in O else "", np.where(t1a & O.t2_avail, "T1+T2", np.where(t1a, "T1", np.where(O.t2_avail, "T2", "none"))))
passed = np.where(t1a, O.t1, True) & np.where(O.t2_avail, O.t2, True) & (t1a | O.t2_avail); failed = (t1a & ~O.t1) | (O.t2_avail & ~O.t2)
O["status"] = np.where(~sv, "", np.where(failed, "rejected: third epoch", np.where(O.band_fail, "rejected: band test", np.where(passed, "confirmed", "two-epoch only"))))
if TWO: O.loc[sv & (O.n_good < 2) & (O.status == "confirmed"), "status"] = "single Roman exposure"
O.loc[fast, "status"] = np.where(O.n_good.values[fast] >= 2, "confirmed", "single Roman exposure") if TWO else "confirmed"
O.loc[(O.status == "confirmed") & O.latent_fail, "status"] = "rejected: latent image"
say("two-epoch survivors %d: confirmed %d, rejected by a third epoch %d, rejected by the band test %d, two-epoch only %d, single Roman exposure (not listed) %d" %
    tuple([sv.sum()] + [(O.status == s).sum() for s in ("confirmed", "rejected: third epoch", "rejected: band test", "two-epoch only", "single Roman exposure")]))
say("   rejected by the latent-image test: %d" % (O.status == "rejected: latent image").sum())
say("   third epoch used for the confirmed: %s" % O[O.status == "confirmed"].third.value_counts().to_dict())
say("   fast channel (pairs 1.0 to 4.5 arcsec apart with a third epoch on the track): %d rows, confirmed with 2 or more Roman exposures %d, single exposure %d" % (fast.sum(), (fast & (O.status == "confirmed")).sum(), (fast & (O.status == "single Roman exposure")).sum()))
for a, b in ((20, 25), (25, 30), (30, 40), (40, 50), (50, 70), (70, 100), (100, 150), (150, 320)):
    if a >= 70: say("   %d-%d mas/yr (fast channel): confirmed %d" % (a, b, (fast & (O.status == "confirmed") & (O.mu >= a) & (O.mu < b)).sum())); continue
    m = sv & (O.mu >= a) & (O.mu < b); say("   %d-%d mas/yr: survivors %d, confirmed %d, rejected %d, two-epoch only %d; pass rate where a test exists %.2f" %
                                           (a, b, m.sum(), (m & (O.status == "confirmed")).sum(), (m & O.status.str.startswith("rejected")).sum(), (m & (O.status == "two-epoch only")).sum(),
                                            (m & (O.status == "confirmed")).sum() / max((m & O.status.isin(["confirmed", "rejected: third epoch"])).sum(), 1)))
WDALL = (sys.argv[3] != "0") if len(sys.argv) > 3 else False        # removal rule of A11c: below mu_pub only white-dwarf candidates stay
C = O[(O.status == "confirmed") & ((O.mu >= MU_PUB) | (WDALL & O.wd_rule))].copy()
say("confirmed at >= 20 mas/yr, all classes: %d; classes: %s" % ((O.status == "confirmed").sum(), O[O.status == "confirmed"]["class"].value_counts().to_dict()))
O[O.status == "confirmed"].assign(name="")[["idx", "rra", "rdec", "pmE", "pmN", "sE", "sN", "mag", "iMeanPSFMag", "third", "class", "channel"]].round({"rra": 7, "rdec": 7, "pmE": 2, "pmN": 2, "sE": 2, "sN": 2, "mag": 2, "iMeanPSFMag": 2}).to_csv(PR + "/kepler_confirmed_all.csv", index=False)
say("LIST at >= %.0f mas/yr: %d; classes: %s" % (MU_PUB, len(C), C["class"].value_counts().to_dict())); say("   white dwarf candidates and the Kilic line: %s" % C[C.wd_rule].wd_note.value_counts().to_dict())
from astropy.coordinates import SkyCoord; import astropy.units as u
def names(D):
    c = SkyCoord(D.rra.values * u.deg, D.rdec.values * u.deg); return ["Roman J" + a.ra.to_string(unit=u.hourangle, sep="", precision=2, pad=True) + a.dec.to_string(sep="", precision=1, alwayssign=True, pad=True) for a in c]
keep = ["name", "idx", "objID", "rra", "rdec", "tR", "raMean", "decMean", "epoch", "pmE", "pmN", "mu", "sE", "sN", "S", "n_good", "ndate", "mag", "snr", "gMeanPSFMag", "rMeanPSFMag", "iMeanPSFMag", "zMeanPSFMag", "yMeanPSFMag",
        "nDetections", "e", "gclass", "g_id", "G", "grE", "grN", "gr_sig", "t1_ratio", "J", "eJ", "u_ep", "urE", "urN", "ur_sig", "t2_ratio", "third", "nband", "status", "H_r", "H_i", "g_i", "r_i", "i_z", "z_y", "i_F146", "y_F146",
        "ms_colour", "d_ms", "v_ms", "v_ms_low", "kilic_wd", "class", "wd_note", "H_g", "ie", "det", "channel"]
for D, fn in ((C, "kepler_candidates.csv"), (O[sv & (O.status == "two-epoch only")].copy(), "kepler_two_epoch_only.csv"), (O[sv & O.status.str.startswith("rejected")].copy(), "kepler_rejected.csv"), (O[sv & (O.status == "single Roman exposure")].copy(), "kepler_single_exposure.csv")):
    if len(D): D["name"] = names(D)
    else: D["name"] = []
    D = D.sort_values("mu", ascending=False)[keep]; fl = [c for c in D.columns if D[c].dtype.kind == "f"]
    D = D.round({c: (7 if c in ("rra", "rdec", "raMean", "decMean") else 4 if c in ("tR", "epoch", "u_ep") else 3) for c in fl}); D.to_csv(PR + "/" + fn, index=False)
open(PR + "/final.txt", "w").write("\n".join(L) + "\n")
