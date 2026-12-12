"""Channel A control (ii): blind recovery of catalogued dwarf / LSB galaxies inside the footprint of the detection mosaic.
A known object is 'in footprint' if the 0.88 arcsec block at its position was ever covered. It is 'detected' if a real
S/N >= 5 detection lies within max(10 arcsec, catalogue Re); 'passes' if that detection also passes A4-A7 (and A8 when
the fit table exists).  usage: a07_known_recovery.py <tag> <det_filt>:<det_visit>
output: work/dwarfgal/<tag>/known_recovery.csv, known_recovery_summary.txt"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[v] = "1"
import sys, re, glob, warnings, numpy as np, pandas as pd, importlib
warnings.simplefilter("ignore")
sys.path.insert(0, "code/dwarfgal"); import dwlib; a01 = importlib.import_module("a01_hosts")
from astropy.wcs import WCS; from astropy.io import fits
DWARF_SOURCES = ["FDS dwarf", "FDS LSB", "FDS dwarfs photometry", "Fornax Cluster Catalog", "NGFS", "DES Y3 LSB", "SMUDGes", "ELVES", "MATLAS", "Nearby Galaxy", "Neighboring", "50 Mpc"]
def num(info, key):
    m = re.search(r"(?:^|; )%s=([-+0-9.eE]+)" % re.escape(key), info); return float(m.group(1)) if m else np.nan
if __name__ == "__main__":
    tag = sys.argv[1]; df, dv = sys.argv[2].split(":"); W = dwlib.W + "/" + tag; DM = "%s/mos_%s_%s" % (W, df, dv)
    K = pd.read_csv("work/dwarfgal/known/%s_known.csv" % tag); K = K[K.source.apply(lambda s: any(d in s for d in DWARF_SOURCES))].reset_index(drop=True)
    M = {os.path.basename(f)[:6]: dict(np.load(f, allow_pickle=True)) for f in glob.glob(DM + "/*_mosaic.npz")}; wcs = {p: WCS(fits.Header.fromstring(str(M[p]["wcs"][0]))) for p in M}
    infoot = np.zeros(len(K), bool)
    for p in M:
        x, y = wcs[p].all_world2pix(np.c_[K.ra, K.dec], 0).T; xi, yi = np.round(x).astype(int), np.round(y).astype(int); u = M[p]["u16"]; ok = (xi >= 0) & (yi >= 0) & (xi < u.shape[1]) & (yi < u.shape[0])
        infoot[ok] |= np.isfinite(u[yi[ok], xi[ok]])
    K = K[infoot].reset_index(drop=True)
    # one row per sky object: group catalogue rows within 5 arcsec
    K["grp"] = -1; g = 0
    for i in range(len(K)):
        if K.grp[i] >= 0: continue
        s = a01.sep(K.ra[i], K.dec[i], K.ra.values, K.dec.values) * 3600; K.loc[(s < 5) & (K.grp < 0), "grp"] = g; g += 1
    a05 = importlib.import_module("a05_candidates"); GA = a05.load_gaia(tag); GR = a05.star_radius(GA.G.values); SN = {p: np.load("%s/%s_b16_snr.npy" % (DM, p), mmap_mode="r") for p in M}
    D = pd.read_csv(W + "/cand_b16.csv"); F = pd.read_csv(W + "/fits_b16.csv") if os.path.exists(W + "/fits_b16.csv") else None; rows = []
    for gi, kk in K.groupby("grp"):
        ra, de = kk.ra.mean(), kk.dec.mean(); info = " || ".join(kk["info"].astype(str)); re_cat = np.nanmax([num(i, k) for i in kk["info"].astype(str) for k in ("reff", "Re", "Reff1")] + [np.nan]) if True else np.nan
        rmag = np.nanmin([num(i, k) for i in kk["info"].astype(str) for k in ("rmag", "r'mag")] + [np.nan]); arat = np.nanmax([num(i, k) for i in kk["info"].astype(str) for k in ("arat", "b/a")] + [np.nan])
        mu_r = rmag + 2.5 * np.log10(2 * np.pi * re_cat ** 2 * (arat if np.isfinite(arat) else 1.0)) if np.isfinite(rmag) and np.isfinite(re_cat) and re_cat > 0 else np.nan
        rad = max(10.0, re_cat if np.isfinite(re_cat) and re_cat < 120 else 10.0); s = a01.sep(ra, de, D.ra.values, D.dec.values) * 3600 if len(D) else np.array([]); j = np.where(s < rad)[0]
        rec = dict(names=" = ".join(sorted(set(kk["name"].astype(str)))), sources="; ".join(sorted(set(kk.source))), ra=ra, dec=de, re_cat=re_cat, rmag_cat=rmag, mu_e_r_cat=mu_r, detected=len(j) > 0)
        if len(j):
            q = D.iloc[j].sort_values("snr", ascending=False).iloc[0]; rec.update(det_id=q.id, det_sep=float(s[j].min()), snr=q.snr, A4=bool(q.A4), A5=bool(q.A5), A6=bool(q.A6), A7a=bool(q.A7a), A7b=bool(q.A7b), pass_A4_A7=bool(q.pass_all), in_galaxy=q.in_galaxy)
            if F is not None and (F.id == q.id).any():
                f = F[F.id == q.id].iloc[0]; rec.update(A8=bool(f.A8), re_fit=f.get("re_as", np.nan), mu_e_fit=f.get("mu_e_mean", np.nan), mtot_fit=f.get("mtot", np.nan))
        # why not: state of the map at the catalogue position
        for p in M:
            x, y = wcs[p].all_world2pix([[ra, de]], 0)[0]; xi, yi = int(round(x)), int(round(y)); u = M[p]["u16"]
            if not (0 <= xi < u.shape[1] and 0 <= yi < u.shape[0] and np.isfinite(u[yi, xi])): continue
            r3 = int(max(3, rad / 0.88)); sl = (slice(max(0, yi - r3), yi + r3 + 1), slice(max(0, xi - r3), xi + r3 + 1)); rec["unmasked_frac"] = float(M[p]["g16"][sl].mean())
            sn = SN[p][(slice(None),) + sl].astype("f4"); rec["max_snr_at_pos"] = float(np.nanmax(sn)) if np.isfinite(sn).any() else np.nan
            rec["peak_sb_f158"] = float(dwlib.ab_sb(max(np.nanmax(u[sl] - M[p]["bg"][sl]), 1e-9))); break
        gs = a01.sep(ra, de, GA.ra.values, GA.dec.values) * 3600; rec["near_star"] = bool((gs < GR).any())
        if not rec["detected"]:
            ms = rec.get("max_snr_at_pos", np.nan)
            if not np.isfinite(ms): rec["reason"] = "masked as compact or too few unmasked blocks"
            elif ms >= 5: rec["reason"] = "blend: S/N >= 5 at the position but the peak of that connected region is farther than the match radius (max %.1f)" % ms
            elif rec.get("peak_sb_f158", 99) < 21.5 and rec.get("unmasked_frac", 1) < 0.7: rec["reason"] = "bright compact galaxy, masked by rule A1 (peak %.1f mag/arcsec2)" % rec["peak_sb_f158"]
            else: rec["reason"] = "below S/N 5 (max %.1f)" % ms
        else:
            fails = [k for k in ("A4", "A5", "A6", "A7a", "A7b", "A8") if k in rec and rec[k] is False]; rec["reason"] = "passes" if not fails else "fails " + ",".join(fails)
        rows.append(rec)
    R = pd.DataFrame(rows); R.to_csv(W + "/known_recovery.csv", index=False)
    L = ["known dwarf / LSB / nearby-catalogue objects in the %s footprint (grouped within 5 arcsec): %d" % (tag, len(R))]
    if len(R):
        L.append("detected at S/N >= 5: %d ; of these passing A4-A7: %d" % (int(R.detected.sum()), int(R.get("pass_A4_A7", pd.Series(dtype=bool)).fillna(False).sum())))
        for lo, hi in ((0, 23), (23, 24), (24, 25), (25, 26), (26, 30)):
            m = (R.mu_e_r_cat >= lo) & (R.mu_e_r_cat < hi)
            if m.any(): L.append("  catalogue <mu_e,r> %g-%g: n=%d detected=%d pass A4-A7=%d" % (lo, hi, int(m.sum()), int(R.detected[m].sum()), int(R.get("pass_A4_A7", pd.Series(False, index=R.index)).fillna(False)[m].sum())))
        m = ~np.isfinite(R.mu_e_r_cat); L.append("  no catalogue surface brightness: n=%d detected=%d" % (int(m.sum()), int(R.detected[m].sum())))
    if len(R):
        L.append("reasons: " + "; ".join("%s: %d" % (k, v) for k, v in R.reason.str.replace(r" \(.*", "", regex=True).value_counts().items()))
        pa = R[(R.reason == "passes")]; L.append("known objects passing every rule (A4-A8): %d" % len(pa))
        ok = R[np.isfinite(R.get("re_fit", np.nan)) & np.isfinite(R.re_cat) & (R.re_cat > 1.5) & (R.get("A8", False) == True)] if "re_fit" in R else R.iloc[:0]
        if len(ok): L.append("fitted Re (F158) / catalogue Re (optical) for %d known objects with catalogue Re > 1.5 arcsec passing A8: median %.2f, 16-84%% %.2f-%.2f" % (len(ok), np.median(ok.re_fit / ok.re_cat), *np.percentile(ok.re_fit / ok.re_cat, [16, 84])))
    open(W + "/known_recovery_summary.txt", "w").write("\n".join(L) + "\n"); print("\n".join(L))
