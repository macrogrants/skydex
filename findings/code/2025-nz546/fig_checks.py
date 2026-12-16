# Figure: (a,b) joint-fit residuals; (c) Rubin template with alert and static source; (d) PSF broadening vs S/N
import json, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
B, O, A, G, T2 = '#257de0', '#f47230', '#00b894', '#666666', '#191919'
F = json.load(open('./work/fit_nz546.json'))['rubin+decam+alert']
R = F['resid']
fig = plt.figure(figsize=(11, 6.2), dpi=110)
gs = fig.add_gridspec(2, 3, width_ratios=[1.35, 1, 1], hspace=0.42, wspace=0.32)
groups = [('Rubin 2025 (MPC)', lambda r: r['src'] == 'MPC', B, 'o'), ('DECam 2019 (NSC DR2)', lambda r: r['src'] == 'DECam', O, 's'), ('Rubin 2026 alert', lambda r: r['src'] == 'alert', A, 'D')]
for k, (key, lab) in enumerate([('dra', 'O−C  RA·cosδ (″)'), ('ddec', 'O−C  Dec (″)')]):
    ax = fig.add_subplot(gs[k, 0])
    for name, sel, col, mk in groups:
        rr = [r for r in R if sel(r)]
        t = Time([r['t'].rstrip('Z') for r in rr], format='isot', scale='utc').decimalyear
        ax.errorbar(t, [r[key] for r in rr], yerr=[r['sra' if key == 'dra' else 'sdec'] for r in rr], fmt=mk, ms=6, color=col, mec='white', mew=1, elinewidth=1.2, capsize=0, label=name)
    ax.axhline(0, color=G, lw=0.8, zorder=0); ax.set_ylim(-0.9, 0.9); ax.set_ylabel(lab, fontsize=9)
    ax.tick_params(labelsize=8); [s.set_visible(False) for s in (ax.spines['top'], ax.spines['right'])]
    if k == 0:
        ax.set_title('Joint-fit residuals, 17 positions (χ² 5.3, 28 dof)', fontsize=9.5, loc='left')
        ax.legend(fontsize=7.5, frameon=False, loc='lower right', ncol=1)
# template cutout
H = fits.open('./work/fink/alert_Template.fits'); Hd = fits.open('./work/fink/alert_Difference.fits'); w = WCS(H[0].header)
bc = json.load(open('./work/blend_check.json'))
for j, (HH, title) in enumerate([(Hd, 'Rubin difference (z, 2026-07-06)'), (H, 'Rubin template (z)')]):
    ax = fig.add_subplot(gs[0, 1 + j])
    im = HH[0].data; v = np.nanpercentile(im, [2, 99.5])
    ax.imshow(im, origin='lower', cmap='gray_r', vmin=v[0], vmax=v[1])
    xa, ya = w.world_to_pixel_values(302.2995258712, -27.9672674665)
    xt, yt = w.world_to_pixel_values(bc['template_free']['ra'], bc['template_free']['dec'])
    ax.add_patch(plt.Circle((xa, ya), 3.2, fill=False, color=A, lw=1.6))
    ax.plot([xt], [yt], marker='+', ms=12, mew=1.6, color=O)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_title(title, fontsize=9.5, loc='left')
    if j == 1:
        ax.text(0.03, 0.04, 'circle: alert position\n+: static source, z≈23.1,\n   0.8″ away', transform=ax.transAxes, fontsize=7.5, color=T2, va='bottom', bbox=dict(fc='white', ec='none', alpha=0.8, pad=1.5))
    # 1" scale bar
    sc = abs(np.linalg.det(w.pixel_scale_matrix)) ** 0.5 * 3600
    ax.plot([2, 2 + 1 / sc], [27, 27], color=T2, lw=2); ax.text(2 + 0.5 / sc, 25.6, '1″', fontsize=7.5, color=T2, va='top', ha='center', bbox=dict(fc='white', ec='none', alpha=0.8, pad=0.5))
# broadening
ax = fig.add_subplot(gs[1, 1:])
Bd = json.load(open('./work/broaden.json'))
for lab0, col, mk in [('known asteroid', B, 'o'), ('unassoc.', G, 'v'), ('NZ546', A, 'D')]:
    rr = [b for b in Bd if b['label'].startswith(lab0 if lab0 != 'NZ546' else 'NZ546')]
    ax.errorbar([b['snr'] for b in rr], [b['best_sigma_pix'] for b in rr], yerr=[[b['best_sigma_pix'] - b['lo'] for b in rr], [b['hi'] - b['best_sigma_pix'] for b in rr]], fmt=mk, ms=7, color=col, mec='white', mew=1, elinewidth=1.2,
                label={'known asteroid': 'known asteroids, same exposure', 'unassoc.': 'other new transients, same exposure', 'NZ546': '2026 alert (NZ546)'}[lab0])
ax.set_xscale('log'); ax.set_xlabel('alert S/N', fontsize=9); ax.set_ylabel('extra blur beyond pipeline PSF (pix)', fontsize=9)
ax.set_ylim(-0.2, 2.2); ax.tick_params(labelsize=8); [s.set_visible(False) for s in (ax.spines['top'], ax.spines['right'])]
ax.set_title('Known asteroids in the same exposure are also broader than the PSF model', fontsize=9.5, loc='left')
ax.legend(fontsize=7.5, frameon=False, loc='upper right')
fig.savefig('./work/checks.png', bbox_inches='tight', dpi=110)
from PIL import Image
Image.open('./work/checks.png').convert('RGB').save('./work/checks.webp', quality=82, method=6)
import os; print(os.path.getsize('./work/checks.webp'))
