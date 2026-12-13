import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd, json
from scipy.spatial import cKDTree
# Provenance: adapted from code/muse_dualagn/02_pairs.py + 02b_controls.py (read-only reuse), single tier 1049S.
BASE="the project root"; OUT=f"{BASE}/work/muse_dualagncosm/results"
def unit(ra,dec):
    r=np.deg2rad(np.asarray(ra,float)); d=np.deg2rad(np.asarray(dec,float))
    return np.column_stack([np.cos(d)*np.cos(r),np.cos(d)*np.sin(r),np.sin(d)])
def chord(t): return 2*np.sin(np.deg2rad(t/3600.0)/2)
def pair_thetas(ra,dec,rmin,rmax):
    if len(ra)<2: return np.empty((0,2),int),np.array([])
    U=unit(ra,dec); pr=cKDTree(U).query_pairs(chord(rmax),output_type="ndarray")
    if len(pr)==0: return pr,np.array([])
    dots=np.einsum("ij,ij->i",U[pr[:,0]],U[pr[:,1]]); th=np.rad2deg(np.arccos(np.clip(dots,-1,1)))*3600
    m=th>=rmin; return pr[m],th[m]
def count_pairs(ra,dec,rmin=1.0,rmax=10.0): return int(len(pair_thetas(ra,dec,rmin,rmax)[0]))
def dedup(P):
    U=unit(P.ra.values,P.dec.values); pr=cKDTree(U).query_pairs(chord(0.5),output_type="ndarray")
    parent=list(range(len(P)))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for a,b in pr:
        x,y=find(int(a)),find(int(b))
        if x!=y: parent[max(x,y)]=min(x,y)
    groups={}
    for i in range(len(P)): groups.setdefault(find(i),[]).append(i)
    keep=[]
    for mem in groups.values():
        mem=np.array(mem); order=np.lexsort((P.ra.values[mem],P.m_f158.values[mem])); keep.append(int(mem[order[0]]))
    keep=np.sort(keep); return P.iloc[keep].copy().reset_index(drop=True),len(groups)
def dedup_idx(ra,dec,mag):
    U=unit(ra,dec); pr=cKDTree(U).query_pairs(chord(0.5),output_type="ndarray")
    parent=list(range(len(ra)))
    def find(x):
        while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
        return x
    for a,b in pr:
        x,y=find(int(a)),find(int(b))
        if x!=y: parent[max(x,y)]=min(x,y)
    groups={}
    for i in range(len(ra)): groups.setdefault(find(i),[]).append(i)
    keep=[mem[int(np.lexsort((ra[mem],mag[mem]))[0])] for mem in groups.values()]
    return np.array(sorted(keep))

B=pd.read_parquet(f"{OUT}/box_1049_1049S.parquet")
C=pd.read_parquet(f"{OUT}/clean_1049_1049S.parquet")
results={}; pair_rows=[]; member_store={}
for scope,mt in [("AB",["A","B"]),("C",["C"]),("A",["A"]),("B",["B"])]:
    P=B[B.magtier.isin(mt)].copy().reset_index(drop=True)
    D,ng=dedup(P)
    pr,th=pair_thetas(D.ra.values,D.dec.values,1.0,10.0)
    pr20,th20=pair_thetas(D.ra.values,D.dec.values,0.5,20.0)
    bins={}
    for lo,hi in [(0.5,1),(1,3),(3,5),(5,10),(10,20)]:
        bins[f"{lo}-{hi}"]=int(((th20>=lo)&(th20<hi if hi<20 else th20<=hi)).sum()) if len(th20) else 0
    vc=P.cell.value_counts()
    results[scope]=dict(scope=scope,raw_n=int(len(P)),per_tier_raw={m:int((P.magtier.values==m).sum()) for m in mt},dedup_n=int(len(D)),dedup_groups=int(ng),pairs_1_10=int(len(pr)),bins=bins,top_cell=str(vc.index[0]) if len(vc) else "",top_cell_n=int(vc.iloc[0]) if len(vc) else 0)
    print(scope,results[scope],flush=True)
    if scope=="AB":
        member_store=D
        for (i,j),t in zip(pr,th):
            r=dict(prog="1049",tier="1049S",theta=float(t),i=int(i),j=int(j))
            for sfx,idx in [("a",int(i)),("b",int(j))]:
                for c in ["ra","dec","cell","x","y","m_f158","m_f062","magtier","ndet_f158","ndates_f158","ndates_f062"]:
                    r[f"{c}_{sfx}"]=D[c].iloc[idx]
                r["c1_"+sfx]=float(D.c1.iloc[idx])
            pair_rows.append(r)
pairs=pd.DataFrame(pair_rows); pairs.to_csv(f"{OUT}/pairs_primary_rawlist.csv",index=False)
print("primary pairs total",len(pairs),flush=True)
D=member_store
pr,th=pair_thetas(D.ra.values,D.dec.values,1.0,10.0)
parent=list(range(len(D)))
def find(x,parent=parent):
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
for a,b in pr:
    x,y=find(int(a)),find(int(b))
    if x!=y: parent[x]=y
involved=set(pr.ravel().tolist()) if len(pr) else set()
comp={}
for i in sorted(involved): comp.setdefault(find(i),[]).append(i)
sys_rows=[]
for mem in comp.values():
    mem=sorted(mem); edges=[float(t) for (a,b),t in zip(pr,th) if a in mem and b in mem]
    sys_rows.append(dict(prog="1049",tier="1049S",members=";".join(map(str,mem)),n_members=len(mem),min_theta=min(edges) if edges else np.nan,
        mean_m158=float(np.mean([D.m_f158.iloc[k] for k in mem])),both_ge20=bool(all(D.m_f158.iloc[k]>=20.0 for k in mem)),
        cells=";".join(sorted(set(D.cell.iloc[k] for k in mem))),same_cell=bool(len(set(D.cell.iloc[k] for k in mem))==1)))
SYS=pd.DataFrame(sys_rows)
if len(SYS):
    SYS["rank_key_both"]=~SYS.both_ge20
    SYS=SYS.sort_values(["rank_key_both","mean_m158","min_theta"]).reset_index(drop=True)
    SYS["pixel_rank"]=SYS.index+1; SYS["in_pixel_sample"]=SYS.pixel_rank<=40
    SYS["system_id"]=[f"DC{i+1:04d}" for i in range(len(SYS))]
SYS.to_csv(f"{OUT}/systems_primary.csv",index=False)
print("systems",len(SYS),"pixel_sample",int(SYS.in_pixel_sample.sum()) if len(SYS) else 0,flush=True)
if len(SYS): print(SYS.head(45).to_string(),flush=True)
pix=[]
if len(SYS):
    for _,s in SYS[SYS.in_pixel_sample].iterrows():
        mem=[int(x) for x in str(s.members).split(";")]
        cand=[(float(t),int(a),int(b)) for (a,b),t in zip(pr,th) if a in mem and b in mem]; cand.sort(); t,a,b=cand[0]
        for role,idx in [("a",a),("b",b)]:
            pix.append(dict(system_id=s.system_id,pixel_rank=int(s.pixel_rank),prog="1049",tier="1049S",role=role,member_idx=idx,theta_pair=t,
                ra=float(D.ra.iloc[idx]),dec=float(D.dec.iloc[idx]),cell=D.cell.iloc[idx],x=float(D.x.iloc[idx]),y=float(D.y.iloc[idx]),
                m_f158=float(D.m_f158.iloc[idx]),m_f062=float(D.m_f062.iloc[idx]),c1=float(D.c1.iloc[idx]),magtier=D.magtier.iloc[idx],
                ndet_f158=float(D.ndet_f158.iloc[idx]),ndates_f158=float(D.ndates_f158.iloc[idx]),ndates_f062=float(D.ndates_f062.iloc[idx]),
                same_cell=bool(s.same_cell),n_members=int(s.n_members)))
pd.DataFrame(pix).to_csv(f"{OUT}/pixel_sample_members.csv",index=False)
print("pixel members",len(pix),flush=True)

# ---------- controls (primary AB) ----------
Cab=C[C.magtier.isin(["A","B"])].reset_index(drop=True)
Bab=B[B.magtier.isin(["A","B"])].reset_index(drop=True)
real=count_pairs(D.ra.values,D.dec.values); Nded=len(D)
print("real deduped pairs",real,"Nded",Nded,flush=True)
# C1a label permutation among clean
rng=np.random.default_rng(20261213); strata={m:np.where(Cab.magtier.values==m)[0] for m in ["A","B"]}
nbox={m:int((Bab.magtier.values==m).sum()) for m in ["A","B"]}
c1a=[]; n1a=[]
for it in range(200):
    sel=np.concatenate([rng.choice(strata[m],size=nbox[m],replace=False) for m in ["A","B"]])
    kp=dedup_idx(Cab.ra.values[sel],Cab.dec.values[sel],Cab.m_f158.values[sel]); n1a.append(len(kp))
    c1a.append(count_pairs(Cab.ra.values[sel][kp],Cab.dec.values[sel][kp]))
c1a=np.array(c1a); print("C1a",c1a.mean(),c1a.std(ddof=1),flush=True)
# C1b uniform in cells
cells=Cab.groupby("cell").agg(ra_c=("ra","median"),dec_c=("dec","median")).reset_index()
rngb=np.random.default_rng(20261216); c1b=[]
for it in range(200):
    ci=rngb.integers(0,len(cells),size=Nded); ra_c=cells.ra_c.values[ci]; dec_c=cells.dec_c.values[ci]
    dec_s=dec_c+rngb.uniform(-0.03665,0.03665,size=Nded); ra_s=ra_c+rngb.uniform(-0.03665,0.03665,size=Nded)/np.cos(np.deg2rad(dec_c))
    c1b.append(count_pairs(ra_s,dec_s))
c1b=np.array(c1b); print("C1b",c1b.mean(),c1b.std(ddof=1),flush=True)
# C2 per-source 300as displacement x20
rng2=np.random.default_rng(20261214); c2=[]
ra=D.ra.values; dec=D.dec.values
for it in range(20):
    phi=rng2.uniform(0,2*np.pi,len(D)); dra=300*np.cos(phi)/3600/np.cos(np.deg2rad(dec)); ddec=300*np.sin(phi)/3600
    c2.append(count_pairs(ra+dra,dec+ddec))
c2=np.array(c2); print("C2",c2.mean(),c2.max(),flush=True)
# C3 colour scramble x20 (degenerate with C1a for single colour; seed-consistency)
boxlo,boxhi=-0.40,1.05; rng3=np.random.default_rng(20261215); c3=[]; n3=[]
for it in range(20):
    vv=np.empty(len(Cab))
    for m in ["A","B"]:
        ix=np.where(Cab.magtier.values==m)[0]; vv[ix]=Cab.c1.values[ix][rng3.permutation(len(ix))]
    ok=(vv>=boxlo)&(vv<=boxhi); n3.append(int(ok.sum()))
    kp=dedup_idx(Cab.ra.values[ok],Cab.dec.values[ok],Cab.m_f158.values[ok])
    idx=np.where(ok)[0][kp]; c3.append(count_pairs(Cab.ra.values[idx],Cab.dec.values[idx]))
c3=np.array(c3); print("C3",c3.mean(),c3.std(ddof=1) if len(c3)>1 else 0,"Nmean",np.mean(n3),flush=True)
# C4 shifted boxes +0.7 headline, -0.7/+1.4 diagnostics (deduped pairs among clean)
c4={}
for sh in [0.7,-0.7,1.4]:
    ok=(Cab.c1.values>=boxlo+sh)&(Cab.c1.values<=boxhi+sh)
    kp=dedup_idx(Cab.ra.values[ok],Cab.dec.values[ok],Cab.m_f158.values[ok]); idx=np.where(ok)[0][kp]
    c4[str(sh)]=dict(pairs=int(count_pairs(Cab.ra.values[idx],Cab.dec.values[idx])),members_raw=int(ok.sum()),members_dedup=int(len(kp)))
    print("C4 shift",sh,c4[str(sh)],flush=True)
meta=json.load(open(f"{OUT}/footprint_meta.json"))
area_as2=meta["footprint_deg2_approx"]*3600**2; N=Nded
exp=N*(N-1)/2*np.pi*(10**2-1**2)/area_as2
ctrl=dict(prog="1049",tier="1049S",scope="AB",real=int(real),N_raw=int(len(Bab)),N_dedup=int(Nded),
    C1a_mean=float(c1a.mean()),C1a_sd=float(c1a.std(ddof=1)),C1a_min=int(c1a.min()),C1a_max=int(c1a.max()),C1a_Nmean=float(np.mean(n1a)),
    C1b_mean=float(c1b.mean()),C1b_sd=float(c1b.std(ddof=1)),C1b_min=int(c1b.min()),C1b_max=int(c1b.max()),
    C2_mean=float(c2.mean()),C2_sd=float(c2.std(ddof=1)),C2_max=int(c2.max()),
    C3_mean=float(c3.mean()),C3_sd=float(c3.std(ddof=1)),C3_Nmean=float(np.mean(n3)),C3_note="single-colour scramble degenerate with C1a (random N_box subset of clean), seed-consistency only",
    C4_shift_p07_pairs=int(c4["0.7"]["pairs"]),C4_shift_p07_members_dedup=int(c4["0.7"]["members_dedup"]),
    C4_shift_m07_pairs=int(c4["-0.7"]["pairs"]),C4_shift_p14_pairs=int(c4["1.4"]["pairs"]),
    C5_analytic=float(exp),footprint_deg2_approx=float(meta["footprint_deg2_approx"]))
pd.DataFrame([ctrl]).to_csv(f"{OUT}/controls_summary.csv",index=False)
json.dump(dict(real=results,control=ctrl,C1a_counts=c1a.tolist(),C1b_counts=c1b.tolist(),C2_counts=c2.tolist(),C3_counts=c3.tolist(),C3_N=n3,C4=c4),open(f"{OUT}/pairs_summary.json","w"),indent=1,default=str)
# dense-cell diagnostic: pairs excluding top cell members (raw, diagnostic only)
vc=Bab.cell.value_counts(); print("top cells raw box AB",vc.head(5).to_dict(),flush=True)
# ---------- planted catalogue test ----------
pr20,_=pair_thetas(D.ra.values,D.dec.values,1,20)
inpair=set(pr20.ravel().tolist()) if len(pr20) else set()
iso=[i for i in range(len(D)) if i not in inpair][:30]
plant=[]
for sep in [1.0,2.0,5.0,9.0]:
    for i in iso[:10]:
        for pa in [0.0,1.57]:
            dra=sep*np.cos(pa)/3600/np.cos(np.deg2rad(D.dec.iloc[i])); ddec=sep*np.sin(pa)/3600
            ra2=np.append(D.ra.values,D.ra.iloc[i]+dra); dec2=np.append(D.dec.values,D.dec.iloc[i]+ddec)
            pr2,th2=pair_thetas(ra2,dec2,1,10)
            rec=any((set(e)=={i,len(D)}) for e in pr2) if len(pr2) else False
            plant.append(dict(sep=sep,base_idx=int(i),pa=pa,recovered=bool(rec)))
PL=pd.DataFrame(plant); PL.to_csv(f"{OUT}/planted_test.csv",index=False)
print(PL.groupby("sep").recovered.agg(["sum","count"]),flush=True)
print("DONE02")
