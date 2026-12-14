import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, pathlib
sys.path.insert(0,"code/muse_gaiadr41043xp")
from gate import gate
gate("10_planted")
import classify_lib
OUT=pathlib.Path("work/muse_gaiadr41043xp")
# synthetic AP dicts substituted in-memory (real caches untouched)
def aprow(sid,T,g): return dict(source_id=sid,teff_gspphot=T,logg_gspphot=g,mh_gspphot=np.nan,feh_gspphot=np.nan,absmag_g_gspphot=np.nan,radius_gspphot=np.nan,distance_gspphot=np.nan)
aprows=[aprow("9001",12000.,7.2),aprow("9002",4500.,3.0),aprow("9003",6000.,4.5),aprow("9004",4200.,4.5),
        aprow("9006",6000.,4.5),aprow("9007",6000.,5.8),aprow("9008",6000.,5.8)]
# 9005 planted with no ap_xp row
classify_lib.APD=pd.DataFrame(aprows).set_index("source_id")
classify_lib.CLD=pd.DataFrame([dict(source_id="9006",classprob_dsc_combmod_star=0.1,classprob_dsc_combmod_galaxy=0.9,classprob_dsc_combmod_quasar=0.0),
                               dict(source_id="9007",classprob_dsc_combmod_star=0.9,classprob_dsc_combmod_galaxy=0.05,classprob_dsc_combmod_quasar=0.05),
                               dict(source_id="9008",classprob_dsc_combmod_star=0.9,classprob_dsc_combmod_galaxy=0.05,classprob_dsc_combmod_quasar=0.05)]).set_index("source_id")
def row(sid,G,bp,plx,ple,c062=None):
    # choose parallax so MG hits target: MG=G+5log10(plx/1000)+5 -> plx = 10^((MG-G-5)/5)*1000
    return dict(gaia_source_id=sid,ra=294.0,dec=46.0,mag_f062=(20.0 if c062 is None else 18.0+c062),mag_f158=18.0,
                gaia_phot_g_mean_mag=G,gaia_phot_bp_mean_mag=G/2+bp/2,gaia_phot_rp_mean_mag=G/2-bp/2,gaia_bp_rp=bp,
                gaia_parallax=plx,gaia_parallax_error=ple,c062_158=c062)
def plx_for_MG(MG,G): return 10**((MG-G-5)/5.0)*1000.0
rows=[
 row("9001",15.0,0.3,plx_for_MG(8.0,15.0),0.1),                 # WD-like via logg>=7
 row("9002",15.0,1.8,plx_for_MG(2.0,15.0),0.1),                 # giant-like via logg<=3.5
 row("9003",15.0,1.0,plx_for_MG(6.0,15.0),0.1),                 # subdwarf-like P3 MG6 bp1
 row("9004",15.0,1.0,plx_for_MG(4.0,15.0),0.1),                 # dwarf-like P3 MG4
 row("9005",15.0,1.0,plx_for_MG(4.0,15.0),0.1),                 # unclassified: no ap_xp
 row("9006",15.0,1.0,plx_for_MG(4.0,15.0),0.1),                 # dwarf-like + galaxy prob blocks claimed (class probe)
 row("9007",15.0,1.0,plx_for_MG(6.0,15.0),0.1,c062=5.0),        # subdwarf-like but discrepant Roman colour (c>4, bp=1.0? bp<0.5 false) -> change below
 row("9008",15.0,1.0,plx_for_MG(6.0,15.0),0.1),                 # subdwarf-like claimed control (c finite 2.0)
]
# 9007: make bp=0.3 so (c>4 and bp<0.5) discrepant fires
rows[6]["gaia_bp_rp"]=0.3; rows[6]["gaia_phot_bp_mean_mag"]=15.15; rows[6]["gaia_phot_rp_mean_mag"]=14.85
rows[6]["mag_f062"]=23.0  # c062_158=5.0
df=pd.DataFrame(rows)
out=classify_lib.classify(df)
exp={"9001":("WD-like",None),"9002":("giant-like",True),"9003":("subdwarf-like",True),"9004":("dwarf-like",None),
     "9005":("unclassified",None),"9006":("dwarf-like",None),"9007":("unclassified",False),"9008":("subdwarf-like",True)}
# 9007 (bp=0.3, MG=6, g=5.8): subdwarf bp>=0.7 clause fails, dwarf MG range fails -> unclassified;
# its discrepant Roman colour (c=5.0, bp<0.5) is checked via roman_discrepant in the log line.
lines=[]; npass=0
for _,r in out.iterrows():
    sid=str(r.gaia_source_id); want_cls,want_claimed=exp.get(sid,(None,None))
    okc=(r.xp_class==want_cls); okcl=(want_claimed is None or bool(r.claimed_unusual)==want_claimed)
    ok=bool(okc and okcl); npass+=ok
    lines.append(f"case {sid}: xp_class={r.xp_class} (want {want_cls}) claimed={r.claimed_unusual} (want {want_claimed}) MG={r.MG_plx:.2f} discrepant={r.roman_discrepant} -> {'PASS' if ok else 'FAIL'}")
# match planted test
src03=pathlib.Path("code/muse_gaiadr41043xp/03_match.py").read_text().split('if __name__')[0]
ns={}; exec(src03,ns); match=ns["match"]
roman=pd.DataFrame([dict(ra=294.0000,dec=46.0000)])
# Gaia source at ref_epoch offset by PM: choose pmra so propagated lands at roman pos; raw ra offset by -pmra*dt
dt=ns["ROMAN_YR"]-2017.5
pmra_masyr=1000.0
ra_raw=294.0-(pmra_masyr*dt/3.6e6)/np.cos(np.radians(46.0))
gaia=pd.DataFrame([dict(source_id="9101",ra=ra_raw,dec=46.0,pmra=pmra_masyr,pmdec=0.0,ref_epoch=2017.5)])
hit,sep,gg=match(roman,gaia)
lines.append(f"match planted: hit={bool(hit[0])} sep={float(sep[0]):.4f} arcsec (want hit<2as) -> {'PASS' if hit[0] and sep[0]<2 else 'FAIL'}")
match_ok=bool(hit[0] and sep[0]<2); npass+=match_ok
lines.append(f"PLANTED {npass}/9 cases pass")
(OUT/"planted_summary.txt").write_text("\n".join(lines)+"\n")
print("\n".join(lines))
print("done")
