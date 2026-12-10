"""Step 7: first-pass 'is it already known?' for every star flagged by the real run.
Sources: AAVSO VSX bulk file version 2026-10-18 (10 arcsec; see 07a_vsx_local.py), TESS EB catalogue Prsa+ 2022 (TIC), Gaia DR3 vari_eclipsing_binary,
Gaia DR3 vari_classifier_result, Gaia DR3 NSS Eclipsing* solutions, SIMBAD object type (Harvard mirror, from the TIC match).
A missing input table is recorded as an error, never as a non-match.
Usage: 07_known_bulk.py -> known_bulk.csv"""
import csv, json, os, sys, time, requests
import math
def load_vsx():
    """VSX entries near sample stars (from the 2026-10-18 bulk file), hashed on 0.05 deg cells."""
    g = {}
    for r in csv.DictReader(open("cats/vsx_near.csv")):
        ra, dec = float(r["ra"]), float(r["dec"])
        g.setdefault((int(ra * math.cos(math.radians(dec)) * 20 // 1), int(dec * 20 // 1)), []).append((ra, dec, r))
    return g
def vsx(g, ra, dec, rad_arcsec=10.0):
    out = []
    cd = math.cos(math.radians(dec)); ci, cj = int(ra * cd * 20 // 1), int(dec * 20 // 1)
    for di in (-1, 0, 1):
        for dj in (-1, 0, 1):
            for a, d, r in g.get((ci + di, cj + dj), []):
                sep = 3600 * math.hypot((a - ra) * cd, d - dec)
                if sep <= rad_arcsec and r["varflag"] != "3":   # VSX flag 3 = non-variable; 2 = duplicate still counts
                    out.append(dict(Name=r["name"], VariabilityType=r["type"], Period=r["period"], sep=round(sep, 1)))
    return out
def load_set(path, key):
    return {r[key]: r for r in csv.DictReader(open(path))} if os.path.exists(path) else None
if __name__ == "__main__":
    # positive control on the VSX path: FU Pup (EA), which is in the sample
    G = load_vsx()
    pc = vsx(G, 116.54204006622017, -16.10076483889331)
    assert pc and pc[0]["Name"] == "FU Pup", "VSX positive control failed"
    assert vsx(G, 10.0, 10.0) == [], "VSX negative control failed"
    samp = {r["tic"]: r for r in csv.DictReader(open("sample.csv")) if r["tic"]}
    prsa = set()
    for l in open("cats/prsa22.tsv"):
        p = l.split("\t")
        if p[0].strip().isdigit(): prsa.add(str(int(p[0])))
    assert "334061347" in prsa or len(prsa) > 4000
    eb3 = load_set("cats/gaia_dr3_eb.csv", "source_id"); cls3 = load_set("cats/gaia_dr3_cls.csv", "source_id"); nssE = load_set("cats/gaia_dr3_nss_ecl.csv", "source_id")
    sim = {r["source_id"]: r for r in csv.DictReader(open("tic_match.csv")) if r["tic"]}
    cache = {}
    WHICH = sys.argv[1] if len(sys.argv) > 1 else "real"          # "control": same check on the sign-flipped hits
    OUTF = "known_bulk.csv" if WHICH == "real" else "known_bulk_ctrl.csv"
    rows = [r for r in csv.DictReader(open("flagged.csv")) if r["which"] == WHICH]
    out = []
    for i, r in enumerate(rows):
        tic = r["tic"]; s = samp[tic]
        if True:
            v = vsx(G, float(s["ra"]), float(s["dec"]))
            d = dict(tic=tic, vsx_status="error" if v is None else "ok", vsx_n=0 if not v else len(v),
                     vsx_name="; ".join(x.get("Name", "") for x in (v or [])), vsx_type="; ".join(x.get("VariabilityType", "") or "?" for x in (v or [])),
                     vsx_period="; ".join(str(x.get("Period", "")) for x in (v or [])))
            cache[tic] = d
        d = dict(cache[tic]); sid = r["source_id"]
        d.update(source_id=sid, in_prsa22=int(tic in prsa),
                 gaia_dr3_eb="ERR" if eb3 is None else int(sid in eb3),
                 gaia_dr3_class="ERR" if cls3 is None else cls3.get(sid, {}).get("best_class_name", ""),
                 gaia_dr3_nss_ecl="ERR" if nssE is None else int(sid in nssE),
                 simbad_otype=sim.get(sid, {}).get("simbad_otype", ""), simbad_main_id=sim.get(sid, {}).get("simbad_main_id", ""))
        known = []
        if d["vsx_n"]: known.append("VSX")
        if d["in_prsa22"]: known.append("Prsa22")
        if d["gaia_dr3_eb"] == 1: known.append("GaiaDR3_EB")
        if d["gaia_dr3_nss_ecl"] == 1: known.append("GaiaDR3_NSS_Ecl")
        if d["gaia_dr3_class"] in ("ECL",): known.append("GaiaDR3_class_ECL")
        if d["simbad_otype"] in ("EB*", "El*", "EclBin", "EllipVar"): known.append("SIMBAD_" + d["simbad_otype"])
        d["known"] = "|".join(known)
        d["lookup_error"] = int(d["vsx_status"] != "ok" or "ERR" in (d["gaia_dr3_eb"], d["gaia_dr3_class"], d["gaia_dr3_nss_ecl"]))
        out.append(d)
    w = csv.DictWriter(open(OUTF, "w"), fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    import collections
    print("flagged", len(out), "known", sum(1 for d in out if d["known"]), "lookup errors", sum(d["lookup_error"] for d in out),
          "unknown so far", sum(1 for d in out if not d["known"] and not d["lookup_error"]))
    print(collections.Counter(d["known"] for d in out).most_common(12))
