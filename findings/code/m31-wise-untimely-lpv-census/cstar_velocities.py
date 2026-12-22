"""Radial velocities of the census carbon stars from DESI DR1 spectra.

DESI's Redrock has no carbon-star template, so it fits these stars as GALAXY/QSO at z~0.85 and gives no velocity.
Method: cross-correlate each M31 carbon-star spectrum against Milky Way carbon stars observed by DESI whose
velocity Gaia DR3 RVS has measured (Gaia DR3 LPVs flagged is_cstar). Each reference spectrum is shifted to rest
with its Gaia velocity; the target velocity is the median over the best-matching references.

Validation: the same machinery measures each reference star from the others (leave-one-out) and is compared with
its Gaia velocity, which gives the bias and scatter of the method (scatter includes Mira pulsation, ~10 km/s).

Inputs:  cache/cstar/desi_cstar_match.csv (scripts/cstar_desi_find.py), results/census_desi_spectra.csv
Outputs: results/cstar_velocities.csv, results/cstar_reference_loo.csv, results/cstar_velocities.txt,
         results/fig_cstar_velocities.png
"""
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from sparcl.client import SparclClient

ROOT = Path(__file__).resolve().parents[1]; R = ROOT / "results"; C = ROOT / "cache" / "cstar"
CKMS = 299792.458
LO, HI = 6000.0, 9000.0                      # observed range used (r + z arms; CN red system lives here)
TELLURIC = [(6860, 6960), (7150, 7350), (7580, 7720), (8120, 8360), (8900, 9100)]
VGRID = np.arange(-900.0, 500.01, 4.0)       # km/s
NBEST = 7                                    # references kept per target (highest peak correlation)
CN_CUT = 0.80                                # cn_7877 below this = carbon star (M stars are 0.85-1.23)

cl = SparclClient()

def fetch(targetids):
    f = cl.find(outfields=["sparcl_id", "targetid", "specprimary"],
                constraints={"targetid": [int(t) for t in targetids], "data_release": ["DESI-DR1"]}, limit=5000)
    F = pd.DataFrame(f.records)
    F = F[F.specprimary == True]
    out = {}
    for i in range(0, len(F), 200):
        res = cl.retrieve(uuid_list=list(F.sparcl_id[i:i + 200]), include=["targetid", "wavelength", "flux", "ivar"])
        for r in res.records:
            out[int(r.targetid)] = (np.array(r.wavelength), np.array(r.flux), np.array(r.ivar))
    return out

def normalise(w, f, iv):
    """Divide by a 151-pixel running median (~120 A), clip, return log-lambda grid arrays and a weight mask."""
    good = (iv > 0) & np.isfinite(f) & (w > LO) & (w < HI)
    for a, b in TELLURIC: good &= ~((w > a) & (w < b))
    ff = np.where(good, f, np.nan)
    s = pd.Series(ff).rolling(151, center=True, min_periods=40).median().to_numpy()
    n = ff / s - 1.0
    ok = good & np.isfinite(n) & (s > 0)
    n = np.where(ok, np.clip(n, -1.5, 1.5), 0.0)
    return np.log(w), n, ok.astype(float)

def ccf(lw_t, n_t, m_t, lw_r, n_r, m_r):
    """Correlation of target with reference (reference already at rest) as a function of target velocity."""
    out = np.full(len(VGRID), np.nan)
    for k, v in enumerate(VGRID):
        sh = np.log1p(v / CKMS)                           # observed = rest * (1 + v/c)
        nr = np.interp(lw_t - sh, lw_r, n_r, left=0, right=0)
        mr = np.interp(lw_t - sh, lw_r, m_r, left=0, right=0) > 0.99
        m = (m_t > 0) & mr
        if m.sum() < 500: continue
        a, b = n_t[m], nr[m]
        a = a - a.mean(); b = b - b.mean()
        out[k] = (a * b).sum() / np.sqrt((a * a).sum() * (b * b).sum())
    return out

def peak(c):
    if np.all(np.isnan(c)): return np.nan, np.nan
    k = int(np.nanargmax(c))
    if 0 < k < len(c) - 1 and np.isfinite(c[k - 1]) and np.isfinite(c[k + 1]):
        y0, y1, y2 = c[k - 1], c[k], c[k + 1]
        d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2) if (y0 - 2 * y1 + y2) != 0 else 0.0
        return VGRID[k] + d * (VGRID[1] - VGRID[0]), y1
    return VGRID[k], c[k]

# ---------------- references ----------------
M = pd.read_csv(C / "desi_cstar_match.csv")
M = M[M.specprimary == True].drop_duplicates("targetid")
print(f"Gaia carbon LPVs with RVS velocity and a DESI DR1 spectrum: {M.source_id.nunique()} stars, {len(M)} spectra")
refspec = fetch(M.targetid)
refs = []
for m in M.itertuples():
    if m.targetid not in refspec: continue
    w, f, iv = refspec[m.targetid]
    snr = np.nanmedian((f * np.sqrt(iv))[(iv > 0) & (w > 7800) & (w < 8800)])
    lw, n, mk = normalise(w / (1 + m.rv / CKMS), f, iv)          # to rest frame with the Gaia velocity
    lwo, no, mko = normalise(w, f, iv)                            # observed frame (for leave-one-out targets)
    refs.append(dict(tid=m.targetid, sid=m.source_id, rv=m.rv, rv_err=m.rv_err, G=m.G, snr=snr,
                     rest=(lw, n, mk), obs=(lwo, no, mko), spectype=m.spectype))
refs = [r for r in refs if r["snr"] > 5]
print(f"Gaia references with S/N>5 in 7800-8800 A: {len(refs)}")
# Second, independent anchor: the two bright carbon stars in the Draco dSph found by scripts/cstar_dsph_scan.py.
# Their velocity is Redrock's STAR fit; their mean is compared with Draco's systemic velocity (-290.7 km/s, Walker+2015).
DR = pd.read_csv(C / "dsph_cn.csv"); DR = DR[(DR.gal == "Draco") & (DR.cn_7877 < 0.8) & (DR.cn_9140 < 0.8) & (DR.snr > 50)]
drspec = fetch(DR.targetid)
draco = []
for m in DR.itertuples():
    w, f, iv = drspec[m.targetid]; v = m.z * CKMS
    draco.append(dict(tid=m.targetid, sid=-1, rv=v, rv_err=np.nan, G=np.nan, snr=m.snr,
                      rest=normalise(w / (1 + v / CKMS), f, iv), obs=normalise(w, f, iv), spectype="Draco"))
print("Draco carbon references:", [(d["tid"], round(d["rv"], 1)) for d in draco], "mean", round(np.mean([d["rv"] for d in draco]), 1))

def measure(obs, pool):
    pk = []
    for r in pool:
        c = ccf(*obs, *r["rest"]); v, h = peak(c)
        if np.isfinite(v): pk.append((h, v, r["tid"]))
    pk.sort(reverse=True)
    best = pk[:NBEST]
    vs = np.array([b[1] for b in best])
    return np.median(vs), 1.4826 * np.median(np.abs(vs - np.median(vs))), best[0][0] if best else np.nan, best

# ---------------- leave-one-out validation ----------------
loo = []
for i, r in enumerate(refs):
    v, s, h, _ = measure(r["obs"], refs[:i] + refs[i + 1:])
    loo.append(dict(targetid=r["tid"], source_id=r["sid"], G=r["G"], snr=r["snr"], gaia_rv=r["rv"], gaia_rv_err=r["rv_err"],
                    ccf_v=v, ccf_spread=s, peak=h, resid=v - r["rv"]))
L = pd.DataFrame(loo); L.to_csv(R / "cstar_reference_loo.csv", index=False)
res = L.resid.dropna(); bias = res.median(); rms = 1.4826 * np.median(np.abs(res - bias))
print(f"leave-one-out: N={len(res)}, median(CCF-Gaia)={bias:+.1f} km/s, robust sigma={rms:.1f} km/s, "
      f"|resid|>50: {(res.abs() > 50).sum()}")

dra_chk = []
for d in draco:
    v, sp, h, _ = measure(d["obs"], refs) if refs else (np.nan,) * 4
    dra_chk.append((d["tid"], d["rv"], v))
print("Draco stars measured with Gaia references (Redrock v, CCF v):", [(a, round(b, 1), round(c, 1)) for a, b, c in dra_chk])
allrefs = refs + draco

# leave-one-out at degraded S/N (to match the faint M31 targets): add noise to the reference being measured
rng = np.random.default_rng(1)
deg = []
for target_snr in (3, 5):
    for i, r in enumerate(refs[:40]):
        lw, n, mk = r["obs"]
        sig = np.std(n[mk > 0]) if (mk > 0).any() else 0
        noise = rng.normal(0, 1.0 / target_snr, len(n)) * (mk > 0)
        v, s, h, _ = measure((lw, n + noise, mk), refs[:i] + refs[i + 1:])
        deg.append(dict(snr=target_snr, resid=v - r["rv"]))
D = pd.DataFrame(deg)

# ---------------- M31 carbon stars ----------------
S = pd.read_csv(R / "census_desi_spectra.csv")
X = pd.read_csv(R / "census_desi_match.csv")[["desi_targetid", "final", "w1", "period_d", "proj_kpc", "xi", "eta", "ra", "dec"]]
S = S.merge(X.rename(columns={"desi_targetid": "targetid"}), on="targetid", how="left", suffixes=("", "_x"))
CS = S[(S.cn_7877 < CN_CUT) & S.desi_spectype.str.strip().isin(["GALAXY", "QSO"])].copy()
tspec = fetch(CS.targetid)
out = []
for m in CS.itertuples():
    w, f, iv = tspec[int(m.targetid)]
    obs = normalise(w, f, iv)
    v, s, h, best = measure(obs, allrefs)
    vd = [peak(ccf(*obs, *d["rest"]))[0] for d in draco]
    # noise bootstrap with the best references only
    pool = [r for r in allrefs if r["tid"] in {b[2] for b in best}]
    sd = np.where(iv > 0, 1 / np.sqrt(np.where(iv > 0, iv, 1)), 0)
    boots = []
    for b in range(20):
        fb = f + rng.normal(0, 1, len(f)) * sd
        vb, _, _, _ = measure(normalise(w, fb, iv), pool)
        boots.append(vb)
    out.append(dict(targetid=int(m.targetid), ra=m.ra, dec=m.dec, final=m.final, w1=m.w1, period_d=m.period_d,
                    proj_kpc=m.proj_kpc, xi=m.xi, eta=m.eta, median_snr=m.median_snr, cn_7877=m.cn_7877,
                    redrock_type=m.desi_spectype.strip(), v_ccf=v, v_template_spread=s,
                    v_boot_sigma=np.std(boots), peak_corr=h, v_draco_only=np.mean(vd), best_refs=";".join(str(b[2]) for b in best)))
V = pd.DataFrame(out)

def v_disk(xi, eta, vsys=-300.0, vrot=240.0, inc=77.0, pa=38.0):
    """Line-of-sight velocity of a flat, circular M31 disk at tangent-plane position (xi east, eta north, deg).
    SW major axis approaches (more negative), NE recedes."""
    p, i = np.radians(pa), np.radians(inc)
    X = xi * np.sin(p) + eta * np.cos(p)            # along major axis, + toward NE
    Y = (-xi * np.cos(p) + eta * np.sin(p)) / np.cos(i)
    return vsys + vrot * np.sin(i) * X / np.hypot(X, Y)
V["v_disk_model"] = v_disk(V.xi, V.eta)
V.to_csv(R / "cstar_velocities.csv", index=False)
# M stars (Redrock velocities) with the same model
Mst = S[S.desi_spectype.str.strip() == "STAR"].copy(); Mst["v_disk_model"] = v_disk(Mst.xi, Mst.eta)

lines = ["# Carbon-star velocities (scripts/cstar_velocities.py)",
         f"references: {len(refs)} Milky Way carbon LPVs (Gaia DR3 is_cstar, RVS velocity, DESI DR1 S/N>5)",
         f"leave-one-out vs Gaia: N={len(res)} median offset {bias:+.1f} km/s, robust sigma {rms:.1f} km/s",
         *[f"  degraded to S/N {s}: median {g.resid.median():+.1f}, robust sigma {1.4826*np.median(np.abs(g.resid-g.resid.median())):.1f} km/s, "
           f"|resid|>50: {(g.resid.abs()>50).sum()}/{len(g)}" for s, g in D.groupby('snr')],
         f"Draco carbon references (Redrock): {[round(d['rv'],1) for d in draco]}, mean {np.mean([d['rv'] for d in draco]):.1f} vs Draco systemic -290.7",
         f"Draco stars via Gaia references: {[(round(b,1), round(c,1)) for a,b,c in dra_chk]}",
         "", "Carbon stars (CCF); v_disk_model = flat disk, vsys -300, vrot 240, i 77, PA 38",
         V[["targetid", "final", "proj_kpc", "xi", "eta", "median_snr", "v_ccf", "v_draco_only", "v_template_spread", "v_boot_sigma", "peak_corr", "v_disk_model"]].round(2).to_string(index=False),
         "", "M stars (Redrock) with the same disk model",
         Mst[["targetid", "final", "proj_kpc", "xi", "eta", "median_snr", "desi_v", "v_disk_model"]].round(2).to_string(index=False)]
(R / "cstar_velocities.txt").write_text("\n".join(lines) + "\n", encoding="utf-8"); print("\n".join(lines))

# ---------------- figure ----------------
fig, ax = plt.subplots(1, 3, figsize=(15, 4.3))
ax[0].scatter(L.gaia_rv, L.ccf_v, s=14, c="k", label="Milky Way carbon stars (leave-one-out)")
dv = [d["rv"] for d in draco]; dc = [c_ for _, _, c_ in dra_chk]
ax[0].scatter(dv, dc, s=22, marker="s", c="#7c3aed", label="Draco carbon stars (Redrock vs CCF)")
lim = [min(np.nanmin(L.gaia_rv), min(dv)) - 30, np.nanmax(L.gaia_rv) + 30]
ax[0].plot(lim, lim, color="#dc2626", lw=0.8); ax[0].set_xlabel("reference velocity (km/s)"); ax[0].set_ylabel("DESI cross-correlation velocity (km/s)")
ax[0].legend(fontsize=7); ax[0].set_title(f"Method check: offset {bias:+.1f}, scatter {rms:.1f} km/s (N={len(L)})", fontsize=9)
# map: velocity colour on the M31 tangent plane
allv = pd.concat([pd.DataFrame(dict(xi=V.xi, eta=V.eta, v=V.v_ccf, kind="C", final=V.final)),
                  pd.DataFrame(dict(xi=Mst.xi, eta=Mst.eta, v=Mst.desi_v, kind="M", final=Mst.final))])
for k, mk in (("C", "*"), ("M", "o")):
    a = allv[allv.kind == k]
    sc = ax[1].scatter(a.xi, a.eta, c=a.v, cmap="coolwarm", vmin=-550, vmax=-50, s=90 if k == "C" else 40, marker=mk,
                       edgecolor="k", lw=0.4, label="carbon star" if k == "C" else "M star")
pa = np.radians(38); t = np.linspace(-3, 3, 2); ax[1].plot(t * np.sin(pa), t * np.cos(pa), color="grey", lw=0.6, ls="--")
ax[1].text(1.6 * np.sin(pa) + 0.1, 1.6 * np.cos(pa) + 0.5, "major axis\n(NE recedes)", fontsize=7, color="grey")
ax[1].scatter([0], [0], marker="+", c="k"); ax[1].set_xlim(2.6, -2.6); ax[1].set_ylim(-4, 3); ax[1].set_aspect("equal")
ax[1].set_xlabel("xi (deg, east left)"); ax[1].set_ylabel("eta (deg)"); ax[1].legend(fontsize=7, loc="lower left")
plt.colorbar(sc, ax=ax[1], label="heliocentric v (km/s)"); ax[1].set_title("Census stars with DESI velocities", fontsize=9)
# measured vs flat-disk prediction
for a, mk, c_, lab in ((V.assign(v=V.v_ccf), "*", "#f97316", "carbon (this work)"), (Mst.assign(v=Mst.desi_v), "o", "#2563eb", "M (Redrock)")):
    ax[2].scatter(a.v_disk_model, a.v, marker=mk, s=70 if mk == "*" else 30, c=c_, edgecolor="k", lw=0.4, label=lab)
ax[2].plot([-650, 0], [-650, 0], color="grey", lw=0.6); ax[2].axhspan(-150, 50, color="#e5e7eb", zorder=-1)
ax[2].text(-640, -100, "Milky Way foreground range", fontsize=7, color="#6b7280")
ax[2].set_xlabel("flat-disk prediction (km/s; vrot 240, i 77, PA 38)"); ax[2].set_ylabel("measured v (km/s)")
ax[2].legend(fontsize=7); ax[2].set_title("Against a simple disk model", fontsize=9)
fig.tight_layout(); fig.savefig(R / "fig_cstar_velocities.png", dpi=110)
