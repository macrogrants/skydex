#!/usr/bin/env python
"""WDJ2043+0705 (Gaia DR4 1748188784828166528): the 2.84-hour brightness cycle in Gaia, ZTF and Pan-STARRS, and the figure.

    uv run --with pandas --with pyarrow --with numpy --with duckdb --with astropy --with matplotlib python -I runs/dr4_Cfaint/wdj2043/assemble.py

Found 2026-12-13 by the Gaia short-term scatter sweep (runs/dr4_scatter/): the star's transits flip between two levels
0.3 mag apart. Data:
  Gaia        DR4 epoch photometry, accepted G transits (81). Times are barycentric already (days from 2010.0, TCB).
  ZTF         public data release from the SNAD mirror (vet/<id>/ztf_snad_cone60.json), the object within 2 arcsec, g and r
              (field 1538). SNAD's MJD is already at the Sun (heliocentric, UTC); only the step from the Sun to the solar-system
              barycentre (under 5 s) and from UTC to TDB is made here. Until 2026-12-22 the full correction was applied a second time.
  Pan-STARRS  DR2 detections matched in the search (vet/<id>/ps1_det.csv), psfQfPerfect > 0.95, g r i z y; times moved to
              the barycentre the same way (the 35 s between the survey's time scale and UTC is ignored: 0.003 cycle).
Steps: (1) Lomb-Scargle periodogram of Gaia alone and of ZTF alone (each with shuffled-data controls); (2) one period for
everything: for each trial frequency and phase, every band gets its own mean and amplitude of cos(phase), chi2 summed over
Gaia G, ZTF g, r and Pan-STARRS g, r, i, z (y has 5 points and is only plotted); (3) amplitudes per band at the best
frequency with errors from the fit; (4) the same fit with each band's phase left free, to see whether the bands move
together. Errors: photometric, with 0.02 mag added in quadrature for ZTF and Pan-STARRS.
Writes epochs.csv, numbers.json and wdj2043_cycle.png next to this file.
"""
import json, sys, warnings, numpy as np, pandas as pd
warnings.filterwarnings('ignore')
from astropy.utils import iers; iers.conf.auto_download = False; iers.conf.iers_degraded_accuracy = 'ignore'
from astropy.time import Time; from astropy.coordinates import SkyCoord, EarthLocation; import astropy.units as u
from astropy.timeseries import LombScargle
R = '.'; sys.path.insert(0, R)
from wdsweep import dr4io
sid = 1748188784828166528; D = f'{R}/runs/dr4_Cfaint/wdj2043'; V0 = f'{R}/runs/dr4_Cfaint/vet/{sid}'
c = pd.read_parquet(f'{R}/data/dr4/sample_Cfaint.parquet').set_index('source_id').loc[sid]; star = SkyCoord(c.ra * u.deg, c.dec * u.deg)
def bary(mjd, lat, lon, h):
    t = Time(np.asarray(mjd, float), format='mjd', scale='utc', location=EarthLocation(lat=lat * u.deg, lon=lon * u.deg, height=h * u.m)); return (t.tdb + t.light_travel_time(star)).mjd
def sun_to_bary(mjd, lat, lon, h):
    t = Time(np.asarray(mjd, float), format='mjd', scale='utc', location=EarthLocation(lat=lat * u.deg, lon=lon * u.deg, height=h * u.m)); return (t.tdb + (t.light_travel_time(star, 'barycentric') - t.light_travel_time(star, 'heliocentric'))).mjd
num = dict(source_id=str(sid), name=str(c.WDJ_name), G=float(c.phot_g_mean_mag), bp_rp=float(c.bp_rp), parallax=float(c.parallax), parallax_error=float(c.parallax_error), teff_H=float(c.teff_H), mass_H=float(c.mass_H), Pwd=float(c.Pwd), pm=float(np.hypot(c.pmra, c.pmdec)))
rows = []
lc = dr4io.load(f'{R}/data/dr4/epoch_Cfaint', ids=[sid]); g = lc[(lc.source_id == sid) & ~lc.phot_reject & np.isfinite(lc.g)].sort_values('t')
for r in g.itertuples(): rows.append(dict(survey='Gaia', band='G', bmjd=55197.0 + r.t, mag=float(r.g), err=float(np.clip(1.0857 / r.g_foe, 0.005, 0.2)), fov=int(r.fov)))
d = json.load(open(f'{V0}/ztf_snad_cone60.json'))
for oid, o in d.items():
    m = o['meta']; sep = np.hypot((m['coord']['ra'] - c.ra) * np.cos(np.radians(c.dec)), m['coord']['dec'] - c.dec) * 3600
    if sep < 2 and m['filter'] in ('zg', 'zr') and len(o['lc']):
        x = pd.DataFrame(o['lc']); bm = sun_to_bary(x.mjd.values, 33.3563, -116.8650, 1712)
        for t_, mg, e in zip(bm, x.mag, x.magerr): rows.append(dict(survey='ZTF', band=m['filter'][1], bmjd=float(t_), mag=float(mg), err=float(np.hypot(e, 0.02)), fov=0))
P = pd.read_csv(f'{V0}/ps1_det.csv'); P = P[(P.psfFlux > 0) & (P.psfQfPerfect > 0.95) & P.filterID.isin([1, 2, 3, 4, 5])].copy(); bm = bary(P.obsTime.values, 20.7071, -156.2559, 3048)
for t_, f, fl, fe in zip(bm, P.filterID, P.psfFlux, P.psfFluxErr): rows.append(dict(survey='Pan-STARRS', band='grizy'[int(f) - 1], bmjd=float(t_), mag=float(-2.5 * np.log10(fl / 3631)), err=float(np.hypot(1.0857 * fe / fl, 0.02)), fov=0))
E = pd.DataFrame(rows); E['key'] = E.survey + ' ' + E.band; E['d'] = E.mag - E.groupby('key').mag.transform('median'); E = E[np.abs(E.d) < 0.8].reset_index(drop=True)
# ---- (1) separate periodograms
fr = np.linspace(0.05, 60, 1200000); rng = np.random.default_rng(4); per = {}
for nm, q in (('Gaia', E[E.survey == 'Gaia']), ('ZTF', E[E.survey == 'ZTF'])):
    ls = LombScargle(q.bmjd.values, q.d.values, q.err.values); p = ls.power(fr); k = np.argmax(p); sh = [float(LombScargle(q.bmjd.values, rng.permutation(q.d.values), q.err.values).power(fr[::6]).max()) for _ in range(100)]
    win = (fr > 8.3) & (fr < 8.6); kw = np.argmax(p[win]); per[nm] = dict(n=int(len(q)), best_f=float(fr[k]), best_power=float(p[k]), best_f_near=float(fr[win][kw]), power_near=float(p[win][kw]), shuffled_max=float(np.max(sh)), shuffled_median=float(np.median(sh)),
                                                                      aliases={f'{a:+.4f}': float(ls.power(np.array([fr[win][kw] + a]))[0]) for a in (-4, 4, -1.0027, 1.0027)}, second_harmonic=float(ls.power(np.array([2 * fr[win][kw]]))[0]))
num['periodograms'] = per
# ---- (2) one frequency and phase for everything
fit_keys = ['Gaia G', 'ZTF g', 'ZTF r', 'Pan-STARRS g', 'Pan-STARRS r', 'Pan-STARRS i', 'Pan-STARRS z']; F = E[E.key.isin(fit_keys)]; t0 = 57500.0
grp = [(k, q.bmjd.values - t0, q.d.values, 1 / q.err.values ** 2) for k, q in F.groupby('key')]
def chi2(f, ph):
    tot = 0.0; out = {}
    for k, t, y, w in grp:
        x = np.cos(2 * np.pi * (f * t - ph)); S, Sx, Sy, Sxx, Sxy = w.sum(), (w * x).sum(), (w * y).sum(), (w * x * x).sum(), (w * x * y).sum(); det = S * Sxx - Sx ** 2; a = (S * Sxy - Sx * Sy) / det; c0 = (Sy - a * Sx) / S
        tot += float((w * (y - c0 - a * x) ** 2).sum()); out[k] = (float(a), float(np.sqrt(S / det)), float(c0))
    return tot, out
fg = np.arange(8.4428, 8.4448, 2e-7); pg = np.linspace(0, 1, 48, endpoint=False); best = (np.inf, 0, 0); prof = np.empty(len(fg))
for i, f in enumerate(fg):
    cs = [chi2(f, ph)[0] for ph in pg]; j = int(np.argmin(cs)); prof[i] = cs[j]
    if cs[j] < best[0]: best = (cs[j], f, pg[j])
c2, f0, ph0 = best; pf = np.linspace(ph0 - 0.03, ph0 + 0.03, 121); cs = [chi2(f0, ph)[0] for ph in pf]; ph0 = float(pf[int(np.argmin(cs))]); c2, amps = chi2(f0, ph0)
if amps['Gaia G'][0] < 0: ph0 = (ph0 + 0.5) % 1; c2, amps = chi2(f0, ph0)     # convention: phase 0 = faintest in Gaia
nu = len(F) - 2 * len(grp) - 2; scale = c2 / nu
ff = np.arange(f0 - 6e-5, f0 + 6e-5, 2e-7); pff = np.linspace(0, 1, 240, endpoint=False); fine = np.array([min(chi2(f, ph)[0] for ph in pff) for f in ff]); c2f = float(fine.min()); inside = ff[fine < c2f + scale]   # 1-sigma range of the frequency, errors rescaled to chi2/dof = 1
others = sorted(set(np.round(fg[(prof < prof.min() + 9 * scale)], 5)) - set(np.round(fg[np.abs(fg - f0) < 3e-5], 5)))
num['joint'] = dict(f=float(f0), f_err=float((inside.max() - inside.min()) / 2), period_min=float(1440 / f0), period_h=float(24 / f0), period_err_s=float(86400 / f0 ** 2 * (inside.max() - inside.min()) / 2), phase0_bmjd=float(t0 + ph0 / f0), chi2=float(c2), dof=int(nu), n=int(len(F)),
                    other_frequencies_within_9=[float(x) for x in others[:12]], amplitude={k: [round(a, 4), round(e * np.sqrt(scale), 4)] for k, (a, e, _) in amps.items()})
# ---- (4) phase of each band left free
free = {}
for k, t, y, w in grp:
    Xc, Xs = np.cos(2 * np.pi * f0 * t), np.sin(2 * np.pi * f0 * t); A = np.vstack([np.ones_like(t), Xc, Xs]).T * np.sqrt(w)[:, None]; co, *_ = np.linalg.lstsq(A, y * np.sqrt(w), rcond=None); cov = np.linalg.inv(A.T @ A) * scale
    amp = float(np.hypot(co[1], co[2])); phk = float((np.arctan2(co[2], co[1]) / (2 * np.pi)) % 1); pe = float(np.sqrt((co[2] ** 2 * cov[1, 1] + co[1] ** 2 * cov[2, 2]) / amp ** 4) / (2 * np.pi)); free[k] = [round(amp, 4), round(float(np.sqrt((co[1] ** 2 * cov[1, 1] + co[2] ** 2 * cov[2, 2]) / amp ** 2)), 4), round(((phk - ph0 + 0.5) % 1) - 0.5, 3), round(pe, 3), int(len(t))]
num['free_phase'] = free; E['phase'] = ((E.bmjd - t0) * f0 - ph0) % 1; E['dm'] = E.d - E.key.map({k: v[2] for k, v in amps.items()}).fillna(0.0); E.to_csv(f'{D}/epochs.csv', index=False); json.dump(num, open(f'{D}/numbers.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in num.items() if k in ('periodograms', 'joint', 'free_phase')}, indent=1))
# ---- figure
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
BLUE, ORANGE, AQUA = '#257de0', '#f47230', '#00b894'; INK, INK2, AXIS, GRID = '#1b1f24', '#4a5058', '#b9bec6', '#e7e9ed'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10.5, 'axes.edgecolor': AXIS, 'axes.linewidth': 0.8, 'xtick.color': INK2, 'ytick.color': INK2, 'axes.labelcolor': INK2, 'text.color': INK})
fig, ax = plt.subplots(3, 1, figsize=(12, 10.6), sharex=True); fig.patch.set_facecolor('white'); xx = np.linspace(0, 2, 400)
def panel(a, items, title):
    a.set_facecolor('white'); a.grid(axis='y', color=GRID, lw=0.8); a.set_axisbelow(True); a.tick_params(length=0)
    for s in ('top', 'right', 'left'): a.spines[s].set_visible(False)
    a.spines['bottom'].set_color(AXIS); a.axhline(0, color=AXIS, lw=1.0, zorder=1)
    for key, col, mk, filled, lab in items:
        q = E[E.key == key]; a_k = amps.get(key, (np.nan,))[0]
        for sh in (0, 1):
            a.errorbar(q.phase + sh, q.dm, yerr=q.err, fmt='none', ecolor=col, elinewidth=0.7, alpha=0.45, zorder=2)
            a.scatter(q.phase + sh, q.dm, s=30, marker=mk, facecolor=col if filled else 'white', edgecolor='white' if filled else col, linewidth=0.6 if filled else 1.2, zorder=3, label=lab if sh == 0 else None)
    a.plot(xx, amps['Gaia G'][0] * np.cos(2 * np.pi * xx), color=BLUE, lw=1.2, alpha=0.55, zorder=1); a.set_ylim(0.45, -0.45); a.set_ylabel('mag from the mean level (down is fainter)', fontsize=9.5); a.set_title(title, loc='left', fontsize=10.5, color=INK2, pad=6); a.legend(loc='upper right', ncol=5, frameon=False, fontsize=9.2, handletextpad=0.3, columnspacing=1.2)
panel(ax[0], [('Gaia G', BLUE, 'o', True, 'Gaia G, 81 transits')], 'Gaia, 2014 to 2019 (the curve is the cosine fitted to Gaia, repeated in the panels below)')
panel(ax[1], [('ZTF g', ORANGE, 'o', False, 'ZTF g'), ('ZTF r', ORANGE, 's', True, 'ZTF r')], 'ZTF, 2018 to 2025')
panel(ax[2], [('Pan-STARRS g', AQUA, 'o', True, 'g'), ('Pan-STARRS r', AQUA, 's', True, 'r'), ('Pan-STARRS i', AQUA, '^', True, 'i'), ('Pan-STARRS z', AQUA, 'D', True, 'z'), ('Pan-STARRS y', AQUA, 'v', False, 'y')], 'Pan-STARRS, 2009 to 2014')
ax[2].set_xlim(0, 2); ax[2].set_xlabel(f"phase of the {num['joint']['period_min']:.2f}-minute cycle (two cycles shown; phase 0 = faintest in Gaia)", fontsize=9.5)
fig.suptitle('WDJ2043+0705: a white dwarf candidate whose brightness cycles by 0.3 mag every 2.84 hours', x=0.065, y=0.975, ha='left', fontsize=13.5, color=INK, fontweight='bold')
fig.text(0.065, 0.945, f"Gaia DR4 {sid}, G 19.4, about 226 pc. Every point is one measurement, folded on a single period of {num['joint']['period_min']:.3f} minutes.\n"
         'Gaia finds this period on its own, and ZTF finds it or its one-day alias; Pan-STARRS, taken up to ten years earlier, follows the same cycle in step.', ha='left', va='top', fontsize=10.5, color=INK2, linespacing=1.45)
fig.subplots_adjust(left=0.065, right=0.985, top=0.875, bottom=0.055, hspace=0.20); fig.savefig(f'{D}/wdj2043_cycle.png', dpi=170, facecolor='white'); print('wrote', f'{D}/wdj2043_cycle.png')
