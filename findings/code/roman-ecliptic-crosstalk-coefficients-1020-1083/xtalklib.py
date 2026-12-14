import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
"""Integer-centre forced aperture photometry shared by 03_measure.py and
03b_planted.py (aper02, median 10-16 px annulus on dq==0 pixels)."""
import numpy as np

_yy, _xx = np.mgrid[-16:17, -16:17]
_rr = np.hypot(_xx, _yy)
APMASK = _rr <= 1.818
ANNMASK = (_rr >= 10) & (_rr < 16)
NPIXML = int(APMASK.sum())

def measure(data, dq, ix, iy, njy):
    if not (16 < ix < 4071 and 16 < iy < 4071):
        return dict(flux02=np.nan, err02=np.nan, ndq=-1, peak=np.nan, sky=np.nan)
    st = data[iy-16:iy+17, ix-16:ix+17]
    dst = dq[iy-16:iy+17, ix-16:ix+17]
    ann = st[ANNMASK]; anndq = dst[ANNMASK]
    vals = ann[np.isfinite(ann) & (anndq == 0)].astype(float)
    if len(vals) < 100:
        return dict(flux02=np.nan, err02=np.nan, ndq=-1, peak=np.nan, sky=np.nan)
    sky = float(np.median(vals))
    sig = 1.4826 * float(np.median(np.abs(vals - sky)))
    ap = st[APMASK].astype(float)
    flux = float(np.nansum(ap - sky) * njy)
    err = float(sig * np.sqrt(NPIXML + NPIXML*NPIXML/max(len(vals), 1)) * njy)
    ndq = int((dst[APMASK] != 0).sum())
    peak = float((st[16, 16] - sky) * njy) if np.isfinite(st[16, 16]) else np.nan
    return dict(flux02=flux, err02=err, ndq=ndq, peak=peak, sky=sky*njy)
