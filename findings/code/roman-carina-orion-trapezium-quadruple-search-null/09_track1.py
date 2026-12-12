"""Track 1: catalogued multiple / Trapezium systems inside the Roman release image, tested with Gaia DR3 by the same
Step-2 criteria as the blind search (RULES.md section 8).

Catalogues (cone of 52' about the image centre, then cut to the image footprint):
  WDS  B/wds/wds ; Tokovinin MSC  J/ApJS/235/6 ; Salukvadze Trapezium catalogue I/134 (the task's "V/44" does not resolve) ;
  Abt & Corbally (2000) J/ApJ/541/841 ; SIMBAD objects of type '**'.
Each VizieR query path is also run on the Orion Trapezium (theta1 Ori C, position from SIMBAD) as a positive control.

Inputs : work/trapezium/gaia_all.parquet, deliverables/roman_release_wcs.json, work/trapezium/coverage_mask.npz
Outputs: work/trapezium/queries/track1/* (raw responses), deliverables/track1_catalogued_systems.csv,
         deliverables/track1_component_matches.csv, work/trapezium/track1_tests.parquet, work/trapezium/track1_summary.json
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/09_track1.py
"""
import os, sys, json, itertools, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from quartets import *
from wdslib import *
import qlog, vz

cat = Cat(load_gaia()); cat.trees()
wcs = cat.wcs
wj = json.load(open(os.path.join(DELIV, "roman_release_wcs.json")))
ra0, dec0 = wj["center_radec"]
RCONE = 52 * 60.0


def in_image(ra, dec):
    x, y = wcs.world2pix(ra, dec)
    ok = (x >= 50) & (x <= NX - 51) & (y >= 50) & (y <= NY - 51)
    return ok & ~is_blank(cat.mask, x, y), x, y


summary = dict(catalogues={})
# ------------------------------------------------------------------ positive-control position (Orion Trapezium)
p = qlog.tap_sync(qlog.SIMBAD_TAP, "SELECT b.main_id, b.ra, b.dec, b.otype FROM basic AS b JOIN ident AS i ON i.oidref = b.oid WHERE i.id = '* tet01 Ori C'",
                  "track1/simbad_control_tet01OriC")
ctl = pd.read_csv(p); cra, cdec = float(ctl.ra[0]), float(ctl.dec[0])
for src, tag in [("B/wds", "B_wds"), ("J/ApJS/235/6", "J_ApJS_235_6"), ("I/134", "I_134"), ("J/ApJ/541/841", "J_ApJ_541_841"), ("V/44", "V_44")]:
    t, info, path = vz.cone(src, ra0, dec0, RCONE, "track1/vizier_" + tag)
    tc, infoc, pathc = vz.cone(src, cra, cdec, 120.0, "track1/vizier_" + tag + "_control_OrionTrapezium")
    summary["catalogues"][src] = dict(rows_in_cone={k: len(v) for k, v in t.items()}, control_rows_at_theta1OriC={k: len(v) for k, v in tc.items()},
                                      errors=[i for i in info if "rror=" in i])
    print(src, summary["catalogues"][src])

# Salukvadze (I/134) has no coordinate columns, so a cone search on it returns nothing by construction.  The all-sky table
# is fetched instead and positions are derived from the IDS designations (B1900, 0.1 min x 1 arcmin) precessed to ICRS.
from astropy.coordinates import SkyCoord, FK4
import astropy.units as u
for src, tag in [("I/134", "I_134"), ("J/ApJ/541/841", "J_ApJ_541_841")]:
    qlog.http_get(vz.HOSTS[0], "track1/vizier_%s_allsky" % tag, "tsv", params={"-source": src, "-out.all": "1", "-out.max": "unlimited", "-out.add": "_RAJ2000,_DEJ2000"},
                  timeout=600, count=lambda t: sum(len(v) for v in vz.parse_tsv(t)[0].values()))
st = vz.parse_tsv(open(os.path.join(qlog.QDIR, "track1/vizier_I_134_allsky.tsv"), errors="replace").read())[0]["I/134/data"]
sm = st[st.MainFlag.str.strip() == "*"].copy()
def _ids(i):
    m = re.match(r"^(\d{2})(\d{3})([NS])(\d{2})(\d{2})$", i.strip())
    return ((int(m.group(1)) + int(m.group(2)) / 600.0) * 15, (int(m.group(4)) + int(m.group(5)) / 60.0) * (1 if m.group(3) == "N" else -1))
rd = np.array([_ids(i) for i in sm.IDS]); sc = SkyCoord(rd[:, 0] * u.deg, rd[:, 1] * u.deg, frame=FK4(equinox="B1900")).icrs
sm["ra"] = sc.ra.deg; sm["dec"] = sc.dec.deg
okimg, sx, sy = in_image(sm.ra.values, sm.dec.values)
# allow for the 1.5' precision of the IDS position: also flag systems within 3' of the image boundary
near_img = (sx >= -1700) & (sx <= NX + 1700) & (sy >= -1700) & (sy <= NY + 1700)
sep_c = angsep(sm.ra.values, sm.dec.values, ra0, dec0) / 60.0
sep_o = angsep(sm.ra.values, sm.dec.values, cra, cdec) / 60.0
summary["catalogues"]["I/134"] = dict(note="no coordinates in table; IDS positions (B1900) precessed", n_systems=int(len(sm)),
                                      systems_inside_image=sm.IDS[okimg].str.strip().tolist(), systems_within_3arcmin_of_image=sm.IDS[near_img].str.strip().tolist(),
                                      nearest_system_to_image_centre=dict(IDS=sm.IDS.values[int(np.argmin(sep_c))].strip(), arcmin=float(sep_c.min())),
                                      control_nearest_to_theta1OriC=dict(IDS=sm.IDS.values[int(np.argmin(sep_o))].strip(), arcmin=float(sep_o.min())))
print("I/134", summary["catalogues"]["I/134"])
ac = vz.parse_tsv(open(os.path.join(qlog.QDIR, "track1/vizier_J_ApJ_541_841_allsky.tsv"), errors="replace").read())[0]["J/ApJ/541/841/trap"]
ara = pd.to_numeric(ac._RAJ2000).values; ade = pd.to_numeric(ac._DEJ2000).values
okac, _, _ = in_image(ara, ade)
sep_ac = angsep(ara, ade, ra0, dec0) / 60.0
summary["catalogues"]["J/ApJ/541/841"]["allsky_rows"] = int(len(ac)); summary["catalogues"]["J/ApJ/541/841"]["rows_inside_image"] = int(okac.sum())
sep_aco = angsep(ara, ade, cra, cdec) / 60.0
summary["catalogues"]["J/ApJ/541/841"]["control_nearest_to_theta1OriC"] = dict(name=("Trap " + ac.Trap.values[int(np.argmin(sep_aco))].strip()), arcmin=float(sep_aco.min()))
summary["catalogues"]["J/ApJ/541/841"]["nearest_to_image_centre"] = dict(name=("Trap " + ac.Trap.values[int(np.argmin(sep_ac))].strip()), arcmin=float(sep_ac.min()))

# ------------------------------------------------------------------ WDS systems
wds = prep_wds(vz.cone("B/wds", ra0, dec0, RCONE, "track1/vizier_B_wds")[0]["B/wds/wds"])
systems = []; matches = []; tests = []
for wid, grp in wds.groupby("WDS"):
    sd = build_system(cat, wid, grp)
    labels, pos, leaf, top = sd["labels"], sd["pos"], sd["leaf"], sd["top"]
    matches += sd["matches"]
    prim = labels[0] if labels else None
    inimg, px, py = in_image(*pos[prim]) if prim else (False, np.nan, np.nan)
    systems.append(dict(catalogue="WDS", system=wid, pairs=sd["pairs"], ra=pos[prim][0] if prim else np.nan, dec=pos[prim][1] if prim else np.nan,
                        x_px=float(px), y_px=float(py), in_image=bool(inimg),
                        leaf_components=",".join(leaf), n_leaf=len(leaf), top_components=",".join(top), n_top=len(top)))
    if inimg:
        tests += test_sets(wid, sd)
S = pd.DataFrame(systems)
M = pd.DataFrame(matches)
# ------------------------------------------------------------------ run the Step-2 tests
Tt = run_tests(cat, tests)
Tt.to_parquet(os.path.join(W, "track1_tests.parquet"))

# ------------------------------------------------------------------ MSC, Salukvadze, Abt & Corbally, SIMBAD
other = []
msc = vz.cone("J/ApJS/235/6", ra0, dec0, RCONE, "track1/vizier_J_ApJS_235_6")[0]
mc = msc.get("J/ApJS/235/6/catalog", pd.DataFrame())
if len(mc): mc = mc.assign(ra_cat=pd.to_numeric(mc["_RAJ2000"]), dec_cat=pd.to_numeric(mc["_DEJ2000"]))
for r in mc.itertuples():
    ok, px, py = in_image(float(r.ra_cat), float(r.dec_cat))
    t2, _, _ = vz.cone("J/ApJS/235/6", float(r.ra_cat), float(r.dec_cat), 5.0, "track1/vizier_MSC_system_%s" % r.ID.strip(), extra={"ID": r.ID.strip()})
    sysrows = t2.get("J/ApJS/235/6/catalog", pd.DataFrame())
    other.append(dict(catalogue="MSC (J/ApJS/235/6, Dec 2023)", system=r.ID.strip() + " " + str(r.m_ID).strip(), ra=float(r.ra_cat), dec=float(r.dec_cat), x_px=float(px), y_px=float(py),
                      in_image=bool(ok), n_leaf=int(r.Nc), note="MSC Nc=%s components, hierarchy Gr=%s; SIMBAD name %s" % (r.Nc.strip(), r.Gr.strip(), r.SimbadName.strip())))
# MSC 'systems' table rows for each MSC id (the hierarchy), saved raw
for r in mc.itertuples():
    qlog.http_get(vz.HOSTS[0], "track1/vizier_MSC_hierarchy_%s" % r.ID.strip(), "tsv", params={"-source": "J/ApJS/235/6", "ID": r.ID.strip(), "-out.all": "1", "-out.max": "200"})
sim = pd.read_csv(qlog.tap_sync(qlog.SIMBAD_TAP,
      "SELECT b.oid, b.main_id, b.otype, b.ra, b.dec, b.coo_bibcode, b.sp_type, b.plx_value, b.pmra, b.pmdec, b.nbref\n"
      "FROM basic AS b WHERE CONTAINS(POINT('ICRS', b.ra, b.dec), CIRCLE('ICRS', %.6f, %.6f, %.4f)) = 1 AND b.otype = '**..'" % (ra0, dec0, 52 / 60),
      "track1/simbad_multiples_cone"))
summary["simbad_otype_counts_in_cone"] = sim.otype.value_counts().to_dict()
vis = sim[sim.otype == "**"].copy()
oids = ",".join(str(int(o)) for o in vis.oid)
hl = pd.read_csv(qlog.tap_sync(qlog.SIMBAD_TAP, "SELECT h.parent, h.child, h.membership, b.main_id, b.otype, b.ra, b.dec FROM h_link AS h JOIN basic AS b ON b.oid = h.child WHERE h.parent IN (%s)" % oids,
                               "track1/simbad_children_of_multiples"))
wds_in = S[S.catalogue == "WDS"]
for r in vis.itertuples():
    ok, px, py = in_image(r.ra, r.dec)
    ch = hl[hl.parent == r.oid]
    sep = angsep(r.ra, r.dec, wds_in.ra.values, wds_in.dec.values) if len(wds_in) else np.array([])
    near = wds_in.iloc[int(np.argmin(sep))].system if len(sep) and sep.min() < 20 else ""
    other.append(dict(catalogue="SIMBAD otype **", system=r.main_id, ra=r.ra, dec=r.dec, x_px=float(px), y_px=float(py), in_image=bool(ok), n_leaf=len(ch) if len(ch) else np.nan,
                      note="SIMBAD children: %s; nearest WDS system within 20\": %s" % (", ".join("%s (%s)" % (a, b) for a, b in zip(ch.main_id, ch.otype)) or "none listed", near or "none")))
O = pd.DataFrame(other)
ALL = pd.concat([S, O], ignore_index=True)
# attach verdicts
if len(Tt):
    vmap = Tt.groupby("system").apply(lambda g: " || ".join("%s [%s]: %s%s" % (r.kind, r.components, r.verdict, (" - " + r.failed_criteria) if r.failed_criteria else "") for r in g.itertuples()))
    ALL["gaia_test"] = ALL.system.map(vmap)
def klass(r):
    if r.catalogue != "WDS": return ""
    if r.n_leaf == 2: return "double (not a quadruple)"
    if r.n_leaf == 3: return "triple (not a quadruple)"
    if r.n_leaf == 4: return "catalogued quadruple"
    return "%d catalogued components (not a quadruple)" % r.n_leaf
ALL["class"] = ALL.apply(klass, axis=1)
ALL.to_csv(os.path.join(DELIV, "track1_catalogued_systems.csv"), index=False)
M.to_csv(os.path.join(DELIV, "track1_component_matches.csv"), index=False)
inim = ALL[ALL.in_image]
summary["wds_systems_in_cone"] = int((S.catalogue == "WDS").sum()); summary["wds_systems_in_image"] = int(((S.catalogue == "WDS") & S.in_image).sum())
summary["wds_in_image_by_n_leaf"] = S[S.in_image].n_leaf.value_counts().sort_index().to_dict()
summary["msc_in_image"] = int(((O.catalogue.str.startswith("MSC")) & O.in_image).sum()) if len(O) else 0
summary["simbad_visual_multiples_in_image"] = int(((O.catalogue == "SIMBAD otype **") & O.in_image).sum()) if len(O) else 0
summary["tests"] = Tt[["system", "kind", "components", "verdict", "failed_criteria"]].to_dict("records") if len(Tt) else []
summary["n_confirmed_catalogued_quadruples"] = int(((Tt.kind == "catalogued quadruple") & (Tt.verdict == "CONFIRMED")).sum()) if len(Tt) else 0
json.dump(summary, open(os.path.join(W, "track1_summary.json"), "w"), indent=1, default=str)
print(json.dumps(summary, indent=1, default=str)[:6000])
