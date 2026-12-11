"""Recompute every number in the Skydex entry gaia-dr4-l-dwarf-j1845-1758 from public archives.
Needs: python3, requests, pandas, numpy. Run: python3 reproduce.py
Archives (anonymous TAP): ESA Gaia archive (DR4, DR3), IRSA (2MASS PSC, CatWISE2020), NOIRLab Data Lab (VHS DR5)."""
import io, requests, numpy as np, pandas as pd

def tap(url, q):
    r = requests.post(url + '/sync', data={'REQUEST': 'doQuery', 'LANG': 'ADQL', 'FORMAT': 'csv', 'QUERY': q}, timeout=300)
    r.raise_for_status()
    return pd.read_csv(io.StringIO(r.text))

ESA, IRSA, NOIR = 'https://gea.esac.esa.int/tap-server/tap', 'https://irsa.ipac.caltech.edu/TAP', 'https://datalab.noirlab.edu/tap'
SID, NB = 4098705333732705152, 4098705329472927232

g = tap(ESA, f"SELECT source_id, ra, dec, l, b, parallax, parallax_error, pmra, pmdec, ruwe, phot_g_mean_mag, "
             f"phot_bp_mean_mag, phot_rp_mean_mag, visibility_periods_used FROM gaiadr4.gaia_source WHERE source_id IN ({SID},{NB})")
s = g[g.source_id == SID].iloc[0]; n = g[g.source_id == NB].iloc[0]
d3 = tap(ESA, f"SELECT astrometric_params_solved, parallax, phot_g_mean_mag, phot_rp_mean_mag FROM gaiadr3.gaia_source WHERE source_id={SID}").iloc[0]
ra0, de0, pa, pd_ = s.ra, s.dec, s.pmra, s.pmdec
cd = np.cos(np.radians(de0))
def at(ep):  # DR4 position propagated linearly to epoch ep (parallax ignored)
    dt = ep - 2017.5
    return ra0 + pa * dt / 3.6e6 / cd, de0 + pd_ * dt / 3.6e6
def sep(a1, d1, a2, d2):
    return np.hypot((a1 - a2) * cd, d1 - d2) * 3600

tm = tap(IRSA, "SELECT designation, ra, dec, jdate, j_m, j_msigcom, h_m, h_msigcom, k_m, k_msigcom, ph_qual, cc_flg FROM fp_psc "
               "WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',281.2834,-17.9737,0.003))=1")
t = tm[tm.designation == '18450790-1758244'].iloc[0]
ep_tm = 2000.0 + (t.jdate - 2451544.5) / 365.25
cw = tap(IRSA, "SELECT source_name, ra, dec, w1mpro, w2mpro, pmra, sigpmra, pmdec, sigpmdec FROM catwise_2020 "
               "WHERE CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',281.28327,-17.97436,0.0015))=1")
v = tap(NOIR, "SELECT ra2000, dec2000, jmjd, japermag3, japermag3err, ksapermag3, ksapermag3err FROM vhs_dr5.vhs_cat_v3 "
              "WHERE ra2000 BETWEEN 281.2795 AND 281.2871 AND dec2000 BETWEEN -17.9784 AND -17.9704")
ep_v_all = 2000.0 + (v.jmjd - 51544.5) / 365.25
v['off'] = [sep(r.ra2000, r.dec2000, *at(e)) for r, e in zip(v.itertuples(), ep_v_all)]
vv = v.sort_values('off').iloc[0]; ep_v = 2000.0 + (vv.jmjd - 51544.5) / 365.25

dist = 1000 / s.parallax; dm = 5 * np.log10(dist) - 5
print(f"Gaia DR4 {SID}: RA {s.ra:.5f} Dec {s.dec:.5f} (J2017.5)  l {s.l:.2f} b {s.b:.2f}")
print(f"  parallax {s.parallax:.2f} +- {s.parallax_error:.2f} mas -> {dist:.2f} +- {dist * s.parallax_error / s.parallax:.2f} pc")
print(f"  pm ({pa:.1f}, {pd_:.1f}) total {np.hypot(pa, pd_):.1f} mas/yr; RUWE {s.ruwe:.2f}; vis periods {s.visibility_periods_used}")
print(f"  G {s.phot_g_mean_mag:.3f}; BP {s.phot_bp_mean_mag}; RP {s.phot_rp_mean_mag}; v_tan {4.74047 * np.hypot(pa, pd_) / 1000 * dist:.1f} km/s")
print(f"  DR3: params solved {d3.astrometric_params_solved}, parallax {d3.parallax}, G {d3.phot_g_mean_mag:.2f}, RP {d3.phot_rp_mean_mag}")
print(f"  neighbour {NB}: {sep(n.ra, n.dec, s.ra, s.dec):.2f}\" away, G {n.phot_g_mean_mag:.2f}, parallax {n.parallax:.2f}")
print(f"2MASS J{t.designation} epoch {ep_tm:.2f}: J {t.j_m} H {t.h_m} Ks {t.k_m} ({t.ph_qual}, cc {t.cc_flg})")
print(f"  offset from propagated position {sep(t.ra, t.dec, *at(ep_tm)):.2f}\", from 2017.5 position {sep(t.ra, t.dec, s.ra, s.dec):.2f}\"")
print(f"VHS DR5 epoch {ep_v:.2f}: J {vv.japermag3:.3f} Ks {vv.ksapermag3:.3f}; offset from propagated {vv.off:.2f}\", "
      f"from neighbour {sep(vv.ra2000, vv.dec2000, n.ra, n.dec):.2f}\"")
print(f"  2MASS->VHS motion ({(vv.ra2000 - t.ra) * cd * 3.6e6 / (ep_v - ep_tm):.1f}, {(vv.dec2000 - t.dec) * 3.6e6 / (ep_v - ep_tm):.1f}) mas/yr over {ep_v - ep_tm:.2f} yr")
c = cw.iloc[0]
print(f"CatWISE2020 {c.source_name}: W1 {c.w1mpro} W2 {c.w2mpro}; pm ({c.pmra * 1000:.0f} +- {c.sigpmra * 1000:.0f}, {c.pmdec * 1000:.0f} +- {c.sigpmdec * 1000:.0f}) mas/yr")
print(f"Absolute mags: M_G {s.phot_g_mean_mag - dm:.2f}, M_J {t.j_m - dm:.2f}, M_Ks {t.k_m - dm:.2f}, M_W2 {c.w2mpro - dm:.2f}")
print(f"Colours: G-J {s.phot_g_mean_mag - t.j_m:.2f}, J-Ks {t.j_m - t.k_m:.2f}, W1-W2 {c.w1mpro - c.w2mpro:.2f}")
