"""DUSTY fits to c5 2026 NIRCam SED (Codex 2792), v2 per Codex 2818: filter-integrated photometry (SVO throughputs, photon-counting),
no physical F062 cut (F062 only reported), exploratory chi2 cut, and a FIXED-luminosity mode to test energy conservation."""
import glob, re, numpy as np, json, sys
import os; D = os.environ.get("DUSTY_DIR", os.environ.get("DUSTY_GRID_DIR", "c5grid")); FD = os.environ.get("FILTER_DIR", "filters")
d = 1.93e6*3.086e16; Lsun = 3.828e26; c = 2.998e8
FIL = {}
for f in ["NIRCam.F150W", "NIRCam.F300M", "NIRCam.F360M", "MIRI.F770W", "MIRI.F1000W", "MIRI.F1500W", "MIRI.F2100W"]:
    a = np.loadtxt(f"{FD}/JWST_{f}.dat"); FIL[f.split(".")[1]] = (a[:, 0]/1e4, a[:, 1])  # um, T
obs = {"F150W": 0.313, "F300M": 11.89, "F360M": 20.67}
REL = float(sys.argv[1]) if len(sys.argv) > 1 else 0.2
DROP = sys.argv[2].split(",") if len(sys.argv) > 2 and sys.argv[2] else []
use = [f for f in obs if f not in DROP]
def synth(lam, fTot, Fbol, band):
    # F_nu averaged with photon-counting weighting: <F_nu> = int F_lambda T lambda dlambda / int T c/lambda dlambda
    l, T = FIL[band]; fl = np.interp(np.log(l), np.log(lam), np.log(np.maximum(fTot, 1e-300))); lamFlam = Fbol*np.exp(fl)  # W/m2
    lm = l*1e-6; Flam = lamFlam/lm; num = np.trapezoid(Flam*T*lm, lm); den = np.trapezoid(T*c/lm, lm)
    return num/den/1e-32  # uJy
def mono(lam, fTot, Fbol, l0): return Fbol*np.interp(np.log(l0), np.log(lam), fTot)/(c/(l0*1e-6))/1e-32
rows = []
for s in sorted(glob.glob(f"{D}/*.s0*")):
    m = re.match(r"T(\d+)_(\w+)_Tin(\d+)\.s(\d+)", s.split("/")[-1]); txt = open(s).read(); mt = re.search(r"taufid=\s*([\d.Ee+-]+)", txt)
    if not mt: continue
    a = np.array([[float(v) for v in l.split()] for l in txt.splitlines() if l.strip() and not l.startswith("#") and len(l.split()) == 8]); a = a[a[:, 0] > 0]
    lam, fTot = a[:, 0], a[:, 1]; F1 = Lsun/(4*np.pi*d**2)
    u = {b: synth(lam, fTot, F1, b) for b in FIL}  # per Lsun
    y = np.array([obs[b] for b in use]); uu = np.array([u[b] for b in use]); w = 1/(REL*y)**2
    L = np.sum(w*uu*y)/np.sum(w*uu*uu); chi2 = float(np.sum(w*(L*uu-y)**2))
    fixed = {}
    for Lf in [3000, 5000, 8000, 15000, 30000, 100000]:
        fixed[Lf] = float(np.sum(w*(Lf*uu-y)**2))
    rows.append(dict(Ts=int(m[1]), dust=m[2], Tin=int(m[3]), tau=float(mt[1]), L=float(L), chi2=chi2, chi2_fixedL=fixed,
                     F062_mono=float(L*mono(lam, fTot, F1, 0.62)), **{b: float(L*u[b]) for b in FIL}))
good = [r for r in rows if r["chi2"] < 4.6]
print(f"models {len(rows)}; REL {REL}; bands {use}; exploratory cut chi2<4.6 -> {len(good)}")
if good:
    L = np.array([r["L"] for r in good]); print(f"  L free: {L.min():.0f}-{L.max():.0f} Lsun; tau {min(r['tau'] for r in good):.1f}-{max(r['tau'] for r in good):.1f}; Tin {sorted(set(r['Tin'] for r in good))}; Ts {sorted(set(r['Ts'] for r in good))}")
    for b in ["F770W", "F1000W", "F1500W", "F2100W"]:
        v = [r[b] for r in good]; print(f"  {b}: {min(v):.0f}-{max(v):.0f} uJy")
    print(f"  F062 (mono) max {max(r['F062_mono'] for r in good):.2g} uJy")
print("fixed-L test: number of models with chi2<4.6 at fixed L (any Ts/dust/Tin/tau):")
for Lf in [3000, 5000, 8000, 15000, 30000, 100000]:
    g = [r for r in rows if r["chi2_fixedL"][Lf] < 4.6]
    print(f"  L={Lf:>6}: {len(g):3d}" + (f"  Tin {sorted(set(r['Tin'] for r in g))} tau {min(r['tau'] for r in g):.1f}-{max(r['tau'] for r in g):.1f}  F2100W {min(r['F2100W']*Lf/r['L'] for r in g):.0f}-{max(r['F2100W']*Lf/r['L'] for r in g):.0f} uJy" if g else ""))
TAG = os.environ.get('TAG', ''); json.dump(rows, open(f"dusty_c5_fits_v2{TAG}_rel{REL}_{'-'.join(DROP) or 'all'}.json", "w"))
