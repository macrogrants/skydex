import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagn/results"
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra,float)); d=np.deg2rad(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
def chord(theta_as): return 2*np.sin(np.deg2rad(theta_as/3600.0)/2)
def pairs_in(ra,dec,rmin,rmax):
    U=unit(ra,dec); tr=cKDTree(U); pr=tr.query_pairs(chord(rmax),output_type="ndarray")
    if len(pr)==0: return np.empty((0,2),int)
    dots=np.einsum("ij,ij->i",U[pr[:,0]],U[pr[:,1]]); th=np.rad2deg(np.arccos(np.clip(dots,-1,1)))*3600
    m=th>=rmin; return pr[m]
def pair_thetas(ra,dec,rmin,rmax):
    pr=pairs_in(ra,dec,rmin,rmax)
    if len(pr)==0: return pr,np.array([])
    U=unit(ra,dec); dots=np.einsum("ij,ij->i",U[pr[:,0]],U[pr[:,1]])
    return pr,np.rad2deg(np.arccos(np.clip(dots,-1,1)))*3600
def dedup(P):
    """collapse <0.5as groups; representative brightest m_f158 tie smallest ra. Returns deduped df + mapping counts."""
    U=unit(P.ra.values,P.dec.values); tr=cKDTree(U); pr=tr.query_pairs(chord(0.5),output_type="ndarray")
    parent=list(range(len(P)))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for a,b in pr:
        ra_,rb_=find(int(a)),find(int(b))
        if ra_!=rb_: parent[max(ra_,rb_)]=min(ra_,rb_)
    groups={}
    for i in range(len(P)): groups.setdefault(find(i),[]).append(i)
    keep=[]
    for root,mem in groups.items():
        mem=np.array(mem); order=np.lexsort((P.ra.values[mem],P.m_f158.values[mem])); keep.append(int(mem[order[0]]))
    keep=np.sort(keep); return P.iloc[keep].copy().reset_index(drop=True), len(groups)

BOX={"1062P":[(-0.40,1.05),(-0.35,0.50),(-0.35,0.45)],"1084A":[(-0.50,0.60),(-0.35,0.50),(-0.35,0.45)],"1084B":[(-0.10,0.40),(-0.15,0.35),(-0.35,0.45)]}
results={}
# ---------- real pairs, deduped, per family ----------
families=[("1062","1062P",True),("1084","1084A",True),("1084","1084B",False)]
pair_rows=[]; member_store={}
for prog,tier,primary in families:
    B=pd.read_parquet(f"{OUT}/box_{prog}_{tier}.parquet")
    for scope,mt in [("AB",["A","B"]),("C",["C"])]:
        P=B[B.magtier.isin(mt)].copy().reset_index(drop=True)
        D,ng=dedup(P)
        key=f"{prog}_{tier}_{scope}"
        pr,th=pair_thetas(D.ra.values,D.dec.values,1.0,10.0)
        # diagnostic bins on deduped
        pr20,th20=pair_thetas(D.ra.values,D.dec.values,0.5,20.0)
        bins={}
        for lo,hi in [(0.5,1),(1,3),(3,5),(5,10),(10,20)]:
            bins[f"{lo}-{hi}"]=int(((th20>=lo)&(th20<hi if hi<20 else th20<=hi)).sum()) if len(th20) else 0
        results[key]=dict(prog=prog,tier=tier,scope=scope,raw_n=int(len(P)),dedup_n=int(len(D)),dedup_groups=int(ng),pairs_1_10=int(len(pr)),bins=bins)
        print(key,results[key],flush=True)
        if primary and scope=="AB":
            member_store[(prog,tier)]=D
            for (i,j),t in zip(pr,th):
                r=dict(prog=prog,tier=tier,theta=float(t),i=int(i),j=int(j))
                for sfx,idx in [("a",int(i)),("b",int(j))]:
                    for c in ["ra","dec","cell","x","y","m_f158","magtier","ndet_f158"]:
                        r[f"{c}_{sfx}"]=D[c].iloc[idx]
                    for cj in ["c1","c2","c3"]: r[f"{cj}_{sfx}"]=float(D[cj].iloc[idx])
                pair_rows.append(r)
pairs=pd.DataFrame(pair_rows); pairs.to_csv(f"{OUT}/pairs_primary_rawlist.csv",index=False)
print("primary pairs total",len(pairs),flush=True)
# systems (primary only)
Dall=pd.concat([v.assign(prog=k[0],tier=k[1]) for k,v in member_store.items()],ignore_index=True) if member_store else None
# build systems per family separately (edges only within family)
sys_rows=[]
for (prog,tier),D in member_store.items():
    pr,th=pair_thetas(D.ra.values,D.dec.values,1.0,10.0)
    parent=list(range(len(D)))
    def find(x,parent=parent):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for a,b in pr:
        ra_,rb_=find(int(a)),find(int(b))
        if ra_!=rb_: parent[ra_]=rb_
    comp={}
    for i in range(len(D)):
        if any((pr[:,0]==i)|(pr[:,1]==i)) if len(pr) else False: comp.setdefault(find(i),[]).append(i)
    for root,mem in comp.items():
        mem=sorted(mem); sub=[(D.ra.iloc[k],D.dec.iloc[k]) for k in mem]
        edges=[float(t) for (a,b),t in zip(pr,th) if a in mem and b in mem]
        sys_rows.append(dict(prog=prog,tier=tier,members=";".join(map(str,mem)),n_members=len(mem),min_theta=min(edges) if edges else np.nan,
                             mean_m158=float(np.mean([D.m_f158.iloc[k] for k in mem])),both_ge20=bool(all(D.m_f158.iloc[k]>=20.0 for k in mem)),
                             cells=";".join(sorted(set(D.cell.iloc[k] for k in mem))),same_cell=bool(len(set(D.cell.iloc[k] for k in mem))==1)))
SYS=pd.DataFrame(sys_rows)
if len(SYS):
    SYS["rank_key_both"]=~SYS.both_ge20
    SYS=SYS.sort_values(["rank_key_both","mean_m158","min_theta"]).reset_index(drop=True)
    SYS["pixel_rank"]=SYS.index+1; SYS["in_pixel_sample"]=SYS.pixel_rank<=40
    SYS["system_id"]=[f"DA{i+1:04d}" for i in range(len(SYS))]
SYS.to_csv(f"{OUT}/systems_primary.csv",index=False)
print("systems",len(SYS),"pixel_sample_systems",int(SYS.in_pixel_sample.sum()) if len(SYS) else 0,flush=True)
if len(SYS): print(SYS.head(45).to_string(),flush=True)
# pixel sample member table (closest pair per system in sample)
pix=[]
if len(SYS):
    for _,s in SYS[SYS.in_pixel_sample].iterrows():
        D=member_store[(s.prog,s.tier)]; mem=[int(x) for x in str(s.members).split(";")]
        pr,th=pair_thetas(D.ra.values,D.dec.values,1.0,10.0)
        cand=[(float(t),int(a),int(b)) for (a,b),t in zip(pr,th) if a in mem and b in mem]
        cand.sort(); t,a,b=cand[0]
        for role,idx in [("a",a),("b",b)]:
            r=dict(system_id=s.system_id,pixel_rank=int(s.pixel_rank),prog=s.prog,tier=s.tier,role=role,member_idx=idx,theta_pair=t,
                   ra=float(D.ra.iloc[idx]),dec=float(D.dec.iloc[idx]),cell=D.cell.iloc[idx],x=float(D.x.iloc[idx]),y=float(D.y.iloc[idx]),
                   m_f158=float(D.m_f158.iloc[idx]),magtier=D.magtier.iloc[idx],ndet_f158=float(D.ndet_f158.iloc[idx]),
                   same_cell=bool(s.same_cell),n_members=int(s.n_members))
            pix.append(r)
pd.DataFrame(pix).to_csv(f"{OUT}/pixel_sample_members.csv",index=False)
print("pixel members",len(pix),flush=True)

# ---------- controls on primary AB deduped ----------
ctrl={}
for (prog,tier),D in member_store.items():
    key=f"{prog}_{tier}"
    ra=D.ra.values.copy(); dec=D.dec.values.copy(); mt=D.magtier.values
    realn=len(pair_thetas(ra,dec,1,10)[0])
    # C1 positions permuted within magtier, 200
    rng=np.random.default_rng(20261213); c1=[]
    for it in range(200):
        pra,pdc=ra.copy(),dec.copy()
        for m in ["A","B"]:
            ix=np.where(mt==m)[0]; p=rng.permutation(ix); pra[ix]=ra[p]; pdc[ix]=dec[p]
        c1.append(len(pair_thetas(pra,pdc,1,10)[0]))
    c1=np.array(c1)
    # C2 per-source 300as displacement, 20
    rng2=np.random.default_rng(20261214); c2=[]
    for it in range(20):
        phi=rng2.uniform(0,2*np.pi,len(D)); dra=300*np.cos(phi)/3600/np.cos(np.deg2rad(dec)); ddec=300*np.sin(phi)/3600
        c2.append(len(pair_thetas(ra+dra,dec+ddec,1,10)[0]))
    c2=np.array(c2)
    # C3 colour scramble among clean AB, 20: box membership from scrambled colours, pairs at real clean positions
    C=pd.read_parquet(f"{OUT}/clean_{prog}_{tier}.parquet"); C=C[C.magtier.isin(["A","B"])].reset_index(drop=True)
    box=BOX[tier]; rng3=np.random.default_rng(20261215); c3=[]
    cols=[C[f"c{j+1}"].values for j in range(3)]
    for it in range(20):
        ok=np.ones(len(C),bool)
        for j,(lo,hi) in enumerate(box):
            vv=np.empty(len(C))
            for m in ["A","B"]:
                ix=np.where(C.magtier.values==m)[0]; vv[ix]=cols[j][rng3.permutation(ix)]
            ok&=(vv>=lo)&(vv<=hi)
        c3.append(len(pair_thetas(C.ra.values[ok],C.dec.values[ok],1,10)[0]))
    c3=np.array(c3)
    # C4 shifted box +0.7 primary colour among clean (no dedup, note: dedup expected minor; apply dedup to shifted set for comparability)
    ok=np.ones(len(C),bool)
    for j,(lo,hi) in enumerate(box):
        s=0.7 if j==0 else 0.0; ok&=(cols[j]>=lo+s)&(cols[j]<=hi+s)
    S=C[ok].reset_index(drop=True); Sd,_=dedup(S); c4=len(pair_thetas(Sd.ra.values,Sd.dec.values,1,10)[0])
    ctrl[key]=dict(real=int(realn),C1_mean=float(c1.mean()),C1_sd=float(c1.std(ddof=1)),C1_min=int(c1.min()),C1_max=int(c1.max()),C1_counts=";".join(map(str,c1)),
                   C2_mean=float(c2.mean()),C2_max=int(c2.max()),C2_counts=";".join(map(str,c2)),C3_mean=float(c3.mean()),C3_sd=float(c3.std(ddof=1)) if len(c3)>1 else 0,C3_counts=";".join(map(str,c3)),
                   C4_shiftbox_pairs=int(c4),shiftbox_members_dedup=int(len(Sd)))
    print(key,ctrl[key],flush=True)
# C5 analytic
meta=json.load(open(f"{OUT}/footprint_meta.json"))
for (prog,tier),D in member_store.items():
    area_as2=meta[prog]["footprint_deg2_approx"]*3600**2; N=len(D)
    exp=N*(N-1)/2*np.pi*(10**2-1**2)/area_as2
    ctrl[f"{prog}_{tier}"]["C5_analytic"]=float(exp); ctrl[f"{prog}_{tier}"]["footprint_deg2_approx"]=meta[prog]["footprint_deg2_approx"]; ctrl[f"{prog}_{tier}"]["N_dedup"]=int(N)
pd.DataFrame([dict(family=k,**{kk:vv for kk,vv in v.items() if kk!="C1_counts" and kk!="C2_counts" and kk!="C3_counts"}) for k,v in ctrl.items()]).to_csv(f"{OUT}/controls_summary.csv",index=False)
json.dump(dict(real=results,controls={k:{kk:vv for kk,vv in v.items()} for k,v in ctrl.items()}),open(f"{OUT}/pairs_summary.json","w"),indent=1,default=str)
tot_real=sum(v["real"] for v in ctrl.values()); tot_c1m=sum(v["C1_mean"] for v in ctrl.values())
print("TOTAL primary real",tot_real,"C1mean",tot_c1m,flush=True)
# ---------- planted catalogue test ----------
plant=[]
for (prog,tier),D in member_store.items():
    pr,_=pair_thetas(D.ra.values,D.dec.values,1,20)
    inpair=set(pr.ravel().tolist()) if len(pr) else set()
    iso=[i for i in range(len(D)) if i not in inpair][:30]
    for sep in [1.0,2.0,5.0,9.0]:
        for k,i in enumerate(iso[:10]):
            for pa in [0.0,1.57]:
                dra=sep*np.cos(pa)/3600/np.cos(np.deg2rad(D.dec.iloc[i])); ddec=sep*np.sin(pa)/3600
                ra2=np.append(D.ra.values,D.ra.iloc[i]+dra); dec2=np.append(D.dec.values,D.dec.iloc[i]+ddec)
                pr2,th2=pair_thetas(ra2,dec2,1,10)
                rec=any((set(e)=={i,len(D)}) for e in pr2) if len(pr2) else False
                plant.append(dict(prog=prog,tier=tier,sep=sep,base_idx=int(i),pa=pa,recovered=bool(rec)))
PL=pd.DataFrame(plant); PL.to_csv(f"{OUT}/planted_test.csv",index=False)
print(PL.groupby(["prog","sep"]).recovered.agg(["sum","count"]),flush=True)
print("DONE02")
