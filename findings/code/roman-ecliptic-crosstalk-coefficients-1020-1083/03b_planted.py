import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[v]="1"
"""03b planted recovery (frozen RULES.md): plant copies of a bright source stamp,
scaled by known injected coefficients, at computed INTRA-same / INTRA-mirror /
INTER-flipx victim positions in a copy of a real image; recover with the identical
aperture code. Gate: >=10 trials and median(recovered/injected) in [0.7, 1.4]."""
import sys, os
import numpy as np, pandas as pd
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from calio import read_cal
from loadgate import gate
from xtalklib import measure

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
W = os.path.join(ROOT, "work", "muse_eclipticcrosstalk") + "/"
gate()
SEL = pd.read_csv(W + "selected_exposures.csv", dtype={"prog": str, "exp": str})
T = pd.read_csv(W + "targets.csv", dtype={"prog": str, "exp": str})
it = SEL[SEL.stratum == "S120"].iloc[0]
prog, exp, filt = str(it.prog), str(it.exp), str(it.filt)
# Amendment A1: stamp source = largest MEASURED source_flux02 in the 03 chunks
# for this exposure (largest kron_flux can be a catalogue fragment with no star
# at the listed position in the image; see RULES.md Amendment A1).
import glob as _glob
_chunks = pd.concat([pd.read_csv(c, usecols=["source_id", "source_det", "sx", "sy", "source_flux02", "prog", "exp"])
                     for c in sorted(_glob.glob(W + "chunks/*.csv"))], ignore_index=True)
_cc = _chunks[(_chunks.prog.astype(str) == prog) & (_chunks.exp.astype(str) == exp)].sort_values("source_flux02", ascending=False)
_b = _cc.iloc[0]
sdet = int(_b.source_det); sx0, sy0 = int(_b.sx), int(_b.sy)
print("stamp source", prog, exp, filt, "det", sdet, "x,y", sx0, sy0, "measured_flux02", float(_b.source_flux02), flush=True)
arrs, metas = read_cal(f"roman/public/{prog}/L2/{exp}_wfi{sdet:02d}_{filt}_cal.asdf", names=("data", "dq"), nchunk=3), None
arr, meta = arrs; njy_s = float(meta["njy_per_pix"]); sdata = arr["data"]; sdq = arr["dq"]; del arr
stamp = sdata[sy0-10:sy0+11, sx0-10:sx0+11].astype(float).copy()
stamp = stamp - np.median(stamp)
assert stamp.shape == (21, 21) and np.isfinite(stamp).all(), "bad stamp"
ms_src = measure(sdata, sdq, sx0, sy0, njy_s)
src_flux = ms_src["flux02"]
print("source measured flux02", src_flux, "peak", ms_src["peak"], flush=True)
vdet = sdet % 18 + 1
arrv, metav = read_cal(f"roman/public/{prog}/L2/{exp}_wfi{vdet:02d}_{filt}_cal.asdf", names=("data", "dq"), nchunk=3)
vdata, vdq, njy_v = arrv["data"], arrv["dq"], float(metav["njy_per_pix"]); del arrv
print("victim det", vdet, "njy ratio v/s", njy_v/njy_s, flush=True)

def cat_tree(det):
    xy = np.load(f"{W}catxy/{prog}_{exp}_{filt}_wfi{det:02d}.npy").astype(float)
    return cKDTree(xy)
trees = {sdet: cat_tree(sdet), vdet: cat_tree(vdet)}
rng = np.random.default_rng(20261214)
COEFFS = [1.0e-3, 4.0e-4, -6.0e-4]
KINDS = ["intra_same", "intra_mirror", "inter_flipx"]
trials = []
tries = 0
while len(trials) < 12 and tries < 4000:
    tries += 1
    kind = KINDS[len(trials) % 3]; coeff_inj = COEFFS[(len(trials)//3) % 3] if False else COEFFS[len(trials) % 3]
    # deterministic cycle: trial i uses coeff COEFFS[i//3] would repeat kind; use i%3 for coeff offset variety too
    coeff_inj = [1.0e-3, 4.0e-4, -6.0e-4][len(trials) % 3]
    fx, fy = int(rng.integers(300, 3800)), int(rng.integers(300, 3800))
    if trees[sdet].query([fx, fy])[0] < 30: continue
    raw = fx + 4; c0, o = raw // 128, raw % 128
    ctarg = (c0 + 5) % 32
    if kind == "intra_same":
        vx, vy, wdet, st = 128*ctarg + o - 4, fy, sdet, stamp
        base = sdata
    elif kind == "intra_mirror":
        vx, vy, wdet, st = 128*ctarg + (127 - o) - 4, fy, sdet, stamp[:, ::-1]
        base = sdata
    else:
        vx, vy, wdet, st = 4087 - fx, fy, vdet, stamp[:, ::-1]
        base = vdata
    if not (40 <= vx <= 4047 and 40 <= vy <= 4047): continue
    if trees[wdet].query([vx, vy])[0] < 30: continue
    if trees[wdet].query([vx+37, vy-29])[0] < 25 or trees[wdet].query([vx-29, vy+41])[0] < 25: continue
    inj = base.copy()
    # plant in raw units: stamp is in source-det raw units; scale by coeff * (njy_s/njy_v) to keep nJy ratio
    wnjy = njy_s if wdet == sdet else njy_v
    inj[vy-10:vy+11, vx-10:vx+11] = inj[vy-10:vy+11, vx-10:vx+11] + st * coeff_inj * (njy_s / wnjy)
    mv = measure(inj, sdq if wdet == sdet else vdq, vx, vy, wnjy)
    ma = measure(inj, sdq if wdet == sdet else vdq, vx+37, vy-29, wnjy)
    mb = measure(inj, sdq if wdet == sdet else vdq, vx-29, vy+41, wnjy)
    if not (np.isfinite(mv["flux02"]) and np.isfinite(ma["flux02"]) and np.isfinite(mb["flux02"])): continue
    fcorr = mv["flux02"] - 0.5*(ma["flux02"] + mb["flux02"])
    rec = fcorr / src_flux
    trials.append(dict(kind=kind, coeff_injected=coeff_inj, coeff_recovered=float(rec),
                       ratio=float(rec/coeff_inj), fx=fx, fy=fy, vx=int(vx), vy=int(vy), victim_det=wdet,
                       victim_flux02=float(mv["flux02"]), shift_mean=float(0.5*(ma["flux02"]+mb["flux02"]))))
    del inj
    print(trials[-1], flush=True)

P = pd.DataFrame(trials)
P.to_csv(W + "planted_proof.csv", index=False)
if len(P):
    med = float(np.median(P.ratio))
    print(f"planted n={len(P)} median ratio={med:.3f} p16={np.percentile(P.ratio,16):.3f} p84={np.percentile(P.ratio,84):.3f} gate_pass={len(P)>=10 and 0.7<=med<=1.4}", flush=True)
else:
    print("planted FAILED: no trials", flush=True)
print("DONE planted", flush=True)
