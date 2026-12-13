import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
import numpy as np, pandas as pd
Q=pd.read_csv("work/muse_compactgroups/pixel_quant.csv")
P=pd.read_parquet("work/muse_photoz/sample_photoz.parquet").set_index("sid")
SEL=pd.read_csv("work/muse_compactgroups/pixel_ranked_subset.csv")
# Visual verdicts recorded AFTER viewing stamps/grpNN.png + montage + zoom_edge.png (2026-12-13).
# Default quant pass = all members offset<=3px and SNR>=5 and finite>=0.5, then visual distinctness in zooms/panels.
visual={
4:("AMBIGUOUS","cross-cell group (5th member 3130560 in another cell, shown in zoom_edge.png); its peak offset 3.6px exceeds frozen 3px criterion (zoom shows galaxy offset from cross)"),
8:("AMBIGUOUS","member 1405608 peak offset 3.6px exceeds frozen 3px criterion; panel shows its galaxy offset from the cross at the panel edge"),
}
try: _zoom=set(pd.read_csv("work/muse_compactgroups/zoom_edge_members.csv").sysidx.unique().tolist())
except Exception: _zoom=set()
def quant_pass(si,mem):
    q=Q[Q.sysidx==si]
    if len(q)!=len(mem): return False
    return bool(((q.peak_offset_px<=3)&(q.aperture_snr_r5>=5)&(q.stamp_finite_frac>=0.5)).all())
rows=[]; sysrows=[]
for si,r in SEL.iterrows():
    mem=[int(x) for x in str(r.members_sids).split(";")]
    if int(si) in visual: verdict,note=visual[int(si)]
    elif quant_pass(int(si),mem):
        extra="; panel-truncated/outside-panel member(s) confirmed as centred galaxies in own-cell zoom stamps (zoom_edge.png)" if int(si) in _zoom else ""
        verdict,note=("PASS-GROUP","quant pass (all members offset<=3px, SNR>=5) and stamps/zooms show distinct extended galaxies at crosses"+extra)
    else: verdict,note=("AMBIGUOUS","quant fail (offset>3px or SNR<5 or fetch/finite issue for >=1 member); stamps inspected, not claimed")
    prows=[P.loc[s] for s in mem]; dc1=[]; dc2=[]
    for i in range(len(mem)):
        for j in range(i+1,len(mem)):
            a,b=prows[i],prows[j]
            if np.isfinite(a.c129_158) and np.isfinite(b.c129_158): dc1.append(abs(float(a.c129_158)-float(b.c129_158)))
            if np.isfinite(a.c106_129) and np.isfinite(b.c106_129): dc2.append(abs(float(a.c106_129)-float(b.c106_129)))
    maxdc1=max(dc1) if dc1 else np.nan; maxdc2=max(dc2) if dc2 else np.nan
    proj="COLOUR-DISSIMILAR" if (np.isfinite(maxdc1) and maxdc1>0.5) or (np.isfinite(maxdc2) and maxdc2>0.5) else ""
    zmean=float(np.mean([float(P.loc[s].z_phot) for s in mem])); dzr=float(max(float(P.loc[s].z_phot) for s in mem)-min(float(P.loc[s].z_phot) for s in mem))
    sysrows.append(dict(sysidx=int(si),members=";".join(map(str,mem)),n_members=len(mem),Dmax=float(r.Dmax),Dmin=float(r.Dmin),RG=float(r.RG),mag_range=float(r.mag_range),mu_G=float(r.mu_G),sigma_ratio=float(r.sigma_ratio),dzrange=dzr,dzrange_Ut=dzr/(0.086*(1+zmean)),zmean=zmean,isolated=bool(r.isolated),ra_cen=float(r.ra_cen),dec_cen=float(r.dec_cen),verdict=verdict,note=note,colour_flag=proj,max_dcol_129_158=maxdc1,max_dcol_106_129=maxdc2))
    for s in mem:
        pr=P.loc[s]; q=Q[(Q.sysidx==si)&(Q.sid==s)]
        rows.append(dict(sysidx=int(si),sid=s,ra=float(pr.ra),dec=float(pr.dec),cell=pr.cell,m_f158=float(pr.m_f158),z_phot=float(pr.z_phot),ncov_f158=float(pr.ncov_f158),single_visit=bool(pr.single_visit),latent_applicability=("NOT_APPLICABLE multi-visit ncov>=2" if float(pr.ncov_f158)>=2 else "NOT_CHECKED single-visit member (ncov<2)"),peak_offset_px=float(q.peak_offset_px.iloc[0]) if len(q) else np.nan,aperture_snr_r5=float(q.aperture_snr_r5.iloc[0]) if len(q) else np.nan,verdict_system=verdict))
V=pd.DataFrame(rows); S=pd.DataFrame(sysrows)
V.to_csv("work/muse_compactgroups/pixel_verdicts.csv",index=False); S.to_csv("work/muse_compactgroups/system_verdicts.csv",index=False)
print(S.verdict.value_counts().to_dict() if len(S) else "no systems"); print(S.to_string(index=False))
print("colour flags",int((S.colour_flag!="").sum()) if len(S) else 0); print("single-visit members",int(V.single_visit.sum()) if len(V) else 0,"of",len(V))
