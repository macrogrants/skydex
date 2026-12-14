import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"
import pathlib, sys
sys.path.insert(0, "code/muse_gaiadr41007apclass")
from taplib import tapdf
OUT = pathlib.Path("work/muse_gaiadr41007apclass"); OUT.mkdir(parents=True, exist_ok=True)
SID = "3836258810193119360"
ok = True
cl = tapdf(f"SELECT source_id,classprob_dsc_combmod_star,classprob_dsc_combmod_galaxy,classprob_dsc_combmod_quasar,classlabel_dsc_joint FROM gaiadr4.ap_class WHERE source_id={SID}", dtype={"source_id": str})
print("canary ap_class rows", 0 if cl is None else len(cl), (cl.iloc[0].to_dict() if cl is not None and len(cl) else {}), flush=True)
ok &= cl is not None and len(cl) == 1
cone = tapdf("SELECT TOP 20 source_id,ra,dec,phot_g_mean_mag FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',294.32,46.39,0.1))", dtype={"source_id": str})
print("canary 1007 cone rows", 0 if cone is None else len(cone), flush=True)
ok &= cone is not None and len(cone) == 20
print("CANARY_PASS" if ok else "CANARY_FAIL", flush=True)
(OUT / "canary_verdict.txt").write_text("PASS\n" if ok else "FAIL\n")
raise SystemExit(0 if ok else 2)
