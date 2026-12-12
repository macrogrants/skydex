"""Day-of known-object checks (2026-12-11) for CWISE J202138.11-562826.9, every path paired with a positive control in the same
session; an empty or errored reply (or a failed control) is recorded as 'not checked', never as 'no match'.
Modes:
  21_novelty.py simbad_gaia OUTDIR   SIMBAD (CfA TAP, 15") + Gaia DR3/DR4 (ESA TAP, 10"); controls 2MASSI J0443058-320209 (L6), 2MASS J05103520-4208140 (T5)
  21_novelty.py locallists LISTDIR   local copies of ultracool lists (UltracoolSheet = Best+2024, Kirkpatrick+2021/2024, Backyard Worlds, ...; see litlists.py)
  21_novelty.py vizier OUTDIR        VizieR CfA mirror, per-catalogue control before each target cone, plus the all-catalogue cone
Skydex main/PR checks were run by hand (gh api search/issues; position search of findings/*.md on a fresh fetch); results in novelty_2026-12-11.json."""
import sys
MODE = sys.argv.pop(1)

if MODE == 'simbad_gaia':
    import sys, os, json, time, csv, io, math, urllib.request, urllib.parse
    UA = {"User-Agent": "skydex-client"}
    out = sys.argv[1]
    def post(url, d, t=120):
        r = urllib.request.Request(url, data=urllib.parse.urlencode(d).encode(), headers=UA)
        return urllib.request.urlopen(r, timeout=t).read().decode()
    def simbad(ra, dec, rad):
        q = "select main_id,ra,dec,otype,sp_type,pmra,pmdec from basic where contains(point('ICRS',ra,dec),circle('ICRS',%f,%f,%f))=1" % (ra, dec, rad/3600)
        t = post("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", dict(request="doQuery", lang="adql", format="tsv", query=q))
        if not t.startswith("main_id"): raise RuntimeError(t[:200])
        return list(csv.DictReader(io.StringIO(t), delimiter="\t"))
    def gaia(tab, ra, dec, rad):
        q = "SELECT source_id,ra,dec,phot_g_mean_mag,pmra,pmdec,parallax FROM %s WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%f,%f,%f))" % (tab, ra, dec, rad/3600)
        t = post("https://gea.esac.esa.int/tap-server/tap/sync", dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", QUERY=q))
        if not t.startswith("source_id"): raise RuntimeError(t[:200])
        return list(csv.DictReader(io.StringIO(t)))
    T = ("CWISE J202138.11-562826.9", 305.408591, -56.473905)
    CTRL = [("2MASSI J0443058-320209 (L6)", 70.77421, -32.03486), ("2MASS J05103520-4208140 (T5)", 77.64671, -42.13722)]
    res = {}
    for name, fn, rad in [("simbad", lambda a, d, r: simbad(a, d, r), 15), ("gaia_dr3", lambda a, d, r: gaia("gaiadr3.gaia_source", a, d, r), 10),
                          ("gaia_dr4", lambda a, d, r: gaia("gaiadr4.gaia_source", a, d, r), 10)]:
        R = {"utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "radius_arcsec": rad, "controls": {}}
        ok = True
        for c, ca, cd in CTRL[:1] if name != "simbad" else CTRL:
            try: rows = fn(ca, cd, 5); R["controls"][c] = rows; ok &= len(rows) > 0
            except Exception as e: R["controls"][c] = "error " + repr(e)[:150]; ok = False
            time.sleep(2)
        try: R["target"] = fn(T[1], T[2], rad); R["status"] = "ok" if ok else "not checked (control failed)"
        except Exception as e: R["target"] = "error " + repr(e)[:150]; R["status"] = "not checked"
        res[name] = R; print(name, R["status"], json.dumps(R)[:900], flush=True); time.sleep(2)
    json.dump(res, open(os.path.join(out, "simbad_gaia.json"), "w"), indent=1)

if MODE == 'locallists':
    import sys, os, glob, csv, math, re
    L = sys.argv[1]
    T = {"J2021 target": (305.408591, -56.473905, 55341.237, 86.0, -120.0), "control 2MASSI J0443-3202": (70.77421, -32.03488, 57388.0, -8.5, 198.1)}
    def track(a, d, mjd, pa, pd):
        out = []
        for y in range(1995, 2027, 2):
            dt = (51544.5 + 365.25 * (y - 2000) - mjd) / 365.25
            out.append((a + pa * dt / 3.6e6 / math.cos(math.radians(d)), d + pd * dt / 3.6e6))
        return out
    TR = {k: track(*v) for k, v in T.items()}
    def sexa(s, ra):
        p = re.split(r"[ :hmsd]+", s.strip()); p = [x for x in p if x]
        if len(p) < 3: return None
        sg = -1 if p[0].startswith("-") else 1; v = abs(float(p[0])) + float(p[1]) / 60 + float(p[2]) / 3600
        return v * 15 if ra else sg * v
    def rows(f):
        txt = open(f, errors="ignore").read().splitlines()
        if f.endswith(".tsv"):
            body = [l for l in txt if l and not l.startswith("#")]
            if len(body) < 3: return
            hdr = body[0].split("\t"); data = [l.split("\t") for l in body[3:]]
        elif f.endswith(".csv"):
            r = list(csv.reader(txt)); hdr = r[0]; data = r[1:]
        else: return
        ri = [i for i, h in enumerate(hdr) if re.fullmatch(r"(_?RA(J2000|_ICRS|deg|_deg|_j2000_formula)?|ra(_deg)?|RAdeg)", h.strip(), re.I)]
        di = [i for i, h in enumerate(hdr) if re.fullmatch(r"(_?DE(J2000|_ICRS|deg|_deg)?|dec(_deg|_j2000_formula)?|DEdeg)", h.strip(), re.I)]
        if not ri or not di: return
        for x in data:
            try:
                a, d = x[ri[0]], x[di[0]]
                a = float(a) if re.fullmatch(r"-?[\d.]+", a.strip()) else sexa(a, True); d = float(d) if re.fullmatch(r"[-+]?[\d.]+", d.strip()) else sexa(d, False)
                if a is not None and d is not None: yield a, d
            except Exception: pass
    used = 0; hits = {k: [] for k in T}
    for f in sorted(glob.glob(os.path.join(L, "*.csv")) + glob.glob(os.path.join(L, "vizier", "*.tsv"))):
        n = 0
        for a, d in rows(f):
            n += 1
            for k, tr in TR.items():
                if abs(d - tr[0][1]) > 0.02: continue
                s = min(math.hypot((a - ta) * math.cos(math.radians(td)), d - td) * 3600 for ta, td in tr)
                if s < 10: hits[k].append((os.path.basename(f), round(s, 1)))
        if n: used += 1
        print(os.path.basename(f), n)
    print("tables parsed:", used); print(hits)

if MODE == 'vizier':
    import sys, os, json, time, urllib.request, urllib.parse
    UA = {"User-Agent": "skydex-client"}; out = sys.argv[1]
    BASE = "https://vizier.cfa.harvard.edu/viz-bin/asu-tsv"
    TGT = (305.408591, -56.473905)
    L6 = (70.77421, -32.03488)        # 2MASSI J0443058-320209, L6 (20 pc)
    CW = (77.64671, -42.13722)        # 2MASS J05103520-4208140, T5
    # catalogue, control position (an entry of that catalogue), target radius (arcsec)
    CATS = [("II/365/catwise", L6, 10), ("J/ApJS/253/7", L6, 10), ("J/ApJS/271/55", (33.37613, -46.91400), 10), ("J/ApJ/889/74", (0.028450, -70.813604), 10),
            ("I/355/gaiadr3", L6, 10), ("II/367", L6, 10)]
    def q(src, pos, rad):
        p = {"-c": "%f %f" % pos, "-c.rs": str(rad), "-out.max": "50", "-out.add": "_r"}
        if src: p["-source"] = src
        t = urllib.request.urlopen(urllib.request.Request(BASE + "?" + urllib.parse.urlencode(p), headers=UA), timeout=300).read().decode(errors="ignore")
        err = "QUERY_STATUS=ERROR" in t or "not currently reachable" in t
        tabs = {}; cur = None; st = 0
        for l in t.splitlines():
            if l.startswith("#Name:"): cur = l[6:].strip(); st = 0; tabs.setdefault(cur, 0); continue
            if l.startswith("#") or cur is None or not l.strip(): continue
            if set(l.strip()) <= set("-\t "): st = 2; continue
            if st == 2: tabs[cur] += 1
        return err, tabs, t
    res = {"utc_start": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for src, ctrl, rad in CATS + [(None, L6, 8)]:
        key = src or "ALL catalogues"; R = {}
        try:
            e, tabs, _ = q(src, ctrl, 5); R["control_rows"] = sum(tabs.values()); R["control_error"] = e
            if e or R["control_rows"] == 0: R["status"] = "not checked (control empty/error)"
            else:
                time.sleep(2); e2, tabs2, t2 = q(src, TGT, rad)
                R["target_error"] = e2; R["n_tables_named"] = len(tabs2); R["target_tables_with_rows"] = {k: v for k, v in tabs2.items() if v}
                R["status"] = "not checked (target error)" if e2 else "ok"
                if src is None and not e2: open(os.path.join(out, "vizier_allcat_target.tsv"), "w").write(t2)
        except Exception as ex: R["status"] = "not checked (%s)" % repr(ex)[:100]
        R["utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()); res[key] = R; print(key, R, flush=True); time.sleep(3)
    json.dump(res, open(os.path.join(out, "vizier.json"), "w"), indent=1)
