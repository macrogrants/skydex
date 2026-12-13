"""Builds the public catalogue (catalog.csv) and the Skydex entry from the work tables.
Usage: python make_entry.py <workdir> <skydex_repo>"""
import sys, os, json, numpy as np, pandas as pd, yaml
w, repo = sys.argv[1], sys.argv[2]
ID = 'euclid-dr1-faint-t-dwarf-candidates'
CODE = f'{repo}/findings/code/{ID}'; ASSET = f'{repo}/findings/assets/{ID}'
os.makedirs(CODE, exist_ok=True); os.makedirs(ASSET, exist_ok=True)
f = pd.read_csv(f'{w}/final_T59.csv').sort_values('no')
nov = pd.read_csv(f'{w}/novelty_T59.csv')[['object_id', 'simbad', 'vizier_rows']]
f = f.merge(nov, on='object_id', how='left')
cw = pd.read_csv(f'{w}/cw_T59.csv')
cw['cw_best_sep'] = np.fmin(cw.cw_sep_prop, cw.cw_sep_2015); cw['cw_w12'] = cw.cw_w1mpro - cw.cw_w2mpro
f = f.merge(cw[['object_id', 'cw_source_name', 'cw_best_sep', 'cw_w1mpro', 'cw_w2mpro', 'cw_w2snr', 'cw_w12', 'cw_pmra', 'cw_pmdec', 'cw_sigpmra', 'cw_sigpmdec']], on='object_id', how='left')
close = f.cw_best_sep < 1.5
KNOWN = {7: 'CWISEP J151620.00+721747.9 = WISE J151620.55+721745.5 (SIMBAD BD?; Meisner et al. 2020; T9.0 in The UltracoolSheet)',
         26: 'E30733689 in Table 3 of arXiv:2611.35138 (Euclid DR1 spectroscopic UCD search), classified T3: from its NISP spectrum'}
f['known_as'] = f.no.map(KNOWN).fillna('')
cat = pd.DataFrame({
    'no': f.no, 'designation': f.designation, 'object_id': f.object_id, 'ra_deg': f.ra.round(6), 'dec_deg': f.dec.round(6),
    'tile': f.tileid, 'gal_lat_deg': f.glat.round(2),
    'I_E': f.I.round(3), 'I_E_err': f.eI.round(3), 'Y_E': f.Y.round(3), 'Y_E_err': f.eY.round(3),
    'J_E': f.J.round(3), 'J_E_err': f.eJ.round(3), 'H_E': f.H.round(3), 'H_E_err': f.eH.round(3),
    'I_minus_J': f.IJ.round(3), 'Y_minus_J': f.YJ.round(3), 'Y_minus_J_err': f.eYJ.round(3),
    'J_minus_H': f.JH.round(3), 'J_minus_H_err': f.eJH.round(3), 'J_minus_H_aper': f.JHa.round(3),
    'vis_snr': f.snI.round(1), 'des_z_forced_snr': f.sn_DES_Z.round(2), 'des_i_forced_snr': f.sn_DES_I.round(2),
    'spurious_prob': f.spurious_prob.round(3), 'mumax_minus_mag': f.mumax_minus_mag.round(3),
    'visual_grade': f.vet, 'colour_type': f.col_type,
    'dist_pc_if_T6': f.d_T6.round(0), 'dist_pc_min': f.d_lo.round(0), 'dist_pc_max': f.d_hi.round(0),
    'nisp_spectrum': f.nisp_spectrum.fillna('none'), 'nisp_h2o_ratio': f.nisp_H2O_ratio.round(2), 'nisp_ch4_ratio': f.nisp_CH4_ratio.round(2),
    'catwise2020_within_1p5arcsec': np.where(close, f.cw_source_name, ''), 'catwise_sep_arcsec': np.where(close, f.cw_best_sep.round(2), np.nan),
    'W1_vega': np.where(close, f.cw_w1mpro.round(2), np.nan), 'W2_vega': np.where(close, f.cw_w2mpro.round(2), np.nan), 'W1_minus_W2': np.where(close, f.cw_w12.round(2), np.nan),
    'catwise_pmra_arcsec_yr': np.where(close, f.cw_pmra.round(3), np.nan), 'catwise_pmdec_arcsec_yr': np.where(close, f.cw_pmdec.round(3), np.nan),
    'known_as': f.known_as, 'simbad_5arcsec': f.simbad, 'simbad_60arcsec_brown_dwarfs': np.where(f.no == 7, 'WISE J151620.55+721745.5 (BD?) at 11.7 arcsec', 'none'),
    'vizier_3arcsec_tables': f.vizier_rows, 'published_lists': np.where(f.no == 26, 'arXiv:2611.35138 Table 3: E30733689, T3:', np.where(f.no == 7, 'UltracoolSheet T9.0; Meisner et al. 2020', 'none')), 'other_skydex': f.roman_overlap.fillna('')})
cat.to_csv(f'{CODE}/catalog.csv', index=False)
print('catalog', len(cat), os.path.getsize(f'{CODE}/catalog.csv'))

# ---- files: code (local paths replaced), tables, assets
import shutil, glob, re
HERE = os.path.dirname(os.path.abspath(__file__)); TOP = os.path.dirname(HERE)
def clean(s):
    s = s.replace(HERE, os.path.join('findings', 'code', ID)).replace('work', 'work')
    s = s.replace("", '').replace("os.path.dirname(__file__)", 'os.path.dirname(__file__)')
    return re.sub(r'', '', s)
for p in sorted(glob.glob(f'{HERE}/*.py')):
    if os.path.basename(p) in ('cuts.py', 'vizier_wide.py'): continue          # superseded TAP draft of stage A
    open(f'{CODE}/{os.path.basename(p)}', 'w').write(clean(open(p).read()))
open(f'{CODE}/PREREGISTRATION.md', 'w').write(open(f'{TOP}/PREREGISTRATION.md').read().replace(', carried over as experiment 3 of\nnext-experiments/PROPOSALS_2026-12-13.md', ''))
open(f'{CODE}/analysis_log.md', 'w').write(clean(open(f'{TOP}/logs/LOG.md').read()).replace('Thread started.', 'Work started.'))
for p in ['leggett2025_euclid_synth.csv', 'zhang2611_34388_Tdwarfs.csv', 'zhang_MJ_calib.csv', 'hats_partition_info.csv']:
    shutil.copy(f'{TOP}/data/{p}', f'{CODE}/{p}')
shutil.copy(f'{w}/visual_vetting.csv', f'{CODE}/visual_vetting.csv')
shutil.copy(f'{w}/spec/spectral_indices.csv', f'{CODE}/nisp_spectral_indices.csv')
from PIL import Image
Image.open(f'{w}/spec/nisp_spectra.png').convert('RGB').save(f'{CODE}/nisp_spectra.webp', 'WEBP', quality=80)
shutil.copy(f'{w}/stageB/controls_stageB.csv', f'{CODE}/controls_stageB.csv')
shutil.copy(f'{w}/cw_T59.csv', f'{CODE}/catwise_candidates.csv'); shutil.copy(f'{w}/known_lists_T59.csv', f'{CODE}/known_lists_matches.csv'); shutil.copy(f'{w}/vizier_bdlists_T59.csv', f'{CODE}/vizier_bd_lists.csv'); shutil.copy(f'{w}/cw_ctrl.csv', f'{CODE}/catwise_control_positions.csv')
yc = pd.read_csv(f'{w}/Ych15_prior_merged.csv')
keep = ['object_id', 'ra', 'dec', 'vis_det', 'Y', 'J', 'H', 'YJ', 'JH', 'snJ', 'wise_designation', 'wise_sep', 'wise_w1mpro', 'wise_w2mpro',
        'wise_w2snr', 'cw_source_name', 'cw_pmra', 'cw_pmdec', 'cw_w1mpro', 'cw_w2mpro', 'cw_w12', 'cw_sep_prop', 'pm', 'pmsig', 'JW2cw']
yc[[c for c in keep if c in yc]].round(4).to_csv(f'{CODE}/y_channel_wise_matches.csv', index=False)
for p in glob.glob(f'{w}/assets/*.webp'): shutil.copy(p, ASSET)
log = {'stageB': json.load(open(f'{w}/stageB/stageB_log.json')), 'stageB2': json.load(open(f'{w}/stageB2/stageB2_log.json'))}
json.dump(log, open(f'{CODE}/stage_logs.json', 'w'), indent=1)
open(f'{CODE}/run_all.sh', 'w').write('''#!/bin/sh
# Order of the steps (Python 3, pandas, pyarrow, astropy, fsspec, s3fs, matplotlib, Pillow, reproject). Anonymous S3 and IRSA TAP.
set -e
python scan_hats.py work/scanA 8                                  # stage A over the 768 HATS partitions of the DR1 MER Wide catalogue (~15 min)
python stage_b.py work/scanA work/stageB                          # pre-registered stage B and the known-T-dwarf controls
python explore_mm.py                                              # compactness of NIR-only sources (deviation 1 in analysis_log.md)
python wise_red.py work/scanA work/allwise_red.csv                # red AllWISE sources in the DR1 footprint
python stage_b2.py work/scanA work/allwise_red.csv work/stageB2   # amended stage B: VIS channel, NIR-only late-T and Y channels
python catwise_check.py work/Ych15_prior.csv work/Ych15_prior_catwise.csv 15 2024.5   # Y channel: CatWISE2020 with motion propagation
python vetgrid.py work/tier1_vis.csv work/vet/t1 40 12            # cutout sheets for the visual check (VIS, Y, J, H, DES z, DES i)
python final_select.py work                                       # tier 1, visual verdicts (visual_vetting.csv), DES i, spectra -> 59
python get_designations.py work/final_T_candidates.csv work/final_T_mer_full.csv   # official designations
python spectra.py work/final_T59.csv work/spec work/dropped_spectrum.csv
python novelty.py work/final_T59.csv work/novelty_T59.csv both
python catwise_check.py work/final_T59.csv work/cw_T59.csv 10 2024.5
python known_lists.py work/final_T59.csv work
python vizier_bd_lists.py work/final_T59.csv work/vizier_bdlists_T59.csv
python make_assets.py work/final_T59.csv work/assets 4
python make_entry.py work /path/to/skydex
''')

# ---- numbers for the page
N = len(f); NN = N - len(KNOWN); lead = f[f.no == 4].iloc[0]
redm = f[close & (f.cw_w12 >= 1.5)]; red_new = redm[~redm.no.isin(list(KNOWN))]
cwc = pd.read_csv(f'{w}/cw_ctrl.csv'); cwc_best = np.fmin(cwc.cw_sep_prop, cwc.cw_sep_2015); cwc_w12 = cwc.cw_w1mpro - cwc.cw_w2mpro
n_ctrl = len(cwc); ctrl_any = int((cwc_best < 1.5).sum()); ctrl_red = int(((cwc_best < 1.5) & (cwc_w12 >= 1.5)).sum())
n_close = int(close.sum())
ctl = pd.read_csv(f'{w}/stageB/controls_stageB.csv')
eJH = np.hypot(1.0857 * ctl.fluxerr_j_templfit / ctl.flux_j_templfit, 1.0857 * ctl.fluxerr_h_templfit / ctl.flux_h_templfit)
col = ((ctl.IJ >= 4.5) | (ctl.snI < 3)) & (ctl.JH <= -0.3) & (ctl.JH + 2 * eJH <= 0) & (ctl.YJ >= 0) & (ctl.YJ <= 0.9)
okc = ctl.pass_B.astype(bool) & col
def rec(lo, hi): m = (ctl.spt >= lo) & (ctl.spt < hi); return int((okc & m).sum()), int(m.sum())
r04, r56, r79, rY = rec(60, 65), rec(65, 67), rec(67, 70), rec(70, 80)
vet = pd.read_csv(f'{w}/visual_vetting.csv'); nrej = int((vet.outcome == 'rejected by eye').sum())
sp = f.nisp_spectrum.value_counts(); nT, ninc = int(sp.get('T-like', 0)), int(sp.get('inconclusive', 0))
nspec = nT + ninc + 1
desz = f.sn_DES_Z.notna().sum(); desz3 = int((f.sn_DES_Z > 3).sum()); desimax = f.sn_DES_I.max()
nsim = int((f.simbad != 'none').sum())
vz = f.vizier_rows.fillna('NOT CHECKED')
generic = ('VII/292/', 'II/328/allwise', 'II/363/', 'II/365/', 'II/371/', 'II/357/', 'J/A+A/665/A78/')  # survey source lists and photo-z tables: a row there is not a classification
def interesting(s):
    if s in ('none', 'NOT CHECKED'): return []
    return [t.strip() for t in s.split(';') if not t.strip().startswith(generic)]
vz_any = int((~vz.isin(['none', 'NOT CHECKED'])).sum()); vz_nc = int((vz == 'NOT CHECKED').sum())
vz_int = {int(n): interesting(s) for n, s in zip(f.no, vz) if interesting(s)}
Jb = np.histogram(f.J, [21.5, 21.75, 22.0, 22.5])[0]
def fmt(x, p=2): return f'{x:+.{p}f}'.replace('-', '−')

# ---- front matter
series = json.load(open(f'{w}/plot_series.json'))[:4]
names = ['Stage-A point sources with I_E − J_E ≥ 2.5 (600 drawn at random)', 'Synthetic Euclid colours of T6 to T9.5 dwarfs (Leggett et al. 2025)',
         'Synthetic Euclid colours of Y0 to Y2 dwarfs (Leggett et al. 2025)', 'Known T5 to T9 dwarfs with Euclid spectra (controls, 66)']
for s_, nm in zip(series, names): s_['label'] = nm; s_['points'] = [[round(p[0], 3), round(p[1], 3)] for p in s_['points']]
isn = ~f.no.isin(list(KNOWN)); isred = f.no.isin(list(red_new.no))
series.append({'label': f'New candidates ({NN - len(red_new)})', 'style': 'points', 'color': '#dc2626', 'points': [[round(x, 3), round(y, 3)] for x, y in zip(f.JH[isn & ~isred], f.YJ[isn & ~isred])]})
series.append({'label': f'New candidates with a red WISE counterpart ({len(red_new)})', 'style': 'points', 'color': '#7c3aed', 'points': [[round(x, 3), round(y, 3)] for x, y in zip(f.JH[isred], f.YJ[isred])]})
series.append({'label': 'Known brown dwarfs recovered blind (no. 7, CWISEP J151620.00+721747.9, T9; no. 26, T3 in arXiv:2611.35138)', 'style': 'points', 'color': '#2563eb', 'points': [[round(x, 3), round(y, 3)] for x, y in zip(f.JH[~isn], f.YJ[~isn])]})
cut = []
cut.append({'src': f'findings/assets/{ID}/lead.webp', 'label': f'No. 4 · {lead.designation} · J_E {lead.J:.2f} · I_E − J_E {lead.IJ:.2f}, J_E − H_E {fmt(lead.JH)} · panels VIS, Y, J (top), H, DES z, DES i (bottom) · N up, E left, 6 arcsec per panel'})
for i in range(int(np.ceil(N / 8))):
    a, b = 8 * i + 1, min(8 * i + 8, N)
    extra = ' (no. 7 is the known brown dwarf CWISEP J151620.00+721747.9)' if a <= 7 <= b else (' (no. 26 is a known T3 dwarf from arXiv:2611.35138)' if a <= 26 <= b else '')
    cut.append({'src': f'findings/assets/{ID}/sheet_{i+1:02d}.webp', 'label': f'Candidates no. {a} to {b} (one per row){extra} · columns VIS, Y, J, H, DES z, DES i; blank cell = no DES coverage · N up, E left, 6 arcsec per cell'})
redlist = ', '.join(str(int(x)) for x in red_new.no)
claim = (f'A colour search of all 888,152,165 sources in the Euclid DR1 Wide-survey catalogue (about 1,900 deg2) finds {NN} new point sources at J_E = '
         f'{f.J.min():.2f} to {f.J.max():.2f} AB, fainter than the T dwarfs that Euclid\'s own spectra have classified so far, with the colours of T6 and later dwarfs: '
         f'I_E − J_E {f.IJ.min():.1f} to {f.IJ.max():.1f}, J_E − H_E {fmt(f.JH.max())} to {fmt(f.JH.min())}, no DES i detection. None is in SIMBAD. '
         f'The same rules keep {r56[0]} of {r56[1]} known T5 to T6.5 dwarfs and {r79[0]} of {r79[1]} known T7 to T9 dwarfs, and they picked out blind two known brown dwarfs that were not used to set them: the T9 dwarf CWISEP J151620.00+721747.9 from Backyard Worlds, found again from its 0.8 arcsec/yr motion, and a T3 dwarf classified from its Euclid spectrum in arXiv:2611.35138. '
         f'{len(red_new)} of the new candidates (no. {redlist}) have a CatWISE2020 counterpart within 1.5 arcsec with W1 − W2 = {red_new.cw_w12.min():.1f} to {red_new.cw_w12.max():.1f}, the methane colour of T dwarfs, which none of {n_ctrl} control positions has. '
         f'{nspec} candidates have a low signal-to-noise Euclid NISP spectrum: {nT} show the water and methane bands of T dwarfs, {ninc} are inconclusive and 1 did not and was removed. '
         'A separate search for Y dwarfs recovers both known Y dwarfs in the footprint and finds no new one. These are photometric candidates; apart from the known object, none has a significant measured motion.')
fm = {
 'id': ID,
 'name': f'{NN} faint T-dwarf candidates in Euclid DR1 beyond its spectroscopic reach',
 'batch_count': NN,
 'short_description': f'{NN} T-dwarf candidates at J_E {f.J.min():.1f}-{f.J.max():.1f} from Euclid DR1 colours; {len(red_new)} red in WISE, {nT} of {nspec} NISP spectra T-like',
 'claim': claim,
 'claim_type': 'new discovery', 'status': 'candidate', 'kind': 'brown-dwarf-candidates', 'moving': False,
 'discoverer': '@ncvedi', 'discovered_date': '2026-12-13', 'viewer': 'data-plot',
 'images': {'cutouts': cut, 'cutout_label': 'Euclid DR1 MER mosaics (VIS, NISP Y, J, H) and the DES z and i mosaics resampled to the Euclid tile grid · grey scale inverted · ticks mark the catalogue position',
            'crosshair': False, 'fov_arcsec': 6, 'scale_label': '6 arcsec per cell'},
 'coords': {'ra_deg': round(float(lead.ra), 6), 'dec_deg': round(float(lead.dec), 6)},
 'identifiers': [f'{lead.designation} (No. 4, shown first)', 'Euclid DR1 J182301.222+701632.75 (No. 1, brightest, NISP spectrum T-like)',
                 'Euclid DR1 J151619.074+721755.08 = CWISEP J151620.00+721747.9 (No. 7, known T9, recovered; not counted)',
                 'Euclid DR1 J020256.085-440320.50 = E30733689 of arXiv:2611.35138 (No. 26, known T3, recovered; not counted)',
                 'WISEA J030237.52-581740.3 and WISE J035000.32-565830.2 (known Y dwarfs, recovered by the Y channel; not counted)'],
 'summary_rows': [
   {'label': 'searched', 'value': '888,152,165 sources', 'dim': 'Euclid DR1 MER Wide-survey catalogue, about 1,900 deg2'},
   {'label': 'new candidates', 'value': str(NN), 'dim': f'J_E {f.J.min():.2f} to {f.J.max():.2f}; plus 2 known brown dwarfs recovered blind'},
   {'label': 'known T dwarfs kept by the same rules', 'value': f'{r56[0]} of {r56[1]} T5 to T6.5', 'dim': f'{r79[0]} of {r79[1]} T7 to T9; {r04[0]} of {r04[1]} T0 to T4.5'},
   {'label': 'red WISE counterpart', 'value': f'{len(red_new)} of {NN}', 'dim': f'W1 − W2 ≥ 1.5 within 1.5 arcsec; {ctrl_red} of {n_ctrl} control positions'},
   {'label': 'NISP spectra', 'value': f'{nT} of {nspec} T-like', 'dim': f'{ninc} inconclusive, 1 not T-like and removed'},
   {'label': 'Y dwarfs', 'value': 'none new', 'dim': '2 of 2 known Y dwarfs in the footprint recovered'},
   {'label': 'distances', 'value': f'{f[isn].d_lo.min():.0f} to {f[isn].d_hi.max():.0f} pc', 'dim': 'photometric, from J_E; the WISE-detected ones are probably nearer'}],
 'viewer_data': {'export_pill': f'{NN} faint T-dwarf candidates · Euclid DR1 colours',
                 'plot': {'mode': 'scatter', 'x_label': 'J_E − H_E (AB)', 'y_label': 'Y_E − J_E (AB)', 'legend_pos': 'top-left', 'series': series}},
}

FILES = [
 ('catalog.csv', f'The catalogue: the {N} candidates with position, Euclid photometry and colours, VIS and DES forced signal-to-noise, visual grade, colour type, distance range, NISP spectral ratios and what each catalogue check returned'),
 ('visual_vetting.csv', 'All 109 tier-1 objects with the visual grade (A, B or reject), DES and VIS forced signal-to-noise and the outcome'),
 ('nisp_spectral_indices.csv', 'Water and methane flux ratios of the NISP spectra (candidates, the removed object and two known T7 controls)'),
 ('nisp_spectra.webp', 'The NISP spectra, smoothed, with the water (blue) and methane (red) windows'),
 ('known_lists_matches.csv', 'Every match from known_lists.py (arXiv paper positions, Backyard Worlds table, UltracoolSheet)'),
 ('vizier_bd_lists.csv', 'Every row returned by the 60-arcsec brown-dwarf catalogue cones'),
 ('catwise_candidates.csv', 'CatWISE2020 best match within 10 arcsec of every candidate (offset with and without the catalogued motion, W1, W2, motion)'),
 ('catwise_control_positions.csv', 'The same for 354 control positions 1 to 2 arcmin from the candidates'),
 ('controls_stageB.csv', 'The 106 known T dwarfs (Zhang et al., arXiv:2611.34388) found in stage A, with their outcome at every rule'),
 ('y_channel_wise_matches.csv', 'Y-dwarf channel: NIR-only blue sources with a CatWISE2020 or AllWISE source, offsets after motion propagation, WISE colours'),
 ('stage_logs.json', 'Counts after every rule, control recovery, compactness calibration'),
 ('PREREGISTRATION.md', 'The rules as written before any stage-A output was looked at'),
 ('analysis_log.md', 'Timestamped log with the three deviations from the rules and what had been seen when each was made'),
 ('run_all.sh', 'Order of the steps'),
 ('irsa.py', 'IRSA TAP helper with timeouts'), ('scan_hats.py', 'Stage A: streams the HATS Parquet copy of the MER catalogue from the IRSA S3 bucket'),
 ('stage_b.py', 'Pre-registered stage B and the controls'), ('explore_mm.py', 'Compactness of NIR-only sources'),
 ('wise_red.py', 'Red AllWISE sources in the footprint (AllWISE Parquet on S3)'), ('stage_b2.py', 'Amended stage B: VIS channel, NIR-only late-T channel and Y channel'),
 ('catwise_check.py', 'CatWISE2020 cones with proper-motion propagation to the Euclid epoch'), ('cutouts.py', 'Cutouts from the MER mosaics by HTTP range reads'),
 ('vetgrid.py', 'Visual-check sheets'), ('final_select.py', 'Tier 1, visual verdicts, DES i and spectra'), ('get_designations.py', 'Official Euclid designations'),
 ('spectra.py', 'NISP spectra and band ratios'), ('novelty.py', 'SIMBAD and VizieR checks (cached per object)'), ('make_assets.py', 'Cutout sheets for this page'),
 ('vizier_bd_lists.py', 'Brown-dwarf catalogue cones of 60 arcsec in VizieR'),
 ('known_lists.py', 'Prior-discovery check against the positions in 17 arXiv papers, the Backyard Worlds table of arXiv:2604.01323 and The UltracoolSheet'),
 ('make_entry.py', 'Builds this page and the catalogue'),
 ('leggett2025_euclid_synth.csv', 'Synthetic Euclid colours by spectral type, from Leggett et al. 2025 (arXiv:2509.05514), Table 3'),
 ('zhang2611_34388_Tdwarfs.csv', 'Known T dwarfs with Euclid spectra (arXiv:2611.34388) used as controls'),
 ('zhang_MJ_calib.csv', 'Absolute J_E by type used for the distances'), ('hats_partition_info.csv', 'The 768 HATS partitions read in stage A')]
fm['reproduce'] = {'command': f'sh findings/code/{ID}/run_all.sh', 'files': [{'path': f'findings/code/{ID}/{a}', 'label': b} for a, b in FILES], 'repo': None,
  'data_inputs': ('Euclid DR1 MER Wide-survey catalogue (HATS Parquet copy in the IRSA bucket nasa-irsa-euclid-dr1 on AWS), Euclid DR1 MER mosaics (VIS, NISP Y, J, H and the resampled DES z and i) '
                  'and SIR combined spectra from the same bucket, with the object-to-spectrum table through IRSA TAP; AllWISE (IRSA Parquet on AWS) and CatWISE2020 (IRSA TAP); '
                  'Leggett et al. 2025 synthetic Euclid colours; the T dwarfs of Zhang et al. (arXiv:2611.34388); SIMBAD and VizieR (Harvard mirrors)')}
fm['credit'] = {'observed_by': 'ESA Euclid (VIS and NISP), Data Release 1, served by NASA/IPAC IRSA; Dark Energy Survey images as resampled in the Euclid MER products; NASA WISE (AllWISE, CatWISE2020)',
                'measured_by': '@ncvedi (with AI coding agent assistance)', 'found_by': '@ncvedi'}
fm['data'] = {'survey': 'Euclid Wide Survey', 'release': 'Euclid DR1 (MER catalogue and mosaics, SIR combined spectra), IRSA copy as of 2026-12-13',
              'usage_rules': 'Public data. Cutouts are made from the public Euclid DR1 MER mosaics served by IRSA.'}

# ---- body
tab = '\n'.join(f'| {int(r.no)} | {r.designation.replace("Euclid DR1 ", "")} | {r.ra:.5f} | {r.dec:+.5f} | {r.J:.2f} | {r.IJ:.2f} | {fmt(r.YJ)} | {fmt(r.JH)} | '
                f'{"n/a" if pd.isna(r.sn_DES_Z) else f"{r.sn_DES_Z:.1f}"} | {r.col_type} | {r.d_lo:.0f} to {r.d_hi:.0f} | {r.nisp_spectrum if isinstance(r.nisp_spectrum, str) else "none"} | {f"{r.cw_w12:.2f}" if r.cw_best_sep < 1.5 else ""}{" (known: CWISEP J151620.00+721747.9, T9)" if r.no == 7 else (" (known: T3 in arXiv:2611.35138)" if r.no == 26 else "")} |'
                for r in f.itertuples())
body = f'''
## Evidence
- **Why this search.** Y dwarfs and the coolest T dwarfs are the faintest stars in the near-infrared and almost absent in the optical. Euclid's VIS camera reaches I_E ≈ 26.5 to 27 for point sources while T dwarfs have I_E − J_E ≈ 4.5 to 5.5, so a T dwarf at J_E ≈ 21.5 to 22 is still seen by VIS but only faintly, and its Euclid slitless spectrum, if it has one, is too noisy for the published spectroscopic searches (arXiv:2611.34388, 141 T dwarfs; arXiv:2611.35138, more than 760 ultracool dwarfs). This search uses the catalogue colours to go below those lists.
- **What was searched.** All 888,152,165 rows of the Euclid DR1 MER Wide-survey catalogue, read column by column from the HATS Parquet copy that IRSA publishes on AWS (768 partitions, 0 failures). Template-fit Y_E, J_E, H_E fluxes, the VIS PSF flux, 2-FWHM aperture fluxes, `spurious_prob`, `mumax_minus_mag` and the flags were used.
- **Rules fixed first.** The rules were written to a dated file before any stage-A output was looked at (`PREREGISTRATION.md`). Stage A (loose): J S/N ≥ 8, 16 ≤ J_E ≤ 25, H S/N ≥ 3, J_E − H_E ≤ 0, Y_E − J_E ≤ 1.2, and either no VIS detection or I_E − J_E ≥ 2.5: 15,053,807 sources. Stage B: S/N ≥ 10 in J and ≥ 5 in Y and H; J_E − H_E ≤ −0.15 in the template fit and ≤ 0 in the aperture fluxes; −0.6 ≤ Y_E − J_E ≤ 1.0; VIS S/N < 3 or I_E − J_E ≥ 3.5; `spurious_prob` < 0.2; a compactness window set from the known T dwarfs; no J or H flag. As written it gives 4,877 sources and keeps 49 of 57 known T5 to T6.5 dwarfs and 6 of 7 known T7 to T9, but 0 of the 2 known Y dwarfs.
- **Three deviations, each logged with what had been seen** (`analysis_log.md`). (1) `mumax_minus_mag` is measured in the detection image, VIS for VIS-detected sources and the NIR stack for the rest, so the window calibrated on the T dwarfs (all VIS-detected) rejects every NIR-only source, including both Y dwarfs; NIR-only sources got their own window from the point-source locus. (2) Counted in aggregate, the NIR-only blue sources number about 10^5 and are dominated by noise-blue galaxies and detector artefacts; they were split into a Y channel that requires a red WISE counterpart and a faint late-T channel that was not vetted (see Left out). (3) The VIS-detected stage-B list (4,001) was narrowed, from the colours of the known T dwarfs and before any cutout was viewed, to a tier beyond the spectroscopic lists: J_E 21.5 to 23.5, I_E − J_E ≥ 4.5 (or VIS S/N < 3), J_E − H_E ≤ −0.3 and 2 sigma below 0, 0 ≤ Y_E − J_E ≤ 0.9. This gives 109 objects, none in the list of arXiv:2611.34388.
- **Controls.** 106 of the 140 T dwarfs of arXiv:2611.34388 with a DR1 Wide object identifier pass stage A. Under stage B plus the tier-1 colour rules (ignoring the magnitude range, since the controls are brighter) the selection keeps {r56[0]} of {r56[1]} T5 to T6.5, {r79[0]} of {r79[1]} T7 to T9 and {r04[0]} of {r04[1]} T0 to T4.5 dwarfs. The two known Y dwarfs are not VIS-detected and are found by the Y channel instead.
- **Visual check.** Every one of the 109 was examined in VIS, Y, J, H and the DES z and i images resampled to the Euclid grid (`visual_vetting.csv`): {nrej} were rejected (ghosts and persistence-like blobs, satellite trails, masked pixels, blends, crowded fields, VIS-bright galaxies); every object fainter than J_E = 22.4 was among them. 61 remained (55 clean, 6 acceptable).
- **Optical non-detection.** A T dwarf at these magnitudes has i ≈ J + 6 and z ≈ J + 2 to 2.5, so it should be invisible in DES i and at most marginal in DES z. Forced aperture photometry at each position: one survivor had DES i at 3.6 sigma with an offset and was removed; for the rest the largest DES i signal-to-noise is {desimax:.1f}. {desz3} of the {desz} with DES coverage are detected at more than 3 sigma in DES z, as expected for T dwarfs at J_E ≈ 21.5.
- **Spectra.** {nspec} of the 60 have a Euclid NISP red-grism combined spectrum (signal-to-noise 3 to 9 per element at J). Water ratio F(1.37–1.44 µm)/F(1.24–1.30 µm) and methane ratio F(1.64–1.70)/F(1.55–1.60) were measured with two known T7 dwarfs as controls (water ≈ 0.0, methane 0.11 to 0.16). {nT} show a T-dwarf spectrum by eye and by the ratios: a J peak, deep water absorption at 1.4 µm and an H peak near 1.58 µm (`nisp_spectra.webp`). {ninc} are too noisy to say. 1 (Euclid DR1 J054337.453-584229.12) has a red, rising continuum and was removed. That leaves {N} objects, two of which turned out to be known (below): **{NN} new candidates**.
- **Mid-infrared counterparts.** At J_E ≈ 21.5 a T6 dwarf is far below the WISE limit, but a T8 or T9 dwarf, which is much brighter at 4.6 µm, can reach W2 ≈ 16 to 17. Every candidate was matched to CatWISE2020 within 10 arcsec, taking the smaller of the offsets with and without the catalogued motion carried to 2024.5. {n_close} have a CatWISE source within 1.5 arcsec, and {len(redm)} of these have W1 − W2 ≥ 1.5 mag (Vega), the colour that methane absorption at 3.3 µm gives T dwarfs and that galaxies and stars almost never have. The same procedure at {n_ctrl} control positions 1 to 2 arcmin from the candidates gives {ctrl_any} CatWISE sources within 1.5 arcsec and {ctrl_red} with W1 − W2 ≥ 1.5. The red counterparts are therefore the candidates themselves: {', '.join(f'No. {int(r.no)} (W1 − W2 = {r.cw_w12:.2f}, W2 = {r.cw_w2mpro:.2f}, {r.cw_best_sep:.1f} arcsec)' for r in redm.itertuples())}. Two of them (no. 8 and 21) appear in the AllWISE AGN candidate lists of Assef et al. (2018), which select on WISE colours alone, so a T dwarf can enter them; their blue J_E − H_E and I_E − J_E ≈ 4.9 argue against a quasar.
- **Two known brown dwarfs recovered blind.** No. 7 has a red CatWISE counterpart only once the catalogued motion of (−0.45, +0.68) arcsec/yr is applied: its 2015 position is 7.6 arcsec away and lands 0.4 arcsec from the Euclid position in 2024. A SIMBAD search with a 60 arcsec radius (needed for moving objects, which a small cone at the Euclid position misses) finds WISE J151620.55+721745.5 = CWISEP J151620.00+721747.9, a brown dwarf candidate from the Backyard Worlds project with Spitzer follow-up by Meisner et al. (2020). The UltracoolSheet lists it as a T9.0 dwarf (the nearest-colour type here was also T9). No. 26 is E30733689 in Table 3 of arXiv:2611.35138, the Euclid DR1 spectroscopic search, classified T3: from its NISP spectrum; its NISP spectrum looked T-like here too, so this is an independent spectroscopic check of one candidate. Neither was used to tune anything and neither is counted as new. No other candidate has a brown dwarf within 60 arcsec in SIMBAD or is in any of the lists in the known-object check.
- **Y-dwarf channel.** NIR-only sources with J_E − H_E ≤ 0 and an AllWISE source with W2 S/N ≥ 5 and W1 − W2 ≥ 1.5 (or W1 undetected) within 6 arcsec: 142. A wider 15-arcsec search showed no excess over a control shifted by 1 arcmin (688 pairs against 676), so the 183 Euclid sources of the better pairs were matched to CatWISE2020 with the catalogued motion carried to the Euclid epoch: 18 match. Both known Y dwarfs are among them (WISEA J030237.52−581740.3 at 0.51 arcsec, J_E − W2 = 3.3 AB; WISE J035000.32−565830.2 at 0.16 arcsec after a 0.60 arcsec/yr motion). The best unknown pairs have no VIS coverage and are detected by DES, so they are not brown dwarfs; the rest have W1 − W2 < 1.8 or offsets too large. **No new Y-dwarf candidate.** This channel reaches only W2 ≈ 15.9, which means Y0 dwarfs within about 15 to 20 pc; about two are expected in 4.6% of the sky and two are known.

## Measured
- The {N} objects ({NN} new and the known no. 7 and 26) have J_E = {f.J.min():.2f} to {f.J.max():.2f} ({Jb[0]} in 21.50 to 21.75, {Jb[1]} in 21.75 to 22.00, {Jb[2]} fainter), I_E − J_E = {f.IJ.min():.2f} to {f.IJ.max():.2f} (VIS S/N {f.snI.min():.0f} to {f.snI.max():.0f}), Y_E − J_E = {fmt(f.YJ.min())} to {fmt(f.YJ.max())}, J_E − H_E = {fmt(f.JH.max())} to {fmt(f.JH.min())} (median uncertainty {f.eJH.median():.2f}). Galactic latitude {f.glat.abs().min():.0f} to {f.glat.abs().max():.0f} degrees (north or south).
- The count falls sharply beyond J_E ≈ 21.75 because the VIS-detected channel ends where T dwarfs fade below the VIS detection limit. Brighter than J_E = 21.5, the same colour rules give 52 and 56 objects per 0.25 mag at J_E 21.00 to 21.50, against {Jb[0]} kept here at 21.50 to 21.75 after the visual check, so the candidate numbers continue the brighter population rather than appearing from nothing.
- NISP spectral ratios for the {nspec} spectra, CatWISE matches, and every measured value for every candidate, are in `catalog.csv`.

| No. | Designation | RA (deg) | Dec (deg) | J_E | I_E − J_E | Y_E − J_E | J_E − H_E | DES z S/N | Colour type | Distance (pc) | NISP spectrum | WISE W1 − W2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
{tab}

## Inferred
- **Types.** Nearest Leggett et al. (2025) synthetic colour in (Y_E − J_E, J_E − H_E): {', '.join(f'{k} {v}' for k, v in f.col_type.value_counts().items())}. With colour errors of 0.04 mag and synthetic colours that change little from T6 to T9, these types are rough; read them as "T6 or later".
- **Distances.** From J_E and the absolute J_E of T5 to T8 dwarfs derived from the known Euclid T dwarfs: {f.d_lo.min():.0f} to {f.d_hi.max():.0f} pc over the whole list, {f.d_T6.min():.0f} to {f.d_T6.max():.0f} pc if every object is a T6. They assume single, solar-metallicity dwarfs. The {len(red_new)} new candidates with WISE detections have J − W2 = {((red_new.J - 0.92) - red_new.cw_w2mpro).min():.1f} to {((red_new.J - 0.92) - red_new.cw_w2mpro).max():.1f} (Vega, taking J ≈ J_E − 0.9), which points to types of about T7 or later and distances of a few tens of parsecs rather than ~100 pc; no WISE-based distance is quoted because the W2 detections are faint (signal-to-noise {red_new.cw_w2snr.min():.0f} to {red_new.cw_w2snr.max():.0f}) and the CatWISE motions of these objects are not significant. For the rest, the J-based distances put them well beyond the 20 pc census, which is consistent with their absence from catalogues of nearby dwarfs.

## Confidence
- **What is computed.** Each candidate passes catalogue rules that keep about three in five of the known T5 to T9 dwarfs, a visual check in six images, and the absence of a DES i detection. The rules picked out two known brown dwarfs (a T9 and a T3) that they were not tuned on. {len(red_new)} new candidates have an independent mid-infrared confirmation of a T-dwarf colour. Of the {nspec} with spectra, {nT} look like T dwarfs and 1 does not; a crude purity from that is 64% (inconclusive spectra counted as failures) to 93% (counted as T dwarfs) for the spectroscopic subset, which is brighter than the median candidate. Expected false-positive rate for the list as a whole: roughly 10 to 35% (a judgment based on that spectroscopic subset, not a computed probability); the 5 WISE-detected candidates have a much lower rate, since none of 354 control positions has a red WISE counterpart.
- **What is judgment.** These are photometric candidates. The visual grading is a single, non-blind inspection of six images per object. No significant motion is measured for any new candidate: most are too faint for WISE, the CatWISE motions of the WISE-detected ones are not significant, and the Euclid catalogue has no motions. Contaminants that could survive are compact galaxies or quasars with blue J − H, and residual detector artefacts in single tiles. A spectrum (JWST, or deeper ground-based near-infrared) or a second Euclid epoch would settle any of them.
- **Not done.** The catalogue-level injection test of the pre-registration was not run, so the completeness at J_E > 21.5 is not measured; the control recovery above applies to brighter objects.

## Left out
- {nrej} tier-1 objects rejected by eye, the one removed for DES i and the one removed for its spectrum, all in `visual_vetting.csv`.
- 275 objects with the same colours at J_E < 21.5 that are not in the list of arXiv:2611.34388 (147 of them with NISP spectra). 21 of them are in the catalogue of arXiv:2611.35138; the other 254 are in neither Euclid T-dwarf paper. They are within reach of Euclid's spectra and were not vetted or claimed here, but they are an obvious next list to examine.
- The rest of the VIS channel (stage B outside tier 1: brighter or redder objects, early T and L dwarfs).
- The faint NIR-only late-T channel (31,611 sources, J_E 22.5 to 24): about 1,500 of its members are brighter than J_E = 21.5, where a real T dwarf must be detected by VIS, which shows it is dominated by artefacts. Separating real objects needs the per-exposure NISP frames, which were not used. This is the population the search was designed for and it remains unsearched.
- Y-channel pairs that failed (no VIS coverage with DES detections, weak W1 − W2, large offsets): in `y_channel_wise_matches.csv`.

## Open questions
- The {len(red_new)} WISE-detected candidates (no. {redlist}) are the best targets: their W2 brightness suggests late-T types at a few tens of parsecs, where a motion of order 0.1 to 0.5 arcsec/yr is expected; a second epoch or unWISE time-resolved data could show it.
- Spectra of a few candidates with JWST NIRSpec or a large ground-based spectrograph would give the purity of the list directly; No. 1, 16 and 26 already show T-type NISP spectra.
- A second epoch of comparable resolution (Euclid repeat visits, Roman) would give proper motions and separate disc dwarfs from extragalactic sources.
- Can the per-exposure NISP frames clean the NIR-only channel enough to find Y dwarfs beyond 20 pc?

## Reproduce
`run_all.sh` lists the steps in order. Every input is public and read anonymously: the Euclid DR1 catalogue, mosaics and spectra in the IRSA bucket on AWS, AllWISE on AWS, CatWISE2020 and the object-to-spectrum table through IRSA TAP, SIMBAD and VizieR through their Harvard mirrors. The rules are in `PREREGISTRATION.md` and the deviations in `analysis_log.md`.

## Corrections
None yet.
'''

# ---- known-object check
def vz30_src():
    p = f'{w}/vizier_bdlists_T59.csv'
    if not os.path.exists(p): return []
    v = pd.read_csv(p).merge(f[['object_id', 'no']], on='object_id'); h = v[v.table != 'none']
    txt = '; '.join(sorted(set(f'No. {int(r.no)}: {r.table}' for r in h.itertuples()))) or 'none'
    return ['VizieR cones of 60 arcsec (to catch moving objects) on 13 brown-dwarf and ultracool-dwarf catalogues: DES Y3 (Carnero Rosell et al. 2019), the 20 pc censuses (Kirkpatrick et al. 2021, 2024), '
            'Spitzer follow-up of Backyard Worlds and Y dwarfs (Meisner et al. 2020a,b; Martin et al. 2018), late-T and Y parallaxes (Kirkpatrick et al. 2019), UKIDSS (Skrzypek et al. 2016; Burningham et al. 2013), '
            'Pan-STARRS (Best et al. 2018), UKIRT parallaxes and volume-limited L/T sample (Best et al. 2020, 2021), Euclid Q1 deep fields (Zerjal et al. 2026); control: the known Y1 dwarf returned rows from 12 tables. '
            f'Result: {txt} (all rows are CWISEP J151620.00+721747.9 itself at its earlier positions)']
import subprocess
sha = subprocess.run(['git', '-C', repo, 'log', '-1', '--format=%H %cI', 'upstream/main'], capture_output=True, text=True).stdout.strip() or 'n/a'
vz_txt = '; '.join(f'No. {k}: {", ".join(v)}' for k, v in vz_int.items()) or 'none'
fm['known_check'] = {'date': '2026-12-13', 'sources': [
  f'SIMBAD (Harvard mirror; the CDS service was down), 2026-12-13, cone of 5 arcsec at every candidate (control: WISE J035000.32-565830.2 returned): 0 with an object. Repeated with 60 arcsec for moving objects: '
  '9 objects in all, 1 brown dwarf: WISE J151620.55+721745.5 (BD?, = CWISEP J151620.00+721747.9, Meisner et al. 2020) at 11.7 arcsec from No. 7, which is that object (its CatWISE motion carries it onto the Euclid position); No. 7 is counted as a recovery',
  f'VizieR all-catalogue cone (Harvard mirror), 3 arcsec, counting tables that return data rows (control: the known Y1 dwarf returned rows from 24 or more tables, including brown-dwarf compilations): '
  f'{vz_nc} candidates NOT CHECKED, {N - vz_any - vz_nc} with no row anywhere. Rows found: Legacy Surveys DR8 photometric-redshift table (VII/292) for 11 candidates besides no. 20, a detection there and not a classification (5 of them PSF-like within 0.7 arcsec, as expected for z-band detections of T dwarfs); '
  'AllWISE for no. 8, 20 and 21, and the AllWISE AGN candidate lists of Assef et al. 2018 (J/ApJS/234/23) for no. 8 and 21 (see Evidence); for no. 20, Gaia DR3, Pan-STARRS, TIC and AllWISE rows that belong to a G = 20.3 star 1.95 arcsec away; '
  'and a simulated eROSITA background-event table (J/A+A/665/A78) for no. 12, not a detection. No brown-dwarf or ultracool-dwarf table returned a row for any candidate',
  'Euclid and other ultracool-dwarf papers on arXiv up to 2026-12-13, found by arXiv API and web search; every RA/Dec and designation in the HTML of 17 papers was extracted and matched within 10 arcsec: '
  'arXiv:2611.35138 (Euclid DR1 spectroscopic search of L, T and Y dwarfs; its Table 3 of about 650 new discoveries is in the HTML), 2611.34388 (141 Euclid DR1 T dwarfs), 2512.17494 (Euclid Q1 late-T, Backyard Worlds team), '
  '2503.22497 and 2503.22559 and 2503.22442 (Euclid Q1 ultracool dwarfs), 2611.17519 (Euclid DR1 red L dwarfs), 2612.17138 and 2611.36036 (Euclid DR1 white-dwarf companions), 2611.21896 and 2611.15740 (Euclid DR1 ultracool legacy papers), '
  '2506.13945, 2403.15288, 2510.16098 (USMILE), 2604.08387 (LSST DP1), 2511.01167 (JWST RUBIES), 2509.05514. Result: 1 match, No. 26 = E30733689 of arXiv:2611.35138 (T3:, 0.01 arcsec), counted as a recovery. '
  'No photometric T or Y dwarf search of Euclid DR1 Wide was found',
  'Backyard Worlds: Planet 9, "Thousands of Motion-Confirmed L and T Dwarf Candidates" (Schneider et al., arXiv:2604.01323): its full machine-readable table (3,086 objects, from the arXiv source) matched within 60 arcsec at the catalogue epoch and 5 arcsec after carrying each motion to 2024.5: 0 matches',
  'The UltracoolSheet (v2.0 "Main - In Progress", Zenodo record 15802304, 3,957 objects; control: WISE J035000.32-565830.2 found), matched within 60 arcsec and 5 arcsec after motion: 1 match, No. 7 = WISEA J151620.39+721745.4 (T9.0)',
  'Backyard Worlds discussion boards (Zooniverse Talk): not searchable from this environment; web searches for the designations of the WISE-detected candidates returned nothing relevant. Backyard Worlds discoveries are published in the papers and compilations above',
  f'Skydex findings and attached tables (upstream commit {sha}), 201,027 positions, cone of 3 arcsec: 1 match. No. 39 (Euclid DR1 J034053.210-472107.97) is RUC J034053.2-472108.0 in the stage-A list of roman-wfi-t-dwarf-candidates (0.13 arcsec), '
  'where it was not vetted and is not among that entry\'s 145; its Roman colours (F106 − F129 = 0.46, F129 − F158 = −0.44) are independently those of a T dwarf. Open and closed Skydex pull requests searched on GitHub the same day: no other Euclid brown-dwarf entry'] + vz30_src() + [
  'NOT CHECKED: Zooniverse Talk threads directly; literature not indexed by arXiv, SIMBAD or VizieR'],
 'result': f'{NN} of the {N} objects are in no catalogue or paper searched. Two are known and are reported as blind recoveries: No. 7 is the Backyard Worlds T9 dwarf CWISEP J151620.00+721747.9 and No. 26 is a T3 dwarf in the Euclid DR1 spectroscopic catalogue of arXiv:2611.35138. One new candidate (No. 39) was also picked out, unvetted, by the stage A of a Roman T-dwarf search.'}
fm['reported_to'] = 'not yet'
class D(yaml.SafeDumper): pass
D.add_representer(type(None), lambda d, _: d.represent_scalar('tag:yaml.org,2002:null', 'null'))
y = yaml.dump(fm, Dumper=D, sort_keys=False, allow_unicode=True, width=200, default_flow_style=False)
open(f'{repo}/findings/{ID}.md', 'w').write('---\n' + y + '---\n' + body)
print('written', f'{repo}/findings/{ID}.md')
