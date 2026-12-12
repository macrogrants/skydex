import os
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_k] = "1"
"""SIMBAD (Harvard TAP mirror) known-object checks (RULES.md section 5).
Must-return control: cone on N132D must return rows. Read-only, generic UA.
Usage: 05_catalog.py   (expects work/muse_snr/candidates_real.csv if present)"""
import csv, json, math, sys, time
import requests

UA = {"User-Agent": "muse-snr-search/1.0 (public-data research)"}
TAP = "https://simbad.harvard.edu/simbad/sim-tap/sync"

def tap(query, timeout=120):
    r = requests.get(TAP, params={"query": query, "format": "csv", "LANG": "ADQL", "REQUEST": "doQuery"}, headers=UA, timeout=timeout)
    r.raise_for_status()
    lines = [l for l in r.text.strip().splitlines() if l.strip()]
    if len(lines) < 2:
        return []
    hdr = [h.strip().strip('"') for h in lines[0].split(",")]
    out = []
    for l in lines[1:]:
        vals = [v.strip().strip('"') for v in l.split(",")]
        out.append(dict(zip(hdr, vals)))
    return out

NEB = "(otype='SNR' OR otype='PN' OR otype='HII' OR otype='Cl*' OR otype='OpC' OR otype='GlC' OR otype='MoC' OR otype='Em*')"
def cone(ra, dec, rad_as):
    q = ("SELECT TOP 200 main_id, ra, dec, otype FROM basic "
         f"WHERE {NEB} AND 1=CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', {ra}, {dec}, {rad_as/3600.0}))")
    return tap(q)

def main():
    log = {"date_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "queries": []}
    # must-return control: N132D = MCSNR J0525-6938, a known LMC SNR
    ctrl = cone(81.2596, -69.6442, 120.0)
    log["control_N132D"] = ctrl[:5]
    log["queries"].append("control N132D cone 60as")
    print("CONTROL N132D:", ctrl[:3])
    if not ctrl:
        print("CONTROL FAILED - SIMBAD counts as not checked")
        json.dump(log, open("work/muse_snr/catalog_log.json", "w"), indent=1)
        return
    # footprint bbox from tiles
    ras, decs = [], []
    for fn in sorted(os.listdir("work/muse_snr/tiles")):
        import numpy as np
        d = np.load(f"work/muse_snr/tiles/{fn}", allow_pickle=True)
        ras.append(float(d["ra_c"])); decs.append(float(d["dec_c"]))
    ra0, ra1 = min(ras)-0.15, max(ras)+0.15
    dec0, dec1 = min(decs)-0.15, max(decs)+0.15
    log["bbox"] = [ra0, ra1, dec0, dec1]
    # all SIMBAD SNR-type objects in bbox (positive-control population)
    q = ("SELECT TOP 500 main_id, ra, dec, otype FROM basic "
         f"WHERE otype='SNR' AND ra BETWEEN {ra0} AND {ra1} AND dec BETWEEN {dec0} AND {dec1}")
    snrs = tap(q)
    log["snr_in_bbox"] = snrs
    print(f"SNR-type in bbox: {len(snrs)}")
    with open("work/muse_snr/simbad_snr_bbox.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["main_id","ra","dec","otype"]); w.writeheader()
        for r in snrs: w.writerow({k: r.get(k,"") for k in ["main_id","ra","dec","otype"]})
    # candidate cones (real variant only, if file exists)
    cand_path = "work/muse_snr/candidates_real.csv"
    matches = []
    if os.path.exists(cand_path):
        for r in csv.DictReader(open(cand_path)):
            rad = max(float(r["radius_as"]), 60.0)
            rows = cone(float(r["ra"]), float(r["dec"]), rad)
            for m in rows:
                try:
                    sep = math.hypot((float(m["ra"])-float(r["ra"]))*math.cos(math.radians(float(r["dec"]))),
                                     float(m["dec"])-float(r["dec"]))*3600
                except Exception:
                    sep = -1
                matches.append(dict(cell=r["cell"], ra=r["ra"], dec=r["dec"], radius_as=r["radius_as"],
                                    main_id=m.get("main_id",""), otype=m.get("otype",""),
                                    mra=m.get("ra",""), mdec=m.get("dec",""), sep_as=round(sep,1)))
            time.sleep(0.2)
    with open("work/muse_snr/candidate_simbad_matches.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["cell","ra","dec","radius_as","main_id","otype","mra","mdec","sep_as"])
        w.writeheader(); w.writerows(matches)
    print(f"candidate matches: {len(matches)}")
    json.dump(log, open("work/muse_snr/catalog_log.json", "w"), indent=1)

if __name__ == "__main__":
    main()
