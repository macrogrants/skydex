"""Independent re-fetch of the NOIRLab Source Catalog DR2 (Nidever et al. 2021) proper motion of CWISE J202138.11-562826.9
from NOIRLab Astro Data Lab TAP, with two controls run in the same session:
  (1) positive control: 2MASSI J0443058-320209 (L6, Gaia DR3 4877448669035035520): NSC DR2 motion vs Gaia DR3 motion;
  (2) field calibration: every Gaia DR3 star with G 17-20.5 within 1.8' of the target, NSC DR2 minus Gaia DR3 motion
      (gives the NSC zero point and how far its quoted errors understate the true scatter at this position).
Writes nsc_dr2_check.json. An empty or non-CSV reply is a failed lookup, not 'no source'.
Usage: 20_nsc_check.py outdir"""
import sys, os, csv, io, json, math, time, urllib.request, urllib.parse
UA = {"User-Agent": "skydex-client"}; out = sys.argv[1]
DL = "https://datalab.noirlab.edu/tap/sync"; GA = "https://gea.esac.esa.int/tap-server/tap/sync"
def tap(url, q, lead):
    d = urllib.parse.urlencode(dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q)).encode()
    for k in range(3):
        try:
            t = urllib.request.urlopen(urllib.request.Request(url, data=d, headers=UA), timeout=180).read().decode()
            if t.startswith(lead): return list(csv.DictReader(io.StringIO(t)))
        except Exception: pass
        time.sleep(20 * (k + 1))
    raise RuntimeError("lookup failed: " + q[:80])
NSCQ = "SELECT ra,dec,pmra,pmdec,pmraerr,pmdecerr,ndet,mjd,deltamjd,gmag,rmag,imag,zmag,ymag,class_star FROM nsc_dr2.object WHERE ra BETWEEN %f AND %f AND dec BETWEEN %f AND %f"
R = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "service": DL, "table": "nsc_dr2.object"}
q = NSCQ % (305.4071, 305.4101, -56.4747, -56.4731); R["target_query"] = q
R["target"] = tap(DL, q, "ra,")
g = tap(GA, "SELECT source_id,ra,dec,pmra,pmdec,pmra_error,pmdec_error,parallax FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',70.7742,-32.0358,0.006))", "source_id")
n = tap(DL, NSCQ % (70.7725, 70.7759, -32.0365, -32.0335), "ra,")
best = min(n, key=lambda x: math.hypot((float(x["ra"]) - float(g[0]["ra"])) * math.cos(math.radians(-32.03)), float(x["dec"]) - float(g[0]["dec"])))
R["control_L6"] = {"gaia_dr3": g[0], "nsc_dr2": best}
gf = tap(GA, "SELECT source_id,ra,dec,pmra,pmdec,pmra_error,pmdec_error,phot_g_mean_mag FROM gaiadr3.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',305.4088,-56.4741,0.03)) AND pmra IS NOT NULL AND phot_g_mean_mag BETWEEN 17 AND 20.5", "source_id")
nf = tap(DL, "SELECT ra,dec,pmra,pmdec,pmraerr,pmdecerr,ndet FROM nsc_dr2.object WHERE ra BETWEEN 305.354 AND 305.463 AND dec BETWEEN -56.504 AND -56.444 AND ndet>20 AND gmag<21", "ra,")
pairs = []
for s in gf:
    a, d = float(s["ra"]), float(s["dec"])
    m = min(nf, key=lambda x: math.hypot((float(x["ra"]) - a) * math.cos(math.radians(d)), float(x["dec"]) - d))
    if math.hypot((float(m["ra"]) - a) * math.cos(math.radians(d)), float(m["dec"]) - d) * 3600 < 1:
        pairs.append(dict(gaia=s["source_id"], G=round(float(s["phot_g_mean_mag"]), 2), d_pmra=round(float(m["pmra"]) - float(s["pmra"]), 2), d_pmdec=round(float(m["pmdec"]) - float(s["pmdec"]), 2),
                          nsc_pmraerr=round(float(m["pmraerr"]), 2), nsc_pmdecerr=round(float(m["pmdecerr"]), 2)))
med = lambda v: sorted(v)[len(v) // 2]
R["field"] = {"n": len(pairs), "median_d_pmra": med([p["d_pmra"] for p in pairs]), "median_d_pmdec": med([p["d_pmdec"] for p in pairs]),
              "rms_pull_ra": round(math.sqrt(sum((p["d_pmra"] / p["nsc_pmraerr"]) ** 2 for p in pairs) / len(pairs)), 2),
              "rms_pull_dec": round(math.sqrt(sum((p["d_pmdec"] / p["nsc_pmdecerr"]) ** 2 for p in pairs) / len(pairs)), 2), "pairs": pairs}
json.dump(R, open(os.path.join(out, "nsc_dr2_check.json"), "w"), indent=1)
t = R["target"][0]; c = R["control_L6"]; f = R["field"]
print("target", t["pmra"], t["pmraerr"], t["pmdec"], t["pmdecerr"], t["ndet"], t["deltamjd"])
print("control NSC", c["nsc_dr2"]["pmra"], c["nsc_dr2"]["pmdec"], "Gaia", c["gaia_dr3"]["pmra"], c["gaia_dr3"]["pmdec"])
print("field", {k: v for k, v in f.items() if k != "pairs"})
