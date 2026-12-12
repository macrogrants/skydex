#!/usr/bin/env python
"""Channel B step 8 (LMC): context for every flagged real dip (A1b, A2 or A3 among D0-D9 survivors):
  * colours from program 1006 (work/lmcvar/colors.parquet, another agent's product, read-only; date-B stars only),
    and the median colour of stars of the same F146 magnitude on the same detector (position on the CMD),
  * known variables within 1.5 arcsec in the compiled external list work/lmcvar/ext/ext_all.parquet
    (OGLE-III/IV, MACHO, EROS-2, VSX, Gaia DR3 variables, SIMBAD, VMC; read-only),
  * periodicity of the star's own detrended light curve (Lomb-Scargle, 0.5-20 h) with the dip masked and unmasked,
    and the sinusoid amplitude: pulsators give asymmetric "dips" that are simply their minima,
  * minimum duration of a central eclipse by a bound companion, T_min = 2R/v_circ(R), for the radius implied by the
    colour-magnitude position (LMC distance modulus 18.48) : T4 of the cuts file, descriptive only.
Output: results/anomalies_enriched.csv
"""
import os, sys
import numpy as np, pandas as pd
from astropy.timeseries import LombScargle
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
SR = os.path.join(ROOT, "work", "dyson", "chanB", "search"); RES = os.path.join(ROOT, "work", "dyson", "chanB", "results")
CAD_H = 1.9466 / 60

d = pd.read_csv(os.path.join(RES, "clean_dips_real.csv"))
d = d[d.pass_noD9 & (d.A1b | d.A2 | d.A3)].copy().reset_index(drop=True)
col = pd.read_parquet(os.path.join(ROOT, "work", "lmcvar", "colors.parquet"), columns=["det", "sid", "m_f062", "m_f087", "m_f106", "m_f146", "m_f158", "m_f213"])
ext = pd.read_parquet(os.path.join(ROOT, "work", "lmcvar", "ext", "ext_all.parquet"))
rows = []
_lc = {}
for _, r in d.iterrows():
    o = dict(det=r.det, date=r.date, sid=r.sid)
    if r.date == 1:
        c = col[(col.det == r.det)]
        me = c[c.sid == r.sid]
        if len(me):
            me = me.iloc[0]
            o.update(m_f062=me.m_f062, m_f106=me.m_f106, m_f146=me.m_f146, m_f213=me.m_f213, c_062_146=me.m_f062 - me.m_f146, c_106_213=me.m_f106 - me.m_f213)
            sim = c[(c.m_f146 - me.m_f146).abs() < 0.25]
            cc = (sim.m_f062 - sim.m_f146).dropna()
            if len(cc) > 20 and np.isfinite(o["c_062_146"]):
                o["c_062_146_pct"] = float((cc < o["c_062_146"]).mean() * 100); o["c_062_146_med"] = float(cc.median())
    sep = np.hypot((ext.ra.values - r.ra) * np.cos(np.radians(r.dec)), ext.dec.values - r.dec) * 3600
    k = np.where(sep < 1.5)[0]
    o["known"] = "; ".join(f"{ext.cat[i]}:{ext.name[i]} [{ext.vtype[i]}] P={ext.period[i]} ({sep[i]:.2f}\")" for i in k[np.argsort(sep[k])][:6]) if len(k) else ""
    key = (r.det, int(r.date))
    if key not in _lc: _lc[key] = dict(np.load(os.path.join(SR, f"{r.det}_d{int(r.date)}_lc.npz")))
    L = _lc[key]; j = np.where(L["sid"] == r.sid)[0]
    if len(j):
        y = L["r"][j[0]].astype("f8"); t = np.arange(len(y)) * CAD_H; g = np.isfinite(y)
        span = t[g].max() - t[g].min()
        for nm, m in (("all", g), ("out", g & ((np.arange(len(y)) < r.t1 - 2) | (np.arange(len(y)) > r.t4 + 2)))):
            if m.sum() < 50: continue
            f = np.linspace(1 / min(20.0, span), 1 / 0.5, 4000)
            ls = LombScargle(t[m], y[m]); p = ls.power(f); kb = int(np.argmax(p))
            th = ls.model_parameters(f[kb]); amp = float(np.hypot(th[1], th[2]))
            o[f"ls_P_h_{nm}"] = float(1 / f[kb]); o[f"ls_power_{nm}"] = float(p[kb]); o[f"ls_amp_{nm}"] = amp; o[f"ls_fap_{nm}"] = float(ls.false_alarm_probability(p[kb]))
        o["rms_out_over_sigma"] = float(np.nanstd(y[g & ((np.arange(len(y)) < r.t1 - 2) | (np.arange(len(y)) > r.t4 + 2))]) / r.sigma)
    rows.append(o)
e = d.merge(pd.DataFrame(rows), on=["det", "date", "sid"], how="left")
e.to_csv(os.path.join(RES, "anomalies_enriched.csv"), index=False)
pd.set_option("display.width", 260); pd.set_option("display.max_rows", 300); pd.set_option("display.max_colwidth", 90)
show = ["det", "date", "sid", "mag", "depth_frac", "T14_h", "d_in", "d_eg", "fast_side", "dchi2_asym", "dchi2_box_b", "A1b", "A1b_only", "A2", "A3", "pass_main",
        "c_062_146", "c_062_146_pct", "ls_P_h_all", "ls_power_all", "ls_P_h_out", "ls_power_out", "known"]
print(e[[c for c in show if c in e]].round(2).to_string())
