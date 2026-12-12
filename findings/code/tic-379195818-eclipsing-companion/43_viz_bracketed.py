"""Step 43 (added in sector-103 post-processing, after the coordinator's 03:05 EST warning that the VizieR CfA mirror returns empty
replies): VizieR cone searches in which every target cone is BRACKETED by a positive control on the same table, run immediately
before and immediately after it (the table's own first row, asked back by position at 3 arcsec). A target reply counts only if
(a) it is HTTP 200, (b) it carries no "Error=" / QUERY_STATUS=ERROR text, and (c) both bracketing controls returned their row.
Otherwise the table is "not_checked" for that star. Empty or malformed replies are never zero matches.
Up to 4 attempts per table, 60 s apart. Usage: 43_viz_bracketed.py <radius_arcsec> out.json tic:ra:dec [tic:ra:dec ...]"""
import sys, json, time, datetime, requests
VIZ = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"; UA = {"User-Agent": "skydex-client"}
TABLES = ["B/vsx/vsx", "B/gcvs/gcvs_cat", "II/366/catv2021", "II/264/asas3", "J/AJ/156/241/table4", "J/ApJS/249/18/table2", "J/ApJS/237/28/table2",
          "J/ApJS/258/16/tess-ebs", "I/358/vclassre", "I/358/veb", "I/358/varisum", "I/358/vrm", "J/AcA/66/405", "J/AcA/63/115",
          "J/ApJS/279/50", "J/A+A/652/A120", "J/ApJS/268/4", "J/MNRAS/503/200", "J/ApJS/247/44", "J/MNRAS/469/3688", "J/ApJS/213/9",
          "J/AJ/167/203", "J/MNRAS/498/1726", "J/AJ/161/273", "J/ApJS/255/6", "J/ApJS/254/39", "J/ApJS/265/4", "J/A+A/619/A97"]
def q(params):
    try: r = requests.get(VIZ, params=params, headers=UA, timeout=90)
    except Exception as e: return None, "exception " + repr(e)[:60]
    t = r.text
    if r.status_code != 200: return None, "HTTP %d" % r.status_code
    if "Error=" in t or "QUERY_STATUS=ERROR" in t: return None, "error text"
    if "#" not in t[:2000]: return None, "empty or malformed reply"
    rows = []; hdr = None; st = 0
    for l in t.split("\n"):
        if l.startswith("#Name:"): st = 0; hdr = None; continue
        if l.startswith("#") or l.startswith("Content-") or l.startswith("DocumentRef"): continue
        if not l.strip(): st = 0 if st >= 3 else st; continue
        if st == 0: hdr = l.split("\t"); st = 1
        elif st in (1, 2): st += 1
        else: rows.append(dict(zip(hdr, [x.strip() for x in l.split("\t")])))
    return rows, "ok"
def own_row(src):
    a, s = q([("-source", src), ("-out.max", "1"), ("-out", "_RAJ2000"), ("-out", "_DEJ2000"), ("-oc.form", "dec")])
    if not a: return None
    return float(a[0]["_RAJ2000"]), float(a[0]["_DEJ2000"])
def control(src, pos):
    b, s = q([("-source", src), ("-c", "%.6f %+.6f" % pos), ("-c.rs", "3"), ("-out.max", "5"), ("-out", "_r")])
    return bool(b)
def bracketed(src, pos, ra, dec, rad):
    for k in range(4):
        c1 = control(src, pos); b, s = q([("-source", src), ("-c", "%.6f %+.6f" % (ra, dec)), ("-c.rs", str(rad)), ("-out.max", "50"), ("-out", "*"), ("-out", "_r")]); c2 = control(src, pos)
        if c1 and c2 and b is not None:
            return dict(status="match" if b else "no_match", n=len(b), rows=b[:5], attempt=k + 1)
        last = "control_before=%s reply=%s control_after=%s" % (c1, s, c2); time.sleep(60)
    return dict(status="not_checked", detail=last)
if __name__ == "__main__":
    rad = float(sys.argv[1]); stars = [x.split(":") for x in sys.argv[3:]]
    out = dict(run_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), mirror=VIZ, radius_arcsec=rad, tables={}, stars={s[0]: {} for s in stars})
    for src in TABLES:
        pos = None
        for k in range(4):
            pos = own_row(src)
            if pos: break
            time.sleep(60)
        out["tables"][src] = dict(control_position=pos)
        for tic, ra, dec in stars:
            out["stars"][tic][src] = bracketed(src, pos, float(ra), float(dec), rad) if pos else dict(status="not_checked", detail="table's own row not retrievable")
            print(tic, src, out["stars"][tic][src]["status"], out["stars"][tic][src].get("n", ""), flush=True)
        json.dump(out, open(sys.argv[2], "w"), indent=1)
    for tic in out["stars"]:
        st = [v["status"] for v in out["stars"][tic].values()]
        out["stars"][tic]["_summary"] = dict(match=st.count("match"), no_match=st.count("no_match"), not_checked=st.count("not_checked"))
    json.dump(out, open(sys.argv[2], "w"), indent=1); print(json.dumps({t: out["stars"][t]["_summary"] for t in out["stars"]}))
