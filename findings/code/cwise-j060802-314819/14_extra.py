"""Per-candidate catalogue context from Data Lab: Legacy Survey DR10 tractor, VHS DR5 full row, DES DR2, Gaia DR3 (10"), AllWISE,
2MASS (10"). Offsets are relative to the VHS J position. Usage: 14_extra.py res name ... -> res/extra_<name>.json"""
import sys, os, csv, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import dlq, offs, fl
res = sys.argv[1]
s4 = {r["source_name"]: r for r in csv.DictReader(open(os.path.join(res, "stage4.csv")))}
for n in sys.argv[2:]:
    f = os.path.join(res, "extra_%s.json" % n)
    if os.path.exists(f): continue
    a, d = fl(s4[n]["v_ra2000"]), fl(s4[n]["v_dec2000"]); out = {}
    Q = (("ls_dr10", "SELECT ra,dec,type,mjd_min,mjd_max,mag_g,mag_r,mag_i,mag_z,snr_z,snr_i,nobs_z,nobs_i,fracflux_z,shape_r FROM ls_dr10.tractor WHERE q3c_radial_query(ra,dec,%f,%f,0.0011)"),
         ("vhs", "SELECT sourceid,ra2000,dec2000,jmjd,ksmjd,japermag3,japermag3err,ksapermag3,ksapermag3err,hapermag3,hapermag3err,yapermag3,yapermag3err,mergedclass,pstar,jell,jpperrbits,kspperrbits,primary_source FROM vhs_dr5.vhs_cat_v3 WHERE q3c_radial_query(ra2000,dec2000,%f,%f,0.0011)"),
         ("des_dr2", "SELECT ra,dec,mag_auto_i,mag_auto_z,mag_auto_y,magerr_auto_z,magerr_auto_y,wavg_mag_psf_z,wavg_mag_psf_y,extended_class_coadd FROM des_dr2.main WHERE q3c_radial_query(ra,dec,%f,%f,0.0011)"),
         ("gaia_dr3_10as", "SELECT source_id,ra,dec,phot_g_mean_mag,pmra,pmdec FROM gaia_dr3.gaia_source WHERE q3c_radial_query(ra,dec,%f,%f,0.0028)"),
         ("allwise", "SELECT designation,ra,dec,sigra,sigdec,w1mpro,w2mpro,w1sigmpro,w2sigmpro,w3mpro,w2snr,w3snr,cc_flags,ext_flg FROM allwise.source WHERE q3c_radial_query(ra,dec,%f,%f,0.0017)"),
         ("twomass_10as", "SELECT designation,ra,dec,j_m,k_m FROM twomass.psc WHERE q3c_radial_query(ra,dec,%f,%f,0.0028)"))
    for tag, sql in Q:
        st, rows = dlq(sql % (a, d), timeout=120, tries=3); time.sleep(1.2)
        for r in rows:
            e, nn = offs(float(r.get("ra", r.get("ra2000"))), float(r.get("dec", r.get("dec2000"))), a, d); r["dE"] = round(e, 2); r["dN"] = round(nn, 2)
        out[tag] = {"status": st, "rows": rows}
    json.dump(out, open(f, "w"), indent=1)
    print(n, {k: (v["status"], len(v["rows"])) for k, v in out.items()})
    for tag in ("ls_dr10", "allwise", "gaia_dr3_10as", "twomass_10as"):
        for r in out[tag]["rows"]: print("   ", tag, {k: (v[:8] if isinstance(v, str) else v) for k, v in r.items() if k not in ("ra", "dec")})
