"""Population control (amendment 9, C2): per target of A9_two_psf_pop.csv, the fraction of exposures whose two-source gain exceeds every
fake, and the scatter of the fitted separation and position angle (mod 180). 'Repeatable double' = fraction >= 0.7 and PA scatter < 20 deg
and separation scatter < 0.04 arcsec.  -> work/satellite/A9_pop_summary.csv"""
import numpy as np, pandas as pd
d = pd.read_csv("work/satellite/A9_two_psf_pop.csv"); d["pa180"] = d.pa % 180
def circ(p):
    a = np.radians(2 * p.values); c, s = np.cos(a).mean(), np.sin(a).mean(); return (np.degrees(np.arctan2(s, c)) / 2) % 180, np.degrees(np.sqrt(-2 * np.log(max(np.hypot(c, s), 1e-9)))) / 2
rows = []
for sid, g in d.groupby("sid"):
    m, sd = circ(g.pa180); rows.append(dict(sid=sid, n=len(g), sn=g.sn.median(), frac_gain=(g.dchi > g.fake_dchi_max).mean(), sep=g.sep.median(), sep_sd=g.sep.std(), fr=g.fr.median(), chi1=g.chi1_n.median(), chi2=g.chi2_n.median(), fchi=g.fake_chi1_n.median(), pa_mean=m, pa_sd=sd))
g = pd.DataFrame(rows); g = g[g.n >= 4]; g["repeatable"] = (g.frac_gain >= 0.7) & (g.pa_sd < 20) & (g.sep_sd < 0.04); g.to_csv("work/satellite/A9_pop_summary.csv", index=False)
print(len(g), "targets with >= 4 exposures of S/N >= 8; repeatable doubles:", int(g.repeatable.sum())); print(g[g.repeatable].round(3).to_string(index=False))
