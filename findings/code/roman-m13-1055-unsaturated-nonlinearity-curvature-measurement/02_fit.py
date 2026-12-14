import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
# Gaia->F146 transform: primary regressor-side faint anchor (G>=19.5, headline units),
# plus labelled sensitivities S-A (published brightflux coef), S-B (own wide fit), S-C (cubic colour anchor).
import numpy as np, pandas as pd, json
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
W = os.path.join(ROOT, "work/muse_m13nonlin")
def mad_sig(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return float(1.4826*np.median(np.abs(x-np.median(x)))) if len(x) else np.nan
def design(df, cubic=False):
    c = df.bp_rp.values - 1.0
    cols = [np.ones(len(df)), df.G.values-19.5, c, c**2]
    if cubic: cols.append(c**3)
    return np.column_stack(cols)
def clipped_fit(X, y, iters=3, nsig=3.0):
    keep = np.isfinite(y) & np.isfinite(X).all(1)
    coef = None
    for it in range(iters):
        coef, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
        r = y - X@coef
        s = mad_sig(r[keep]); med = np.median(r[keep])
        keep = np.isfinite(y) & (np.abs(r-med) <= nsig*s)
    coef, *_ = np.linalg.lstsq(X[keep], y[keep], rcond=None)
    r = y - X@coef
    return coef, keep, float(mad_sig(r[keep])), int(keep.sum()), int((~keep & np.isfinite(y)).sum())
U = pd.read_parquet(os.path.join(W, "units_base.parquet"))
L = pd.read_parquet(os.path.join(W, "units_loose.parquet"))
hl = U[U.tier_headline].copy()
print(f"headline units {len(hl)}", flush=True)
anchor = hl[hl.G.values>=19.5].copy()
print(f"anchor (G>=19.5) {len(anchor)}", flush=True)
rows = []
def fit_and_record(label, train, cubic=False):
    X = design(train, cubic); y = train.m_f146.values.astype(float)
    coef, keep, rms, nk, nc = clipped_fit(X, y)
    rows.append(dict(label=label, n_train=len(train), n_keep=nk, n_clipped=nc, rms_mad=rms,
                     a=float(coef[0]), b=float(coef[1]), c=float(coef[2]), d=float(coef[3]),
                     e=float(coef[4]) if cubic else 0.0, cubic=bool(cubic)))
    print(f"{label}: n={len(train)} keep={nk} clip={nc} MAD={rms:.4f} coef={np.round(coef,4)}", flush=True)
    return coef, keep
coefP, keepP = fit_and_record("primary_anchor_Gge19.5", anchor, cubic=False)
clo, chi = np.percentile(anchor.bp_rp.values[keepP], [1,99])
print(f"anchor bp_rp 1-99pct [{clo:.3f},{chi:.3f}]", flush=True)
coefC, _ = fit_and_record("S-C_cubic_anchor", anchor, cubic=True)
# S-B wide fit: sep<=0.10 base with sat0/qual/sharp, Gaia iso, nn>=1.5, G[17,20], m_f146[18,21]
sb_mask = (U.sat_frac.values==0)&(U.qual.values==True)&(U.sharp.values>=0.3)&(U.sharp.values<=1.3)&(U.gsep2.values>=2.5)&(U.nn.values>=1.5)&(U.G.values>=17)&(U.G.values<=20)&(U.m_f146.values>=18)&(U.m_f146.values<=21)
coefB, _ = fit_and_record("S-B_wide", U[sb_mask].copy(), cubic=False)
# S-A published brightflux coefficients (quoted): m = 1.699148504837192 + 0.9683718065934959*G -1.0165733093161409*bp_rp
info = json.load(open(os.path.join(ROOT, "work/muse_m13brightflux/results/catalogue_info.json")))
coefA = info["coef_mf146"]
rows.append(dict(label="S-A_brightflux_published_rawcoef", n_train=int(info["n_C"]), n_keep=np.nan, n_clipped=np.nan,
                 rms_mad=float(info["sigma_ctrl"]), a=float(coefA[0]), b=float(coefA[1]),
                 c=float(coefA[2]), d=0.0, e=0.0, cubic=False))
print(f"S-A published coef [const,G,bp]={coefA} sigma={info['sigma_ctrl']} n_C={info['n_C']}", flush=True)
# NOTE S-A parametrisation differs (raw G, bp_rp); stored a above is NOT comparable-pivot; prediction uses raw form in apply().
pd.DataFrame(rows).to_csv(os.path.join(W, "calibration.csv"), index=False)
json.dump(dict(primary=coefP.tolist(), cubic=coefC.tolist(), wideB=coefB.tolist(), brightA=list(map(float,coefA)),
               colour_lo=float(clo), colour_hi=float(chi),
               anchor_n=int(len(anchor)), anchor_keep=int(keepP.sum())),
          open(os.path.join(W, "calib.json"), "w"), indent=1)
def pred(df, coef, kind):
    if kind == "A":
        return coef[0] + coef[1]*df.G.values + coef[2]*df.bp_rp.values
    return design(df, cubic=(kind=="C")) @ coef
def attach(df, tag):
    df = df.copy()
    df["mp"] = pred(df, coefP, "P")
    df["mp_A"] = pred(df, coefA, "A")
    df["mp_B"] = pred(df, coefB, "P")
    df["mp_C"] = pred(df, coefC, "C")
    df["colour_guard"] = (df.bp_rp.values>=clo)&(df.bp_rp.values<=chi)
    df["tag"] = tag
    return df
U2 = attach(U, "base"); L2 = attach(L, "loose")
U2.to_parquet(os.path.join(W, "units_fit.parquet"))
L2.to_parquet(os.path.join(W, "units_loose_fit.parquet"))
for lab, m in [("headline", U2.tier_headline.values), ("headline+colour_guard", U2.tier_headline.values & U2.colour_guard.values)]:
    sub = U2[m]
    fitdom = (sub.mp.values>=17.0)&(sub.mp.values<21.5)
    print(f"{lab}: n={len(sub)} fit-domain={int(fitdom.sum())} mp quantiles={np.round(np.percentile(sub.mp.values,[0,5,50,95,100]),2) if len(sub) else []}", flush=True)
    print(f"  by date: {sub.groupby('date').size().to_dict()}  by det(date0): {sub[sub.date==0].det.value_counts().sort_index().to_dict()}", flush=True)
    print(f"  by det(date1): {sub[sub.date==1].det.value_counts().sort_index().to_dict()}", flush=True)
print("DONE fit", flush=True)
