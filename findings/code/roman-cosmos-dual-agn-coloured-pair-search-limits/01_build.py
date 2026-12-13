import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
# Provenance: adapted from code/muse_dualagn/01_build.py + code/muse_qsolocus/02_select.py 1049 block (read-only reuse).
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagncosm/results"
os.makedirs(OUT,exist_ok=True)
def mag(f): return 31.4-2.5*np.log10(np.where(np.asarray(f)>0,np.asarray(f),np.nan))
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra)); d=np.deg2rad(np.asarray(dec))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
u=unit([10.0,10.0],[2.0,2.0+10/3600.0]); th=np.rad2deg(np.arccos(np.clip(u[0]@u[1],-1,1)))*3600
print(f"UNITTEST theta hand 10as dec pair -> {th:.4f} arcsec",flush=True); assert abs(th-10)<0.01
u=unit([10.0,10.0+20/3600.0],[60.0,60.0]); th2=np.rad2deg(np.arccos(np.clip(u[0]@u[1],-1,1)))*3600
print(f"UNITTEST theta hand RA pair dec60 -> {th2:.4f} arcsec",flush=True); assert abs(th2-10)<0.05

F=pd.read_csv(f"{BASE}/work/muse_qsolocus/results/funnel.csv",dtype={"prog":str})
def tier_of(m):
    t=np.full(len(m),"X",dtype=object); t[(m>=19)&(m<23)]="A"; t[(m>=23)&(m<25)]="B"; t[(m>=25)&(m<=26.5)]="C"; return t

S=pd.read_parquet(f"{BASE}/work/muse_redcompact/sample_1049.parquet")
print("1049 parent rows",len(S),flush=True)
EE={"f062":0.80,"f158":0.62}
S["m_f062"]=mag(S.f_f062.values/EE["f062"]); S["m_f158"]=mag(S.f_f158.values/EE["f158"])
S["sn_f062"]=S.f_f062.values/np.where(S.e_f062.values>0,S.e_f062.values,np.nan)
S["sn_f158"]=S.f_f158.values/np.where(S.e_f158.values>0,S.e_f158.values,np.nan)
S["magtier"]=tier_of(S.m_f158.values)
S["c1"]=S.m_f062.values-S.m_f158.values
# frozen qsolocus 1049 clean: finite colour, SN158>=8, SN062>=3, ext_f158<0.5; primary adds ndet_f158>=2
ok=np.isfinite(S.c1.values)&(S.sn_f158.values>=8)&(S.sn_f062.values>=3)
point=ok&(S.ext_f158.values<0.5)
ndet2=S.ndet_f158.values>=2
boxlo,boxhi=-0.40,1.05
inbox=(S.c1.values>=boxlo)&(S.c1.values<=boxhi)
cells=sorted(S.cell.astype(str).unique().tolist())
meta=dict(prog="1049",master_rows=int(len(S)),distinct_cells=int(len(cells)),footprint_deg2_approx=float(len(cells)*0.0733**2),ra_range=[float(S.ra.min()),float(S.ra.max())],dec_range=[float(S.dec.min()),float(S.dec.max())])
print(meta,flush=True)
checks=[]
for mt in ["A","B","C"]:
    inmt=S.magtier.values==mt; base=point&ndet2&inmt
    crow=F[(F.prog=="1049")&(F.tier=="1049S")&(F.magtier==mt)]
    exp_cleanp=int(crow.clean_point.iloc[0]); exp_clean=int(crow.clean_ndet2.iloc[0]); exp_real=int(crow.real.iloc[0])
    sh={s:int((base&(S.c1.values>=boxlo+s)&(S.c1.values<=boxhi+s)).sum()) for s in [0.7,-0.7,1.4]}
    exp_sh={0.7:int(crow["shift+0.7"].iloc[0]),-0.7:int(crow["shift-0.7"].iloc[0]),1.4:int(crow["shift+1.4"].iloc[0])}
    got=dict(clean_point=int((point&inmt).sum()),clean_ndet2=int(base.sum()),real=int((base&inbox).sum()))
    match=bool(got["clean_point"]==exp_cleanp and got["clean_ndet2"]==exp_clean and got["real"]==exp_real and sh==exp_sh)
    checks.append(dict(prog="1049",tier="1049S",magtier=mt,exp_clean_point=exp_cleanp,got_clean_point=got["clean_point"],exp_clean_ndet2=exp_clean,got_clean_ndet2=got["clean_ndet2"],exp_real=exp_real,got_real=got["real"],shift_p07=sh[0.7],shift_m07=sh[-0.7],shift_p14=sh[1.4],exp_shift_p07=exp_sh[0.7],exp_shift_m07=exp_sh[-0.7],exp_shift_p14=exp_sh[1.4],match=match))
    print(mt,got,"exp",exp_cleanp,exp_clean,exp_real,"shifts",sh,"exp_shifts",exp_sh,flush=True)
keep=["ra","dec","cell","x","y","magtier","m_f062","m_f158","c1","sn_f062","sn_f158","ext_f158","ext_f062","r50_f158","fwhm_f158","ndet_f158","ndet_f062","ndates_f158","ndates_f062","nn_arcsec","brightdist_arcsec"]
for label,sel in [("clean",point&ndet2&np.isin(S.magtier.values,["A","B","C"])),("box",point&ndet2&inbox&np.isin(S.magtier.values,["A","B","C"]))]:
    P=S.loc[sel,keep].copy(); P["tier"]="1049S"; P["prog"]="1049"
    P.to_parquet(f"{OUT}/{label}_1049_1049S.parquet",index=False)
    print(label,len(P),P.magtier.value_counts().to_dict(),flush=True)
json.dump(meta,open(f"{OUT}/footprint_meta.json","w"),indent=1)
C=pd.DataFrame(checks); C.to_csv(f"{OUT}/funnel_check.csv",index=False); print(C.to_string(),flush=True)
print("ALL_MATCH",bool(C["match"].all()),flush=True)
assert bool(C["match"].all()), "qsolocus 1049 funnel reproduction FAILED - stop"
print("DONE01")
