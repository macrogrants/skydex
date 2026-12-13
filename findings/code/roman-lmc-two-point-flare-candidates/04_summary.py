#!/usr/bin/env python
"""Aggregate screen/injection/pixel results, dedupe vs PR636, Skydex checks, limits, figures.
RULES: work/muse_lmcflares/RULES.md (frozen 2026-12-13T02:40Z)."""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
import sys, json, glob, subprocess
import numpy as np, pandas as pd
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RES = os.path.join(ROOT, "work", "muse_lmcflares", "results")
FIGS = os.path.join(ROOT, "work", "muse_lmcflares", "figs")
os.makedirs(FIGS, exist_ok=True)

def sep_arcsec(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = map(np.radians, [ra1, dec1, ra2, dec2])
    c = np.sin(dec1)*np.sin(dec2) + np.cos(dec1)*np.cos(dec2)*np.cos(ra1-ra2)
    return np.degrees(np.arccos(np.clip(c, -1, 1)))*3600.0

def main():
    sums = []
    for f in sorted(glob.glob(os.path.join(RES, "wfi*_d*_summary.json"))):
        try: sums.append(json.load(open(f)))
        except Exception: pass
    pairs = []
    for f in sorted(glob.glob(os.path.join(RES, "*_pairs.csv"))):
        try:
            d = pd.read_csv(f)
            if len(d): pairs.append(d)
        except Exception: pass
    P = pd.concat(pairs, ignore_index=True) if pairs else pd.DataFrame()
    counts = {}
    for mode in ("real", "inv", "scr"):
        row = {}
        for stage in ("pairs", "after_simult", "stageB"):
            row[stage] = int(sum(s["counts"].get(mode, {}).get(stage, 0) for s in sums))
        counts[mode] = row
    nqual = int(sum(s["nqual"] for s in sums)); star_hours = float(sum(s["star_hours_qual"] for s in sums))
    nsets = len(sums); nexp = int(sum(s["nexp"] for s in sums))
    # injections
    inj = []
    for f in sorted(glob.glob(os.path.join(RES, "*_inj.csv"))):
        try:
            d = pd.read_csv(f)
            if len(d): inj.append(d)
        except Exception: pass
    I = pd.concat(inj, ignore_index=True) if inj else pd.DataFrame()
    eff = {}
    if len(I):
        for (A, th), g in I.groupby(["A", "th_cad"]):
            outscope = g["maxrun_2p5"] >= 3
            eff["A=%g th=%g" % (A, th)] = dict(n=int(len(g)), rec=float(g["recovered"].mean()),
                                              recB=float(g["recovered_stageB"].mean()),
                                              frac_run_ge3=float(outscope.mean()))
    # PR636 dedupe for real stageB
    realB = P[(P["mode"] == "real") & (P["stageB"] == True)].copy() if len(P) else pd.DataFrame()
    dedupe = []
    pr636_path = os.path.join(ROOT, "skydex_repo", "findings", "code", "roman-commissioning-stellar-flare-candidates", "flare_catalogue.csv")
    pr = pd.read_csv(pr636_path) if os.path.exists(pr636_path) else pd.DataFrame()
    for _, c in realB.iterrows():
        ov = ""
        if len(pr):
            s = sep_arcsec(float(c["ra"]), float(c["dec"]), pr["ra"].values.astype(float), pr["dec"].values.astype(float))
            dt = np.abs(pr["t_peak_mjd"].values.astype(float) - float(c["mjd_j"]))
            m = (s < 2.0) & (dt < 0.05)
            if m.any(): ov = "PR636 overlap: " + ",".join(str(v) for v in pr["name"].values[m][:3])
        dedupe.append(dict(sid=int(c["sid"]), ra=float(c["ra"]), dec=float(c["dec"]), det=str(c["det"]), date=int(c["date"]),
                           mjd_j=float(c["mjd_j"]), pr636=ov))
    Dd = pd.DataFrame(dedupe); Dd.to_csv(os.path.join(RES, "dedupe_pr636.csv"), index=False)
    # pixel
    pix = pd.read_csv(os.path.join(RES, "pixel_check.csv")) if os.path.exists(os.path.join(RES, "pixel_check.csv")) else pd.DataFrame()
    npixpass = int(pix["pixel_pass"].sum()) if len(pix) and "pixel_pass" in pix else 0
    claim = []
    if len(pix) and npixpass:
        ovs = set(Dd.loc[Dd["pr636"] != "", "sid"]) if len(Dd) else set()
        for _, r in pix[pix["pixel_pass"] == True].iterrows():
            if int(r["sid"]) not in ovs: claim.append(int(r["sid"]))
    # Skydex checks for real stageB (short, offline index if present)
    skylog = os.path.join(RES, "skydex_checks.txt")
    with open(skylog, "w") as fh:
        if len(realB):
            fh.write("sets searched %d, real stageB %d\n" % (nsets, len(realB)))
            for _, c in realB.head(200).iterrows():
                for rad in (10, 2):
                    try:
                        o = subprocess.run([os.path.join(ROOT, ".venv", "bin", "python"), os.path.join(ROOT, "code", "skydex", "match.py"),
                                            str(float(c["ra"])), str(float(c["dec"])), str(rad)], capture_output=True, text=True, timeout=120, cwd=ROOT)
                        fh.write("sid %s rad %d rc %d\n%s\n" % (c["sid"], rad, o.returncode, (o.stdout or "")[:2000]))
                    except Exception as e:
                        fh.write("sid %s rad %d NOT CHECKED %r\n" % (c["sid"], rad, e))
        else:
            fh.write("no real stageB passers; Skydex per-candidate check not applicable\n")
    # limits for zero claim-ready (per injection cell, stageB efficiency; run>=3 cells excluded by construction check)
    limits = {}
    if not claim:
        for k, v in eff.items():
            e = v["recB"]
            if e > 0: limits[k] = dict(effB=e, rate95_per_star_hour=float(3.0 / (star_hours * e)) if star_hours else None,
                                       frac95=float(3.0 / (max(nqual, 1) * e)))
    agg = dict(nsets=nsets, nexp=nexp, nqual=nqual, star_hours=star_hours, counts=counts,
               n_inj=int(len(I)) if len(I) else 0, eff=eff, n_real_stageB=int(len(realB)),
               n_pr636_overlap=int(sum(1 for d in dedupe if d["pr636"])), npix=int(len(pix)), npixpass=npixpass,
               claim_sids=claim, limits=limits,
               sets=[dict(det=s["det"], date=s["date"], nqual=s["nqual"], nexp=s["nexp"]) for s in sums])
    json.dump(agg, open(os.path.join(RES, "aggregate.json"), "w"), indent=1, sort_keys=True)
    # figure: counts + efficiency
    try:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
        modes = ["real", "inv", "scr"]; x = np.arange(3); wdt = 0.25
        for i, st in enumerate(("pairs", "after_simult", "stageB")):
            ax[0].bar(x + (i-1)*wdt, [counts[m][st] for m in modes], wdt, label=st)
        ax[0].set_xticks(x); ax[0].set_xticklabels(modes); ax[0].set_yscale("log"); ax[0].legend(); ax[0].set_title("exactly-2 pairs by stage")
        for A in sorted(set(float(k.split()[0][2:]) for k in eff)):
            pts = [(float(k.split()[1][3:]), v["recB"]) for k, v in eff.items() if float(k.split()[0][2:]) == A]
            pts.sort(); ax[1].plot([p[0] for p in pts], [p[1] for p in pts], "o-", label="A=%g" % A)
        ax[1].set_xlabel("t_half (cadences)"); ax[1].set_ylabel("stageB recovery"); ax[1].set_ylim(-0.05, 1.05); ax[1].legend(); ax[1].set_title("injections (exactly-2 screen)")
        fig.tight_layout(); fig.savefig(os.path.join(FIGS, "counts_eff.png"), dpi=120); plt.close(fig)
    except Exception as e:
        print("fig fail", e, flush=True)
    with open(os.path.join(RES, "summary.txt"), "w") as fh:
        fh.write("MUSE_LMCFLARES SUMMARY (RULES frozen 2026-12-13T02:40Z)\n")
        fh.write(json.dumps(agg, indent=1, sort_keys=True))
        fh.write("\n\nPer-set:\n")
        for s in sums: fh.write("%s d%d nqual %d nexp %d counts %s\n" % (s["det"], s["date"], s["nqual"], s["nexp"], json.dumps(s["counts"])))
    print(json.dumps(agg, indent=1, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()
