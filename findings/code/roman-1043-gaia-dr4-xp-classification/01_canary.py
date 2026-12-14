import os, sys
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import pathlib
sys.path.insert(0,"code/muse_gaiadr41043xp")
from gate import gate
gate("01_canary")
from taplib import tapdf
OUT=pathlib.Path("work/muse_gaiadr41043xp"); OUT.mkdir(parents=True,exist_ok=True)
SID="3836258810193119360"
ok=True
gs=tapdf(f"SELECT source_id,ra,dec,phot_g_mean_mag,ref_epoch FROM gaiadr4.gaia_source WHERE source_id={SID}",dtype={"source_id":str})
print("canary gaia_source rows",0 if gs is None else len(gs),flush=True); ok&= gs is not None and len(gs)==1
ap=tapdf(f"SELECT source_id,teff_gspphot,logg_gspphot FROM gaiadr4.ap_xp WHERE source_id={SID}",dtype={"source_id":str})
print("canary ap_xp rows",0 if ap is None else len(ap), (ap.iloc[0].to_dict() if ap is not None and len(ap) else {}),flush=True); ok&= ap is not None and len(ap)==1
cl=tapdf(f"SELECT source_id,classprob_dsc_combmod_star FROM gaiadr4.ap_class WHERE source_id={SID}",dtype={"source_id":str})
print("canary ap_class rows",0 if cl is None else len(cl),flush=True); ok&= cl is not None and len(cl)==1
cone=tapdf("SELECT TOP 20 source_id,ra,dec,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',294.37,46.32,0.1))",dtype={"source_id":str})
print("canary 1043 cone rows",0 if cone is None else len(cone),flush=True); ok&= cone is not None and len(cone)==20
print("CANARY_PASS" if ok else "CANARY_FAIL")
(OUT/"canary_verdict.txt").write_text("PASS\n" if ok else "FAIL\n")
raise SystemExit(0 if ok else 2)
