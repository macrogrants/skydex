"""Channel A step 4c: apply the pre-written contamination rule (cuts_A section 6 with amendment A3) to every excess star.
Inputs: excess_selected.csv (a05), roman/<id>_{neighbours.csv,stamps.npz,contrast.csv} (a07), wise_image_checks.csv (a10).
For each star: unique Roman neighbours (catalogue detections merged within 0.25 arcsec across exposures), aperture
photometry of each on the profile-subtracted stamps (r = 0.2 and 0.4 arcsec, sky annulus 0.8-1.2 arcsec, units calibrated
against the catalogue), concentration C = F04/F02, EXTENDED if C > field median + 3 robust sigma and S/N(0.4) >= 10.
Flux-ratio test: S_excess / S_nir <= 3000 for EXTENDED (or RED) neighbours; point-like neighbours outside 3 arcsec by the
Rayleigh-Jeans extrapolation >= 30% of the excess. Verdict per star and a table of all neighbours.
usage: a11_vet.py [excess_selected.csv]"""
import sys, os, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import *
RO = OUT + "/roman"; PXS = 0.11
S = pd.read_csv(sys.argv[1] if len(sys.argv) > 1 else OUT + "/excess_selected.csv", dtype={"source_id": str}); S["id"] = S.source_id
def resid(d, xy):
    yy, xx = np.mgrid[:d.shape[0], :d.shape[1]]; r = np.hypot(xx - xy[0], yy - xy[1]); out = np.full(d.shape, np.nan); k = np.round(r / 1.0).astype(int)   # 1-pixel annuli
    for i in np.unique(k):
        m = k == i; v = d[m]; v = v[np.isfinite(v)]
        if len(v) > 5: out[m] = d[m] - np.median(v)
    return out
def phot(img, x, y):
    if not (np.isfinite(x) and np.isfinite(y)): return np.nan, np.nan, np.nan
    yy, xx = np.mgrid[max(int(y) - 14, 0):int(y) + 15, max(int(x) - 14, 0):int(x) + 15]
    if yy.size == 0 or xx.max() >= img.shape[1] or yy.max() >= img.shape[0]: return np.nan, np.nan, np.nan
    s = img[yy, xx]; r = np.hypot(xx - x, yy - y) * PXS; ann = s[(r > 0.8) & (r < 1.2)]; ann = ann[np.isfinite(ann)]
    if len(ann) < 20: return np.nan, np.nan, np.nan
    sky = np.median(ann); sg = 1.4826 * np.median(np.abs(ann - sky)); f2 = np.nansum((s - sky)[r < 0.2]); f4 = np.nansum((s - sky)[r < 0.4]); n4 = (r < 0.4).sum()
    return f2, f4, sg * np.sqrt(n4)
allnb = []; verd = []
for c in S.itertuples():
    cid = c.id; fn = RO + "/%s_neighbours.csv" % cid
    Sx3 = max(c.F3 - c.F3p, 0) if np.isfinite(c.F3) else 0.0; Sx4 = max(c.F4 - c.F4p, 0) if np.isfinite(c.F4) else 0.0   # Jy
    v = dict(id=cid, ra=c.ra, dec=c.dec, cls=c.cls, Sx3_mJy=Sx3 * 1e3, Sx4_mJy=Sx4 * 1e3)
    if not os.path.exists(fn) or not os.path.exists(RO + "/%s_stamps.npz" % cid):
        v["verdict"] = "UNDETERMINED"; v["why"] = "no Roman catalogue/stamp (%s)" % (open(RO + "/%s_done" % cid).read() if os.path.exists(RO + "/%s_done" % cid) else "not run"); verd.append(v); continue
    N = pd.read_csv(fn); con = pd.read_csv(RO + "/%s_contrast.csv" % cid); z = np.load(RO + "/%s_stamps.npz" % cid); v["n_exposures_cat"] = N.exp.nunique(); v["filters"] = ",".join(sorted(N.filt.unique()))
    # r_blind: outer radius of the contiguous run of bad annuli (more than 20 percent flagged) starting at the centre, per
    # stamp; the best stamp is used. Coverage: area-weighted fraction of good pixels between r_blind and the beam radius.
    best = None
    for ex, cc in con.groupby("exp"):
        cc = cc.sort_values("r_in"); bad = (cc.frac_bad > 0.2).values; k = 0
        while k < len(bad) and bad[k]: k += 1
        rbx = max(0.5, float(cc.r_out.values[k - 1]) if k > 0 else 0.5); ar = (cc.r_out ** 2 - cc.r_in ** 2).values; good = 1 - cc.frac_bad.values
        cov = {R: float((ar * good)[(cc.r_in.values >= rbx) & (cc.r_out.values <= R)].sum() / max(ar[(cc.r_in.values >= rbx) & (cc.r_out.values <= R)].sum(), 1e-9)) for R in (6, 12)}
        if best is None or (cov[6], -rbx) > (best[1][6], -best[0]): best = (rbx, cov, ex)
    rb = best[0]; v["r_blind"] = rb; v["cover6"] = best[1][6]; v["cover12"] = best[1][12]; cb = con[con.exp == best[2]]
    for rr in (1, 2, 3, 6, 12):
        q = cb[(cb.r_in <= rr) & (cb.r_out > rr)]; v["lim5_ab_%d" % rr] = float(q.lim5_ab.max()) if len(q) else np.nan
    need = 12 if (c.ex4 and not c.ex3) else 6
    if rb >= 3.0 or best[1][need] < 0.75:
        v["verdict"] = "UNDETERMINED"; v["why"] = "Roman pixels unusable in the beam (r_blind %.2f, good-pixel coverage within %d arcsec %.2f)" % (rb, need, best[1][need]); verd.append(v); continue
    # unique neighbours across exposures: offsets (east, north) in arcsec from the star
    N = N[np.isfinite(N.sep) & np.isfinite(N.pa)].copy(); N["dE"] = N.sep * np.sin(np.radians(N.pa)); N["dN"] = N.sep * np.cos(np.radians(N.pa)); N = N[N.sep > rb].copy(); N["grp"] = -1; g = 0
    for i in N.index:
        if N.at[i, "grp"] >= 0: continue
        m = (np.hypot(N.dE - N.at[i, "dE"], N.dN - N.at[i, "dN"]) < 0.25) & (N.grp < 0); N.loc[m, "grp"] = g; g += 1
    # colours (multi-filter fields only): bluest minus reddest filter per unique source; RED = redder than the 97.5th
    # percentile of field sources (12.5-60 arcsec) within 1.5 mag of the neighbour (>= 20 of them, else all)
    fl = sorted(N.filt.unique()); red = {}
    if len(fl) >= 2:
        P = N.pivot_table(index="grp", columns="filt", values="ab", aggfunc="median"); col = P[fl[0]] - P[fl[-1]]; mag = P[fl[-1]]; sp = N.groupby("grp").sep.median().reindex(col.index)
        ref = col[(sp > 12.5) & col.notna()]
        for gi in col.index[(sp <= 12.5) & col.notna()]:
            r0 = ref[(mag.reindex(ref.index) - mag[gi]).abs() < 1.5]; r0 = r0 if len(r0) >= 20 else ref
            if len(r0) >= 10: red[gi] = (float(col[gi]), float(np.percentile(r0, 97.5)), bool(col[gi] > np.percentile(r0, 97.5)))
    N = N[N.sep <= 12.5].copy()
    tags = sorted({k[:-5] for k in z.files if k.endswith("_data")}); R = {t: resid(z[t + "_data"].astype(float), z[t + "_xy"]) for t in tags}; flag = False; why = []
    for gid, G in N.groupby("grp"):
        dE, dN = G.dE.median(), G.dN.median(); sep = float(np.hypot(dE, dN)); row = dict(id=cid, sep=sep, pa=float(np.degrees(np.arctan2(dE, dN)) % 360), n_det=len(G), n_exp=G.exp.nunique(), ab_cat=float(G.ab.median()), filt=",".join(sorted(G.filt.unique())))
        Cs = []; f4s = []; sn = []
        for t in tags:
            cal = float(con[con.exp == t[:25]].cal_njy_per_dn.iloc[0]) if (con.exp == t[:25]).any() else 51.6
            no, ea, xy = z[t + "_north"], z[t + "_east"], z[t + "_xy"]; x = xy[0] + dN * no[0] + dE * ea[0]; y = xy[1] + dN * no[1] + dE * ea[1]; f2, f4, e4 = phot(R[t], x, y)
            if np.isfinite(f4) and f2 > 0: Cs.append(f4 / f2); f4s.append(f4 * cal / 0.825); sn.append(f4 / e4)
        if gid in red: row["colour"] = red[gid][0]; row["colour_p975"] = red[gid][1]; row["RED"] = red[gid][2]; row["colour_filters"] = fl[0] + "-" + fl[-1]
        row["C"] = float(np.median(Cs)) if Cs else np.nan; row["S_nir_nJy"] = float(np.median(f4s)) if f4s else float(G.kron_flux.median()); row["snr04"] = float(np.median(sn)) if sn else np.nan
        row["ab_pix"] = 31.4 - 2.5 * np.log10(row["S_nir_nJy"]) if row["S_nir_nJy"] > 0 else np.nan
        row["ratio_W3"] = Sx3 * 1e9 / row["S_nir_nJy"] if (row["S_nir_nJy"] > 0 and sep <= 6) else np.nan; row["ratio_W4"] = Sx4 * 1e9 / row["S_nir_nJy"] if row["S_nir_nJy"] > 0 else np.nan
        row["rj_frac_W3"] = row["S_nir_nJy"] * 1e-9 * (1.5 / 11.6) ** 2 / Sx3 if (Sx3 > 0 and sep <= 6) else np.nan; row["rj_frac_W4"] = row["S_nir_nJy"] * 1e-9 * (1.5 / 22.1) ** 2 / Sx4 if Sx4 > 0 else np.nan
        allnb.append(row)
    verd.append(v)
NB = pd.DataFrame(allnb); V = pd.DataFrame(verd)
if len(NB):
    # stellar locus of the concentration (amendment A11): mode of C among field sources (sep > 6 arcsec, S/N >= 50),
    # scatter from the sources below the mode (the side not contaminated by galaxies)
    fs = NB[(NB.sep > 6) & (NB.snr04 >= 50) & np.isfinite(NB.C) & (NB.C > 0.8) & (NB.C < 4)]
    if len(fs) > 50:
        h, e = np.histogram(fs.C, bins=np.arange(0.8, 4.0001, 0.05)); hs = np.convolve(h, [1, 2, 1], mode="same"); cm = float(e[np.argmax(hs)] + 0.025); lo = fs.C[fs.C < cm]; cs = float(1.4826 * np.median(cm - lo)) if len(lo) > 10 else 0.1
    else: cm, cs = 1.42, 0.1
    print("concentration of field sources (sep>6\", S/N>=50): n=%d, stellar mode %.3f, robust sigma (lower side) %.3f -> EXTENDED if C > %.3f; fraction of S/N>=50 field sources above it: %.2f" % (len(fs), cm, cs, cm + 3 * cs, (fs.C > cm + 3 * cs).mean() if len(fs) else np.nan))
    open(OUT + "/concentration_locus.txt", "w").write("mode %.4f sigma %.4f threshold %.4f n %d\n" % (cm, cs, cm + 3 * cs, len(fs)))
    NB["EXTENDED"] = (NB.C > cm + 3 * cs) & (NB.snr04 >= 10); NB["classified"] = NB.snr04 >= 10
    use3 = (S.set_index("id").ex3.reindex(NB.id).values).astype(bool); use4 = (S.set_index("id").ex4.reindex(NB.id).values).astype(bool)
    if "RED" not in NB: NB["RED"] = False
    NB["RED"] = NB.RED.fillna(False).astype(bool)
    NB["contam_ext"] = (NB.EXTENDED | NB.RED) & ((use3 & (NB.ratio_W3 <= 3000)) | (use4 & (NB.ratio_W4 <= 3000)))
    NB["contam_unclassified"] = ~NB.classified & ((use3 & (NB.ratio_W3 <= 3000)) | (use4 & (NB.ratio_W4 <= 3000)))
    NB["contam_rj"] = ~NB.EXTENDED & ~NB.RED & (NB.sep > 3) & ((use3 & (NB.rj_frac_W3 >= 0.3)) | (use4 & (NB.rj_frac_W4 >= 0.3)))
    NB["grade"] = np.where(np.fmin(NB.ratio_W3.fillna(np.inf), NB.ratio_W4.fillna(np.inf)) <= 30, "ordinary-galaxy ratio (<=30)", np.where(np.fmin(NB.ratio_W3.fillna(np.inf), NB.ratio_W4.fillna(np.inf)) <= 3000, "needs a dust-obscured galaxy (30-3000)", "too faint even for a DOG (>3000)"))
    NB.to_csv(OUT + "/roman_neighbours_all.csv", index=False)
    a = NB.groupby("id").agg(n_nb=("sep", "size"), n_ext=("contam_ext", "sum"), n_uncl=("contam_unclassified", "sum"), n_rj=("contam_rj", "sum"), min_ratio=("ratio_W4", "min")).reset_index(); V = V.merge(a, on="id", how="left")
else:
    for k in ("n_nb", "n_ext", "n_uncl", "n_rj"): V[k] = np.nan
W = pd.read_csv(OUT + "/wise_image_checks.csv", dtype={"id": str}) if os.path.exists(OUT + "/wise_image_checks.csv") else pd.DataFrame(columns=["id"])
V = V.merge(W[[c for c in ("id", "status", "w3_off_w1", "w4_off_w1", "w3_cirrus", "w4_cirrus", "w3_peak_snr", "w4_peak_snr", "OFFSET", "CIRRUS") if c in W.columns]], on="id", how="left")
def verdict(r):
    if isinstance(r.get("verdict_pre"), str): return r["verdict_pre"]
    if (r.n_ext or 0) > 0 or (r.n_rj or 0) > 0: return "CONTAMINATION-PLAUSIBLE"
    if (r.n_uncl or 0) > 0: return "CONTAMINATION-PLAUSIBLE (unclassified faint neighbour)"
    return "ROMAN-CLEAN"
# WISE image flags are applied only in the band(s) in which the star has its excess (amendment A8)
e3 = S.set_index("id").ex3.reindex(V.id).values.astype(bool); e4 = S.set_index("id").ex4.reindex(V.id).values.astype(bool)
for k in ("w3_off_w1", "w4_off_w1", "w3_cirrus", "w4_cirrus"):
    if k not in V: V[k] = np.nan
V["OFFSET"] = (e3 & (V.w3_off_w1 > 2.0)) | (e4 & (V.w4_off_w1 > 4.0)); V["CIRRUS"] = (e3 & (V.w3_cirrus > 0.3)) | (e4 & (V.w4_cirrus > 0.3))
V["wise_img_checked"] = (e3 & V.w3_off_w1.notna() | ~e3) & (e4 & V.w4_off_w1.notna() | ~e4)
V["verdict_pre"] = V["verdict"] if "verdict" in V else np.nan
V["verdict"] = V.apply(verdict, axis=1); V["survivor"] = (V.verdict == "ROMAN-CLEAN") & ~V.OFFSET & ~V.CIRRUS & V.wise_img_checked
V.to_csv(OUT + "/vetting_verdicts.csv", index=False); pd.set_option("display.width", 300); print(V.round(2).to_string(index=False)); print(V.verdict.value_counts()); print("survivors:", int(V.survivor.sum()))
