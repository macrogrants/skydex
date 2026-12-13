"""Stage B as amended by DEVIATIONS 1-2 (logs/LOG.md, 13:05-13:15 UTC).
VIS channel: pre-registered stage B unchanged (vis_det = 1).
NIR-only (vis_det = 0): B1, B3, B4, B5, B7, compactness -1.45..-0.75, then
  Y channel:      J-H <= 0.0 and a red AllWISE source (W2 S/N>=5; W1-W2>=1.5 or W1 S/N<3) within 6"
  late-T channel: J-H <= -0.40, (J-H) + 3 sigma <= 0, 0.1 <= Y-J <= 0.9
Usage: python stage_b2.py <scanA_dir> <allwise_red.csv> <outdir>"""
import sys, os, glob, json, numpy as np, pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
sys.path.insert(0, os.path.dirname(__file__))
import stage_b as sb

MM_VIS = (-3.0931127071380615, -2.1066927909851074)   # from stage_b.py T5+ controls
MM_NIR = (-1.45, -0.75)

def main():
    src, wfile, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
    d = pd.concat([pd.read_parquet(f) for f in glob.glob(os.path.join(src, 'parts', '*.parquet'))], ignore_index=True)
    d = sb.mags(d.drop_duplicates('object_id'))
    d['eJH'] = 1.0857*np.hypot(1/d.snJ, 1/d.snH)
    c = sb.cuts(d, *MM_VIS)
    base = c['B1_sn'] & c['B3_YJ'] & c['B4_vis'] & c['B5_spur'] & c['B7_flags']
    vis = base & c['B2_JH'] & c['B6_compact'] & (d.vis_det == 1)
    nir = base & (d.vis_det == 0) & d.mumax_minus_mag.between(*MM_NIR) & (d.JH <= 0.0)
    log = {'vis_channel': int(vis.sum()), 'nir_base': int(nir.sum())}
    lateT = nir & (d.JH <= -0.40) & (d.JH + 3*d.eJH <= 0) & d.YJ.between(0.1, 0.9)
    log['lateT_channel'] = int(lateT.sum())
    # Y channel: AllWISE red match
    w = pd.read_csv(wfile)
    n = d[nir].copy()
    cn = SkyCoord(n.ra.values*u.deg, n.dec.values*u.deg); cw = SkyCoord(w.ra.values*u.deg, w.dec.values*u.deg)
    iw, inn, sep, _ = cn.search_around_sky(cw, 6*u.arcsec)
    m = pd.DataFrame({'iw': iw, 'inn': inn, 'sep': sep.arcsec}).sort_values('sep').drop_duplicates('inn')
    yc = n.iloc[m.inn.values].copy()
    for k in ['designation', 'ra', 'dec', 'w1mpro', 'w1sigmpro', 'w1snr', 'w2mpro', 'w2sigmpro', 'w2snr', 'pmra', 'pmdec', 'cc_flags', 'ext_flg', 'nb']:
        yc['wise_' + k] = w.iloc[m.iw.values][k].values
    yc['wise_sep'] = m.sep.values
    yc['J_W2ab'] = yc.J - (yc.wise_w2mpro + 3.339)
    log['Y_channel_raw'] = int(len(yc))
    yc.to_csv(os.path.join(out, 'Ychannel.csv'), index=False)
    d[vis].to_csv(os.path.join(out, 'vischannel.csv'), index=False)
    d[lateT].to_csv(os.path.join(out, 'lateTchannel.csv'), index=False)
    # Y-dwarf controls
    for oid, name in sb.YDW.items():
        r = d[d.object_id == oid]
        log[name] = dict(nir=bool(nir[r.index].any()), lateT=bool(lateT[r.index].any()), Ych=bool(oid in set(yc.object_id)))
    json.dump(log, open(os.path.join(out, 'stageB2_log.json'), 'w'), indent=1); print(json.dumps(log, indent=1))

if __name__ == '__main__':
    main()
