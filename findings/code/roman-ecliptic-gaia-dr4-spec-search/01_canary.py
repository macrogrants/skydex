import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# TAP_SCHEMA inventory + must-return canaries C1-C6 (frozen RULES).
# If canary fails on both endpoints after bounded retries: exit 2, NOT CHECKED.
import sys, pathlib, json
sys.path.insert(0,"code/muse_gaiadr4eclipticspec")
from taplib import tapdf, MODE
W=pathlib.Path("work/muse_gaiadr4eclipticspec"); (W/"raw").mkdir(parents=True,exist_ok=True)
res={}
tables=["gaia_source","galaxy_candidates","qso_candidates","gum_galaxy","gum_qso","grav_lens_redshift","ap_class"]
inv=tapdf("SELECT table_name,schema_name FROM TAP_SCHEMA.tables WHERE schema_name='gaiadr4'")
# Amendment A1 (2026-12-14, mechanics only, after probe): AIP TAP_SCHEMA lists
# fully-qualified table_name values (gaiadr4.galaxy_candidates); strip prefix.
have=set(str(x).split(".")[-1] for x in inv.table_name) if inv is not None else set()
res["inventory_present"]={t:(t in have) for t in tables}
res["endpoint"]=MODE[0]
print("inventory",res["inventory_present"],"endpoint",MODE[0],flush=True)
for t in tables:
    if t in have:
        c=tapdf(f"SELECT column_name,datatype FROM TAP_SCHEMA.columns WHERE table_name='gaiadr4.{t}'",dtype={"column_name":str})
        if c is not None: c.to_csv(W/f"raw/cols_{t}.csv",index=False)
        res[f"cols_{t}"]=0 if c is None else len(c)
def cone_join(table,ra,dec,rdeg,extra):
    q=(f"SELECT TOP 20 gs.source_id,gs.ra,gs.dec,{extra} FROM gaiadr4.gaia_source gs "
       f"JOIN gaiadr4.{table} gc ON gc.source_id=gs.source_id "
       f"WHERE 1=CONTAINS(POINT('ICRS',gs.ra,gs.dec),CIRCLE('ICRS',{ra},{dec},{rdeg}))")
    return tapdf(q,dtype={"source_id":str})
c1=tapdf("SELECT TOP 20 source_id,ra,dec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',187.277,2.052,0.1))",dtype={"source_id":str})
res["C1"]=0 if c1 is None else len(c1); print("C1 gaia_source 3C273 cone",res["C1"],flush=True)
c2=cone_join("qso_candidates",187.277,2.052,0.1,"gc.redshift_qsoc AS zq,gc.classprob_dsc_combmod_quasar AS pq")
res["C2"]=0 if c2 is None else len(c2); res["C2_zfinite"]=bool(c2 is not None and len(c2) and c2.zq.notna().any())
print("C2 qso 3C273",res["C2"],res["C2_zfinite"],flush=True)
c3=cone_join("galaxy_candidates",10.684,41.269,1.0,"gc.redshift_ugc AS zg,gc.classprob_dsc_combmod_galaxy AS pg")
res["C3"]=0 if c3 is None else len(c3); print("C3 galaxy M31",res["C3"],flush=True)
res["C4"]=False
if c1 is not None and len(c1):
    sid=str(c1.source_id.iloc[0])
    rt=tapdf(f"SELECT source_id FROM gaiadr4.gaia_source WHERE source_id={sid}",dtype={"source_id":str})
    res["C4"]=bool(rt is not None and len(rt)==1 and str(rt.source_id.iloc[0])==sid)
print("C4 round-trip",res["C4"],flush=True)
c5=tapdf("SELECT TOP 20 source_id,ra,dec FROM gaiadr4.gaia_source WHERE 1=CONTAINS(POINT('ICRS',ra,dec),CIRCLE('ICRS',229.45,-3.65,0.1))",dtype={"source_id":str})
res["C5"]=0 if c5 is None else len(c5); print("C5 ecliptic p00 cone",res["C5"],flush=True)
c6=tapdf("SELECT source_id,redshift_qsoc,redshift_qsoc_prob,classprob_dsc_combmod_quasar FROM gaiadr4.qso_candidates WHERE source_id=1652371603508534656",dtype={"source_id":str})
res["C6"]=0 if c6 is None else len(c6)
if c6 is not None and len(c6): res["C6_row"]=c6.iloc[0].to_dict()
print("C6 known qso control",res["C6"],res.get("C6_row"),flush=True)
res["endpoint_final"]=MODE[0]
ok = res["C1"]>=1 and res["C2"]>=1 and res["C2_zfinite"] and res["C3"]>=1 and res["C4"] and res["C5"]==20
res["canary_pass"]=bool(ok)
# per-table ready flags (spectro tables need their own control)
res["table_ready"]={"gaia_source":res["C1"]>=1 and res["C4"],
  "qso_candidates":res["C2"]>=1 and res["C2_zfinite"],
  "galaxy_candidates":res["C3"]>=1,
  "gum_galaxy":("gum_galaxy" in have),"gum_qso":("gum_qso" in have),
  "grav_lens_redshift":("grav_lens_redshift" in have),"ap_class":("ap_class" in have)}
(W/"canary.json").write_text(json.dumps(res,indent=1,default=str))
print("CANARY_PASS" if ok else "CANARY_FAIL", res["table_ready"],flush=True)
raise SystemExit(0 if ok else 2)
