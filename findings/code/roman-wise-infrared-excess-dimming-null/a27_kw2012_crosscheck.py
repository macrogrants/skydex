"""Channel A positive control on a published list: Kennedy & Wyatt 2012 (MNRAS 426, 91; VizieR J/MNRAS/426/91), 271
Kepler-field stars with plausible WISE excesses. Cross-match (2 arcsec, their WISE positions) with (i) the Gaia+AllWISE
matched table of this search, (ii) the main-sample excess list, (iii) the vetting verdicts. Reports the recovery
fraction and, for the recovered stars, the comparison of their flux ratios with ours and the verdict distribution.
Input file is a download: run with python -I. Output: kw2012_crosscheck.csv"""
import sys, io, numpy as np, pandas as pd
OUT = "work/dyson/chanA"
L = [l for l in open(OUT + "/lit/kennedy_wyatt_2012.tsv", encoding="utf-8", errors="replace").read().splitlines() if l and not l.startswith("#")]; hdr = L[0].split("\t"); data = [l.split("\t") for l in L[3:] if len(l.split("\t")) == len(hdr)]
K = pd.DataFrame(data, columns=hdr).apply(lambda c: c.str.strip()); print("columns:", hdr); print("rows:", len(K))
rc, dc = "_RA", "_DE"; K["ra"] = pd.to_numeric(K[rc], errors="coerce"); K["dec"] = pd.to_numeric(K[dc], errors="coerce")
def xm(K, T, tra, tdec, rad=2.0):
    from scipy.spatial import cKDTree
    def xyz(ra, dec): ra, dec = np.radians(ra), np.radians(dec); return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]
    d, i = cKDTree(xyz(T[tra].values, T[tdec].values)).query(xyz(K.ra.values, K.dec.values)); s = np.degrees(2 * np.arcsin(d / 2)) * 3600; return np.where(s <= rad, i, -1), s
M = pd.read_parquet(OUT + "/matched.parquet"); from astropy.coordinates import SkyCoord; import astropy.units as u
i, s = xm(K, M, "w_ra", "w_dec"); K["in_matched"] = i >= 0; K["source_id"] = [str(M.source_id.values[j]) if j >= 0 else "" for j in i]
for c in ("R3", "S3", "R4", "S4", "q3", "q4", "ex3", "ex4", "w3snr", "region", "parallax_over_error"): K["our_" + c] = [M[c].values[j] if j >= 0 else np.nan for j in i]
K["b"] = SkyCoord(K.ra.values * u.deg, K.dec.values * u.deg).galactic.b.deg
E = pd.read_csv(OUT + "/excess_main.csv", dtype={"source_id": str}); V = pd.read_csv(OUT + "/vetting_verdicts.csv", dtype={"id": str}); K["selected_main"] = K.source_id.isin(E.source_id); K = K.merge(V[["id", "verdict", "OFFSET", "CIRRUS", "survivor"]], left_on="source_id", right_on="id", how="left")
F = pd.read_csv(OUT + "/survivors_final.csv", dtype={"id": str}); K = K.merge(F[["id", "status"]].rename(columns={"id": "sid"}), left_on="source_id", right_on="sid", how="left"); K.to_csv(OUT + "/kw2012_crosscheck.csv", index=False)
print("in our Gaia+AllWISE matched table (plx/err>5, footprint): %d of %d" % (K.in_matched.sum(), len(K))); m = K[K.in_matched]
print("  of these |b|>=11: %d; W3 quality ok: %d; selected as excess in the main sample: %d" % ((m.b.abs() >= 11).sum(), (m.our_q3 == True).sum(), m.selected_main.sum()))
print("  not selected, reasons: |b|<11: %d; quality fail (q3 and q4 false): %d; below thresholds with quality: %d" % ((~m.selected_main & (m.b.abs() < 11)).sum(), (~m.selected_main & (m.b.abs() >= 11) & ~(m.our_q3 == True) & ~(m.our_q4 == True)).sum(), (~m.selected_main & (m.b.abs() >= 11) & ((m.our_q3 == True) | (m.our_q4 == True))).sum()))
print(K[K.selected_main].verdict.value_counts().to_string()); print("OFFSET or CIRRUS among selected:", int((K[K.selected_main].OFFSET | K[K.selected_main].CIRRUS).sum()), " survivors:", int(K.survivor.fillna(False).sum())); pd.set_option("display.width", 250)
num = [c for c in hdr if c not in (rc, dc)][:8]; print(K[K.survivor.fillna(False).astype(bool)][num + ["source_id", "our_R3", "our_S3", "our_R4", "our_S4", "status"]].to_string(index=False))
