"""All-fields extension, step 2: the public Roman imaging footprints as sky fields, written BEFORE any search.

Every detector outline of every imaging exposure (WFI_IMAGE with a filter; grism, prism, wavefront-sensing and
low-order exposures left out) is laid down from the focal-plane template.  Outlines whose centres chain together within
0.3 deg form one field, whatever the program.  Each field is cut by the 1 deg sky tiles of allfields.py; a raster of
the searchable footprint (>= 5.5 arcsec inside a detector) is saved per (field, tile).

Modes
  build   fields.csv, tiles.csv, masks/, template check against real outlines
  probe   Gaia DR3 source density at each field (one 3 arcmin cone per field, counted here, ESA archive, synchronous)

Inputs : work/trapezium/allfields/exposures.csv, focal_plane_template.json, l2_index_1059.csv (template check)
Outputs: work/trapezium/allfields/fields.csv, tiles.csv, polys.npz, masks/mask_<field>_<i>_<j>.npz, template_check.json
Run    : nice -n 19 ionice -c3 .venv/bin/python code/trapezium/32_allfields_footprints.py build
"""
import os, sys, json, time
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"): os.environ[_v] = "1"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from allfields import *
import qlog
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from astropy.coordinates import SkyCoord
import astropy.units as u
MD = os.path.join(AF, "masks"); os.makedirs(MD, exist_ok=True)
mode = sys.argv[1] if len(sys.argv) > 1 else "build"


def unit(ra, dec):
    ra = np.radians(ra); dec = np.radians(dec); return np.c_[np.cos(dec) * np.cos(ra), np.cos(dec) * np.sin(ra), np.sin(dec)]


if mode == "build":
    e = load_exposures(); P, who = detector_polys(e)
    print(len(e), "imaging exposures,", len(P), "detector outlines", flush=True)
    # template check: predicted against real outlines of program 1059 (never used to build the template)
    d = pd.read_csv(os.path.join(W, "l2_index_1059.csv")); d["exp"] = d.file.str[:25]; d = d.set_index(["exp", "det"]); dev = []
    for n in np.flatnonzero(e.prog.values == 1059)[::5]:
        for q in np.flatnonzero(who == n):
            det = "wfi" + str(e.dets[n]).split()[q - np.flatnonzero(who == n)[0]]
            if (e.exp[n], det) not in d.index: continue
            R = np.array([float(x) for x in d.loc[(e.exp[n], det), "s_region"].replace("POLYGON ICRS", "").split()]).reshape(-1, 2)
            X, Y = local_xy(P[q][:, 0], P[q][:, 1], R[0, 0], R[0, 1]); X2, Y2 = local_xy(R[:, 0], R[:, 1], R[0, 0], R[0, 1])
            dev.append(float(np.hypot(X - X2, Y - Y2).max()))
    json.dump(dict(program=1059, n_outlines=len(dev), max_corner_offset_arcsec=dict(median=float(np.median(dev)), max=float(np.max(dev)))), open(os.path.join(AF, "template_check.json"), "w"))
    print("template check, program 1059: %d outlines, corner offset median %.2f max %.2f arcsec" % (len(dev), np.median(dev), np.max(dev)), flush=True)
    # fields: friends-of-friends on outline centres
    cen = unit(P[:, :, 0].mean(1), P[:, :, 1].mean(1)); cen /= np.linalg.norm(cen, axis=1)[:, None]
    keep = dedupe(P); ck = cen[keep]
    pr = cKDTree(ck).query_pairs(2 * np.sin(np.radians(0.3) / 2), output_type="ndarray")
    nc, lab = connected_components(coo_matrix((np.ones(len(pr)), (pr[:, 0], pr[:, 1])), shape=(len(ck), len(ck))), directed=False)
    labP = lab[cKDTree(ck).query(cen)[1]]              # every outline (duplicates included) gets the field of its nearest kept outline
    order = np.argsort([-np.sum(labP == k) for k in range(nc)]); F = []; T = []
    Pk = P[keep]; labk = lab
    np.savez_compressed(os.path.join(AF, "polys.npz"), polys=Pk.astype(np.float64), field=np.array([int(np.flatnonzero(order == k)[0]) + 1 for k in labk]))
    for fid, k in enumerate(order, 1):
        ex = e.iloc[np.unique(who[labP == k])]; pk = Pk[labk == k]
        c = ck[labk == k].mean(0); c /= np.linalg.norm(c); ra0 = float(np.degrees(np.arctan2(c[1], c[0])) % 360); dec0 = float(np.degrees(np.arcsin(c[2])))
        gal = SkyCoord(ra0 * u.deg, dec0 * u.deg).galactic
        rad = float(np.degrees(np.arccos(np.clip(ck[labk == k] @ c, -1, 1))).max())
        ti, tj = tile_of(pk[:, :, 0].ravel(), pk[:, :, 1].ravel()); area = 0.0; nt = 0
        for (i, j) in sorted(set(zip(ti.tolist(), tj.tolist()))):
            b = tile_box(i, j)
            near = np.degrees(np.arccos(np.clip(ck[labk == k] @ unit(np.array([b["rac"]]), np.array([b["decc"]]))[0], -1, 1))) < 0.75 * TILE + PAD_WIDE / 3600.0 + 0.15
            m = TileMask(i, j, pk[near], pad=PAD_WIDE, path=os.path.join(MD, "mask_%d_%d_%d.npz" % (fid, i, j)))
            a = m.core_area_deg2()
            if a <= 0:
                os.remove(os.path.join(MD, "mask_%d_%d_%d.npz" % (fid, i, j))); continue
            T.append(dict(field=fid, i=i, j=j, rac=b["rac"], decc=b["decc"], searchable_area_deg2=a, n_outlines=int(near.sum()))); area += a; nt += 1
        F.append(dict(field=fid, ra=ra0, dec=dec0, l=float(gal.l.deg), b=float(gal.b.deg), radius_deg=rad, programs=" ".join(str(x) for x in sorted(ex.prog.unique())),
                      n_exposures=len(ex), n_outlines=int(np.sum(labP == k)), n_outlines_distinct=int(np.sum(labk == k)), filters=" ".join(sorted(ex.filt.unique())),
                      first=str(ex.start.min())[:10], last=str(ex.start.max())[:10], median_exptime_s=float(ex.exptime.median()), total_exptime_ks=float(ex.exptime.sum() / 1000.0),
                      n_tiles=nt, searchable_area_deg2=area))
        pd.DataFrame(F).to_csv(os.path.join(AF, "fields.csv"), index=False); pd.DataFrame(T).to_csv(os.path.join(AF, "tiles.csv"), index=False)
        print(fid, F[-1]["programs"], "ra %.3f dec %.3f l %.1f b %.1f  exp %d  tiles %d  area %.3f deg2" % (ra0, dec0, gal.l.deg, gal.b.deg, len(ex), nt, area), flush=True)
    print(len(F), "fields; total searchable area %.2f deg2" % sum(f["searchable_area_deg2"] for f in F))
elif mode == "probe":
    F = pd.read_csv(os.path.join(AF, "fields.csv")); z = np.load(os.path.join(AF, "polys.npz")); rows = []
    for f in F.itertuples():
        pk = z["polys"][z["field"] == f.field]; c = unit(pk[:, :, 0].mean(1), pk[:, :, 1].mean(1))
        n = int(np.argmax(c @ unit(np.array([f.ra]), np.array([f.dec]))[0])); ra, dec = float(pk[n, :, 0].mean()), float(pk[n, :, 1].mean())
        q = ("SELECT astrometric_params_solved, parallax_over_error FROM gaiadr3.gaia_source "
             "WHERE 1 = CONTAINS(POINT('ICRS', ra, dec), CIRCLE('ICRS', %.5f, %.5f, 0.05))" % (ra, dec))
        try:
            for attempt in range(6):                 # the archive answered HTTP 503 to about half of the synchronous requests on 2026-12-12
                try:
                    r = pd.read_csv(qlog.tap_sync(qlog.GAIA_TAP, q, "allfields/density_probe_field%02d" % f.field, maxrec=500000)); break
                except RuntimeError:
                    if attempt == 5: raise
                    time.sleep(10 * (attempt + 1))
            a = np.pi * 0.05 ** 2
            rows.append(dict(field=f.field, probe_ra=ra, probe_dec=dec, gaia_per_deg2=len(r) / a, gaia_5p_per_deg2=float((r.astrometric_params_solved > 3).sum()) / a,
                             gaia_poe5_per_deg2=float((r.parallax_over_error >= 5).sum()) / a))
        except Exception as ex:
            rows.append(dict(field=f.field, probe_ra=ra, probe_dec=dec, gaia_per_deg2=np.nan, gaia_5p_per_deg2=np.nan, gaia_poe5_per_deg2=np.nan)); print("probe failed", f.field, repr(ex)[:100])
        pd.DataFrame(rows).to_csv(os.path.join(AF, "density_probe.csv"), index=False)
    print(pd.DataFrame(rows).round(0).to_string())
elif mode == "plan":
    # per-field decisions of amendment 5, written before any Gaia catalogue of these fields is downloaded
    F = pd.read_csv(os.path.join(AF, "fields.csv")).merge(pd.read_csv(os.path.join(AF, "density_probe.csv")), on="field")
    NAME = {1: "Kepler field mosaic", 2: "LMC", 3: "M13", 4: "Galactic bulge and centre", 7: "NGC 2506 region", 14: "Carina Nebula (calibrated images)", 15: "Orion Nebula region",
            18: "Vega field", 12: "NGC 1433", 23: "NGC 1316 region", 30: "COSMOS", 72: "SMC outskirts",
            60: "NGC 6866 region"}       # by position, from memory; not checked against a name resolver (60: SIMBAD lists NGC 6866 as parent of stars in the field, added 2026-12-12)
    F["name"] = [NAME.get(f, "") for f in F.field]
    F["run"] = 1
    F["wide"] = (F.field != 4).astype(int)            # the bulge field: 15 arcsec search only (see RULES.md amendment 5c)
    F["stream"] = (F.field == 4).astype(int)
    F["pad_arcsec"] = np.where(F.wide == 1, PAD_WIDE, PAD_STD)
    F["inject"] = (F.searchable_area_deg2 >= 2.0).astype(int)
    F.to_csv(os.path.join(AF, "fields_plan.csv"), index=False)
    print(F[["field", "name", "programs", "searchable_area_deg2", "gaia_per_deg2", "wide", "stream", "pad_arcsec", "inject"]].round(2).head(12).to_string(index=False)); print("inject fields:", F.field[F.inject == 1].tolist())
