"""Stages 1-3. Per box: CatWISE2020 from IRSA TAP (stage-1 cuts server-side), VHS DR5 + Gaia DR3 lookups at NOIRLab Data Lab
(VALUES lists with q3c lateral joins; no filters inside the lateral, they defeat the q3c index).
Usage: 01_fetch.py boxes.txt outdir   (resumable; per box one CSV of VHS-matched rows that pass the stage-3 photometric cuts,
and one JSON of counts). Rows failing cuts are counted, not stored."""
import sys, os, csv, time, json, math, io, requests
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import dlq, fl, sep, prop, EPOCH0, UA
IRSA = "https://irsa.ipac.caltech.edu/TAP/sync"
# Amendment A5: CatWISE2020 sources without an AllWISE association have an empty cc_flags; the first pass (cc_flags LIKE '00%')
# silently dropped them. Second pass: CCMODE=null selects exactly those rows; all other cuts identical.
CCSEL = "cc_flags IS NULL" if os.environ.get("CCMODE") == "null" else "cc_flags LIKE '00%%'"
boxes = [l.split()[:5] for l in open(sys.argv[1]) if l.strip() and not l.startswith("#")]
out = sys.argv[2]; os.makedirs(out, exist_ok=True)
CW = "source_name,source_id,ra_pm,dec_pm,pmra,pmdec,sigpmra,sigpmdec,w1mpro_pm,w1sigmpro_pm,w2mpro_pm,w2sigmpro_pm,w2snr_pm,nb,ab_flags,cc_flags,glon,glat,rchi2_pm,par_pm,par_pmsig"
VH = "sourceid,ra2000,dec2000,jmjd,japermag3,japermag3err,hapermag3,hapermag3err,ksapermag3,ksapermag3err,yapermag3,yapermag3err,mergedclass,pstar,primary_source,jpperrbits"

def irsa(adql):
    last = ""
    for i in range(2):
        try:
            r = requests.post(IRSA, data={"QUERY": adql, "FORMAT": "CSV"}, headers={"User-Agent": UA}, timeout=150)
            t = r.text
            if r.status_code == 200 and t.startswith("source_name"): return "ok", list(csv.DictReader(io.StringIO(t)))
            last = "HTTP %d %s" % (r.status_code, t[:200].replace("\n", " "))
        except Exception as e: last = repr(e)[:200]
        time.sleep(15 * (i + 1))
    return "error: " + last, []

for name, ra0, ra1, d0, d1 in boxes:
    f = os.path.join(out, name + ".csv")
    if os.path.exists(f): continue
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(out)), "STOP")): break
    t0 = time.time()
    adql = ("SELECT %s FROM catwise_2020 WHERE ra>=%s AND ra<%s AND dec>=%s AND dec<%s AND (glat>15 OR glat<-15) AND w2snr_pm>10 "
            "AND ((w1mpro_pm-w2mpro_pm)>0.4 OR w1mpro_pm IS NULL) AND (pmra*pmra+pmdec*pmdec)>=0.0225 "
            "AND (pmra*pmra/(sigpmra*sigpmra)+pmdec*pmdec/(sigpmdec*sigpmdec))>25 AND ab_flags='00' AND %s AND nb<=2"
            % (CW, ra0, ra1, d0, d1, CCSEL))
    st, rows = irsa(adql)
    if st != "ok":   # fallback: Data Lab copy of the same catalogue
        print(name, "IRSA failed, using Data Lab copy:", st[:80], flush=True)
        st, rows = dlq(adql.replace("FROM catwise_2020", "FROM catwise2020.main"), timeout=600, tries=2)
    if st != "ok":
        print(name, st, flush=True); open(os.path.join(out, name + ".err"), "w").write(st); continue
    cnt = dict(box=name, cw_server=len(rows), s1=0, vhs_any=0, vhs_point_J=0, vhs_colour=0, vhs_pos=0, gaia=0, s3=0, err="")
    s1 = []
    for r in rows:
        pa, pd, sa, sd = (fl(r[k]) for k in ("pmra", "pmdec", "sigpmra", "sigpmdec")); mu = math.hypot(pa, pd)
        smu = math.sqrt((pa * sa) ** 2 + (pd * sd) ** 2) / mu
        if mu >= 0.15 and mu / smu >= 5:
            r["mu"] = round(mu, 4); r["sig_mu"] = round(smu, 4); r["pm_snr"] = round(mu / smu, 2); s1.append(r)
    cnt["s1"] = len(s1)
    best = {}; ok = True
    for i in range(0, len(s1), 400):
        ch = s1[i:i + 400]
        vals = ",".join("('%s',%s,%s)" % (r["source_name"], r["ra_pm"], r["dec_pm"]) for r in ch)
        st, vr = dlq("SELECT c.id,%s FROM (VALUES %s) AS c(id,ra,dec) JOIN LATERAL (SELECT * FROM vhs_dr5.vhs_cat_v3 v "
                     "WHERE q3c_join(c.ra,c.dec,v.ra2000,v.dec2000,0.002)) v ON true" % (",".join("v." + x for x in VH.split(",")), vals), timeout=300)
        time.sleep(1.2)
        if st != "ok": ok = False; cnt["err"] = st; break
        byid = {}
        for v in vr: byid.setdefault(v["id"], []).append(v)
        for r in ch:
            vs = byid.get(r["source_name"], [])
            if vs: cnt["vhs_any"] += 1
            flags = [0, 0, 0]
            for v in vs:
                J, eJ, jm = fl(v["japermag3"]), fl(v["japermag3err"]), fl(v["jmjd"])
                if J is None or not (0 < J <= 19.0) or eJ is None or eJ >= 0.2 or v["mergedclass"] not in ("-1", "-2") or jm is None or jm < 50000: continue
                flags[0] = 1
                if J - fl(r["w2mpro_pm"]) < 1.8: continue
                flags[1] = 1
                a, d = prop(fl(r["ra_pm"]), fl(r["dec_pm"]), fl(r["pmra"]), fl(r["pmdec"]), EPOCH0, jm)
                s = sep(a, d, fl(v["ra2000"]), fl(v["dec2000"]))
                if s > 1.0: continue
                flags[2] = 1
                k = r["source_name"]
                if k not in best or s < best[k]["vhs_sep_prop"]:
                    rr = dict(r); rr.update({"v_" + x: v[x] for x in VH.split(",")}); rr["vhs_sep_prop"] = round(s, 3)
                    rr["vhs_sep_static"] = round(sep(fl(r["ra_pm"]), fl(r["dec_pm"]), fl(v["ra2000"]), fl(v["dec2000"])), 3); rr["box"] = name
                    best[k] = rr
            cnt["vhs_point_J"] += flags[0]; cnt["vhs_colour"] += flags[1]; cnt["vhs_pos"] += flags[2]
    cand = list(best.values())
    if ok and cand:   # stage 2: Gaia DR3 source within 1.5" of the CatWISE position (epoch 2015.4 vs Gaia 2016.0)
        for i in range(0, len(cand), 400):
            ch = cand[i:i + 400]
            vals = ",".join("('%s',%s,%s)" % (r["source_name"], r["ra_pm"], r["dec_pm"]) for r in ch)
            st, gr = dlq("SELECT c.id,g.source_id,g.ra,g.dec,g.phot_g_mean_mag,g.pmra,g.pmdec FROM (VALUES %s) AS c(id,ra,dec) JOIN LATERAL "
                         "(SELECT * FROM gaia_dr3.gaia_source g WHERE q3c_join(c.ra,c.dec,g.ra,g.dec,0.0004166667)) g ON true" % vals, timeout=300)
            time.sleep(1.2)
            if st != "ok": ok = False; cnt["err"] = st; break
            g = {}
            for x in gr: g.setdefault(x["id"], []).append(x)
            for r in ch:
                r["gaia_n"] = len(g.get(r["source_name"], [])); r["gaia_G"] = ";".join(x["phot_g_mean_mag"] for x in g.get(r["source_name"], []))
    if not ok:
        print(name, "ERR", cnt["err"][:150], flush=True); open(os.path.join(out, name + ".err"), "w").write(cnt["err"]); continue
    cnt["gaia"] = sum(1 for r in cand if r["gaia_n"] > 0); keep = [r for r in cand if r["gaia_n"] == 0]; cnt["s3"] = len(keep)
    with open(f + ".tmp", "w", newline="") as fh:
        fields = CW.split(",") + ["mu", "sig_mu", "pm_snr"] + ["v_" + x for x in VH.split(",")] + ["vhs_sep_prop", "vhs_sep_static", "box", "gaia_n", "gaia_G"]
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(cand)
    os.rename(f + ".tmp", f); json.dump(cnt, open(os.path.join(out, name + ".json"), "w"))
    print(time.strftime("%H:%M:%S"), json.dumps(cnt), "%.0fs" % (time.time() - t0), flush=True)
