"""Assemble the draft Skydex entry of the Roman LMC short-brightening search (program 1018) from body.md, text.json,
numbers.json, plot_series.json and survivors.csv.  The tables of the body are generated here from the result files
({{TABLE_...}} placeholders in body.md), and every {{key}} placeholder is filled from the flat dictionary printed
with --keys, so that no number in the entry is typed by hand.
usage (from the project root): python skydex/lmcshort/make_entry.py [--keys]"""
import json, sys, re, os
import numpy as np, pandas as pd, yaml
D = 'skydex/lmcshort/'
T = json.load(open(D + 'text.json'))                     # id, name, short_description, claim, claim_type, kind, summary_rows, known_check, figure captions
N = json.load(open(D + 'numbers.json'))
ID = T['id']; A = 'findings/assets/%s/' % ID; F = 'findings/code/%s/' % ID
series = json.load(open(D + 'plot_series.json'))


def sig(x, n=2):
    if x is None or not np.isfinite(x): return 'n/a'
    if x == 0: return '0'
    e = int(np.floor(np.log10(abs(x))))
    if -3 <= e < 5:
        s = f'{x:.{max(0, n - 1 - e)}f}'
        return s
    m = x / 10 ** e
    return f'{m:.{n - 1}f} × 10^{e}'.replace('^-', '^−')


# ---------------------------------------------------------------- flat dictionary of numbers
K = {}
for nm in ('A', 'B'):
    d = N['date' + nm]
    K[f'n_stars_{nm}'] = f"{d['n_searched']:,}"; K[f'n_exp_{nm}'] = str(d['n_exp']); K[f'span_h_{nm}'] = f"{d['span_h']:.1f}"; K[f'star_hours_{nm}'] = sig(d['star_hours'], 3)
    K[f'n_ref_{nm}'] = f"{d['n_ref']:,}"; K[f'mag_p50_{nm}'] = f"{d['mag_p50']:.1f}"; K[f'sig_p50_{nm}'] = f"{100 * d['sig_eff_p50']:.1f}"
K['light_curves'] = f"{N['light_curves']:,}"; K['star_hours_raw'] = sig(N['star_hours_raw'], 3); K['star_years_raw'] = f"{N['star_years_raw']:,.0f}"
K['star_hours_raw_million'] = f"{N['star_hours_raw'] / 1e6:.1f}"
for c in ('real', 'inv', 'scr'):
    K[f'surv_{c}'] = f"{N['survivors'][c]:,}"; K[f'pre_{c}'] = f"{N['pretrigger'][c]:,}"; K[f'asym_{c}'] = str(N['asymmetric_only'][c])
    for dd in ('date0', 'date1'): K[f'surv_{c}_{dd}'] = f"{N['survivors_by_date'].get(c + '_' + dd, 0):,}"
E = pd.DataFrame(N['efficiency'])
def erow(lab): return E[E.tE_h == lab].iloc[0]
for lab in E.tE_h:
    r = erow(lab); k = lab.replace('.', 'p').replace('-', '_')
    K[f'effA_{k}'] = f"{r.eff_dateA:.2f}"; K[f'effB_{k}'] = f"{r.eff_dateB:.2f}"; K[f'esh_{k}'] = sig(r.eff_star_hours, 2); K[f'rate_{k}'] = sig(r.rate_per_star_per_yr_95, 2) if np.isfinite(r.rate_per_star_per_yr_95) else 'n/a'
best = E.loc[E.eff_star_hours.idxmax()]; K['esh_best'] = sig(best.eff_star_hours, 3); K['esh_best_bin'] = best.tE_h.replace('-', ' to '); K['rate_best'] = sig(best.rate_per_star_per_yr_95, 2)
IL = N.get('image_level') or {}
for k in ('image_over_catalogue_selection_only', 'image_over_catalogue_including_vetting', 'vet_pass_all', 'V4', 'V4b', 'V2', 'V7', 'disagree_fraction'):
    K['img_' + k] = f"{IL[k]:.2f}" if IL.get(k) is not None else 'n/a'
K['img_n_events'] = f"{IL.get('n_events', 0):,}"; K['img_n_vetted'] = f"{IL.get('n_vetted', 0):,}"
Ls = N.get('lens') or {}
if Ls:
    K['lens_best_mass'] = sig(Ls['best_mass_finite'], 1); K['lens_N_best'] = sig(Ls['N_best_finite'], 2); K['lens_best_mass_point'] = sig(Ls['best_mass_point'], 1); K['lens_N_best_point'] = sig(Ls['N_best_point'], 2)
    K['lens_f95_best'] = sig(3.0 / Ls['N_best_finite'], 2) if Ls['N_best_finite'] > 0 else 'n/a'; K['lens_N_at_1pct'] = sig(0.01 * Ls['N_best_finite'], 1)
K['n_verdict'] = json.dumps(N.get('verdicts', {})); K['n_new_candidates'] = str(N.get('n_new_candidates', 'n/a')); K['n_asymmetric'] = str(N.get('n_asymmetric_real', 'n/a'))
K['ID'] = T['id']
EXTRA = T.get('extra_keys', {})          # text blocks of the body; they may use the number keys above, and are filled below
if '--keys' in sys.argv:
    for k, v in K.items(): print(f'{k:45s} {v}')
    sys.exit(0)

# ---------------------------------------------------------------- tables
def table_cutflow():
    cf = N['cutflow']; rows = ['| Step | Real | Inverted | Scrambled |', '|---|---|---|---|']
    for k, v in cf.items():
        if k == 'sets': continue
        last = k.startswith('E11')
        f = (lambda x: f'**{x:,}**') if last else (lambda x: f'{x:,}')
        rows.append(f"| {k} | {f(v['real'])} | {f(v['inv'])} | {f(v['scr'])} |")
    return '\n'.join(rows)

def table_eff():
    rows = ['| Einstein time (h) | Efficiency, first / second date | Efficiency-weighted star-hours | Rate limit if none is lensing, per star per year |', '|---|---|---|---|']
    for r in E.itertuples():
        rows.append(f"| {r.tE_h.replace('-', ' to ')} | {r.eff_dateA:.3f} / {r.eff_dateB:.3f} | {sig(r.eff_star_hours, 3)} | {sig(r.rate_per_star_per_yr_95, 2) if np.isfinite(r.rate_per_star_per_yr_95) and r.eff_star_hours > 0 else 'none'} |")
    return '\n'.join(rows)

def table_img():
    out = []
    for nm, lab in (('A', 'first date'), ('B', 'second date')):
        t = N.get('image_level_date' + nm)
        if not t: continue
        rows = [f'*{lab}*', '', '| Einstein time (h) | Events | Catalogue level | Image level | Image level and pixel vetting |', '|---|---|---|---|---|']
        for r in t:
            if r.get('eff_catalogue') is None: continue
            v = r.get('eff_image_vetted')
            rows.append(f"| {r['tE_h'].replace('-', ' to ')} | {r['n']} | {r['eff_catalogue']:.3f} | {r['eff_image']:.3f} | {'%.3f' % v if v is not None else 'not vetted'} |")
        out.append('\n'.join(rows))
    return '\n\n'.join(out)

def table_lens():
    if not Ls: return ''
    L = pd.DataFrame(Ls['table']); rows = ['| Lens mass (solar) | Earth masses | Mean Einstein time (h) | Share of events with source smaller than the Einstein ring | Expected events, point source | Expected events, finite-source cut | Halo fraction giving 3 events |', '|---|---|---|---|---|---|---|']
    for r in L.itertuples():
        if not (1e-10 <= r.M_Msun <= 1.01e-3) or abs(np.log10(r.M_Msun) * 2 - round(np.log10(r.M_Msun) * 2)) > 0.01: continue
        n = r.N_finite_cut_R1p5_f1
        rows.append(f"| {sig(r.M_Msun, 2)} | {sig(r.M_Mearth, 2)} | {sig(r.mean_tE_h, 2)} | {r.frac_rate_rho_below_1_R1p5:.2f} | {sig(r.N_point_source_f1, 2)} | {sig(n, 2)} | {sig(3.0 / n, 2) if n > 3.0 else ('above 1' if n > 0 else 'no limit')} |")
    return '\n'.join(rows)

def table_survivors():
    f = D + 'survivors.csv'
    if not os.path.exists(f): return ''
    S = pd.read_csv(f); notes = T.get('survivor_notes', {})
    rows = ['| Star | RA, Dec (deg) | F146 | Peak (%) | Width at half maximum (h) | Trigger S/N | Pixel flux / catalogue flux | Verdict by the rules as frozen | Verdict with the amended moving-object test | Note |', '|---|---|---|---|---|---|---|---|---|---|']
    for r in S.itertuples():
        ratio = r.dF_diff_nJy / r.dF_psf_nJy if hasattr(r, 'dF_diff_nJy') and np.isfinite(getattr(r, 'dF_diff_nJy', np.nan)) and getattr(r, 'dF_psf_nJy', 0) else np.nan
        date = '2026-11-17' if int(r.date) == 0 else '2026-11-29/30'
        rows.append(f"| {r.det} star {int(r.sid)}, {date} | {r.ra:.5f}, {r.dec:.5f} | {r.mag:.2f} | {100 * r.peak_frac:.1f} | {r.fwhm_h:.2f} | {r.S_pos:.1f} | {'%.2f' % ratio if np.isfinite(ratio) else 'not measured'} | "
                    f"{r.verdict_rules_as_frozen}{(': ' + str(r.failed_tests_rules_as_frozen)) if isinstance(r.failed_tests_rules_as_frozen, str) and r.failed_tests_rules_as_frozen else ''} | "
                    f"{r.verdict}{(': ' + str(r.failed_tests)) if isinstance(r.failed_tests, str) and r.failed_tests else ''} | {notes.get(r.name, '')} |")
    return '\n'.join(rows)

TABLES = dict(TABLE_CUTFLOW=table_cutflow, TABLE_EFF=table_eff, TABLE_IMG=table_img, TABLE_LENS=table_lens, TABLE_SURVIVORS=table_survivors)

def fill(s):
    def rp(m):
        k = m.group(1)
        if k in TABLES: return TABLES[k]()
        if k not in K: raise KeyError('placeholder without a value: ' + k)
        return K[k]
    return re.sub(r'\{\{([A-Za-z0-9_]+)\}\}', rp, s)

def fill_obj(o):
    if isinstance(o, str): return fill(o)
    if isinstance(o, list): return [fill_obj(x) for x in o]
    if isinstance(o, dict): return {k: fill_obj(v) for k, v in o.items()}
    return o

for k, v in EXTRA.items(): K[k] = v if '{{' not in v else None
for k, v in EXTRA.items():
    if K[k] is None: K[k] = fill(v)
T = fill_obj(T)
images = dict(cutout=None, cutout_label=None, fov_arcsec=36, survey='auto', blink_surveys=[], scale_label=None)
if T.get('figure'): images.update(figure=A + T['figure'], figure_caption=T['figure_caption'])
front = dict(id=ID, name=T['name'], batch_count=N['light_curves'], short_description=T['short_description'], claim=T['claim'], claim_type=T['claim_type'], status='candidate', kind=T['kind'], moving=False,
             discoverer='@pmcao, Anna Cao, Alex Cao', discovered_date='2026-12-12', viewer='data-plot', images=images,
             coords=dict(ra_deg=None, dec_deg=None, epoch_mjd=None), identifiers=T['identifiers'], summary_rows=T['summary_rows'],
             viewer_data=dict(export_pill=T['export_pill'], plot=dict(mode='scatter', x_label='Einstein time of the injected point-lens event (hours)', y_label='Fraction recovered by the full selection',
                                                                     x_log=True, y_ref=0, legend_pos='top-right', series=series)))
files = [(a, fill(b)) for a, b in T['files']]
have = set(os.listdir(D + 'code')) if os.path.isdir(D + 'code') else set()
if have:
    miss = [a for a, _ in files if a not in have]; extra = sorted(have - {a for a, _ in files})
    if miss or extra: sys.exit(f'file list and skydex/lmcshort/code/ disagree: listed but absent {miss}; present but not listed {extra}')
front['reproduce'] = dict(command='sh %srun_all.sh' % F, files=[dict(path=F + a, label=b) for a, b in files], repo=None, data_inputs=T['data_inputs'])
front['credit'] = dict(observed_by=T['observed_by'], measured_by='@pmcao, Anna Cao and Alex Cao, with the analysis carried out by Claude (AI agents) on the public products',
                       found_by='@pmcao, Anna Cao and Alex Cao, with Claude (AI agents)')
front['data'] = T['data']
front['known_check'] = T['known_check']
front['reported_to'] = 'not yet'
body = fill(open(D + 'body.md').read())
open(D + ID + '.md', 'w').write('---\n' + yaml.safe_dump(front, sort_keys=False, allow_unicode=True, width=200) + '---\n\n' + body)
print(len(front['short_description']), 'characters in the short description;', len(front['claim']), 'in the claim;', [len(s['points']) for s in series], 'plot points;', len(files), 'files listed')
