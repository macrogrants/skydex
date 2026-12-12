"""Known high-redshift objects in the searched footprints (positive controls and novelty reference).
  NED TAP (NEDTAP.objdir) and SIMBAD TAP (CfA mirror, then CDS): every object with a catalogued redshift > 5.9 within the field circles
  control query for each service: ULAS J1120+0641 (z = 7.08) must be returned by the same query form
outputs: work/highz/known/{ned,simbad}_z6.csv, work/highz/known/{ned,simbad}_log.txt
usage: 07_known.py"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import io, datetime, requests, pandas as pd
O = "work/highz/known"; os.makedirs(O, exist_ok=True)
S = requests.Session(); S.headers["User-Agent"] = "python-requests"
EP = ["https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "https://simbad.cds.unistra.fr/simbad/sim-tap/sync"]
FIELDS = [("pfac1084", 264.4, 73.06, 0.9), ("edfs1062", 58.9, -49.25, 0.9), ("cosmos1049", 150.2, 2.3, 1.1), ("n1433_1089", 55.6, -47.3, 0.9),
          ("c1020_01002", 229.459, -3.753, 0.6), ("c1020_01003", 239.688, 6.040, 0.6), ("c1020_03001", 156.508, 10.093, 0.6), ("c1020_03002", 155.455, 19.431, 0.6),
          ("c1020_03003", 140.851, 26.976, 0.6), ("c1020_03004", 228.867, 39.654, 0.6), ("c1020_03005", 304.674, -29.985, 0.6), ("c1020_03006", 337.093, -8.600, 0.6),
          ("c1020_03007", 248.030, 74.886, 0.6), ("c1020_s08", 316.397, -7.292, 0.6), ("c1020_s09", 317.993, -11.718, 0.6), ("c1020_s10", 319.502, -16.182, 0.6),
          ("c1020_s11", 320.939, -20.677, 0.6), ("c1020_s12", 322.316, -25.201, 0.6), ("c1020_s13", 323.643, -29.748, 0.6), ("c1020_s14", 324.932, -34.317, 0.6),
          ("c1020_s15", 326.195, -38.904, 0.6), ("c1020_s16", 327.443, -43.507, 0.6), ("c1020_s17", 328.693, -48.124, 0.6)]
def q(adql, eps, fmt):
    for ep in eps:
        try:
            r = S.post(ep, data=dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", request="doQuery", lang="adql", format="csv", query=adql, QUERY=adql) if fmt == "both" else dict(request="doQuery", lang="adql", format="csv", query=adql), timeout=40)
            if r.status_code == 200 and not r.text.lstrip().startswith("<"): return pd.read_csv(io.StringIO(r.text)), ep
        except Exception as e:
            pass
    return None, None
SERV = dict(ned=(["https://ned.ipac.caltech.edu/tap/sync"], "both",
                 "SELECT prefname, ra, dec, z, zflag, prefphytype, z_bibcode FROM NEDTAP.objdir WHERE z > %s AND CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', %s, %s, %s)) = 1", "prefname", "z"),
            simbad=(EP, "lower",
                    "SELECT main_id, ra, dec, rvz_redshift, rvz_type, otype FROM basic WHERE rvz_redshift > %s AND CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %s, %s, %s)) = 1", "main_id", "rvz_redshift"))
for name_s, (eps, fmt, form, cn, cz) in SERV.items():
    log = ["%s queries, UTC %s" % (name_s.upper(), datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"))]
    c, ep = q(form % (6.3, 170.0062, 6.6901, 0.2), eps, fmt)
    log.append("control (ULAS J1120+0641 region, z > 6.3, r = 0.2 deg): %s via %s" % ("FAILED" if c is None else "%d rows: %s" % (len(c), "; ".join("%s z=%.3f" % (a, b) for a, b in zip(c[cn], c[cz]))), ep))
    out = []
    if c is None: log.append("all fields: NOT CHECKED (service unreachable; control query failed)")
    else:
        for name, ra, dec, r in FIELDS:
            d, ep = q(form % (5.9, ra, dec, r), eps, fmt)
            if d is None: log.append("%s: NOT CHECKED (query failed)" % name); continue
            d.insert(0, "field", name); out.append(d); log.append("%s (%.3f %+.3f r %.1f deg): %d objects with z > 5.9" % (name, ra, dec, r, len(d)))
    if out: pd.concat(out, ignore_index=True).to_csv(O + "/%s_z6.csv" % name_s, index=False)
    open(O + "/%s_log.txt" % name_s, "w").write("\n".join(log) + "\n"); print("\n".join(log))
