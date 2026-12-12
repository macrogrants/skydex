"""Primary-system check (THRESHOLDS 9(i)) and Gaia details for shortlisted pairs.
For each pair: Gaia DR4 sources within 30" of the primary; co-distant = |plx - plx_p| <= 3 sigma (combined) and
plx/err >= 3. The brightest co-distant source is the host; separation, PA and |dmu| (mas/yr and km/s) are recomputed
against it; escape speed for an assumed total mass. Also the companion's extra DR4 columns, and the host's RUWE and
presence in nss_two_body_orbit / nss_resolved_pair / gbms_multiples.
usage: python3 vet_gaia.py short.csv out.csv"""
import sys, io, time, math, urllib.request, urllib.parse
import numpy as np, pandas as pd
UA = {"User-Agent": "skydex-client"}
def tap(q):
    d = urllib.parse.urlencode({"REQUEST": "doQuery", "LANG": "ADQL", "FORMAT": "csv", "QUERY": q}).encode()
    for k in range(4):
        try:
            t = urllib.request.urlopen(urllib.request.Request("https://gea.esac.esa.int/tap-server/tap/sync", data=d, headers=UA), timeout=150).read().decode()
            if not t.lstrip().startswith("<"): return pd.read_csv(io.StringIO(t))
        except Exception: pass
        time.sleep(5 * (k + 1))
    return None
COLS = ("source_id,ra,dec,parallax,parallax_error,pmra,pmdec,pmra_error,pmdec_error,phot_g_mean_mag,phot_bp_mean_mag,phot_rp_mean_mag,bp_rp,"
        "ruwe,visibility_periods_used,astrometric_excess_noise,unreliable_astrometry,ipd_frac_multi_peak,radial_velocity,radial_velocity_error")
S = pd.read_csv(sys.argv[1]); out = []
for r in S.itertuples():
    o = dict(prim_id=r.prim_id, comp_id=r.comp_id)
    cone = tap(f"SELECT {COLS}, DISTANCE(POINT('ICRS',ra,dec),POINT('ICRS',{r.ra_p},{r.dec_p}))*3600 AS d FROM gaiadr4.gaia_source "
               f"WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',{r.ra_p},{r.dec_p},{30/3600}))")
    comp = tap(f"SELECT {COLS} FROM gaiadr4.gaia_source WHERE source_id={r.comp_id}")
    if cone is None or comp is None: o["status"] = "QUERY_FAILED"; out.append(o); print(o, flush=True); continue
    c = comp.iloc[0]
    cd = cone[(cone.parallax / cone.parallax_error >= 3) & (np.abs(cone.parallax - r.plx_p) <= 3 * np.hypot(cone.parallax_error, r.plxerr_p))]
    cd = cd[cd.source_id != r.comp_id].sort_values("phot_g_mean_mag")
    h = cd.iloc[0] if len(cd) else cone[cone.source_id == r.prim_id].iloc[0]
    o["n_cone30"] = len(cone); o["codistant30"] = "; ".join(f"{int(x.source_id)} G={x.phot_g_mean_mag:.2f} d={x.d:.2f}\" plx={x.parallax:.3f}" for x in cd.itertuples())
    o["host_id"] = int(h.source_id); o["host_is_prim"] = int(h.source_id) == int(r.prim_id)
    for k in ("ra", "dec", "parallax", "parallax_error", "pmra", "pmdec", "phot_g_mean_mag", "bp_rp", "ruwe", "radial_velocity"):
        o["host_" + k] = h[k]
    for k in COLS.split(",")[1:]:
        o["c_" + k] = c[k]
    cdec = math.cos(math.radians(h.dec))
    dx, dy = (c.ra - h.ra) * cdec * 3600, (c.dec - h.dec) * 3600
    o["sep_host"] = math.hypot(dx, dy); o["pa_host"] = math.degrees(math.atan2(dx, dy)) % 360
    o["s_au"] = o["sep_host"] / (h.parallax / 1000)
    dmu = math.hypot(c.pmra - h.pmra, c.pmdec - h.pmdec)
    o["dmu_host"] = dmu; o["dv_kms"] = 4.74 * dmu / h.parallax
    o["sig_dv"] = 4.74 / h.parallax * math.sqrt(c.pmra_error ** 2 + c.pmdec_error ** 2)
    o["MG_c"] = c.phot_g_mean_mag + 5 * math.log10(h.parallax / 100); o["MG_host"] = h.phot_g_mean_mag + 5 * math.log10(h.parallax / 100)
    o["vesc_1Msun"] = 29.78 * math.sqrt(2 * 1.0 / o["s_au"])
    nss = tap(f"SELECT source_id, solution_type FROM gaiadr4.nss_two_body_orbit WHERE source_id={int(h.source_id)}")
    mu = tap(f"SELECT source_id, number_of_pairs, related_sources FROM gaiadr4.nss_multiplicity WHERE source_id={int(h.source_id)}")
    o["host_nss_multiplicity"] = "FAILED" if mu is None else ";".join(f"{a}:{b}" for a, b in zip(mu.number_of_pairs, mu.related_sources)) or "none"
    rp = tap(f"SELECT source_id FROM gaiadr4.nss_resolved_pair WHERE source_id IN ({int(h.source_id)},{int(r.comp_id)})")
    gm = tap(f"SELECT source_id1, source_id2 FROM gaiadr4.gbms_multiples WHERE source_id1 IN ({int(h.source_id)},{int(r.comp_id)}) OR source_id2 IN ({int(h.source_id)},{int(r.comp_id)})")
    o["host_nss_orbit"] = "FAILED" if nss is None else ";".join(nss.solution_type.astype(str)) or "none"
    o["nss_resolved_pair"] = "FAILED" if rp is None else ";".join(rp.source_id.astype(str)) or "none"
    o["gbms_multiples"] = "FAILED" if gm is None else ";".join(f"{a}-{b}" for a, b in zip(gm.source_id1, gm.source_id2)) or "none"
    o["status"] = "ok"; out.append(o); print({k: o[k] for k in ("prim_id", "comp_id", "host_is_prim", "sep_host", "MG_c", "dv_kms", "codistant30")}, flush=True)
pd.DataFrame(out).to_csv(sys.argv[2], index=False)
