"""Positive control for the SDSS-V DR19 APOGEE visit table: a Gaia DR3 NSS SB1 with multi-visit SDSS-V APOGEE RVs."""
from common import *
GA="https://gea.esac.esa.int/tap-server/tap"
s,r=skyserver("dr19","select top 60 APOGEE_ID,RA,DEC,NVISITS,VSCATTER,VRAD,GAIA_SOURCEID from apogee_drp_allstar where NVISITS>=6 and VSCATTER>15 and VSCATTER<60 and GAIA_GMAG<12",timeout=150,tries=2)
print(s,len(r)); sys.stdout.flush()
ids=[x["GAIA_SOURCEID"] for x in r if x["GAIA_SOURCEID"] not in ("","0","-1")]
s2,o=tap(GA,f"select source_id,nss_solution_type,period,eccentricity,semi_amplitude_primary,center_of_mass_velocity from gaiadr3.nss_two_body_orbit where source_id in ({','.join(ids)}) and nss_solution_type like 'SB1%'",timeout=120)
print(s2,len(o))
if o:
    g=o[0]; st=[x for x in r if x["GAIA_SOURCEID"]==g["source_id"]][0]
    s3,v=skyserver("dr19",f"select APOGEE_ID,MJD,JD,VRAD,VRELERR,SNR,STARFLAGS,N_COMPONENTS from apogee_drp_allvisit where APOGEE_ID='{st['APOGEE_ID']}' order by JD",timeout=150,tries=2)
    # and the same positional box query used for the targets
    import math
    R=5/3600; dra=R/math.cos(math.radians(float(st['DEC'])))
    s4,b=skyserver("dr19",f"select APOGEE_ID,JD,VRAD from apogee_drp_allvisit where RA between {float(st['RA'])-dra:.6f} and {float(st['RA'])+dra:.6f} and DEC between {float(st['DEC'])-R:.6f} and {float(st['DEC'])+R:.6f}",timeout=200,tries=2)
    json.dump(dict(gaia_orbit=g,star=st,visits=v,box_query_status=s4,box_query_n=len(b)),open("../out/sdss/control_sdss5_sb1.json","w"),indent=1)
    print("CONTROL",g,st); print("by-id visits:",s3,len(v)," box query:",s4,len(b))
    for x in v: print("   ",x)
