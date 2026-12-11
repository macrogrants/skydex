"""Amendments AM1-AM3 to the frozen cuts (see CUTS_v2_2026-12-11.txt, section AMENDMENTS), applied identically to real, scrambled and
split comparisons, for the tier-1 and tier-2 positions written by 07_post.py.
  AM1 (T): hot-pixel coincidence veto: median sharpness >= 1.15 and median fwhm <= 0.22 over the passing rows.
  AM2 (T): the reference set must be empty in EVERY filter: reject if >= 2 reference exposures (any filter) have a catalogue row of any
           quality within 0.30 arcsec.
  AM4 (F): clean-row class. The AM3 statistics recomputed from rows without DO_NOT_USE, JUMP_DET, HOT, WARM, LOW_QE, NO_GAIN_VALUE,
           OTHER_BAD_PIXEL bits: C1 = change confirmed in >= 2 filters and no filter changing the other way; C0 = fewer than 2 filters
           have clean rows in both sets (untestable); X = tested in >= 2 filters and not confirmed (artefact of flagged pixels).
  AM3 (F): cross-filter consistency class. Per filter, weighted-mean 0.4-arcsec aperture flux in S and in R from all good rows within
           0.15 arcsec; nsame = filters changing in the candidate's sense by >= 0.10 mag and >= 2 sigma; nopp = filters changing the
           other way by >= 2 sigma; class C if nopp = 0 and nsame >= min(3, number of filters measured in both sets).
usage: 07b_amend.py <field> <tag> [--blind]
outputs in work/transients2/<field>/<tag>/: posA_T.csv, posA_F.csv (all kinds, one line per position and comparison), amend_counts.csv"""
import sys, os, re, json, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t2lib as T
from fields2 import FIELDS
from scipy.spatial import cKDTree
field, tag = sys.argv[1], sys.argv[2]; blind = "--blind" in sys.argv
out = "work/transients2/%s/%s" % (field, tag); run = json.load(open(out + "/run.json")); ra0, dec0 = run["ra0"], run["dec0"]; C = run["cuts"]; cfg = FIELDS[field]
E, FP = T.load_exposures(cfg["progs"], cfg.get("box")); Ex = pd.read_csv(out + "/exposures.csv", index_col=0)
assert (E.exp.values == Ex.exp.values).all() and (E.filt.values == Ex.filt.values).all(); E["half"] = Ex.half.values
BADBITS = (1 << 0) | (1 << 2) | (1 << 11) | (1 << 12) | (1 << 13) | (1 << 19) | (1 << 30)     # DO_NOT_USE, JUMP_DET, HOT, WARM, LOW_QE, NO_GAIN_VALUE, OTHER_BAD_PIXEL
def spec(name):
    m = re.match(r"appear_(\d+)_vs_(\d+)", name)
    if m: return [(int(m[1]), None)], [(int(m[2]), None)]
    m = re.match(r"disappear_(\d+)_vs_(\d+)", name)
    if m: return [(int(m[1]), None)], [(int(m[2]), None)]
    m = re.match(r"scramble(\d)_(\d+)_(\d+)", name)
    if m:
        k, x, y = int(m[1]), int(m[2]), int(m[3]); L = [([(x, 0), (y, 0)], [(x, 1), (y, 1)]), ([(x, 1), (y, 1)], [(x, 0), (y, 0)]), ([(x, 0), (y, 1)], [(x, 1), (y, 0)]), ([(x, 1), (y, 0)], [(x, 0), (y, 1)])]
        return L[k]
    m = re.match(r"split_(\d+)_(\d)v(\d)", name); x = int(m[1]); return [(x, int(m[2]))], [(x, int(m[3]))]
def emask(sp):
    m = np.zeros(E.index.max() + 1, bool)
    for ep, h in sp: m[E.index[((E.epoch == ep) & ((E.half == h) if h is not None else True)).values]] = True
    return m
def groups(t, cols):
    t = t[t.tier.isin([1, 2])]
    if not len(t): return pd.DataFrame()
    g = t.groupby(["kind", "comparison", "grp"]); o = g.agg(xi=("xi", "mean"), eta=("eta", "mean"), tier=("tier", "min"), nfilt=("filt", "nunique"), filters=("filt", lambda s: ",".join(sorted(set(s)))), **cols).reset_index()
    return o
Tp = pd.read_parquet(out + "/post_T.parquet") if os.path.exists(out + "/post_T.parquet") else pd.DataFrame()
Fp = pd.read_parquet(out + "/post_F.parquet") if os.path.exists(out + "/post_F.parquet") else pd.DataFrame()
GT = groups(Tp, dict(sharp=("sharp", "median"), fwhm=("fwhm", "median"), sn_med=("sn_med", "max"), ext=("ext", "mean"), f_on=("f_on", "median"), gaia_star=("gaia_star", "any"), d_gaia=("d_gaia", "min"))) if len(Tp) else pd.DataFrame()
GF = groups(Fp, dict(sig=("sig", lambda s: s.loc[s.abs().idxmax()]), dmag=("dmag", lambda s: s.loc[s.abs().idxmax()]), P=("P", "max"), ext=("ext", "mean"), fwhm=("fwhm", "median"), sn_med=("sn_med", "max"),
                     f4S=("f4S", "median"), f4R=("f4R", "median"), gaia_star=("gaia_star", "any"), d_gaia=("d_gaia", "min"))) if len(Fp) else pd.DataFrame()
for G in (GT, GF):
    if len(G): G["nRany"] = 0; G["nsame"] = 0; G["nopp"] = 0; G["nmeas"] = 0; G["dm_all"] = ""; G["nsame_cl"] = 0; G["nmeas_cl"] = 0; G["nnull_cl"] = 0; G["nopp_cl"] = 0; G["dm_clean"] = ""
masks = {c: tuple(map(emask, spec(c))) for c in set(GT.comparison if len(GT) else []) | set(GF.comparison if len(GF) else [])}
filters = sorted(E.filt.unique())
for filt in filters:
    d = T.load_filter(E, filt, ra0, dec0)
    if not len(d): continue
    good = T.good_mask(d, C).values if hasattr(T.good_mask(d, C), "values") else T.good_mask(d, C)
    xy = np.r_[np.c_[d.xi.values, d.eta.values], np.c_[d.xic.values, d.etac.values]]; ie2 = np.r_[d.ie.values, d.ie.values]; okk = np.isfinite(xy).all(1); tr = cKDTree(xy[okk]); ie2 = ie2[okk]
    g = d[good]; trg = cKDTree(np.c_[g.xi.values, g.eta.values]); gie = g.ie.values; gf = g.aper04_flux.values.astype(float); ge = g.aper04_flux_err.values.astype(float)
    gclean = (g.image_flags.values.astype(np.int64) & BADBITS) == 0
    for G, isT in ((GT, True), (GF, False)):
        if not len(G): continue
        nb = tr.query_ball_point(G[["xi", "eta"]].values, C["r_absent"]); nbg = trg.query_ball_point(G[["xi", "eta"]].values, 0.15)
        for i, (idx, idg, comp) in enumerate(zip(nb, nbg, G.comparison)):
            Sm, Rm = masks[comp]
            if len(idx): G.iat[i, G.columns.get_loc("nRany")] += len(set(ie2[idx][Rm[ie2[idx]]]))
            if not isT and len(idg):
                idg = np.array(idg); s = Sm[gie[idg]]; r = Rm[gie[idg]]; ok = np.isfinite(gf[idg]) & (ge[idg] > 0)
                if (s & ok).sum() >= 1 and (r & ok).sum() >= 1:
                    wS = 1 / ge[idg][s & ok] ** 2; wR = 1 / ge[idg][r & ok] ** 2; fS = (gf[idg][s & ok] * wS).sum() / wS.sum(); fR = (gf[idg][r & ok] * wR).sum() / wR.sum()
                    sg = (fS - fR) / np.sqrt(1 / wS.sum() + 1 / wR.sum() + (0.02 * fS) ** 2 + (0.02 * fR) ** 2); dm = -2.5 * np.log10(fS / fR) if fS > 0 and fR > 0 else np.nan; sgn = np.sign(G.sig.iat[i])
                    G.iat[i, G.columns.get_loc("nmeas")] += 1; G.iat[i, G.columns.get_loc("dm_all")] += "%s:%+.2f " % (filt, dm)
                    if np.sign(sg) == sgn and abs(sg) >= 2 and abs(dm) >= 0.10: G.iat[i, G.columns.get_loc("nsame")] += 1
                    if np.sign(sg) == -sgn and abs(sg) >= 2: G.iat[i, G.columns.get_loc("nopp")] += 1
                    cl = gclean[idg]
                    if (s & ok & cl).sum() >= 1 and (r & ok & cl).sum() >= 1:        # AM4: the same change from rows without bad-pixel bits only
                        wS = 1 / ge[idg][s & ok & cl] ** 2; wR = 1 / ge[idg][r & ok & cl] ** 2; fS = (gf[idg][s & ok & cl] * wS).sum() / wS.sum(); fR = (gf[idg][r & ok & cl] * wR).sum() / wR.sum()
                        sgc = (fS - fR) / np.sqrt(1 / wS.sum() + 1 / wR.sum() + (0.02 * fS) ** 2 + (0.02 * fR) ** 2); dmc = -2.5 * np.log10(fS / fR) if fS > 0 and fR > 0 else np.nan
                        G.iat[i, G.columns.get_loc("nmeas_cl")] += 1; G.iat[i, G.columns.get_loc("dm_clean")] += "%s:%+.2f " % (filt, dmc)
                        if np.sign(sgc) == sgn and abs(sgc) >= 2 and abs(dmc) >= 0.10: G.iat[i, G.columns.get_loc("nsame_cl")] += 1
                        elif np.sign(sgc) == -sgn and abs(sgc) >= 2: G.iat[i, G.columns.get_loc("nopp_cl")] += 1
                        else: G.iat[i, G.columns.get_loc("nnull_cl")] += 1
    del d, g
cnt = []
if len(GT):
    GT["spike"] = GT.sharp >= 1.15; GT["Rdet"] = GT.nRany >= 2; GT["keep"] = ~GT.spike & ~GT.Rdet
    GT["cls"] = np.where(GT.ext <= C["t_ext_max"], "A", "B"); GT["ra"], GT["dec"] = T.tan_deproject(GT.xi, GT.eta, ra0, dec0); GT["mag_on"] = T.abmag(GT.f_on); GT.to_csv(out + "/posA_T.csv", index=False)
    for tr_ in (1, 2):
        for lab, m in (("T tier %d before amendments" % tr_, GT.tier == tr_), ("T tier %d after AM1 (spike)" % tr_, (GT.tier == tr_) & ~GT.spike), ("T tier %d after AM1+AM2" % tr_, (GT.tier == tr_) & GT.keep)):
            cnt.append(dict(step=lab, **{k: int((m & (GT.kind == k)).sum()) for k in ("real", "scramble", "split")}))
if len(GF):
    GF["consistent"] = (GF.nopp == 0) & (GF.nsame >= np.minimum(3, GF.nmeas)) & (GF.nmeas >= 2); GF["ra"], GF["dec"] = T.tan_deproject(GF.xi, GF.eta, ra0, dec0)
    # AM4 class: C1 = change confirmed from clean rows in >= 2 filters and never contradicted; C0 = fewer than 2 filters testable; X = contradicted
    GF["clean_cls"] = np.where((GF.nsame_cl >= 2) & (GF.nopp_cl == 0), "C1", np.where(GF.nmeas_cl <= 1, "C0", "X"))
    GF["mag4_S"] = T.abmag(GF.f4S); GF["mag4_R"] = T.abmag(GF.f4R); GF.to_csv(out + "/posA_F.csv", index=False)
    for tr_ in (1, 2):
        for lab, m in (("F tier %d before amendments" % tr_, GF.tier == tr_), ("F tier %d class C (AM3)" % tr_, (GF.tier == tr_) & GF.consistent), ("F tier %d class C, not a Gaia star" % tr_, (GF.tier == tr_) & GF.consistent & ~GF.gaia_star),
                       ("F tier %d class C, clean-row class C1 (AM4)" % tr_, (GF.tier == tr_) & GF.consistent & (GF.clean_cls == "C1")), ("F tier %d class C, clean-row class C0 (untestable)" % tr_, (GF.tier == tr_) & GF.consistent & (GF.clean_cls == "C0")),
                       ("F tier %d class C, clean-row class X (contradicted)" % tr_, (GF.tier == tr_) & GF.consistent & (GF.clean_cls == "X"))):
            cnt.append(dict(step=lab, **{k: int((m & (GF.kind == k)).sum()) for k in ("real", "scramble", "split")}))
cnt = pd.DataFrame(cnt); cnt.to_csv(out + "/amend_counts.csv", index=False)
nc = pd.read_csv(out + "/counts.csv").groupby("kind").comparison.nunique().to_dict()
print("comparisons per kind (T counts both orderings, F one):", nc); print((cnt.drop(columns=["real"]) if blind else cnt).to_string(index=False))
