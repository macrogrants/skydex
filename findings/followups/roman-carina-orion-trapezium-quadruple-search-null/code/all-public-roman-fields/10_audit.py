"""Novelty / literature audit for a list of quartets (Track 2 survivors, near misses, and Track 1 systems).

For each quartet: a 30" cone about the centroid and a 3" cone about each star are queried in
  WDS (B/wds), Tokovinin MSC (J/ApJS/235/6), Abt & Corbally 2000 (J/ApJ/541/841),
  Salukvadze (I/134; no coordinates in the table, so the all-sky list is matched on positions derived from the IDS
  designations precessed from B1900, with a 3' tolerance),
  El-Badry, Rix & Heintz 2021 (J/MNRAS/506/2269 is tried on every reachable VizieR host; "not checked" if it does not resolve),
  SIMBAD (all objects in the cones; identifiers of each star; parents in the SIMBAD hierarchy h_link),
  membership / YSO catalogues: Hunt & Reffert 2023 cluster members (J/A+A/673/A114), Goeppl & Preibisch 2022
  (J/A+A/660/A11), Goeppl+ 2025 (J/A+A/695/A48), Chandra Gum 31 (J/A+A/564/A120), Chandra NGC 3293 (J/A+A/605/A85),
  VCNS IR-excess (J/A+A/585/A49), Herschel embedded YSOs (J/A+A/549/A67), Pan-Carina YSO catalogue (J/ApJS/194/14),
  VVVX/APOGEE-2 YSOs (J/AJ/170/135), CCCP (J/ApJS/194/2), MYStIX probable members (J/ApJS/209/32);
  near-infrared photometry: 2MASS PSC (II/246) and the VISTA Carina Nebula Survey (J/A+A/572/A116).
The project's Skydex index is also checked (read-only; the index is NOT rebuilt here because rebuilding runs git).

Inputs : work/trapezium/audit_targets.json  (list of dicts: name, source_ids[4])
Outputs: work/trapezium/queries/audit/<name>/*.tsv|csv (raw), work/trapezium/audit_<name>.json, work/trapezium/audit_summary.json
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/10_audit.py [targets.json]
"""
import os, sys, json, re, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quartets import *
import qlog, vz

# optional argument: another targets file; a target may carry "gaia_csv" (raw Gaia response under queries/) and "tangent"
# for a field outside the Carina image.  With an argument the summary goes to audit_summary_<stem>.json.
TFILE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(W, "audit_targets.json")
targets = json.load(open(TFILE))
SUMFILE = "audit_summary.json" if len(sys.argv) <= 1 else "audit_summary_%s.json" % os.path.splitext(os.path.basename(TFILE))[0]
_cat0 = None
def get_cat(tg):
    global _cat0
    if "gaia_csv" in tg:
        return Cat(pd.read_csv(os.path.join(qlog.QDIR, tg["gaia_csv"])), tangent=tuple(tg["tangent"]))
    if _cat0 is None: _cat0 = Cat(load_gaia())
    return _cat0
MULT = [("WDS", "B/wds"), ("MSC", "J/ApJS/235/6"), ("AbtCorbally2000", "J/ApJ/541/841"), ("ElBadry2021", "J/MNRAS/506/2269")]
MEMB = [("HuntReffert2023", "J/A+A/673/A114/members"), ("GoepplPreibisch2022", "J/A+A/660/A11"), ("Goeppl2025", "J/A+A/695/A48"),
        ("ChandraGum31", "J/A+A/564/A120"), ("ChandraNGC3293", "J/A+A/605/A85"), ("VCNS_IRexcess", "J/A+A/585/A49"), ("HerschelYSO", "J/A+A/549/A67"),
        ("PanCarinaYSO", "J/ApJS/194/14"), ("VVVX_YSO", "J/AJ/170/135"), ("CCCP", "J/ApJS/194/2"), ("MYStIX", "J/ApJS/209/32")]
NIR = [("2MASS", "II/246"), ("VCNS", "J/A+A/572/A116")]

# Salukvadze positions (all-sky table fetched by 09_track1.py)
from astropy.coordinates import SkyCoord, FK4
import astropy.units as u
st = vz.parse_tsv(open(os.path.join(qlog.QDIR, "track1/vizier_I_134_allsky.tsv"), errors="replace").read())[0]["I/134/data"]
def _ids(i):
    m = re.match(r"^(\d{2})(\d{3})([NS])(\d{2})(\d{2})$", i.strip())
    return ((int(m.group(1)) + int(m.group(2)) / 600.0) * 15, (int(m.group(4)) + int(m.group(5)) / 60.0) * (1 if m.group(3) == "N" else -1))
rd = np.array([_ids(i) for i in st.IDS]); sc = SkyCoord(rd[:, 0] * u.deg, rd[:, 1] * u.deg, frame=FK4(equinox="B1900")).icrs
sal_ra, sal_dec = sc.ra.deg, sc.dec.deg

allsum = {}
for tg in targets:
    cat = get_cat(tg); pos = {int(s): i for i, s in enumerate(cat.sid)}
    name = tg["name"]; idx = np.array([pos[int(s)] for s in tg["source_ids"]])
    d = "audit/%s/" % name
    os.makedirs(os.path.join(qlog.QDIR, d), exist_ok=True)
    ra = cat.df.ra.values[idx]; dec = cat.df.dec.values[idx]
    rac, decc = tan_inverse(cat.X[idx].mean() / 3600.0, cat.Y[idx].mean() / 3600.0, cat.wcs.crval); rac = float(rac); decc = float(decc)
    # optional per target: "cone_arcsec" (radius of the centroid cone, default 30; the key stays "centroid30") and
    # "membership" (list of [key, VizieR source] replacing the Carina list), for fields other than Carina and for wide quartets
    RC = float(tg.get("cone_arcsec", 30.0)); memb = [tuple(x) for x in tg["membership"]] if "membership" in tg else MEMB
    cones = [("centroid30", rac, decc, RC)] + [("star%s3" % "ABCD"[k], float(ra[k]), float(dec[k]), 3.0) for k in range(4)]
    out = dict(name=name, cone_arcsec=RC, source_ids=[int(s) for s in tg["source_ids"]], centroid=[rac, decc], multiplicity={}, membership={}, nir={}, simbad={}, notes=[])
    # ---- multiplicity catalogues
    for key, src in MULT:
        res = {}
        for cname, r_, d_, rad in cones:
            try:
                t, info, p = vz.cone(src, r_, d_, rad, d + "%s_%s" % (key, cname))
                err = [i for i in info if "rror=" in i]
                if err:
                    res[cname] = dict(status="not checked", reason=err[0]); continue
                rows = []
                for tn, tv in t.items():
                    for rr in tv.to_dict("records"):
                        rr["_table"] = tn; rows.append(rr)
                res[cname] = dict(status="checked", n=len(rows), rows=rows)
            except Exception as e:
                res[cname] = dict(status="not checked", reason=repr(e)[:200])
        out["multiplicity"][key] = res
    sep = angsep(sal_ra, sal_dec, rac, decc)
    out["multiplicity"]["Salukvadze_I134"] = dict(status="checked (IDS positions precessed from B1900; 180\" tolerance)", n=int((sep < 180).sum()),
                                                  rows=st[sep < 180].to_dict("records"), nearest_arcmin=float(sep.min() / 60))
    # ---- SIMBAD
    q = ("SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', %.7f, %.7f)) * 3600 AS sep_arcsec "
         "FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', %.7f, %.7f, %.6f)) = 1 ORDER BY sep_arcsec" % (rac, decc, rac, decc, RC / 3600))
    simbad_ok = True
    sb_fail = set()
    def _sb(q_, tag_, kind="cone"):
        """One SIMBAD query.  After the first failure of a kind of query (cone on `basic`, identifier join, hierarchy join; each
        failure is logged with its error text) no further query of that kind is sent for this target."""
        global simbad_ok
        if kind in sb_fail: return None
        try:
            return pd.read_csv(qlog.tap_sync(qlog.SIMBAD_TAP, q_, tag_, timeout=120))
        except Exception as ex:
            sb_fail.add(kind); out["notes"].append("SIMBAD %s query not answered: %s" % (kind, repr(ex)[:160]))
            if kind == "cone": simbad_ok = False
            return None
    EMPTY = pd.DataFrame(columns=["oid", "main_id", "otype", "sp_type"])
    sb = _sb(q, d + "simbad_centroid30")
    out["simbad"]["centroid30"] = sb.to_dict("records") if sb is not None else []
    simbad_cone_ok = sb is not None
    stars = []
    for k in range(4):
        sid = int(cat.sid[idx[k]])
        q = ("SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = 'Gaia DR3 %d'" % sid)
        s1 = _sb(q, d + "simbad_ident_star%s" % "ABCD"[k], "ident")
        q = ("SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.sp_type, b.nbref, DISTANCE(POINT('ICRS', b.ra, b.dec), POINT('ICRS', %.7f, %.7f)) * 3600 AS sep_arcsec "
             "FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', %.7f, %.7f, %.6f)) = 1 ORDER BY sep_arcsec" % (ra[k], dec[k], ra[k], dec[k], 3.0 / 3600))
        s3 = _sb(q, d + "simbad_star%s3" % "ABCD"[k])
        s1 = EMPTY if s1 is None else s1; s3 = EMPTY if s3 is None else s3
        rec = dict(star="ABCD"[k], source_id=sid, by_identifier=s1.to_dict("records"), within3=s3.to_dict("records"))
        oids = sorted(set(s1.oid.tolist() + s3.oid.tolist()))
        if oids:
            q = ("SELECT h.child, h.parent, h.membership, b.main_id, b.otype FROM h_link AS h JOIN basic AS b ON b.oid = h.parent WHERE h.child IN (%s)" % ",".join(str(int(o)) for o in oids))
            hp = _sb(q, d + "simbad_parents_star%s" % "ABCD"[k], "hlink")
            rec["parents"] = hp.to_dict("records") if hp is not None else []
            q = ("SELECT i.oidref, i.id FROM ident AS i WHERE i.oidref IN (%s)" % ",".join(str(int(o)) for o in oids))
            ai = _sb(q, d + "simbad_allids_star%s" % "ABCD"[k], "ident")
            rec["identifiers"] = ai.id.tolist() if ai is not None else []
        if not simbad_ok:
            rec["by_identifier"] = [dict(main_id="not checked (SIMBAD unreachable)", otype="?")]
        elif "ident" in sb_fail and not len(s3):
            rec["by_identifier"] = [dict(main_id="no SIMBAD object within 3\" (cone query; identifier query not answered)", otype="-")]
        stars.append(rec)
    out["simbad"]["stars"] = stars
    # ---- membership / YSO and NIR catalogues (3" per star, plus 30" centroid for membership)
    for group, lst, cl in (("membership", memb, cones), ("nir", NIR, cones[1:])):
        for key, src in lst:
            res = {}
            for cname, r_, d_, rad in cl:
                try:
                    t, info, p = vz.cone(src, r_, d_, rad, d + "%s_%s" % (key, cname))
                    err = [i for i in info if "rror=" in i]
                    if err:
                        res[cname] = dict(status="not checked", reason=err[0]); continue
                    rows = []
                    for tn, tv in t.items():
                        for rr in tv.to_dict("records"):
                            rr["_table"] = tn; rows.append(rr)
                    res[cname] = dict(status="checked", n=len(rows), rows=rows)
                except Exception as e:
                    res[cname] = dict(status="not checked", reason=repr(e)[:200])
            out[group][key] = res
    # ---- Skydex index (read-only)
    try:
        r = subprocess.run([os.path.join(ROOT, ".venv/bin/python"), "code/skydex/match.py", "%.6f" % rac, "%.6f" % decc, "%d" % max(60, RC)], cwd=ROOT, capture_output=True, text=True, timeout=120)
        out["skydex"] = dict(status="checked (existing index, not rebuilt)", output=r.stdout.strip().split("\n")[:12])
    except Exception as e:
        out["skydex"] = dict(status="not checked", reason=repr(e)[:200])
    json.dump(out, open(os.path.join(W, "audit_%s.json" % name), "w"), indent=1, default=str)
    # compact summary
    def nrows(g, key, which=None):
        r = out[g][key]; tot = 0; st_ = set()
        for cn, v in r.items():
            if which and not cn.startswith(which): continue
            st_.add(v["status"]); tot += v.get("n", 0)
        return ("not checked" if st_ == {"not checked"} else tot)
    summ = dict(WDS_30=nrows("multiplicity", "WDS", "centroid"), WDS_3=nrows("multiplicity", "WDS", "star"), MSC=nrows("multiplicity", "MSC"),
                AbtCorbally=nrows("multiplicity", "AbtCorbally2000"), ElBadry=nrows("multiplicity", "ElBadry2021"),
                Salukvadze=out["multiplicity"]["Salukvadze_I134"]["n"],
                simbad_in_30=(len(out["simbad"]["centroid30"]) if simbad_cone_ok else "not checked (SIMBAD unreachable)"), simbad_otypes_30=sorted(set(str(r["otype"]) for r in out["simbad"]["centroid30"])),
                star_simbad=[dict(star=s["star"], ids=[r["main_id"] for r in s["by_identifier"]] or [r["main_id"] for r in s["within3"]],
                                  otypes=[r["otype"] for r in s["by_identifier"]] or [r["otype"] for r in s["within3"]],
                                  parents=[(p["main_id"], p["otype"]) for p in s.get("parents", [])]) for s in stars],
                membership={k: nrows("membership", k) for k, _ in memb}, membership_star={k: nrows("membership", k, "star") for k, _ in memb}, cone_arcsec=RC,
                nir={k: nrows("nir", k) for k, _ in NIR}, notes=out["notes"], skydex=out["skydex"].get("output", out["skydex"].get("reason")))
    allsum[name] = summ
    print(name, json.dumps(summ, default=str)[:1500], flush=True)
json.dump(allsum, open(os.path.join(W, SUMFILE), "w"), indent=1, default=str)
