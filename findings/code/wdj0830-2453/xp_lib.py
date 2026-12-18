"""Shared reading and stacking of Gaia DR4 per-visit XP spectra (used by xp_checks.py; same rules as xp_bump.py)."""
import ast, os, numpy as np, pandas as pd
R = './'; G = np.arange(60.0)
def arr(s): return np.array(ast.literal_eval(s.replace('NaN', 'None').replace('nan', 'None')), dtype=float) if isinstance(s, str) else np.full(60, np.nan)
def visits(sid, band='rp', dates=False):
    f = R + f'data/{sid}.csv'
    if not os.path.exists(f) or os.path.getsize(f) < 5000: return (None, None) if dates else None
    d = pd.read_csv(f); F, E, T = [], [], []
    for _, r in d.iterrows():
        x, fl, e = arr(r[band + '_pseudo_wavelength']), arr(r[band + '_flux']), arr(r[band + '_flux_error']); k = np.isfinite(x) & np.isfinite(fl) & np.isfinite(e) & (e > 0)
        if k.sum() < 30: continue
        F.append(np.interp(G, x[k], fl[k], left=np.nan, right=np.nan)); E.append(np.nanmedian(e[k])); T.append(np.datetime64('2010-01-01') + np.timedelta64(int(r[band + '_obs_time'] * 86400), 's'))
    F, E, T = np.array(F), np.array(E), np.array(T); k = (E > 0.5 * np.median(E)) & (E < 3 * np.median(E)); return (F[k], T[k]) if dates else F[k]
def S(F):
    m = np.nanmedian(F, 0); return m[15:18].mean() / m[20:36].mean(), m
def S_mean(F):
    m = np.nanmedian(F, 0); s = 1.4826 * np.nanmedian(np.abs(F - m), 0); G2 = np.where(np.abs(F - m) < 4 * s, F, np.nan); mm = np.nanmean(G2, 0); return mm[15:18].mean() / mm[20:36].mean()
