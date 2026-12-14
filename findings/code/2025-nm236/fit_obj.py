"""N-body fit of MPC observations (nbfit from the NZ546 work) with outlier rejection.
Usage: fit_obj.py "2010 XS58" [extra_rows.json]
Writes ./fits/<desig>.json with state, cov (bary ICRF, au, au/d) at jd0 2461200.5 TDB.
"""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("RTP_DATA", "./data")
import nbfit, loadobs
desig = sys.argv[1]
js = json.load(open(f"./mpc/{desig.replace(' ', '_')}_obs.json"))[0]["ADES_DF"]
rows = []
for r in js:
    if r.get("Obstype", "optical") != "optical" or r.get("deprecated"): continue
    if r["stn"] in ("C51", "C57", "250", "247", "C53", "C59", "274", "245") : continue  # space-based / roving: skip
    y = int(r["obstime"][:4])
    dflt = 1.0 if y < 2000 else (0.5 if y < 2012 else 0.3)
    sra = float(r["rmsra"]) if r.get("rmsra") not in (None, "") else dflt
    sde = float(r["rmsdec"]) if r.get("rmsdec") not in (None, "") else dflt
    if r["stn"] == "X05" and r.get("rmsra") in (None, ""): sra = sde = 0.1
    rows.append(dict(t=r["obstime"], ra=float(r["ra"]), dec=float(r["dec"]), sra=max(sra, 0.05), sdec=max(sde, 0.05),
                     stn=r["stn"], src="MPC"))
if len(sys.argv) > 2:
    rows += json.load(open(sys.argv[2]))
rows.sort(key=lambda r: r["t"])
jd0 = 2461200.5
x0 = loadobs.mpc_state(desig, jd0)
o = nbfit.Obs(rows)
use = np.ones(len(rows), bool)
x = x0
for rnd in range(4):
    x, cov, dra, dde, chi2 = nbfit.fit(x, jd0, o, use=use, verbose=False)
    nr = np.hypot(dra / o.sra, dde / o.sdec)
    new = nr < 4.0
    print(f"round {rnd}: chi2 {chi2:.1f} n_used {use.sum()} / {len(use)}", flush=True)
    if (new == use).all(): break
    use = new
# rescale covariance if reduced chi2 > 1
dof = 2 * use.sum() - 6
s2 = max(1.0, chi2 / dof)
cov = cov * s2
el = nbfit.bary_elements(x, jd0)
rng = np.random.default_rng(1)
C = rng.multivariate_normal(x, cov, 200)
E = [nbfit.bary_elements(c, jd0) for c in C]
sd = {k: float(np.std([e[k] for e in E])) for k in ("a", "e", "i", "q")}
print(desig, {k: round(v, 5) for k, v in el.items()}, "sd", {k: round(v, 6) for k, v in sd.items()}, f"chi2/dof {chi2:.1f}/{dof}")
os.makedirs("./fits", exist_ok=True)
json.dump(dict(desig=desig, state=x.tolist(), cov=cov.tolist(), jd0=jd0, el=el, sd=sd, chi2=float(chi2), dof=int(dof),
               n=len(rows), n_used=int(use.sum()), first=rows[0]["t"], last=rows[-1]["t"],
               resid=[dict(t=r['t'], stn=r['stn'], src=r['src'], dra=float(a), ddec=float(b), used=bool(u))
                      for r, a, b, u in zip(rows, dra, dde, use)]),
          open(f"./fits/{desig.replace(' ', '_')}.json", "w"), indent=1)
