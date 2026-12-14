import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd
import gain1026_lib as gl

W = "work/muse_1026gain"; os.makedirs(W, exist_ok=True)
# muse_1026skyflat 03_analyze exact aggregations (copied)
def arcmin_map(f32):
    out = np.full((8, 8), np.nan)
    for I in range(8):
        for J in range(8):
            sub = f32[4*I:4*I+4, 4*J:4*J+4]
            if int(np.isfinite(sub).sum()) >= 8:
                out[I, J] = float(np.nanmedian(sub))
    return out

quoted_A8 = 12.651031235736804e-3
quoted_A32 = 19.980244306388112e-3
G = gl.load_det("wfi12", "G")
f = gl.fgrid(G)
A8 = gl.rms(arcmin_map(f)); A32 = gl.rms(f)
dA8 = abs(A8 - quoted_A8); dA32 = abs(A32 - quoted_A32)
ok = bool(dA8 < 1e-6 and dA32 < 1e-6)
lines = [f"muse_1026gain pilot (RULES 'Pilot')",
         f"wfi12 A8 recomputed {A8:.12e} vs quoted {quoted_A8:.12e} |diff|={dA8:.3e}",
         f"wfi12 A32 recomputed {A32:.12e} vs quoted {quoted_A32:.12e} |diff|={dA32:.3e}",
         f"PILOT {'PASS' if ok else 'FAIL'} (frozen tol 1e-6 fractional each)"]
open(f"{W}/pilot_report.txt", "w").write("\n".join(lines) + "\n")
print("\n".join(lines), flush=True)
if not ok:
    sys.exit(1)
