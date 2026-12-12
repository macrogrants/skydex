"""Channel A, second look at the survivors (POST-HOC: written after the survivor table was seen; recorded as amendment
A12; it changes no pre-registered verdict, it adds notes). Three independent indications that the AllWISE source is not
(only) the Gaia star:
  P1 position: AllWISE position vs the Gaia position at epoch 2010.5 differs by more than 0.5 arcsec and more than
     3 sigma (AllWISE sigra/sigdec, plus 0.05 arcsec floor).
  P2 colour: W1-W2 residual from the stellar locus d12 > 0.2 mag and > 3 sigma (catalogue errors plus 0.014 mag locus
     scatter): AGN-like or dusty-galaxy-like W1-W2.
  P3 Roman point source: a point-like Roman source within 6 arcsec with S_excess/S_F146 <= 100 (a QSO or compact
     galaxy at that ratio could supply the excess; the pre-written rule only tested extended or red neighbours).
Output: survivors_notes.csv"""
import sys, numpy as np, pandas as pd
sys.path.insert(0, "code/dyson"); from a_lib import *
s = pd.read_csv(OUT + "/survivors.csv", dtype={"id": str}); x = pd.read_csv(OUT + "/excess_main.csv", dtype={"source_id": str}); n = pd.read_csv(OUT + "/roman_neighbours_all.csv", dtype={"id": str})
m = s[["id"]].merge(x, left_on="id", right_on="source_id"); rows = []
for r in m.itertuples():
    dE = (r.w_ra - r.ra10) * np.cos(np.radians(r.dec)) * 3600; dN = (r.w_dec - r.dec10) * 3600; sp = float(np.hypot(dE, dN)); es = float(np.hypot(np.hypot(r.sigra, r.sigdec), 0.05)); pa = float(np.degrees(np.arctan2(dE, dN)) % 360)
    e12 = float(np.sqrt(r.w1sigmpro ** 2 + r.w2sigmpro ** 2 + 0.014 ** 2)); g = n[(n.id == r.id) & (n.sep <= 6) & n.classified & ~n.EXTENDED & (n.ratio_W3.fillna(np.inf).clip(upper=n.ratio_W4.fillna(np.inf)) <= 100)].sort_values("sep")
    o = dict(id=r.id, ra=r.ra, dec=r.dec, G=r.phot_g_mean_mag, allwise_gaia_sep=sp, allwise_gaia_pa=pa, sep_sigma=sp / es, P1=bool(sp > 0.5 and sp / es > 3), d12=r.d12, d12_sigma=r.d12 / e12, P2=bool(r.d12 > 0.2 and r.d12 / e12 > 3), P3=bool(len(g) > 0))
    if len(g): o.update(p3_sep=float(g.sep.iloc[0]), p3_pa=float(g.pa.iloc[0]), p3_ab=float(g.ab_pix.iloc[0]), p3_ratio=float(min(g.ratio_W3.fillna(np.inf).iloc[0], g.ratio_W4.fillna(np.inf).iloc[0])))
    o["n_posthoc_flags"] = int(o["P1"]) + int(o["P2"]) + int(o["P3"]); rows.append(o)
R = pd.DataFrame(rows).sort_values("G"); R.to_csv(OUT + "/survivors_notes.csv", index=False); pd.set_option("display.width", 260); print(R.round(2).to_string(index=False)); print("no post-hoc flag:", int((R.n_posthoc_flags == 0).sum()), "of", len(R))
