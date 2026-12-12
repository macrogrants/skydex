"""Tests of the alternatives for every grade-1 object (rules section 6) and for listed extra objects.
usage: 16_checks.py <seldir> [--extra file.csv] [--nodossier]

For each object (grade 1 in <seldir>/candidates.csv; extra rows give tag,oid,ra,dec,dE,dN):
  1. dossier from the cutouts already harvested (10_dossier.py --fromsel): per-filter, per-date two-PSF photometry, panels,
     Roman positions of both components;
  2. every source of the cached parent catalogues within 6 arcsec, with its distance from each component and, where the
     catalogue gives a position error, the component it can be assigned to;
  3. in COSMOS, the COSMOS2015 (Laigle et al. 2016, VizieR J/ApJS/224/24) row nearest each component: type and photometric redshift;
  4. SIMBAD and NED objects within 10 arcsec (answers kept in the dossier directory and reused); the Skydex index within 30 arcsec;
  4c. evidence from dedicated checks of single objects, read from work/qsopair/extra_evidence.csv (written by 17_pair_f35.py);
      a companion that is itself a parent brings its catalogue redshift into the projection test;
  4b. in the 26 fields with F062, F106, F158 and F213: the K-excess colour kx of each component from the per-exposure
      catalogues (reverse search, amendment A6; kx >= 0.25 and >= 5 sigma is quasar-like, the stellar locus is kx = 0).
      The test is applied only where sigma(kx) <= 0.05;
  5. a rule-based statement for each alternative (a) foreground star, (b) lensed quasar, (c) inactive companion,
     (d) projection at a different redshift.
Outputs in <seldir>/checks/: catalogue_matches.csv, cosmos2015.csv, simbad_ned.csv, skydex.csv, verdicts.csv.

Assignment rule for a catalogue source with 1-sigma position error e (arcsec): assigned to a component if it lies within
2e of that component and farther than 3e from the other; otherwise "either". Errors used: Chandra COSMOS-Legacy PosErr;
CSC 2.1 95 per cent ellipse semi-major axis r0 / 2.45; 4XMM ePos; eRASS1 posErr; VLA-COSMOS 3 GHz 0.1; VLASS 0.5; FIRST 1.0;
optical catalogues 0.2 (floor 0.15 everywhere for the Roman positions and frame ties)."""
import os, sys, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qlib import *
import catq
import pandas as pd
os.chdir(ROOT); CODE = os.path.dirname(os.path.abspath(__file__))
seldir = sys.argv[1]; OUT = seldir + "/checks"; os.makedirs(OUT, exist_ok=True)
G = pd.read_csv(seldir + "/candidates.csv"); G = G[G.grade == 1].copy()
G["tag"] = "g1_" + G.oid + ["" if k == 0 else "_" + "bcdefgh"[k - 1] for k in G.groupby("oid").cumcount()]      # a second companion of the same parent gets its own tag
L = G[["tag", "oid", "ra_p", "dec_p", "dE", "dN", "field", "z", "z_src", "cats", "sep", "qA", "dcol"]].rename(columns=dict(ra_p="ra", dec_p="dec"))
if "--extra" in sys.argv:
    E = pd.read_csv(sys.argv[sys.argv.index("--extra") + 1]); L = pd.concat([L, E], ignore_index=True)
PA = pd.read_csv(WORK + "/parents.csv", low_memory=False).set_index("pid")

CATS = {  # name: (ra column, dec column, id column, error function of the row in arcsec, kind)
    "cls": ("RAJ2000", "DEJ2000", "ID", lambda r: float(r["PosErr"]), "X-ray"),
    "csc21": ("RAICRS", "DEICRS", "2CXO", lambda r: float(r["r0"]) / 2.45, "X-ray"),
    "xmm": ("RA_ICRS", "DE_ICRS", "4XMM", lambda r: float(r["ePos"]), "X-ray"),
    "erass1": ("RA_ICRS", "DE_ICRS", "IAUName", lambda r: float(r["posErr"]), "X-ray"),
    "vla3": ("RAJ2000", "DEJ2000", "VLA", lambda r: 0.1, "radio"),
    "vlass": ("RAJ2000", "DEJ2000", "CompName", lambda r: 0.5, "radio"),
    "first": ("RAJ2000", "DEJ2000", "FIRST", lambda r: 1.0, "radio"),
    "milliquas": ("RAJ2000", "DEJ2000", "Name", lambda r: 0.2, "quasar catalogue"),
    "dr16q": ("RAJ2000", "DEJ2000", "SDSS", lambda r: 0.2, "spectrum"),
    "desi": ("RAICRS", "DEICRS", "TargetID", lambda r: 0.2, "spectrum"),
    "gaia": ("RA_ICRS", "DE_ICRS", "Source", lambda r: 0.2, "Gaia"),
    "gaiaqso": ("RA_ICRS", "DE_ICRS", "Source", lambda r: 0.2, "Gaia QSO candidate"),
    "wise_r90": ("RAJ2000", "DEJ2000", None, lambda r: 0.5, "WISE"),
    "wise_c75": ("RAJ2000", "DEJ2000", None, lambda r: 0.5, "WISE"),
}
A6 = pd.read_parquet(WORK + "/rev/selected.parquet", columns=["field", "ra", "dec", "sel"]) if os.path.exists(WORK + "/rev/selected.parquet") else None
A6 = A6[A6.sel] if A6 is not None else None      # the sources selected by the registered reverse search (amendment A6)
XE = pd.read_csv(WORK + "/extra_evidence.csv") if os.path.exists(WORK + "/extra_evidence.csv") else pd.DataFrame(columns=["oid", "comp", "cls", "text", "source"])
PALL = pd.read_csv(WORK + "/parents.csv", low_memory=False)
RV = pd.read_parquet(WORK + "/rev/merged.parquet", columns=["field", "ra", "dec", "m_F062", "m_F106", "m_F158", "m_F213", "sn_F062", "sn_F106", "sn_F158", "sn_F213", "is_extended_F158", "is_extended_F106"]) \
    if os.path.exists(WORK + "/rev/merged.parquet") else None
LOC = json.load(open(WORK + "/rev/locus.json")) if os.path.exists(WORK + "/rev/locus.json") else None
off = lambda ra, dec, ra0, dec0: ((ra - ra0) * 3600 * np.cos(np.radians(dec0)), (dec - dec0) * 3600)

cm, c15, sn, sk, ver = [], [], [], [], []
for r in L.itertuples():
    D = WORK + "/cand/" + r.tag
    if "--nodossier" not in sys.argv or not os.path.exists(D + "/pos.json"):
        subprocess.run([sys.executable, os.path.join(CODE, "10_dossier.py"), r.tag, r.oid, repr(r.ra), repr(r.dec), "0.5", repr(r.dE), repr(r.dN), "--fromsel", seldir],
                       stdout=subprocess.DEVNULL)
    if not os.path.exists(D + "/pos.json"):
        print(r.tag, "no dossier (no usable exposure)"); continue
    P = json.load(open(D + "/pos.json")); S = pd.read_csv(D + "/sed.csv")
    ra1, dec1, ra2, dec2 = P["ra1"], P["dec1"], P["ra2"], P["dec2"]
    v = dict(tag=r.tag, oid=r.oid, field=r.field, ra1=ra1, dec1=dec1, ra2=ra2, dec2=dec2, sep=float(np.hypot(P["oE"], P["oN"])),
             pa=float(np.degrees(np.arctan2(P["oE"], P["oN"])) % 360), prim_offset_from_cat=float(np.hypot(P["pE"], P["pN"])),
             pos_scatter=float(np.nanmax([P["pE_sd"], P["pN_sd"], P["oE_sd"], P["oN_sd"]])), z_parent=r.z, parent_cats=r.cats)
    for f, q in S.groupby("filt"):
        w = 1 / q.e_q ** 2
        v["q_" + f] = float((q.q * w).sum() / w.sum()); v["eq_" + f] = float(w.sum() ** -0.5); v["plike_" + f] = float(q.pointlike_frac.mean())
        v["m1_" + f] = float(q.m1.mean()); v["m2_" + f] = float(q.m2.mean())
        # variability of each component between dates (largest difference over its error)
        if len(q) > 1:
            v["var1_" + f] = float((q.f1_njy.max() - q.f1_njy.min()) / np.hypot(q.e1_njy.iloc[q.f1_njy.values.argmax()], q.e1_njy.iloc[q.f1_njy.values.argmin()]))
            v["var2_" + f] = float((q.f2_njy.max() - q.f2_njy.min()) / np.hypot(q.e2_njy.iloc[q.f2_njy.values.argmax()], q.e2_njy.iloc[q.f2_njy.values.argmin()]))
    fl = sorted(S.filt.unique())
    if len(fl) >= 2:
        a, b = fl[0], fl[-1]
        v["colour_filters"] = a + "-" + b; v["col1"] = v["m1_" + a] - v["m1_" + b]; v["col2"] = v["m2_" + a] - v["m2_" + b]
        v["dcol"] = v["col2"] - v["col1"]; v["e_dcol"] = 1.0857 * float(np.hypot(v["eq_" + a] / v["q_" + a], v["eq_" + b] / v["q_" + b]))
    # ---- cached catalogues
    ev1, ev2 = [], []; spec = dict(primary=[], companion=[])
    for c, (cr, cdn, cid, ef, kind) in CATS.items():
        fn = WORK + "/cat/%s_%s.csv" % (r.field, c)
        if not os.path.exists(fn) or os.path.getsize(fn) < 5: continue
        T = pd.read_csv(fn, low_memory=False)
        if not len(T) or cr not in T: continue
        T[cr] = pd.to_numeric(T[cr], errors="coerce"); T[cdn] = pd.to_numeric(T[cdn], errors="coerce"); T = T[T[cr].notna() & T[cdn].notna()].reset_index(drop=True)
        if not len(T): continue
        if c == "desi": T = T[pd.to_numeric(T.ZWARN, errors="coerce") == 0].reset_index(drop=True)      # failed DESI fits carry a placeholder redshift
        if not len(T): continue
        e1, n1 = off(T[cr].values, T[cdn].values, ra1, dec1)
        if c == "gaia":      # Gaia positions moved from 2016.0 to the Roman epoch
            e1 = e1 + T.pmRA.fillna(0).values * 10.85 / 1000; n1 = n1 + T.pmDE.fillna(0).values * 10.85 / 1000
        d1 = np.hypot(e1, n1); d2 = np.hypot(e1 - P["oE"], n1 - P["oN"])
        for i in np.nonzero(np.fmin(d1, d2) <= 6.0)[0]:
            t = T.iloc[i]; e = max(0.15, ef(t)) if np.isfinite(ef(t)) else np.nan
            asg = "primary" if (d1[i] <= 2 * e and d2[i] > 3 * e) else "companion" if (d2[i] <= 2 * e and d1[i] > 3 * e) else "either" if min(d1[i], d2[i]) <= 3 * e else "neither"
            row = dict(tag=r.tag, cat=c, kind=kind, id=str(t[cid]) if cid else "", err_1sig=e, d_primary=d1[i], d_companion=d2[i], assigned=asg)
            if c == "gaia":
                row["extra"] = "G=%.2f pm_sig=%.1f plx_sig=%.1f" % (t.Gmag, np.hypot(t.pmRA / t.e_pmRA, t.pmDE / t.e_pmDE), t.Plx / t.e_Plx)
                if asg == "companion" or (d2[i] < 0.3): v["gaia2"] = row["extra"]
                if asg == "primary" or (d1[i] < 0.3): v["gaia1"] = row["extra"]
            if c in ("dr16q", "desi", "milliquas", "gaiaqso"): row["extra"] = "z=%s" % t.get("z")
            if c == "desi": row["extra"] += " type=%s" % t.get("OType")
            if c in ("dr16q", "desi") and asg in ("primary", "companion"):
                spec[asg].append(("QSO" if c == "dr16q" else str(t.get("OType")).strip(), float(t.get("z")), c))
            cm.append(row)
            isagn = kind in ("X-ray", "radio", "quasar catalogue", "Gaia QSO candidate", "WISE") or (kind == "spectrum" and (c == "dr16q" or str(t.get("OType")).strip() == "QSO"))
            if isagn:
                (ev1 if asg == "primary" else ev2 if asg == "companion" else []).append(c)
                if asg == "either": v.setdefault("either", []).append(c)
    v["agn_evidence_primary_only"] = "|".join(sorted(set(ev1))); v["agn_evidence_companion_only"] = "|".join(sorted(set(ev2)))
    v["agn_evidence_unassignable"] = "|".join(sorted(set(v.pop("either", []))))
    # ---- COSMOS2015
    if r.field == "F19":
        try:
            T = catq.vizier("J/ApJS/224/24/cosmos2015", r.ra, r.dec, 8 / 3600, cols="RAJ2000,DEJ2000,Seq,OType,zPDF,zPDF_l68,zPDF_u68,ipmag,Ksmag")
            for c in T.columns: T[c] = pd.to_numeric(T[c], errors="coerce")
            e1, n1 = off(T.RAJ2000.values, T.DEJ2000.values, ra1, dec1); d1 = np.hypot(e1, n1); d2 = np.hypot(e1 - P["oE"], n1 - P["oN"])
            for nm, d in (("1", d1), ("2", d2)):
                i = int(np.argmin(d))
                if d[i] <= 0.5:
                    t = T.iloc[i]
                    v.update({"c15_seq" + nm: int(t.Seq), "c15_type" + nm: t.OType, "c15_zphot" + nm: t.zPDF, "c15_zlo" + nm: t.get("zPDF_l68"), "c15_zhi" + nm: t.get("zPDF_u68"),
                              "c15_i" + nm: t.ipmag, "c15_d" + nm: d[i]})
            T["tag"] = r.tag; T["d_primary"] = d1; T["d_companion"] = d2; c15.append(T)
        except Exception as e:
            v["c15_note"] = "NOT CHECKED: %s" % repr(e)[:80]
    # ---- K-excess colour of each component from the four-band catalogues
    if RV is not None and r.field in LOC["field_offset"]:
        T = RV[(RV.field == r.field) & (np.abs(RV.dec - dec1) < 8 / 3600)]
        if len(T):
            e1, n1 = off(T.ra.values, T.dec.values, ra1, dec1); d1 = np.hypot(e1, n1); d2 = np.hypot(e1 - P["oE"], n1 - P["oN"])
            for nm, d in (("1", d1), ("2", d2)):
                i = int(np.argmin(d))
                if d[i] <= 0.25:
                    t = T.iloc[i]; c1 = t.m_F062 - t.m_F106
                    kx = (t.m_F158 - t.m_F213) - np.interp(c1, LOC["c1_centres"], LOC["c2_median"]) - LOC["field_offset"][r.field]; ekx = 1.0857 * np.hypot(1 / t.sn_F158, 1 / t.sn_F213)
                    if np.isfinite(kx) and t.sn_F062 >= 10 and t.sn_F106 >= 10 and t.sn_F213 >= 10:
                        a6 = A6[A6.field == r.field]; a6 = bool(len(a6) and (np.hypot((a6.ra.values - t.ra) * np.cos(np.radians(t.dec)), a6.dec.values - t.dec) * 3600).min() < 0.1)
                        v.update({"kx" + nm: float(kx), "ekx" + nm: float(ekx), "kx_c1_" + nm: float(c1), "cat_extended" + nm: bool(t.is_extended_F158 or t.is_extended_F106), "a6_selected" + nm: a6,
                                  "kx_class" + nm: "quasar-like" if (kx >= 0.25 and kx >= 5 * ekx and c1 <= 1.0) else ("stellar locus" if (ekx <= 0.05 and kx <= 0.10) else "not testable")})
    # ---- SIMBAD and NED (10 arcsec), Skydex (30 arcsec)
    for nm, urls, q in (("simbad", catq.SIMBAD, "SELECT main_id, ra, dec, otype, rvz_redshift FROM basic WHERE CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.6f, %.6f, %.6f)) = 1"),
                        ("ned", [catq.NED], "SELECT prefname, ra, dec, prefphytype, z FROM NEDTAP.objdir WHERE CONTAINS(POINT('J2000', ra, dec), CIRCLE('J2000', %.6f, %.6f, %.6f)) = 1")):
        got = False; cfn = D + "/%s_cone.csv" % nm
        if os.path.exists(cfn) and "--requery" not in sys.argv:
            T = pd.read_csv(cfn); got = True
        for u in ([] if got else urls):
            try:
                T = catq.tap(u, q % (ra1, dec1, 10 / 3600), timeout=90); got = True; break
            except Exception as e:
                err = repr(e)[:80]
        if not got:
            v[nm] = "NOT CHECKED: " + err; continue
        T = T.iloc[:, :5]; T.columns = ["name", "ra", "dec", "type", "z"][:len(T.columns)]; T.to_csv(cfn, index=False)
        if len(T):
            e1, n1 = off(T.ra.values, T.dec.values, ra1, dec1); T["d_primary"] = np.hypot(e1, n1); T["d_companion"] = np.hypot(e1 - P["oE"], n1 - P["oN"])
            T["tag"] = r.tag; T["service"] = nm; sn.append(T)
        v[nm] = "; ".join("%s [%s%s] %.1f/%.1f" % (t["name"], t["type"], "" if t.z != t.z else " z=%.4g" % t.z, t.d_primary, t.d_companion) for _, t in T.sort_values("d_primary").iterrows()) if len(T) else "nothing within 10 arcsec"
    v["spec_primary"] = "; ".join("%s z=%.4f (%s)" % x for x in spec["primary"]); v["spec_companion"] = "; ".join("%s z=%.4f (%s)" % x for x in spec["companion"])
    if len(sn) and sn[-1].tag.iloc[0] == r.tag:
        for T in [x for x in sn if x.tag.iloc[0] == r.tag]:
            for nm, col in (("1", "d_primary"), ("2", "d_companion")):
                t = T.sort_values(col).iloc[0]
                if t[col] <= 0.5: v["%s_at%s" % (T.service.iloc[0], nm)] = "%s [%s%s]" % (t["name"], t["type"], "" if t.z != t.z else " z=%.4g" % t.z)
    o = subprocess.run([sys.executable, os.path.join(ROOT, "code/skydex/match.py"), "%.6f" % ra1, "%.6f" % dec1, "30"], capture_output=True, text=True).stdout.strip().split("\n")
    v["skydex_30arcsec"] = " / ".join(x.strip() for x in o if "match(es)" in x or "skydex commit" in x)
    v["skydex_n"] = int([x for x in o if "match(es)" in x][0].split(":")[1].split()[0]) if any("match(es)" in x for x in o) else -1
    # ---- rule-based statements
    plA = [v.get("plike_" + f, np.nan) for f in fl]; point2 = bool(np.nanmax(plA) >= 0.5) if len(plA) else False
    gm = lambda g: max(float(g.split("pm_sig=")[1].split()[0]), float(g.split("plx_sig=")[1])) if "pm_sig" in str(g) else np.nan
    locus2 = v.get("kx_class2") == "stellar locus" and not v.get("cat_extended2", True)
    xe = XE[XE.oid == r.oid]; xs1 = xe[(xe.comp == 1) & (xe.cls == "stellar locus")]; xs2 = xe[(xe.comp == 2) & (xe.cls == "stellar locus")]      # evidence from a dedicated check of this object
    if len(xe): v["extra_evidence"] = " | ".join("component %d: %s [%s]" % (t.comp, t.text, t.source) for t in xe.itertuples())
    star2 = (v.get("c15_type2") == 1) or (gm(v.get("gaia2")) >= 5) or any(t == "STAR" for t, _, _ in spec["companion"]) or locus2 or bool(len(xs2))
    star1 = any(t == "STAR" for t, _, _ in spec["primary"]) or (gm(v.get("gaia1")) >= 5) or ((v.get("c15_type1") == 1) and not any(t == "QSO" for t, _, _ in spec["primary"])) or bool(len(xs1))
    v["alt_a_star"] = ("favoured: companion is " + xs2.text.iloc[0]) if len(xs2) else ("favoured: companion is point-like and on the stellar locus in four Roman bands (kx = %.2f +- %.2f)" % (v["kx2"], v["ekx2"])) if locus2 and not ((v.get("c15_type2") == 1) or (gm(v.get("gaia2")) >= 5)) else \
                      "favoured: companion is classed as a star (COSMOS2015 SED, Gaia motion or spectrum)" if star2 else \
                      ("not favoured: companion has a K excess over the stellar locus (kx = %.2f +- %.2f)%s" % (v["kx2"], v["ekx2"], "" if v.get("a6_selected2") else
                          "; it is not in the registered colour-selected list (fainter than its limit or flagged extended), so this is not counted as AGN evidence")) if v.get("kx_class2") == "quasar-like" else \
                      ("open: companion is point-like and has no classification" if point2 and v.get("c15_type2") is None else
                       "not favoured: companion is resolved" if not point2 else "not favoured: companion SED classed as a galaxy")
    if len(xs1): v["alt_a_star"] += "; the PRIMARY is " + xs1.text.iloc[0]
    elif star1: v["alt_a_star"] += "; the PRIMARY is itself classed as a star (spectrum, Gaia motion or COSMOS2015 SED) and has no quasar spectrum"
    dc, edc = v.get("dcol", np.nan), v.get("e_dcol", np.nan)
    v["alt_b_lens"] = "not favoured: companion resolved" if not point2 else \
                      ("not favoured: colours differ by %.2f +- %.2f mag" % (dc, edc) if abs(dc) > 3 * edc and abs(dc) > 0.2 else "open: two point-like images of similar colour; no lens galaxy looked for below the residual noise")
    if v.get("kx_class2") == "quasar-like" and v.get("a6_selected2"): ev2 = ev2 + ["roman_kx"]; v["agn_evidence_companion_only"] = "|".join(sorted(set(ev2)))
    # is the companion itself a parent? then its catalogue redshift is used in the projection test
    pf = PALL[PALL.field == r.field]; dpp = np.hypot((pf.ra.values - P["ra2"]) * np.cos(np.radians(P["dec2"])), pf.dec.values - P["dec2"]) * 3600
    if len(pf) and dpp.min() < 0.3:
        pp = pf.iloc[int(np.argmin(dpp))]; v["companion_is_parent"] = pp.pid; v["companion_parent_cats"] = pp.cats; v["companion_parent_z"] = pp.z; v["companion_parent_zsrc"] = pp.z_src
    ev1i = sorted(set(ev1) - {"milliquas"})      # Milliquas gives an optical position for a source classed elsewhere; not independent evidence on its own
    v["alt_c_inactive"] = "open: no independent AGN evidence is assignable to the companion" if not ev2 else "AGN evidence assigned to the companion: " + v["agn_evidence_companion_only"]
    z1 = r.z if r.z == r.z and r.z > 0 else v.get("c15_zphot1", np.nan); z2 = v.get("c15_zphot2", np.nan)
    zl = []
    for nm in ("1", "2"):       # literature redshift of the object within 0.5 arcsec of each component: SIMBAD, else NED
        zz = [float(str(v[k]).split("z=")[1].rstrip("]")) for k in ("simbad_at" + nm, "ned_at" + nm) if "z=" in str(v.get(k))]
        zl.append(zz[0] if zz and zz[0] > 0.01 else np.nan)
    v["z_lit1"], v["z_lit2"] = zl
    za = r.z if (str(getattr(r, "z_src", "")) in ("desi", "dr16q") or zl[0] != zl[0]) else zl[0]      # primary: spectroscopic parent redshift, else the literature value at its position
    if spec["companion"]:
        t, zs, c = spec["companion"][0]; v["dz_over_1pz"] = abs(zs - z1) / (1 + z1)
        v["alt_d_projection"] = ("established: companion has a %s spectrum, %s z=%.4f, against %.3f" % (c, t, zs, z1)) if v["dz_over_1pz"] > 0.01 else "excluded by the companion spectrum: %s z=%.4f" % (t, zs)
    elif zl[1] == zl[1] and za == za and abs(zl[1] - za) / (1 + za) > 0.15:
        v["dz_over_1pz"] = abs(zl[1] - za) / (1 + za)
        v["alt_d_projection"] = "favoured: SIMBAD/NED list z=%.4g for the object at the companion position, against z=%.4g for the primary (catalogued values, possibly photometric)" % (zl[1], za)
    elif zl[1] == zl[1] and za == za and abs(zl[1] - za) / (1 + za) <= 0.01:
        v["dz_over_1pz"] = abs(zl[1] - za) / (1 + za)
        v["alt_d_projection"] = "not favoured: SIMBAD/NED list z=%.4g for the object at the companion position, equal to the primary's %.4g within 0.01(1+z)" % (zl[1], za)
    elif v.get("companion_parent_z", np.nan) == v.get("companion_parent_z", np.nan) and z1 == z1 and v["companion_parent_z"] > 0:
        zc = v["companion_parent_z"]; dz = abs(zc - z1) / (1 + z1); v["dz_over_1pz"] = dz; lowres = "gaiaqso" in (str(v["companion_parent_zsrc"]), str(getattr(r, "z_src", "")))
        v["alt_d_projection"] = ("favoured: the companion is itself a catalogued quasar candidate with z=%.3f (%s), against %.3f (%s)%s" % (zc, v["companion_parent_zsrc"], z1, getattr(r, "z_src", ""),
                                 "; Gaia low-resolution redshifts are not spectroscopic confirmations" if lowres else "")) if dz > 0.15 else \
                                ("open: the companion is itself a catalogued quasar candidate with z=%.3f (%s), within 0.15(1+z) of %.3f" % (zc, v["companion_parent_zsrc"], z1))
    elif z2 == z2 and z1 == z1 and z2 > 0:
        dz = abs(z2 - z1) / (1 + z1); v["dz_over_1pz"] = dz
        v["alt_d_projection"] = ("favoured: companion photometric z %.2f against %.3f" % (z2, z1)) if dz > 0.15 else ("open: companion photometric z %.2f is within 0.15(1+z) of %.3f, which does not establish the same redshift" % (z2, z1))
    else:
        v["alt_d_projection"] = "open: no redshift for the companion"
    v["agn_primary_independent"] = "|".join(ev1i); v["both_have_agn_evidence"] = bool(ev1i) and bool(ev2)
    if star1 or star2: out = "rejected: star (%s)" % ("both components" if star1 and star2 else "primary" if star1 else "companion")
    elif v["alt_d_projection"].startswith(("established", "favoured")): out = "rejected: companion at a different redshift"
    elif ev2 and not ev1i: out = "not a pair: the AGN evidence (%s) belongs to the companion; the object at the catalogue position has none of its own" % v["agn_evidence_companion_only"]
    elif not ev2 and not ev1i and v["agn_evidence_unassignable"]: out = "not a pair candidate: the AGN evidence cannot be assigned to one component; nothing shows two AGN"
    elif v["both_have_agn_evidence"]: out = "candidate close quasar pair (both components have independent AGN evidence; spectra needed)"
    else: out = "not a pair candidate: AGN evidence for the primary only; companion is %s" % ("a galaxy at the same catalogued redshift" if v["alt_d_projection"].startswith("not favoured") else "a galaxy at a possibly similar redshift" if "open: companion photometric" in v["alt_d_projection"] else "unclassified")
    v["outcome"] = out
    ver.append(v); print(r.tag, "done", flush=True)

V = pd.DataFrame(ver); V.to_csv(OUT + "/verdicts.csv", index=False)
pd.DataFrame(cm).to_csv(OUT + "/catalogue_matches.csv", index=False)
if c15: pd.concat(c15).to_csv(OUT + "/cosmos2015.csv", index=False)
if sn: pd.concat(sn).to_csv(OUT + "/simbad_ned.csv", index=False)
pd.set_option("display.width", 300); pd.set_option("display.max_colwidth", 90)
for v in ver:
    print("\n== %s  sep %.2f pa %.0f  z_parent %s  cats %s" % (v["tag"], v["sep"], v["pa"], v["z_parent"], v["parent_cats"]))
    for k in ("outcome", "kx_class1", "kx_class2", "alt_a_star", "alt_b_lens", "alt_c_inactive", "alt_d_projection", "agn_evidence_primary_only", "agn_evidence_companion_only", "agn_evidence_unassignable", "spec_primary", "spec_companion", "simbad_at1", "simbad_at2", "ned_at1", "ned_at2", "skydex_30arcsec"):
        print("   %-28s %s" % (k, str(v.get(k))[:230]))
