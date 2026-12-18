#!/usr/bin/env python
"""H-alpha bump statistic on stacked Gaia DR4 per-visit red-prism (RP) spectra. The test is fixed in TEST.md.

    uv run -q --with pandas --with numpy python -I runs/vanish2/xp/xp_bump.py

S = mean stacked RP flux in samples 15, 16, 17 divided by the mean in samples 20 to 35; stack = per-sample median over visits,
visits with a median error outside 0.5 to 3 times the star's median dropped. Bootstrap error: visits resampled 2,000 times.
Reads data/<source_id>.csv (DataLink EPOCH_SPECTRUM_XP) for the targets, the reference stars and comparison.csv. Writes xp_bump.csv
and stacks.csv (the stacked spectra)."""
import ast, os, numpy as np, pandas as pd
R = './'; G = np.arange(60.0); rng = np.random.default_rng(1)
def arr(s): return np.array(ast.literal_eval(s.replace('NaN', 'None').replace('nan', 'None')), dtype=float) if isinstance(s, str) else np.full(60, np.nan)
def visits(sid, band='rp'):
    f = R + f'data/{sid}.csv'
    if not os.path.exists(f) or os.path.getsize(f) < 5000: return None
    try: d = pd.read_csv(f)
    except Exception: return None
    if band + '_flux' not in d: return None
    F, E = [], []
    for _, r in d.iterrows():
        x, fl, e = arr(r[band + '_pseudo_wavelength']), arr(r[band + '_flux']), arr(r[band + '_flux_error']); k = np.isfinite(x) & np.isfinite(fl) & np.isfinite(e) & (e > 0)
        if k.sum() < 30: continue
        F.append(np.interp(G, x[k], fl[k], left=np.nan, right=np.nan)); E.append(np.nanmedian(e[k]))
    if not F: return None
    F, E = np.array(F), np.array(E); k = (E > 0.5 * np.median(E)) & (E < 3 * np.median(E)); return F[k]
def S(F):
    m = np.nanmedian(F, 0); return m[15:18].mean() / m[20:36].mean(), m
T = [('WDJ0830-2453', 5695682510641460224, 'target'), ('WDJ0152-2326', 5134239605407145216, 'target'), ('WZ Sge', 1809844934461976832, 'known cataclysmic variable'), ('GW Lib', 6226943645600487552, 'known cataclysmic variable'), ('AM Her', 2123837555230207744, 'known cataclysmic variable')]
C = pd.read_csv(R + 'comparison.csv'); T += [(n, s, k) for n, s, k in zip(C.WDJ_name, C.source_id, C.kind)]
rows, stacks = [], {}
for name, sid, kind in T:
    F = visits(sid)
    if F is None or len(F) < 20: rows.append(dict(name=name, source_id=sid, kind=kind, visits=0 if F is None else len(F))); continue
    s, m = S(F); B = np.array([S(F[rng.integers(0, len(F), len(F))])[0] for _ in range(2000)]); B = B[np.isfinite(B)]
    rows.append(dict(name=name, source_id=sid, kind=kind, visits=len(F), S=round(float(s), 3), S_err=round(float(1.4826 * np.median(np.abs(B - np.median(B)))), 3), continuum_flux=round(float(m[20:36].mean()), 2))); stacks[name] = m
D = pd.DataFrame(rows); D.to_csv(R + 'xp_bump.csv', index=False); pd.DataFrame(stacks).round(4).to_csv(R + 'stacks.csv', index_label='sample')
pd.set_option('display.width', 200); print(D[D.kind != 'faint'].to_string(index=False)); f = D[(D.kind == 'faint') & D.S.notna()]; b = D[(D.kind == 'bright') & D.S.notna()]
print(f'\nfaint comparison stars usable: {len(f)} of {(D.kind == "faint").sum()};  S: min {f.S.min():.2f}, 16% {f.S.quantile(.16):.2f}, median {f.S.median():.2f}, 84% {f.S.quantile(.84):.2f}, max {f.S.max():.2f}')
print(f'bright comparison stars: {len(b)};  S median {b.S.median():.3f}, range {b.S.min():.3f} to {b.S.max():.3f}')
t = D[D.name == 'WDJ0830-2453'].iloc[0]; print(f'WDJ0830: S = {t.S} +- {t.S_err};  faint comparison stars with S at least as high: {(f.S >= t.S).sum()} of {len(f)};  above the bright median by {(t.S - b.S.median()) / t.S_err:.1f} bootstrap sigma')
print(f.sort_values('S', ascending=False).head(6)[['name', 'visits', 'S', 'S_err', 'continuum_flux']].to_string(index=False))
