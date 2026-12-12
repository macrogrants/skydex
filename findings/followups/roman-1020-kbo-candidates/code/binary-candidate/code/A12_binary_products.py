"""Cut-out figure and tables for the double-source candidate 1020_1024_r156_S5_003 (= SH-R1020-007) with the comparison mover
1020_1024_r156_S5_000 of the same stare.  Reads the outputs of A9/A10/A11; writes skydex/satellite/sh-r1020-007-binary-candidate/."""
import numpy as np, pandas as pd, shutil
from PIL import Image, ImageDraw
W = "work/satellite"; O = "skydex/satellite/sh-r1020-007-binary-candidate"; T = "1020_1024_r156_S5_003"; C = "1020_1024_r156_S5_000"; H = 20; Z = 6          # 41 px = 2.26 arcsec, 6x
def tile(I, vmax, sym=False):
    c = I.shape[0] // 2; s = np.nan_to_num(I[c - H:c + H + 1, c - H:c + H + 1])[::-1]          # north up, east left
    v = (s / vmax * 0.5 + 0.5) if sym else np.sqrt(np.clip(s / vmax, 0, 1)); g = (np.clip(v, 0, 1) * 255).astype(np.uint8); return np.kron(g, np.ones((Z, Z), np.uint8))
canvas = np.zeros((512, 512), np.uint8); lab = []
for row, sid in enumerate((T, C)):
    z = np.load("%s/A10_%s_stack.npz" % (W, sid)); S, M = z["S"], z["M"]; vmax = np.nanmax(M); y0 = 6 + row * 256
    for col, (I, sym, name) in enumerate(((S, False, "stack"), (S - M, True, "minus single-source model"))):
        t = tile(I, vmax if not sym else 0.35 * vmax, sym); x0 = 5 + col * 256; canvas[y0:y0 + t.shape[0], x0:x0 + t.shape[1]] = t; lab.append((x0 + 4, y0 + 3, "%s: %s" % ("SH-R1020-007" if sid == T else "comparison mover", name)))
im = Image.fromarray(canvas); d = ImageDraw.Draw(im)
for x, y, s in lab: d.text((x, y), s, fill=255)
d.line((5 + 10, 6 + 230, 5 + 10 + int(0.5 / 0.055 * Z), 6 + 230), fill=255); d.text((5 + 10, 6 + 216), "0.5 arcsec", fill=255); d.text((5 + 200, 6 + 228), "N up, E left", fill=255)
for q in (60, 40, 25):
    im.save(O + "/sh-r1020-007_stack.webp", "WEBP", quality=q)
    import os
    if os.path.getsize(O + "/sh-r1020-007_stack.webp") < 150000: break
print("wrote", O + "/sh-r1020-007_stack.webp", os.path.getsize(O + "/sh-r1020-007_stack.webp"), "bytes")
e = pd.read_csv("%s/A10_%s_exposures.csv" % (W, T)); e["chi1_per_pix"] = e.chi1 / e.npix; e["chi2_per_pix"] = e.chi2 / e.npix; e["chi_smear_per_pix"] = e.chi_smear / e.npix
e[["exp", "filt", "t_h", "x", "y", "sn", "npix", "chi1_per_pix", "chi2_per_pix", "chi_smear_per_pix", "sep", "pa", "ratio_ns", "smear_len", "smear_pa"]].round(3).to_csv(O + "/two_source_fit_per_exposure.csv", index=False)
e = pd.read_csv("%s/A10_%s_exposures.csv" % (W, C)); e["chi1_per_pix"] = e.chi1 / e.npix; e["chi2_per_pix"] = e.chi2 / e.npix
e[["exp", "filt", "t_h", "x", "y", "sn", "npix", "chi1_per_pix", "chi2_per_pix", "sep", "pa", "ratio_ns"]].round(3).to_csv(O + "/two_source_fit_comparison_mover.csv", index=False)
shutil.copy(W + "/A9_pop_summary.csv", O + "/population_control.csv"); shutil.copy(W + "/A11_catalogue_shape.txt", O + "/catalogue_shape.txt"); shutil.copy(W + "/A10_binary_check.txt", O + "/binary_check.txt")
# added checks of amendment 12 (A15): one table of all fitted exposures with detector position, the star test, the wavelength table
shutil.copy(W + "/A15_per_exposure_all.csv", O + "/two_source_fit_all_exposures.csv"); shutil.copy(W + "/A15_star_split.txt", O + "/added_checks.txt"); shutil.copy(W + "/A15_star_split.csv", O + "/star_test_sources.csv")
shutil.copy(W + "/A15_star_exposures.csv", O + "/star_test_exposures.csv"); shutil.copy(W + "/A15_wavelength.csv", O + "/separation_by_filter.csv"); shutil.copy(W + "/RULES_A_2026-12-11.txt", O + "/rules_companions.txt")
os.makedirs(O + "/code", exist_ok=True)
for s in ("slib.py", "A1_targets.py", "A2_fetch.py", "A3_companions.py", "A8_primary_drift.py", "A9_two_psf.py", "A9b_pop_summary.py", "A10_binary_check.py", "A11_catalogue_shape.py", "A12_binary_products.py", "A13_heldout.py", "A14_known_check.py", "A15a_star_select_fetch.py", "A15_star_split.py"):
    shutil.copy("code/satellite/" + s, O + "/code/" + s)
import glob
fs = [p for p in glob.glob(O + "/**", recursive=True) if os.path.isfile(p)]; tot = sum(os.path.getsize(p) for p in fs); big = [p for p in fs if os.path.getsize(p) > 500000]
print("%d files, %.2f MB; over 500 KB: %s" % (len(fs), tot / 1e6, big))
if len(fs) > 95 or tot > 4e6 or big: raise SystemExit("LIMIT EXCEEDED")
