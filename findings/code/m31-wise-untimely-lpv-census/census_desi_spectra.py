"""Fetch the DESI DR1 spectra of census candidates (SPARCL) and plot them with diagnostic stellar features
(TiO bands, Ca II triplet, Na I) to judge the low-confidence GALAXY/QSO redshift fits.
Output: results/census_desi_spectra.npz-free CSV (results/census_desi_spectra.csv) and fig_census_desi_spectra.png"""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sparcl.client import SparclClient
R = Path(__file__).resolve().parents[1] / "results"
M = pd.read_csv(R / "census_desi_match.csv")
cl = SparclClient()
ids = [int(t) for t in M.desi_targetid]
found = cl.find(outfields=["sparcl_id", "targetid", "data_release", "specprimary"],
                constraints={"targetid": ids, "data_release": ["DESI-DR1"]}, limit=500)
F = pd.DataFrame(found.records); F = F[F.specprimary == True] if "specprimary" in F else F
res = cl.retrieve(uuid_list=list(F.sparcl_id), include=["targetid", "wavelength", "flux", "ivar", "model", "redshift", "spectype"])
recs = {int(r.targetid): r for r in res.records}
rows = []
def smooth(y, n=15): return np.convolve(y, np.ones(n) / n, mode="same")
n = len(M); fig, ax = plt.subplots(n, 1, figsize=(11, 1.55 * n), sharex=True)
for i, m in M.iterrows():
    r = recs.get(int(m.desi_targetid)); a = ax[i]
    if r is None: a.text(0.5, 0.5, "no spectrum", transform=a.transAxes); continue
    w, f, iv = np.array(r.wavelength), np.array(r.flux), np.array(r.ivar)
    good = iv > 0; snr = np.nanmedian(f[good] * np.sqrt(iv[good]))
    # TiO depth: flux ratio in-band (7130-7180) vs pseudo-continuum (7030-7050), and CaT region S/N
    def mean(lo, hi): s = good & (w > lo) & (w < hi); return np.nanmedian(f[s]) if s.any() else np.nan
    tio = mean(7065, 7120) / mean(7020, 7050); red_blue = mean(8100, 8300) / mean(5000, 5200)
    # CN red-system heads at ~7877 and ~9140 A (rest; M31 velocities shift them by < 10 A): flux drops redward in carbon stars
    cn1 = mean(7900, 7960) / mean(7820, 7870); cn2 = mean(9170, 9250) / mean(9060, 9130)
    rows.append(dict(targetid=int(m.desi_targetid), ra=m.ra, dec=m.dec, desi_spectype=m.desi_spectype, desi_v=m.desi_v,
                     median_snr=snr, tio_7054=tio, cn_7877=cn1, cn_9140=cn2, red_blue_ratio=red_blue))
    a.plot(w[good], smooth(np.where(good, f, np.nan))[good], lw=0.5, color="k")
    if r.model is not None: a.plot(w, smooth(np.array(r.model)), lw=0.5, color="#dc2626", alpha=0.7)
    a.set_ylim(np.nanpercentile(smooth(f)[good], 1) - 0.2, np.nanpercentile(smooth(f)[good], 99.5) * 1.2)
    a.text(0.005, 0.72, f"{m.desi_spectype.strip()} v={m.desi_v:.0f} km/s  final={m.final}  W1={m.w1:.2f} P={m.period_d:.0f} d  S/N={snr:.1f}",
           transform=a.transAxes, fontsize=7)
    for x in (7054, 7589, 8498, 8542, 8662, 5890): a.axvline(x, color="#2563eb", lw=0.4, alpha=0.5)
ax[-1].set_xlabel("observed wavelength (A); blue lines: TiO 7054/7589 heads, Ca II triplet, Na D; red: Redrock best-fit model")
fig.tight_layout(); fig.savefig(R / "fig_census_desi_spectra.png", dpi=90)
D = pd.DataFrame(rows); D.to_csv(R / "census_desi_spectra.csv", index=False); print(D.round(3).to_string(index=False))
