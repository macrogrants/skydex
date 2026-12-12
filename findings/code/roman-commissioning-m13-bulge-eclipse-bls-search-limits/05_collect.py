"""Collect muse_eclipse search outputs: stage counts (real vs controls),
deduplicated catalogue passers, on-disk bycatch matches, Skydex check.
Usage: 05_collect.py
"""
import os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import glob, json
import numpy as np
import pandas as pd

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
WORK = os.path.join(ROOT, "work", "muse_eclipse")


def sep_arcsec(ra1, dec1, ra2, dec2):
    ra1, dec1, ra2, dec2 = map(np.radians, [ra1, dec1, ra2, dec2])
    c = np.sin(dec1) * np.sin(dec2) + np.cos(dec1) * np.cos(dec2) * np.cos(ra1 - ra2)
    return np.degrees(np.arccos(np.clip(c, -1, 1))) * 3600.0


def main():
    metas = []
    for jf in sorted(glob.glob(os.path.join(WORK, "search", "*.json"))):
        with open(jf) as f:
            m = json.load(f)
        m["file"] = os.path.basename(jf)[:-5]
        metas.append(m)
    rows = []
    for m in metas:
        for mode, c in m["counts"].items():
            rows.append(dict(src=m["src"], set=m["file"], mode=mode, **c))
    cnt = pd.DataFrame(rows)
    cnt.to_csv(os.path.join(WORK, "results", "stage_counts.csv"), index=False)
    summ = cnt.groupby(["src", "mode"])[["n_usable", "n_trigger", "n_A2", "n_single", "n_pass"]].sum()
    print(summ.to_string())
    # passers
    frames = []
    for m in metas:
        cf = os.path.join(WORK, "search", m["file"] + ".csv")
        if not os.path.exists(cf):
            continue
        d = pd.read_csv(cf)
        if len(d):
            frames.append(d)
    allr = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    allr.to_csv(os.path.join(WORK, "results", "all_rows.csv"), index=False)
    realpass = allr[(allr["mode"] == "real") & (allr.get("pass_all", 0) == 1)].copy() if len(allr) else allr
    print("real catalogue passers:", len(realpass))
    # dedup by position (2 arcsec), keep highest snr
    realpass = realpass.sort_values("snr", ascending=False)
    keep = []
    for _, r in realpass.iterrows():
        dup = False
        for k in keep:
            if sep_arcsec(r["ra"], r["dec"], k["ra"], k["dec"]) < 2.0:
                dup = True; break
        if not dup:
            keep.append(r)
    dedup = pd.DataFrame(keep)
    if len(dedup):
        dedup.to_csv(os.path.join(WORK, "results", "passers_dedup.csv"), index=False)
    # on-disk bycatch / known tables
    tables = []
    def loadtab(path, label, namecols):
        if not os.path.exists(path):
            return
        d = pd.read_csv(path, low_memory=False)
        if "ra" in d and "dec" in d:
            tables.append((label, d, namecols))
    loadtab(os.path.join(ROOT, "work/m13/results/candidates_final.csv"), "m13_candidates_final", ["name", "status", "P_h", "shape_class", "known:VSX", "known:SIMBAD", "known:GaiaDR3"])
    loadtab(os.path.join(ROOT, "work/m13/results/bycatch_dips_final.csv"), "m13_bycatch_dips", ["name", "periodic_name", "k_VSX"])
    loadtab(os.path.join(ROOT, "work/bulge/bycatch_A.csv"), "bulge_bycatch_A", ["sin_P"])
    loadtab(os.path.join(ROOT, "work/bulge/bycatch_B.csv"), "bulge_bycatch_B", ["vsx", "vivace", "known"])
    loadtab(os.path.join(ROOT, "work/bulge/bycatch_C.csv"), "bulge_bycatch_C", ["vsx", "vivace", "known"])
    out = []
    PR567 = (250.449692, 36.436435)
    for _, r in dedup.iterrows() if len(dedup) else []:
        rec = dict(src=r["src"], det=r["det"], date=r["date"], sid=r["sid"], ra=r["ra"], dec=r["dec"],
                   mag=r["mag"], period=float(r["bls_period"]), duration=float(r["bls_duration"]),
                   depth=float(r["depth"]), snr=float(r["snr"]),
                   sep_pr567=float(sep_arcsec(r["ra"], r["dec"], *PR567)))
        for label, d, namecols in tables:
            s = sep_arcsec(r["ra"], r["dec"], d["ra"].values.astype(float), d["dec"].values.astype(float))
            j = int(np.argmin(s))
            rec[f"nearest_{label}_arcsec"] = float(s[j])
            if s[j] < 2.0:
                for c in namecols:
                    if c in d.columns:
                        rec[f"{label}:{c}"] = str(d[c].values[j])[:120]
        out.append(rec)
    chk = pd.DataFrame(out)
    chk.to_csv(os.path.join(WORK, "results", "passer_catalogue_checks.csv"), index=False)
    print(chk.to_string() if len(chk) else "no passers")
    # skydex via match.py --csv
    if len(dedup):
        tmp = dedup[["ra", "dec"]].copy(); tmp["id"] = [f"P{i}" for i in range(len(tmp))]
        tmp.to_csv(os.path.join(WORK, "results", "passer_positions.csv"), index=False)
        print("wrote passer_positions.csv; run match.py --csv on it (see summary step)")


if __name__ == "__main__":
    main()
