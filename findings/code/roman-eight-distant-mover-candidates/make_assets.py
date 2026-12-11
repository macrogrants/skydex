"""Cutouts and tables for the eight-candidate entry, from the mover search's vetting products.
Inputs : work/movers/vet/<survivor>.npz (61x61 px L2 cutouts along each track, 'track|...', and at the same sky positions at other times, 'ref|...'),
         work/movers/candidates/candidates_final.csv, work/movers/candidates/MOV-*_astrometry.csv
Outputs: skydex/movers8/<id>_track.webp, <id>_ref.webp (median over exposures, detector frame, 6.7 arcsec, 512x512, one stretch per candidate),
         skydex/movers8/candidates.csv, detections.csv
usage (from the project root): python skydex/movers8/make_assets.py"""
import numpy as np, pandas as pd
from PIL import Image
VET = {'MOV-1049-A': '1049_1208_r150_S35_001', 'MOV-1049-B': '1049_1112_r150_S35_000', 'MOV-1020-A': '1020_1129_r325_S5_000', 'MOV-1020-B': '1020_1129_r326_S5_000',
       'MOV-1020-C': '1020_1129_r326_S5_001', 'MOV-1020-D': '1020_1129_r327_S5_000', 'MOV-1020-E': '1020_0915_r240_S5_000', 'MOV-1020-F': '1020_0915_r240_S5_001'}
out = 'skydex/movers8/'
for cid, v in VET.items():
    z = np.load('work/movers/vet/%s.npz' % v, allow_pickle=True); st = {}
    for k in z.files:
        kind, name, filt, t = k.split('|')
        if filt == 'f213': continue                              # F213 is shallow for these objects and excluded from the tests
        a = z[k].astype(float); a = a - np.nanmedian(a); st.setdefault(kind, []).append(a / (1.4826 * np.nanmedian(np.abs(a)) + 1e-9))
    med = {k: np.nanmedian(np.array(v2), axis=0) for k, v2 in st.items()}
    n = {k: len(v2) for k, v2 in st.items()}
    hi = max(6.0, 0.8 * np.nanmax(med['track'][26:35, 26:35]))
    for k in ('track', 'ref'):
        if k not in med: print(cid, 'no', k); continue
        g = np.nan_to_num(np.clip((med[k] + 1.0) / (hi + 1.0), 0, 1))
        Image.fromarray((255 * g).astype(np.uint8)).resize((512, 512), Image.NEAREST).convert('RGB').save(out + '%s_%s.webp' % (cid.lower(), k), 'WEBP', quality=82, method=6)
    print(cid, n, 'peak %.1f' % np.nanmax(med['track'][26:35, 26:35]), 'ref peak %.1f' % (np.nanmax(med['ref'][26:35, 26:35]) if 'ref' in med else np.nan))
c = pd.read_csv('work/movers/candidates/candidates_final.csv'); c = c[c.id.str.startswith('MOV')]
c.drop(columns=['skydex_within_60arcsec', 'skydex_nearest_arcsec']).to_csv(out + 'candidates.csv', index=False)
pd.concat([pd.read_csv('work/movers/candidates/%s_astrometry.csv' % i) for i in c.id]).to_csv(out + 'detections.csv', index=False)
print(len(c), 'candidates')
