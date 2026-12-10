"""Figure fades.png (three stacked panels) and plot_series.json. Reads only the CSV files in this folder.

Usage:  uv run --with numpy --with pandas --with matplotlib python make_figure.py [OUT_DIR]
Dependencies: numpy, pandas, matplotlib. Writes OUT_DIR/fades.png (default ../../assets/mct-0413-4029/ relative to this file)
and plot_series.json next to this script.
Every instrument is plotted as an offset (mag, fainter downwards) from ITS OWN pre-fade or out-of-fade level:
  Gaia DR4 G visits: median visit magnitude in 2014.5-2015.95 (all stars). DECam: median of the nightly means of the out-of-fade
  nights in the same band (mean if fewer than 3 nights).
  ASAS-SN: each camera against its own median in 2017.5-2018.8 (MCT 0413 g), 2014.5-2016.2 (J0013 V) or 2017.5-2026.9 (J0013 g);
  cameras without data in the reference window are left out (MCT 0413 camera bH). The MCT 0413 ASAS-SN g series stops at 2020.1:
  later levels are not established (comparison-star drift of 0.014-0.035 mag per year). ZTF r (PG 1526): median of 2019.5-2022.2.
Not plotted: DECam i and z of MCT 0413 (blended with the M dwarf 2.7 arcsec away, unreliable) and DECam i of PG 1526 (one baseline night).
ASAS-SN and ZTF points are 30-day medians of the nightly (ASAS-SN) or per-image (ZTF) offsets, at least 3 nights/images,
error = 1.2533 x 1.4826 MAD / sqrt(n) (floor 0.005 mag). Gaia error bars are the formal visit errors; DECam bars the empirical sigma.
Because the references differ, offsets of different instruments are not on one zero point.
"""
import json
import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from visit_metrics import BASELINE, visits_full, offsets

_here = os.path.dirname(os.path.abspath(__file__))
os.chdir(_here)
MCT, PG, J13 = 'MCT 0413-4029', 'PG 1526+014', 'WD J0013-7518'
SID = {MCT: 4841120770494891520, PG: 4417843183603168640, J13: 4685207753933299968}
XLIM = (2013.4, 2026.9)
YLIM = (0.26, -0.11)
ASASN_MCT_END = 2020.1   # MCT 0413 ASAS-SN g levels after this are not established (comparison-star drift)
COL = {'gaia': '#0072B2', 'decam': '#D55E00', 'asassn': '#009E73', 'ztf': '#8E3B8F'}
BIN = 30 / 365.25


def yr_from_mjd(m):
    return 2000.0 + (np.asarray(m) + 2400000.5 - 2451545.0) / 365.25


def binned(x, off, nmin=3):
    """30-day medians: list of (year, median offset, error)."""
    k = np.floor((x - 2014.0) / BIN).astype(int)
    out = []
    for b in np.unique(k):
        o = off[k == b]
        if len(o) < nmin:
            continue
        med = float(np.median(o))
        err = max(1.2533 * 1.4826 * float(np.median(np.abs(o - med))) / np.sqrt(len(o)), 0.005)
        out.append((float(np.mean(x[k == b])), med, err))
    return out


def asassn_series(a, star, band, ref, end=None):
    xs, ys = [], []
    for (field, cam), n in a[(a.star == star) & (a.band == band)].groupby(['field', 'camera']):
        r = n[(n.decimal_year >= ref[0]) & (n.decimal_year < ref[1])].rel_flux
        if len(r) < 5:
            continue
        xs.append(n.decimal_year.values)
        ys.append(-2.5 * np.log10(n.rel_flux.values / np.median(r)))
    x, y = np.concatenate(xs), np.concatenate(ys)
    if end is not None:
        y, x = y[x < end], x[x < end]
    return binned(x, y)


def main(outdir=None):
    outdir = outdir or os.path.normpath(os.path.join(_here, '..', '..', 'assets', 'mct-0413-4029'))
    os.makedirs(outdir, exist_ok=True)
    g = pd.read_csv('gaia_dr4_epoch.csv')
    dc = pd.read_csv('decam_phot.csv')
    asn = pd.read_csv('asassn_nightly.csv')
    zt = pd.read_csv('ztf_pg1526.csv')
    dc['yr'] = yr_from_mjd(dc.mjd)
    dc = dc[~((dc.star == MCT) & dc.band.isin(['i', 'z'])) & ~((dc.star == PG) & (dc.band == 'i'))]   # unreliable / single baseline night: not plotted
    S = {}
    for star in (MCT, PG, J13):
        v, _ = offsets(visits_full(g[g.source_id == SID[star]]), BASELINE)
        S[star] = {'gaia': v}
    asn_ser = {MCT: {'ASAS-SN g': asassn_series(asn, MCT, 'g', (2017.5, 2018.8), end=ASASN_MCT_END)},
               J13: {'ASAS-SN V': asassn_series(asn, J13, 'V', (2014.5, 2016.2)), 'ASAS-SN g': asassn_series(asn, J13, 'g', (2017.5, 2026.9))}}
    zr = zt[(zt['filter'] == 'zr') & (zt.star == 'target')]
    ref = zr[(zr.decimal_year >= 2019.5) & (zr.decimal_year < 2022.2)].rel_mag.median()
    ztf_ser = binned(zr.decimal_year.values, (zr.rel_mag - ref).values)

    plt.rcParams.update({'font.size': 9, 'axes.facecolor': '#fbfbf8', 'figure.facecolor': 'white', 'axes.edgecolor': '#888888',
                         'axes.grid': True, 'grid.color': '#e4e4de', 'grid.linewidth': 0.6})
    fig, axs = plt.subplots(3, 1, figsize=(9.0, 8.8), sharex=True)
    for ax, star in zip(axs, (MCT, PG, J13)):
        v = S[star]['gaia']
        ax.errorbar(v.yr, v.off, v.em, fmt='o', ms=3.6, color=COL['gaia'], ecolor=COL['gaia'], elinewidth=0.8, capsize=0, zorder=3,
                    label='Gaia DR4 G (visits)')
        x = dc[dc.star == star]
        ax.errorbar(x.yr, x.offset_median, x.offset_err_emp, fmt='D', ms=4.8, mfc=COL['decam'], mec='white', mew=0.5, ecolor=COL['decam'],
                    elinewidth=0.7, capsize=0, zorder=4, label='DECam (letter = band)')
        for r in x.itertuples():
            ax.annotate(r.band, (r.yr, r.offset_median), xytext=(4.5, -1.5), textcoords='offset points', fontsize=6.5, color=COL['decam'], zorder=5)
        if star in asn_ser:
            for lab, ser in asn_ser[star].items():
                mk = 'v' if lab.endswith('V') else 's'
                if ser:
                    a = np.array(ser)
                    ax.errorbar(a[:, 0], a[:, 1], a[:, 2], fmt=mk, ms=3.8, color=COL['asassn'], mfc=COL['asassn'] if mk == 's' else 'white',
                                ecolor=COL['asassn'], elinewidth=0.7, capsize=0, alpha=0.9, zorder=2, label=lab + ' (30-day medians)')
        if star == PG:
            a = np.array(ztf_ser)
            ax.errorbar(a[:, 0], a[:, 1], a[:, 2], fmt='^', ms=4, color=COL['ztf'], ecolor=COL['ztf'], elinewidth=0.7, capsize=0, alpha=0.9,
                        zorder=2, label='ZTF r (30-day medians)')
        ax.axhline(0, color='#555555', lw=0.7, zorder=1)
        ax.axvline(2020.0, color='#444444', lw=1.0, ls='--', zorder=1)
        ax.axvline(2018.92, color='#444444', lw=1.0, ls=':', zorder=1)
        ax.set_xlim(*XLIM)
        ax.set_ylim(*YLIM)
        ax.set_ylabel('offset (mag), fainter ↓')
        ax.text(0.012, 0.93, star, transform=ax.transAxes, fontsize=10.5, fontweight='bold', va='top')
        ax.legend(loc='upper right', fontsize=7.5, ncol=2 if star == J13 else 1, frameon=True, framealpha=0.92, edgecolor='#cccccc')
        for s in ('top', 'right'):
            ax.spines[s].set_visible(False)
    axs[0].text(2018.92 - 0.1, 0.165, 'Gaia refocus\n3 Dec 2018', fontsize=7, ha='right', va='bottom', color='#333333')
    axs[0].text(2020.0 + 0.1, 0.165, 'end of\nGaia DR4', fontsize=7, ha='left', va='bottom', color='#333333')
    axs[0].text(0.988, 0.04, 'DECam i, z not plotted (blended with the M dwarf 2.7"). ASAS-SN g after 2020.1 not plotted (comparison-star drift).\n'
                'ASAS-SN camera bH excluded (no data in the reference window).', transform=axs[0].transAxes, fontsize=6.5, ha='right', va='bottom', color='#333333')
    axs[1].text(0.988, 0.04, 'DECam i not plotted (one baseline night).', transform=axs[1].transAxes, fontsize=6.5, ha='right', va='bottom', color='#333333')
    axs[2].set_xlabel('year')
    fig.tight_layout(h_pad=0.8)
    path = os.path.join(outdir, 'fades.png')
    fig.savefig(path, dpi=100)
    print('wrote', path, os.path.getsize(path), 'bytes')

    # ---- plot_series.json for the flagship MCT 0413-4029: [decimal_year, offset_mag, error_mag]
    v = S[MCT]['gaia']
    x = dc[(dc.star == MCT) & (dc.band == 'g')]
    ps = {'object': MCT, 'columns': ['decimal_year', 'offset_mag (positive = fainter)', 'error_mag'],
          'note': 'Each series is relative to its own pre-fade/out-of-fade level: Gaia = median visit magnitude 2014.5-2015.95; DECam g = median of the nightly means of its '
                  'out-of-fade g nights (median of nightly means, mean if fewer than 3 nights); ASAS-SN g = median of 2017.5-2018.8 per camera, '
                  'series ends at 2020.1 (later levels not established), camera bH excluded.',
          'series': {'Gaia DR4 G visits': [[round(float(a), 4), round(float(b), 4), round(float(c), 4)] for a, b, c in zip(v.yr, v.off, v.em)],
                     'DECam g': [[round(float(a), 4), round(float(b), 4), round(float(c), 4)] for a, b, c in zip(x.yr, x.offset_median, x.offset_err_emp)],
                     'ASAS-SN g 30-day medians': [[round(a, 4), round(b, 4), round(c, 4)] for a, b, c in asn_ser[MCT]['ASAS-SN g']]},
          'vertical_lines': {'Gaia refocus': 2018.92, 'end of Gaia DR4': 2020.0}}
    with open('plot_series.json', 'w') as f:
        json.dump(ps, f, separators=(',', ':'))
        f.write('\n')


if __name__ == '__main__':
    main(*sys.argv[1:2])
