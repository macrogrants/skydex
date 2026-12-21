#!/usr/bin/env python3
"""North-up / East-left 512x512 WebP cutouts for the JADES-GS-BD-23 finding, centred on the 2023 JWST position.

  cutout.webp       JWST/NIRCam F150W 2023 (reference epoch)
  blink_2009.webp   HST/WFC3-IR 2009 stack (ERS)
  blink_2011.webp   HST/WFC3-IR 2010-2012 stack (CANDELS + 3D-HST)
  blink_2023.webp   same image as cutout.webp, for the multi-epoch sequence
  three_epoch.webp  the three epochs side by side (figure)
Red ticks: the position measured in that image, read from results.json (no re-measurement).
Green +: ERS.YD9 catalogue position. Purple x: JADES catalogue position. Scale bar 1", compass N/E.
Dates come from the image MJDs.

Usage: python3 -I make_figures.py --results <results.json> --cache <dir used by reproduce.py> --assets <findings/assets/<id>>
"""
import argparse, json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import astrometry as am  # noqa: E402
from reproduce import TARGET, YD9, JWST_REF  # noqa: E402

FOV_ARCSEC = 4.0
NPIX = 200
PIX = FOV_ARCSEC / NPIX


def iso_date(mjd):
    from astropy.time import Time
    return Time(mjd, format='mjd').iso[:10]


def north_up(obs, ra0, dec0):
    from astropy.wcs import WCS
    from scipy.ndimage import map_coordinates
    sci, w, scale, mjd = am.cutout(obs, ra0, dec0, FOV_ARCSEC * 3)
    out = WCS(naxis=2)
    out.wcs.ctype = ['RA---TAN', 'DEC--TAN']; out.wcs.crval = [ra0, dec0]
    out.wcs.crpix = [NPIX / 2 + 0.5, NPIX / 2 + 0.5]; out.wcs.cdelt = [-PIX / 3600, PIX / 3600]  # East left
    yy, xx = np.mgrid[0:NPIX, 0:NPIX]
    ra, dec = out.pixel_to_world_values(xx, yy)
    x, y = w.world_to_pixel_values(ra, dec)
    return map_coordinates(np.nan_to_num(sci), [y, x], order=1, cval=0.0), out, mjd


def panel(ax, img, wcs, title, measured, cats):
    from astropy.visualization import AsinhStretch, ImageNormalize, ManualInterval
    from scipy.ndimage import gaussian_filter
    disp = gaussian_filter(img, 1.0)  # display only
    c0, c1 = int(NPIX * 0.25), int(NPIX * 0.75)
    core = disp[c0:c1, c0:c1]
    lo, hi = np.percentile(core[core != 0], [5, 99.9])
    ax.imshow(disp, origin='lower', cmap='gray_r', norm=ImageNormalize(disp, interval=ManualInterval(lo, hi), stretch=AsinhStretch(0.5)))
    x, y = (float(v) for v in wcs.world_to_pixel_values(*measured))
    g, L = 0.18 / PIX, 0.28 / PIX
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        ax.plot([x + dx * g, x + dx * (g + L)], [y + dy * g, y + dy * (g + L)], color='#c62828', lw=1.8)
    for pos, style in cats:
        cx, cy = wcs.world_to_pixel_values(*pos)
        ax.plot(float(cx), float(cy), **style)
    bar = 1.0 / PIX
    ax.plot([0.05 * NPIX, 0.05 * NPIX + bar], [0.06 * NPIX] * 2, color='#d4a017', lw=2.5)
    ax.text(0.05 * NPIX, 0.09 * NPIX, '1"', color='#d4a017', fontsize=9, fontweight='bold')
    cx, cy, Lc = 0.89 * NPIX, 0.11 * NPIX, 0.5 / PIX
    ax.annotate('', xy=(cx, cy + Lc), xytext=(cx, cy), arrowprops=dict(color='#1565c0', width=1.2, headwidth=6))
    ax.annotate('', xy=(cx - Lc, cy), xytext=(cx, cy), arrowprops=dict(color='#1565c0', width=1.2, headwidth=6))
    ax.text(cx - 0.015 * NPIX, cy + Lc + 0.02 * NPIX, 'N', color='#1565c0', fontsize=9, fontweight='bold')
    ax.text(cx - Lc - 0.05 * NPIX, cy - 0.015 * NPIX, 'E', color='#1565c0', fontsize=9, fontweight='bold')
    ax.set_title(title, fontsize=9); ax.set_xticks([]); ax.set_yticks([])


def save_webp(fig, path, size=(512, 512)):
    from PIL import Image
    png = path.replace('.webp', '.png')
    fig.savefig(png, dpi=150)
    im = Image.open(png).convert('RGB').resize(size, Image.LANCZOS)
    im.save(path, 'WEBP', quality=82); os.remove(png)
    n = os.path.getsize(path)
    if n > 150_000:
        raise SystemExit(f'{path}: {n} bytes exceeds the Skydex 150 KB limit')
    return n


def main():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    ap = argparse.ArgumentParser()
    ap.add_argument('--results', required=True); ap.add_argument('--cache', required=True); ap.add_argument('--assets', required=True)
    a = ap.parse_args()
    R = json.load(open(a.results))
    os.makedirs(a.assets, exist_ok=True)
    ref = R['jwst_reference_position']
    centre = (ref['ra'], ref['dec'])
    epochs = []
    for lab in ('hst_2009', 'hst_2010_2012'):
        tie = R['hst'][lab]['tie']
        if not tie.get('ok'):
            raise SystemExit(f'{lab}: tie failed in results.json, cannot mark the measured position')
        epochs.append((lab, os.path.join(a.cache, f'{lab}_stack_drz.fits'), tuple(tie['target_A']),
                       'HST WFC3/IR stack'))
    epochs.append(('jwst_2023', JWST_REF[0], (ref['ra'], ref['dec']), f'JWST NIRCam {JWST_REF[1]}'))
    cats = [((YD9['ra'], YD9['dec']), dict(marker='+', ms=7, color='#2e7d32', mew=1.2)),
            ((TARGET['ra'], TARGET['dec']), dict(marker='x', ms=6, color='#6a1b9a', mew=1.2))]
    imgs = []
    for lab, src, meas, inst in epochs:
        img, w, mjd = north_up(src, *centre)
        if lab.startswith('hst'):
            st = R['hst'][lab]['stack']
            date = iso_date(st['mjd_start']) if abs(st['mjd_end'] - st['mjd_start']) < 2 else f"{iso_date(st['mjd_start'])[:7]} to {iso_date(st['mjd_end'])[:7]}"
        else:
            date = iso_date(mjd)
        imgs.append((lab, img, w, f'{inst} · {date}', meas))
    sizes = {}
    names = {'hst_2009': 'blink_2009.webp', 'hst_2010_2012': 'blink_2011.webp', 'jwst_2023': 'blink_2023.webp'}
    for lab, img, w, title, meas in imgs:
        fig, ax = plt.subplots(figsize=(4.0, 4.0))
        panel(ax, img, w, title + f' · {FOV_ARCSEC:g}" N up E left', meas, cats)
        fig.tight_layout()
        sizes[names[lab]] = save_webp(fig, os.path.join(a.assets, names[lab]))
        if lab == 'jwst_2023':
            fig2, ax2 = plt.subplots(figsize=(4.0, 4.0))
            panel(ax2, img, w, title + f' · {FOV_ARCSEC:g}" N up E left', meas, cats)
            fig2.tight_layout(); sizes['cutout.webp'] = save_webp(fig2, os.path.join(a.assets, 'cutout.webp')); plt.close(fig2)
        plt.close(fig)
    fig, axs = plt.subplots(1, 3, figsize=(11.5, 4.3))
    for ax, (lab, img, w, title, meas) in zip(axs, imgs):
        panel(ax, img, w, title, meas, cats)
    fig.suptitle(f'JADES-GS-BD-23 = [LBW2011] ERS.YD9 · {FOV_ARCSEC:g}" field centred on the 2023 position, N up, E left · '
                 'red ticks: position measured in that image · green +: ERS.YD9 catalogue · purple x: JADES catalogue', fontsize=8)
    fig.tight_layout()
    sizes['three_epoch.webp'] = save_webp(fig, os.path.join(a.assets, 'three_epoch.webp'), size=(1200, 450))
    plt.close(fig)
    for k, v in sizes.items():
        print(f'{k}: {v} bytes')


if __name__ == '__main__':
    main()
