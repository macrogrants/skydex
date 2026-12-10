"""Find positive controls: Gaia DR3 NSS SB1 binaries (published orbit) that have RAVE DR6 multi-epoch spectra; then run the same
cone query used for the targets and compare the RAVE epoch RVs with the Gaia DR3 SB1 orbit."""
from common import *
from orbit import rv_shape
import numpy as np
GA="https://gea.esac.esa.int/tap-server/tap"
q="""select top 60 n.source_id, g.ra, g.dec, n.period, n.t_periastron, n.eccentricity, n.arg_periastron, n.semi_amplitude_primary, n.center_of_mass_velocity, x.original_ext_source_id
from gaiadr3.nss_two_body_orbit as n join gaiadr3.ravedr6_best_neighbour as x on n.source_id=x.source_id join gaiadr3.gaia_source as g on g.source_id=n.source_id
where n.nss_solution_type='SB1' and n.semi_amplitude_primary>25 and n.significance>40"""
s,r=tap(GA,q,timeout=150); print(s,len(r))
best=None
for x in r:
    c=f"1=CONTAINS(POINT('ICRS',ra_input,dec_input),CIRCLE('ICRS',{float(x['ra']):.6f},{float(x['dec']):.6f},{5/3600:.6f}))"
    s2,rr=tap(GA,f"select rave_obs_id,ra_input,dec_input,hrv_sparv,hrv_error_sparv,snr_med_sparv from external.ravedr6 where {c}",timeout=90)
    print(x["source_id"],x["original_ext_source_id"],"P=%.2f K=%.1f"%(float(x["period"]),float(x["semi_amplitude_primary"])),s2,len(rr)); sys.stdout.flush()
    if len(rr)>=3:
        best=(x,rr); break
    time.sleep(0.5)
if best:
    x,rr=best; json.dump(dict(gaia=x,rave=rr),open("../out/rave_control.json","w"),indent=1)
    print("CONTROL",x)
    for e in rr: print("   ",e)
