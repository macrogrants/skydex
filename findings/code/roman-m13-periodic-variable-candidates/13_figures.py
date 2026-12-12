#!/usr/bin/env python
"""Step 13: summary figures.
  work/m13/results/cmd.png        colour-magnitude diagram (program-1055 coadd photometry) with the periodic stars
  work/m13/results/skymap.png     positions of searched stars, known variables and periodic stars
  work/m13/results/period_amp.png period versus amplitude of the periodic stars, known and not in catalogues
"""
import os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(__file__))
from common import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
RES = os.path.join(WORK, "results")
st = pd.read_parquet(os.path.join(RES, "startable.parquet"))
cat = pd.read_csv(os.path.join(RES, "candidates_final.csv")) if os.path.exists(os.path.join(RES, "candidates_final.csv")) else pd.read_csv(os.path.join(RES, "periodic_catalogue.csv"))
if "status" not in cat: cat["status"] = np.where(cat.known_1arcsec.fillna("") != "", "in a variable catalogue", "not in catalogues queried")
cat["col"] = cat.m_f062 - cat.m_f158
if "vetting_level" in cat: cat = cat[cat.vetting_level >= 1].reset_index(drop=True)      # drop artefacts and duplicates
known = cat.status.str.startswith("in a variable") | cat.status.str.startswith("catalogued") | cat.status.str.startswith("within 3")
bg = st[(st.date == 1) & st.qual & (st.r_arcmin < 8) & (st.pm_member != "nonmember")]
fig, ax = plt.subplots(1, 1, figsize=(6.5, 8))
ax.plot(bg.m_f062 - bg.m_f158, bg.mag, ".", ms=0.6, color="0.65", alpha=0.5, rasterized=True, label="searched stars within 8' (not PM non-members)")
ax.plot(cat.col[known], cat.mag_f146[known], "o", ms=6, mfc="none", mec="#257de0", mew=1.3, label="periodic, catalogued variable or within 3 arcsec of one")
ax.plot(cat.col[~known], cat.mag_f146[~known], "s", ms=6, mfc="none", mec="#e0452f", mew=1.3, label="periodic, not in the catalogues queried")
ax.set_xlim(-2.0, 2.6); ax.set_ylim(25, 14.5); ax.set_xlabel("F062 - F158 (AB mag)"); ax.set_ylabel("F146 (AB mag)"); ax.legend(fontsize=8, loc="lower left"); ax.grid(alpha=0.3)
ax.set_title("M13, Roman program 1055", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(RES, "cmd.png"), dpi=110); plt.close(fig)

fig, axs = plt.subplots(1, 2, figsize=(13, 6))
c = np.cos(np.radians(M13_DEC))
for ax, d in zip(axs, (0, 1)):
    s = st[(st.date == d) & st.qual]
    ax.plot((s.ra - M13_RA) * c * 60, (s.dec - M13_DEC) * 60, ".", ms=0.3, color="0.7", alpha=0.4, rasterized=True)
    ax.plot((cat.ra[known] - M13_RA) * c * 60, (cat.dec[known] - M13_DEC) * 60, "o", ms=5, mfc="none", mec="#257de0", mew=1.1, label="periodic, catalogued")
    ax.plot((cat.ra[~known] - M13_RA) * c * 60, (cat.dec[~known] - M13_DEC) * 60, "s", ms=5, mfc="none", mec="#e0452f", mew=1.1, label="periodic, not in catalogues queried")
    ax.invert_xaxis(); ax.set_aspect("equal"); ax.set_xlabel("RA offset (arcmin)"); ax.set_ylabel("Dec offset (arcmin)")
    ax.set_title(f"date {d}: stars with usable light curves ({len(s)})", fontsize=10)
axs[0].legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(RES, "skymap.png"), dpi=100); plt.close(fig)

fig, ax = plt.subplots(1, 1, figsize=(7, 5))
ax.plot(cat.P_h[known], cat.ptp_mmag[known], "o", ms=6, mfc="none", mec="#257de0", mew=1.3, label="in a variable catalogue")
ax.plot(cat.P_h[~known], cat.ptp_mmag[~known], "s", ms=6, mfc="none", mec="#e0452f", mew=1.3, label="not in the catalogues queried")
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlabel("period (hours)"); ax.set_ylabel("peak-to-peak amplitude in F146 (mmag)"); ax.grid(alpha=0.3, which="both"); ax.legend(fontsize=8)
fig.tight_layout(); fig.savefig(os.path.join(RES, "period_amp.png"), dpi=110); plt.close(fig)
print("figures written")
