"""muse_m13flatpix 04_planted: per-pixel planted recovery (frozen RULES).

White pattern P ~ N(0, 0.01^2) (seed 20261214, clipped +/-0.05) added to
f of every frame of the target detector (wfi07 if measurable else first
measurable). Real and planted epoch accumulators in the same re-read
pass; D = planted full H128 - real full H128. PASS iff corr(D, H128(P))
>= 0.9 and RMS(D)/RMS(H128(P)) in [0.5, 2.0] over commonly valid pixels.
Null plant P=0 reported (differential identically 0 by construction)."""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import sys, time, traceback
sys.path.insert(0, "code/muse_m13flatpix")
import numpy as np, pandas as pd
import flatpix_lib as L

W = "work/muse_m13flatpix"
Hh = Wd = 4088
ver = pd.read_csv(f"{W}/verdicts.csv", dtype={"det": str})
meas = [str(d) for d, m in zip(ver["det"], ver["measurable"]) if str(m).lower() in ("true", "1")]
target = "wfi07" if "wfi07" in meas else (meas[0] if meas else "wfi07")
sample = pd.read_csv(f"{W}/sample12.csv", dtype={"exp": str})
exps = [(str(r.exp), str(r.date), str(r.epoch)) for r in sample.itertuples()]

rng = np.random.default_rng(20261214)
P = np.clip(rng.normal(0.0, 0.01, size=(Hh, Wd)), -0.05, 0.05).astype(np.float32)
lines = [f"target detector: {target} (measurable={meas})",
         f"P: N(0,0.01) clipped +-0.05, RMS(all px)={float(np.std(P)):.6f}"]

acc_r = {k: np.zeros((Hh, Wd), np.float32) for k in ("A", "B")}
acc_p = {k: np.zeros((Hh, Wd), np.float32) for k in ("A", "B")}
cnt_r = {k: np.zeros((Hh, Wd), np.uint8) for k in ("A", "B")}
cnt_p = {k: np.zeros((Hh, Wd), np.uint8) for k in ("A", "B")}
t0 = time.time()
nbad = 0
for exp, date, epoch in exps:
    try:
        fP_r, _, uP_r, _, _ = L.frame_f(exp, target)
        fP_p, _, uP_p, _, _ = L.frame_f(exp, target, plant=P)
    except Exception as e:
        nbad += 1
        lines.append(f"BAD frame {exp}: {type(e).__name__}: {str(e)[:120]}")
        traceback.print_exc()
        continue
    acc_r[epoch][uP_r] += fP_r[uP_r]; cnt_r[epoch][uP_r] += 1
    acc_p[epoch][uP_p] += fP_p[uP_p]; cnt_p[epoch][uP_p] += 1
    del fP_r, fP_p, uP_r, uP_p
lines.append(f"frames read: {12-nbad}/12 ok, {round(time.time()-t0)}s")


def full_H(acc, cnt):
    vA = cnt["A"] >= 3
    vB = cnt["B"] >= 6
    both = vA & vB
    tot = cnt["A"].astype(np.int16) + cnt["B"].astype(np.int16)
    F = np.full((Hh, Wd), np.nan, np.float32)
    F[both] = (acc["A"][both] + acc["B"][both]) / tot[both].astype(np.float32)
    Hm, vh = L.highpass128(F, both)
    return Hm, vh, both


Hr, vhr, bothr = full_H(acc_r, cnt_r)
Hp, vhp, bothp = full_H(acc_p, cnt_p)
common = vhr & vhp
PH, _ = L.highpass128(P, common)
D = Hp - Hr
okmask = common & np.isfinite(D) & np.isfinite(PH)
dv = D[okmask].astype(np.float64)
pv = PH[okmask].astype(np.float64)
corr = float(np.corrcoef(dv, pv)[0, 1]) if len(dv) > 1000 else np.nan
ratio = float(np.std(dv) / np.std(pv)) if len(dv) > 1000 and np.std(pv) > 0 else np.nan
passed = bool(np.isfinite(corr) and corr >= 0.9 and np.isfinite(ratio) and 0.5 <= ratio <= 2.0)
lines.append(f"common pixels: {int(okmask.sum())}")
lines.append(f"corr(D, H128(P)) = {corr:.4f}  RMS ratio = {ratio:.4f}  -> {'PASS' if passed else 'FAIL'}")
lines.append("null plant P=0: differential identically 0 by construction (operative nulls are C1 shifts/permutations and the epoch difference)")
lines.append("PLANTED " + ("PASS" if passed else "FAIL"))
with open(f"{W}/planted_report.txt", "w") as fh:
    fh.write("\n".join(lines) + "\n")
print("\n".join(lines))
if not passed:
    sys.exit(1)
