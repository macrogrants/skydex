"""Channel A step 5 inputs: positive / negative control stars. Resolves names with SIMBAD TAP (Harvard mirror), takes
the seven Hephaistos candidates by Gaia DR3 source_id (hephaistos_gaia.csv, from the Gaia archive), then fetches
Gaia DR3 (cone 2 arcsec at the SIMBAD position, IRSA copy gaia_dr3_source) and AllWISE (cone 10 arcsec, IRSA) rows.
Output: controls_gaia.csv, controls_wise.csv (all AllWISE sources within 10 arcsec of each control)."""
import sys, io, time, datetime, requests, pandas as pd, numpy as np
sys.path.insert(0, "code/dyson"); from a_lib import OUT, UA, sep_arcsec
import importlib; dl = importlib.import_module("a04_download") if False else None
WCOL = ("designation,ra,dec,sigra,sigdec,w1mpro,w1sigmpro,w1snr,w1rchi2,w2mpro,w2sigmpro,w2snr,w2rchi2,w3mpro,w3sigmpro,w3snr,w3rchi2,w4mpro,w4sigmpro,w4snr,w4rchi2,"
        "w1flux,w1sigflux,w2flux,w2sigflux,w3flux,w3sigflux,w4flux,w4sigflux,nb,na,w1sat,w2sat,w3sat,w4sat,cc_flags,ext_flg,var_flg,ph_qual,rchi2,"
        "w3mjdmean,tmass_key,r_2mass,n_2mass,j_m_2mass,j_msig_2mass,h_m_2mass,h_msig_2mass,k_m_2mass,k_msig_2mass")
GCOL = "source_id,ra,dec,pmra,pmdec,parallax,parallax_over_error,phot_g_mean_mag,bp_rp,phot_bp_mean_mag,phot_rp_mean_mag,ruwe,phot_variable_flag,teff_gspphot,ag_gspphot,non_single_star"
LOG = OUT + "/queries_A.log"
def tap(url, q, ctx, extra=None):
    data = dict(FORMAT="csv", QUERY=q, REQUEST="doQuery", LANG="ADQL"); t0 = time.time()
    if extra: data.update(extra)
    try:
        r = requests.post(url, data=data, headers=UA, timeout=300); st = r.status_code; txt = r.text
    except Exception as e: st = "EXC " + type(e).__name__; txt = ""
    open(LOG, "a").write("%s | %s | POST | %s | %s | %s | %d | %.1f | 1\n" % (datetime.datetime.now(datetime.UTC).isoformat(timespec="seconds"), ctx, url, q[:200], st, len(txt), time.time() - t0))
    try: return pd.read_csv(io.StringIO(txt)) if st == 200 else None
    except Exception: return None
names = ["BD+20 307", "HD 23514", "V* V488 Per", "V* RZ Psc", "2MASS J08090250-4858172", "WISE J080822.18-644357.3", "TYC 8241-2652-1", "HD 166191", "V* TW Hya", "KIC 8462852",
         "HD 109085", "HD 113766", "HD 145263", "HD 98800", "V* EF Cha", "HD 131488", "HD 121191", "HD 106906", "HD 114082", "HD 111520"]
rows = []
for n in names:
    s = tap("https://simbad.cfa.harvard.edu/simbad/sim-tap/sync", "SELECT b.main_id, b.ra, b.dec, b.pmra, b.pmdec, b.otype, b.sp_type FROM basic AS b JOIN ident AS i ON i.oidref=b.oid WHERE i.id='%s'" % n, "CONTROL simbad " + n)
    if s is None or len(s) == 0: print("SIMBAD: not resolved:", n); continue
    r = s.iloc[0]; rows.append(dict(name=n, kind="negative" if n.startswith("KIC") else "debris/disc", ra=r.ra, dec=r.dec, pmra=r.pmra, pmdec=r.pmdec, otype=r.otype, sp_type=r.sp_type))
h = pd.read_csv(OUT + "/hephaistos_gaia.csv"); letters = {3496509309189181184: "A", 4843191593270342656: "B", 4649396037451459712: "C", 2660349163149053824: "D", 3190232820489766656: "E", 2956570141274256512: "F", 2644370304260053376: "G"}
for r in h.itertuples(): rows.append(dict(name="Hephaistos " + letters[r.source_id], kind="hephaistos", ra=r.ra, dec=r.dec, pmra=r.pmra, pmdec=r.pmdec, otype="", sp_type="M", source_id=r.source_id))
C = pd.DataFrame(rows); G = []; W = []
for r in C.itertuples():
    # SIMBAD positions are ICRS at epoch 2000; Gaia DR3 at 2016.0; AllWISE at about 2010.5. Cone radii allow for proper motion.
    pm = np.hypot(r.pmra or 0, r.pmdec or 0) / 1000.0
    g = tap("https://irsa.ipac.caltech.edu/TAP/sync", "SELECT %s FROM gaia_dr3_source WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1" % (GCOL, r.ra, r.dec, (3 + 17 * pm) / 3600), "CONTROL gaia " + r.name)
    if g is not None and len(g):
        g = g.sort_values("phot_g_mean_mag").iloc[[0]].copy(); g["name"] = r.name; G.append(g)
    else: print("Gaia: no row for", r.name)
    w = tap("https://irsa.ipac.caltech.edu/TAP/sync", "SELECT %s FROM allwise_p3as_psd WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',%.6f,%.6f,%.6f))=1" % (WCOL, r.ra, r.dec, (10 + 11 * pm) / 3600), "CONTROL allwise " + r.name)
    if w is not None and len(w): w["name"] = r.name; W.append(w)
    else: print("AllWISE: no row for", r.name)
C.to_csv(OUT + "/controls_list.csv", index=False); pd.concat(G).to_csv(OUT + "/controls_gaia.csv", index=False); pd.concat(W).to_csv(OUT + "/controls_wise.csv", index=False)
print(C.to_string()); print(len(G), "Gaia rows", sum(len(w) for w in W), "AllWISE rows")
