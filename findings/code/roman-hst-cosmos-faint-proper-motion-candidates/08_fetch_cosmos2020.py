"""Fetch COSMOS2020 Classic (Weaver et al. 2022; IRSA cosmos2020c) over the Roman 1049 footprint: positions on the
izYJHKs detection image (HSC 2014-2019 + UltraVISTA 2009-2019: an intermediate epoch) and photometry.
Output work/pm/ext/cosmos2020c.parquet"""
import sys; sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from pmlib import *
COLS = ("id,ra,dec,flux_radius,flag_combined,hsc_g_mag_aper2,hsc_g_magerr_aper2,hsc_r_mag_aper2,hsc_r_magerr_aper2,hsc_i_mag_aper2,hsc_i_magerr_aper2,"
        "hsc_z_mag_aper2,hsc_z_magerr_aper2,hsc_y_mag_aper2,hsc_y_magerr_aper2,uvista_y_mag_aper2,uvista_y_magerr_aper2,uvista_j_mag_aper2,uvista_j_magerr_aper2,"
        "uvista_h_mag_aper2,uvista_h_magerr_aper2,uvista_ks_mag_aper2,uvista_ks_magerr_aper2,irac_ch1_mag,irac_ch1_magerr,irac_ch2_mag,irac_ch2_magerr,"
        "id_acs,acs_f814w_mag,acs_mu_class,lp_type,lp_zbest,lp_chi2_best,lp_chis,ez_star_min_chi2,ez_star_teff,id_chandra")
RA0, RA1, D0, D1 = 149.60, 150.90, 1.62, 2.92
step = 0.05; out = []
for a in np.arange(RA0, RA1 - 1e-9, step):
    fn = W + "/ext/c20_strip_%.2f.parquet" % a
    if os.path.exists(fn): out.append(pd.read_parquet(fn)); continue
    d = tap_sync(IRSA, "SELECT %s FROM cosmos2020c WHERE ra>=%.4f AND ra<%.4f AND dec>=%.4f AND dec<%.4f" % (COLS, a, a + step, D0, D1), ctx="c20_strip_%.2f" % a, timeout=900)
    d.to_parquet(fn); out.append(d); print(a, len(d), flush=True)
d = pd.concat([o for o in out if len(o)], ignore_index=True)
d.to_parquet(W + "/ext/cosmos2020c.parquet"); print("total", len(d))
