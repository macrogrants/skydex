import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io
import json
import subprocess
import sys
import time

import numpy as np
import pandas as pd
import requests
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kepstreamlib as K

OUT = "work/muse_gaiadr4kepstreams"
ROMAN_EPOCH = 2026.83


def sph(ra, dec):
    r = np.radians(np.asarray(ra, float))
    d = np.radians(np.asarray(dec, float))
    return np.c_[np.cos(d) * np.cos(r), np.cos(d) * np.sin(r), np.sin(d)]


def match_frac(ra_p, dec_p, tree_data_unit, radius_as):
    t = cKDTree(tree_data_unit)
    dist, idx = t.query(sph(ra_p, dec_p), k=1)
    sep = dist * 206265.0
    return sep <= radius_as, sep, idx


def roman_checks(targets, audit):
    ra0, dec0 = float(audit["ra0"]), float(audit["dec0"])
    R = pd.read_parquet("work/muse_kepgaia4new/sample_1087.parquet")
    rtree = sph(R["ra"].values, R["dec"].values)
    ref = pd.read_parquet(os.path.join(OUT, "sample.parquet"),
                          columns=["source_id", "ref_epoch"]).drop_duplicates("source_id")
    refmap = dict(zip(ref["source_id"].values, ref["ref_epoch"].values))
    pm_lists = {}
    for name, fn in [("kepler_candidates", "work/pm/kepler1087/products/kepler_candidates.csv"),
                     ("kepler_confirmed_all", "work/pm/kepler1087/products/kepler_confirmed_all.csv")]:
        d = pd.read_csv(fn, usecols=["rra", "rdec"])
        pm_lists[name] = sph(d["rra"].values, d["rdec"].values)
    rows = []
    for _, t in targets.iterrows():
        rank = int(t["peak_rank"])
        mem = pd.read_csv(os.path.join(OUT, "peak_members", "peak_%03d.csv" % rank))
        checkable = mem[mem["phot_g"] <= 19.5].copy()
        refep = np.array([refmap.get(s, 2017.5) for s in checkable["source_id"].values], float)
        refep = np.where(np.isfinite(refep), refep, 2017.5)
        dt = ROMAN_EPOCH - refep
        ra_p = checkable["ra"].values + (checkable["pmra"].values * dt / 3.6e6) / np.cos(np.radians(checkable["dec"].values))
        dec_p = checkable["dec"].values + checkable["pmdec"].values * dt / 3.6e6
        ra_p = ra_p % 360.0
        hit, sep, idx = match_frac(ra_p, dec_p, rtree, 1.5)
        ra_s = (ra_p + (60.0 / 3600.0) / np.cos(np.radians(dec_p))) % 360.0
        hit_s, _, _ = match_frac(ra_s, dec_p, rtree, 1.5)
        rec = dict(peak_rank=rank, centre_ra=float(t["centre_ra"]), centre_dec=float(t["centre_dec"]),
                   S=float(t["S"]), N=int(t["N"]), n_members=int(len(mem)),
                   n_checkable_Gle19p5=int(len(checkable)),
                   n_roman_match=int(hit.sum()),
                   roman_frac=float(hit.mean()) if len(checkable) else np.nan,
                   roman_frac_shift60=float(hit_s.mean()) if len(checkable) else np.nan,
                   n_roman_shift60=int(hit_s.sum()),
                   median_n_det_roman=float(np.median(R["n_det"].values[idx[hit]])) if hit.any() else np.nan)
        for name, tree in pm_lists.items():
            h2, _, _ = match_frac(ra_p, dec_p, tree, 2.0)
            rec["n_in_" + name] = int(h2.sum())
        rec["roman_gate_pass"] = bool(rec["n_checkable_Gle19p5"] > 0
                                      and rec["roman_frac"] >= 0.30
                                      and rec["roman_frac"] > rec["roman_frac_shift60"]
                                      and rec["n_roman_match"] >= 5)
        rows.append(rec)
        print(rec, flush=True)
    return pd.DataFrame(rows)


def skydex_checks(targets, audit):
    ra0, dec0 = float(audit["ra0"]), float(audit["dec0"])
    rows = []
    notes = []
    for _, t in targets.iterrows():
        rank = int(t["peak_rank"])
        e1x, e1y = K.unrotate(np.array([-float(t["L_deg"]) / 2]), np.array([0.0]), float(t["theta_deg"]))
        e2x, e2y = K.unrotate(np.array([float(t["L_deg"]) / 2]), np.array([0.0]), float(t["theta_deg"]))
        pts = [("centre", float(t["centre_ra"]), float(t["centre_dec"]))]
        for lab, ox, oy in [("end1", float(e1x[0]), float(e1y[0])), ("end2", float(e2x[0]), float(e2y[0]))]:
            era, edec = K.untangent(np.array([float(t["centre_x"]) + ox]),
                                    np.array([float(t["centre_y"]) + oy]), ra0, dec0)
            pts.append((lab, float(era[0]) % 360.0, float(edec[0])))
        for lab, ra_q, dec_q in pts:
            out = subprocess.run([".venv/bin/python", "code/skydex/match.py",
                                  "%.6f" % ra_q, "%.6f" % dec_q, "60"],
                                 capture_output=True, text=True, timeout=300)
            txt = (out.stdout or "") + (out.stderr or "")
            notes.append("peak %d %s ra=%.5f dec=%.5f rc=%d\n%s" % (rank, lab, ra_q, dec_q, out.returncode, txt))
            nmatch = 0
            for line in txt.splitlines():
                if "match(es) in" in line:
                    try:
                        nmatch = int(line.split(":")[1].strip().split(" ")[0])
                    except Exception:
                        nmatch = -1
            rows.append(dict(peak_rank=rank, point=lab, ra=ra_q, dec=dec_q,
                             n_matches=nmatch, rc=out.returncode))
    with open(os.path.join(OUT, "skydex_checks.txt"), "w") as f:
        f.write("\n".join(notes))
    return pd.DataFrame(rows)


def simbad_checks(targets, audit):
    url = "https://simbad.harvard.edu/simbad/sim-tap/sync"
    hdr = {"User-Agent": "sky-gaiadr4kepstreams/1.0"}
    def tap(adql):
        for k in range(3):
            try:
                r = requests.get(url, params={"REQUEST": "doQuery", "LANG": "ADQL",
                                              "FORMAT": "csv", "QUERY": adql},
                                 headers=hdr, timeout=120)
                if r.status_code == 200 and r.text.strip():
                    time.sleep(0.6)
                    return r.text
                print("SIMBAD http", r.status_code, r.text[:150], flush=True)
            except Exception as e:
                print("SIMBAD err", repr(e), flush=True)
            time.sleep(5 * (k + 1))
        return None
    def cone(ra, dec, rad_deg):
        return tap("SELECT TOP 2000 main_id,otype,ra,dec FROM basic WHERE "
                   "CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.5f,%.5f,%.5f))=1" % (ra, dec, rad_deg))
    can = cone(290.22083, 37.77806, 0.08)
    can_ok = False
    can_text = ""
    if can:
        can_text = can
        can_ok = ("NGC 6791" in can) or ("6791" in can)
    print("SIMBAD canary NGC6791 ok=", can_ok, flush=True)
    name_txt = tap("SELECT main_id,otype,ra,dec FROM basic WHERE main_id='NGC 6791'")
    rows = []
    texts = {"canary_ngc6791": can_text, "name_ngc6791": name_txt or ""}
    if not can_ok:
        for _, t in targets.iterrows():
            rows.append(dict(peak_rank=int(t["peak_rank"]), point="all", status="NOT CHECKED canary failed"))
        return pd.DataFrame(rows), texts, False
    ra0, dec0 = float(audit["ra0"]), float(audit["dec0"])
    for _, t in targets.iterrows():
        rank = int(t["peak_rank"])
        rad = min(1.5, max(0.5, float(t["L_deg"]) / 4))
        pts = [("centre", float(t["centre_ra"]), float(t["centre_dec"]), rad)]
        e1x, e1y = K.unrotate(np.array([-float(t["L_deg"]) / 2]), np.array([0.0]), float(t["theta_deg"]))
        e2x, e2y = K.unrotate(np.array([float(t["L_deg"]) / 2]), np.array([0.0]), float(t["theta_deg"]))
        for lab, ox, oy in [("end1", float(e1x[0]), float(e1y[0])), ("end2", float(e2x[0]), float(e2y[0]))]:
            ex = float(t["centre_x"]) + ox
            ey = float(t["centre_y"]) + oy
            era, edec = K.untangent(np.array([ex]), np.array([ey]), ra0, dec0)
            pts.append((lab, float(era[0]) % 360, float(edec[0]), 0.2))
        cluster_types = ("Cl", "Gl", "St*Cl", "OpCl", "Gr*", "Dwarf", "stream", "HII")
        for lab, ra_q, dec_q, rad_q in pts:
            txt = cone(ra_q, dec_q, rad_q)
            key = "peak%d_%s" % (rank, lab)
            texts[key] = txt or ""
            n = -1
            hits = ""
            if txt:
                try:
                    d = pd.read_csv(io.StringIO(txt))
                    n = int(len(d))
                    if n and "otype" in d.columns:
                        sel = d[d["otype"].astype(str).str.contains("opc|glc|cl|dwarf|gr", case=False, na=False)]
                        hits = ";".join(("%s[%sLong]" % (a, b)) if False else ("%s(%s)" % (a, b))
                                        for a, b in zip(sel["main_id"].astype(str)[:10], sel["otype"].astype(str)[:10]))
                except Exception as e:
                    hits = "parse err %r" % e
            rows.append(dict(peak_rank=rank, point=lab, ra=ra_q, dec=dec_q, radius_deg=rad_q,
                             n_simbad=n, cluster_hits=hits,
                             status="checked" if txt else "NOT CHECKED query failed"))
            print(rows[-1], flush=True)
    return pd.DataFrame(rows), texts, True


def main():
    with open(os.path.join(OUT, "audit.json")) as f:
        audit = json.load(f)
    cand = pd.read_csv(os.path.join(OUT, "candidates.csv")) if os.path.exists(os.path.join(OUT, "candidates.csv")) else pd.DataFrame()
    qc = pd.read_csv(os.path.join(OUT, "peaks_qc.csv"))
    if len(cand) and "all_gates" in cand.columns and bool(cand["all_gates"].any()):
        targets = cand
        print("targets: gate-passing candidates", len(targets), flush=True)
    else:
        targets = qc.sort_values("S", ascending=False).head(3).copy()
        print("targets: top-3 diagnostics (no gate-passing candidate)", len(targets), flush=True)
    targets.to_csv(os.path.join(OUT, "check_targets.csv"), index=False)
    rc = roman_checks(targets, audit)
    rc.to_csv(os.path.join(OUT, "roman_checks.csv"), index=False)
    sk = skydex_checks(targets, audit)
    sk.to_csv(os.path.join(OUT, "skydex_summary.csv"), index=False)
    sb, texts, can_ok = simbad_checks(targets, audit)
    sb.to_csv(os.path.join(OUT, "simbad_summary.csv"), index=False)
    with open(os.path.join(OUT, "simbad_texts.json"), "w") as f:
        json.dump(texts, f, indent=1)
    with open(os.path.join(OUT, "checks_status.json"), "w") as f:
        json.dump(dict(simbad_canary_ok=bool(can_ok),
                       n_targets=int(len(targets)),
                       roman_gate_pass=[bool(v) for v in rc["roman_gate_pass"].values] if len(rc) else []), f, indent=1)
    print("DONE", flush=True)


if __name__ == "__main__":
    main()
