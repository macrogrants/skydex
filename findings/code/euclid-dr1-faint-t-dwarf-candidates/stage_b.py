"""Stage B: apply the pre-registered strict cuts to the stage-A passers, calibrating the compactness window
on known controls only. Usage: python stage_b.py <scanA_dir> <outdir>"""
import sys, os, glob, json, numpy as np, pandas as pd

D = os.path.dirname(__file__)
YDW = {-456564167582948574: 'WISEA J030237.52-581740.3 (Y0:)', -574999749569772762: 'WISE J035000.32-565830.2 (Y1)'}

def mags(d):
    for b, c in [('I', 'flux_vis_psf'), ('Y', 'flux_y_templfit'), ('J', 'flux_j_templfit'), ('H', 'flux_h_templfit')]:
        d[b] = 23.9 - 2.5*np.log10(d[c].clip(lower=1e-9))
    for b, c in [('Ya', 'flux_y_2fwhm_aper'), ('Ja', 'flux_j_2fwhm_aper'), ('Ha', 'flux_h_2fwhm_aper')]:
        d[b] = 23.9 - 2.5*np.log10(d[c].clip(lower=1e-9))
    d['snI'] = d.flux_vis_psf/d.fluxerr_vis_psf
    d['snY'] = d.flux_y_templfit/d.fluxerr_y_templfit
    d['snJ'] = d.flux_j_templfit/d.fluxerr_j_templfit
    d['snH'] = d.flux_h_templfit/d.fluxerr_h_templfit
    d['YJ'] = d.Y - d.J; d['JH'] = d.J - d.H; d['JHa'] = d.Ja - d.Ha; d['IJ'] = d.I - d.J
    return d

def cuts(d, mm_lo, mm_hi, use_flags=True):
    c = {}
    c['B1_sn'] = (d.snJ >= 10) & (d.snY >= 5) & (d.snH >= 5)
    c['B2_JH'] = (d.JH <= -0.15) & (d.JHa <= 0.0)
    c['B3_YJ'] = (d.YJ >= -0.6) & (d.YJ <= 1.0)
    c['B4_vis'] = (d.snI.fillna(0) < 3) | (d.IJ >= 3.5) | (d.vis_det == 0)
    c['B5_spur'] = d.spurious_prob.fillna(1) < 0.2
    c['B6_compact'] = d.mumax_minus_mag.between(mm_lo, mm_hi)
    c['B7_flags'] = (d.flag_j == 0) & (d.flag_h == 0) if use_flags else pd.Series(True, index=d.index)
    return c

def main():
    src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    d = pd.concat([pd.read_parquet(f) for f in glob.glob(os.path.join(src, 'parts', '*.parquet'))], ignore_index=True)
    d = d.drop_duplicates('object_id')
    d = mags(d)
    T = pd.read_csv(os.path.join(D, 'zhang2611_34388_Tdwarfs.csv'))
    # controls: match by object_id (stage-A table) else by position (1")
    ctl = d[d.object_id.isin(set(T.object_id)) | d.object_id.isin(YDW)].copy()
    ctl = ctl.merge(T[['object_id', 'spt']], on='object_id', how='left')
    ctl.loc[ctl.object_id.isin(YDW), 'spt'] = 70.5
    log = {'n_stageA': int(len(d)), 'n_T_list': int(len(T)), 'n_ctl_in_stageA': int(len(ctl)),
           'n_ctl_T7plus_in_stageA': int((ctl.spt >= 67).sum())}
    late = ctl[ctl.spt >= 67]
    if len(late) < 10:
        late = ctl[ctl.spt >= 65]; log['compact_calib'] = 'T5+ (fewer than 10 T7+ controls; deviation logged)'
    else:
        log['compact_calib'] = 'T7+'
    mm = late.mumax_minus_mag.dropna()
    mm_lo, mm_hi = np.percentile(mm, 2.5), np.percentile(mm, 97.5)
    log.update(mm_lo=float(mm_lo), mm_hi=float(mm_hi), n_calib=int(len(mm)))
    cc = cuts(ctl, mm_lo, mm_hi)
    flag_loss = 1 - cc['B7_flags'].mean()
    use_flags = flag_loss <= 0.10
    log['flag_cut_loss_frac'] = float(flag_loss); log['flag_cut_used'] = bool(use_flags)
    # control recovery through every cut (T7+ and Y)
    cc = cuts(ctl, mm_lo, mm_hi, use_flags)
    allp = np.logical_and.reduce(list(cc.values()))
    ctl['pass_B'] = allp
    for k, v in cc.items(): ctl[k] = v
    ctl.to_csv(os.path.join(out, 'controls_stageB.csv'), index=False)
    log['ctl_recovery'] = {f'{lo}-{hi}': [int(allp[(ctl.spt >= lo) & (ctl.spt < hi)].sum()), int(((ctl.spt >= lo) & (ctl.spt < hi)).sum())]
                           for lo, hi in [(60, 65), (65, 67), (67, 70), (70, 75)]}
    c = cuts(d, mm_lo, mm_hi, use_flags)
    m = np.ones(len(d), bool); seq = {}
    for k, v in c.items():
        m &= v.values; seq[k] = int(m.sum())
    log['sequential'] = seq
    sel = d[m].copy()
    sel['is_control'] = sel.object_id.isin(set(ctl.object_id))
    sel.to_csv(os.path.join(out, 'stageB_passers.csv'), index=False)
    json.dump(log, open(os.path.join(out, 'stageB_log.json'), 'w'), indent=1)
    print(json.dumps(log, indent=1))

if __name__ == '__main__':
    main()
