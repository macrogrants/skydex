"""Figure for the HD 70573 b Skydex finding: DR4 along-scan residuals against the claimed orbit, and the exclusion.

Run next to hd70573_reproduce.py, transits_*.csv and results.json (numpy + matplotlib; Pillow for webp).

    python3 hd70573_make_figure.py           # writes figure.png and figure.webp
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import hd70573_reproduce as r  # noqa: E402
INK, MUTED, GRID = '#1f2328', '#59636e', '#d8dee4'
DATA, CLAIM = '#2a6fdb', '#d1495b'


def panel_a(ax):
    d = r.load('include_dropped_flagged')
    a1 = r.a1sini_mas()
    M0 = r.m0_from_tp(r.TP_JD, r.P_DAYS)
    Mb = np.array(r.background(d, 3, True))       # the reproduce script returns plain lists
    B = np.array(r.orbit_basis(d, r.P_DAYS, r.E, M0))
    ti, cov, _ = r.ti_fit(d, 3, True)
    d = {key: np.array(value) for key, value in d.items()}
    q, best = r.q_to_claim(ti, np.linalg.inv(cov), a1, omega=r.OMEGA_DEG, return_params=True)
    claim_ti = r.thiele(best['a0'], best['inc'], math.radians(r.OMEGA_DEG), best['Omega'])
    # fit background + one free scale k on the claimed signal: k = 1 if the orbit is there, 0 if not
    pred = B @ claim_ti
    M = np.column_stack([Mb, pred])
    Mw = M / d['s'][:, None]
    beta = np.linalg.lstsq(Mw, d['w'] / d['s'], rcond=None)[0]
    k, k_err = float(beta[-1]), float(math.sqrt(np.linalg.inv(Mw.T @ Mw)[-1, -1]))
    meas = d['w'] - Mb @ beta[:-1]
    lim = 0.32
    xs = np.array([-lim, lim])
    ax.plot(xs, xs, color=CLAIM, lw=2, label='expected if the planet is real (slope 1)', zorder=2)
    ax.plot(xs, k * xs, color=DATA, lw=2, ls='--', label=f'fitted slope {k:.2f} ± {k_err:.2f}', zorder=2)
    ax.axhline(0, color=GRID, lw=1, zorder=0)
    ax.axvline(0, color=GRID, lw=1, zorder=0)
    ax.errorbar(pred, meas, yerr=d['s'], fmt='o', ms=4, color=DATA, ecolor=DATA, elinewidth=1, alpha=0.85,
                label='DR4 transits (59), background removed', zorder=3)
    ax.set_xlim(-0.2, 0.2)
    ax.set_ylim(-lim, lim)
    ax.set_xlabel(f'along-scan offset predicted by the claimed orbit (mas; best-matching orientation, a0 = {best["a0"]:.2f} mas)',
                  color=INK)
    ax.set_ylabel('measured along-scan offset (mas)', color=INK)
    ax.set_title('A. Gaia measures none of the predicted wobble', loc='left', color=INK, fontsize=10)
    ax.legend(frameon=False, fontsize=8, loc='upper left')
    return k, k_err


def panel_b(ax):
    res = json.loads((HERE / 'results.json').read_text())
    fits = {**{f'j|{k}': v for k, v in res['locked'].items()},
            **{f'b|{k}': v for k, v in res['locked_background_jitter'].items()}}
    accel = [v['sigma'] for k, v in fits.items() if '|5p|' not in k]
    rows = [(f'published elements,\nall {len(fits)} fits', res['locked_sigma_range_both_noise']),
            ("published elements,\nESA's acceleration modelled", [min(accel), max(accel)])]
    groups = {}                                   # one row per K level, spanning every eccentricity tested
    for k, v in res['adverse'].items():
        klabel, e = k.split(',e=')
        groups.setdefault(klabel, []).append((float(e), v['sigma']))
    for klabel, pts in groups.items():
        es, sig = [e for e, _ in pts], [s for _, s in pts]
        rows.append((f'{klabel.replace("sigma", "σ")}, e = {min(es):g}–{max(es):g}\nphase and ω free',
                     [min(sig), max(sig)]))
    y = np.arange(len(rows))[::-1]
    for yi, (label, (lo, hi)) in zip(y, rows):
        if hi > lo:
            ax.plot([lo, hi], [yi, yi], color=CLAIM, lw=6, solid_capstyle='round')
        ax.plot([lo], [yi], 'o', color=CLAIM, ms=7)
        ax.text(hi + 0.25, yi, f'{lo:.1f}–{hi:.1f}σ' if hi > lo else f'{lo:.1f}σ', va='center', color=INK, fontsize=9)
    cal = res['calibration']
    cal_sigma = r.sigma_from_q(cal['q_max'])[0]
    ax.axvspan(0, cal_sigma, color=GRID, alpha=0.7, lw=0)
    ax.text(cal_sigma + 0.1, y[-1] - 0.55, f'claimed orbit injected into these transits: worst of {cal["n"]} '
            f'= {cal_sigma:.1f}σ', color=MUTED, fontsize=8, va='center')
    ax.set_yticks(y, [lab for lab, _ in rows], fontsize=8, color=INK)
    ax.set_xlim(0, 11)
    ax.set_ylim(y[-1] - 0.9, y[0] + 0.5)
    ax.set_xlabel('exclusion of the claimed orbit (Gaussian-equivalent σ, χ² with 2 dof)', color=INK)
    ax.set_title('B. Exclusion across fits and the most adverse cases', loc='left', color=INK, fontsize=10)


def main():
    plt.rcParams.update({'font.size': 9, 'axes.edgecolor': MUTED, 'xtick.color': MUTED, 'ytick.color': MUTED,
                         'axes.spines.top': False, 'axes.spines.right': False})
    fig, (a, b) = plt.subplots(2, 1, figsize=(8, 7.6), gridspec_kw=dict(height_ratios=[1.35, 1]))
    k, k_err = panel_a(a)
    print(f'slope k = {k:.3f} +/- {k_err:.3f}')
    panel_b(b)
    fig.suptitle('HD 70573 (Gaia DR4 3090083696499829376): DR4 epochs vs the 852-day companion of Setiawan et al. 2007',
                 fontsize=10, color=INK, x=0.01, ha='left')
    fig.tight_layout()
    fig.savefig(HERE / 'figure.png', dpi=150)
    from PIL import Image
    Image.open(HERE / 'figure.png').save(HERE / 'figure.webp', quality=88)


if __name__ == '__main__':
    main()
