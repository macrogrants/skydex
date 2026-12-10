"""Gaia DR3/DR4 catalogue-level RVS data for the six targets (TAP): all_source_rvs, gaia_source DR3, NSS tables, RVS transit times."""
from common import *
import os
GA="https://gea.esac.esa.int/tap-server/tap"; OUT="../out/gaia_tap"; os.makedirs(OUT,exist_ok=True)
ids=",".join(str(v["gaia"]) for v in TARGETS.values())
Q={
 "dr4_all_source_rvs":f"select * from gaiadr4.all_source_rvs where source_id in ({ids})",
 "dr4_gaia_source":f"select source_id,ra,dec,parallax,parallax_error,pmra,pmdec,ruwe,phot_g_mean_mag,bp_rp from gaiadr4.gaia_source where source_id in ({ids})",
 "dr3_gaia_source":f"select source_id,phot_g_mean_mag,radial_velocity,radial_velocity_error,rv_nb_transits,rv_amplitude_robust,rv_chisq_pvalue,rv_renormalised_gof,rv_visibility_periods_used,rv_time_duration from gaiadr3.gaia_source where source_id in ({ids})",
 "dr2_gaia_source":f"select source_id,radial_velocity,radial_velocity_error,rv_nb_transits from gaiadr2.gaia_source where source_id in ({ids})",
 "dr4_nss_two_body_orbit":f"select * from gaiadr4.nss_two_body_orbit where source_id in ({ids})",
 "dr4_rvs_two_body_orbit":f"select * from gaiadr4.rvs_two_body_orbit where source_id in ({ids})",
 "dr4_rvs_transit_description":f"select * from gaiadr4.rvs_transit_description where source_id in ({ids})",
 "dr3_nss_two_body_orbit":f"select * from gaiadr3.nss_two_body_orbit where source_id in ({ids})",
 "dr3_nss_non_linear_spectro":f"select * from gaiadr3.nss_non_linear_spectro where source_id in ({ids})",
}
for k,q in Q.items():
    s,r=tap(GA,q,timeout=120)
    json.dump(dict(status=s,query=q,rows=r,when=time.strftime("%Y-%m-%dT%H:%M:%SZ",time.gmtime())),open(f"{OUT}/{k}.json","w"),indent=0)
    print(k,s,len(r))
    if k in("dr3_gaia_source","dr2_gaia_source"): 
        for x in r: print("   ",x)
    if k=="dr4_rvs_transit_description":
        from collections import Counter; print("   ",Counter(x["source_id"] for x in r))
