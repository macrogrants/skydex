import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero audit for muse_lmcpn: filters for the 1018 field, why colours must come
# from program 1006, PN line dilution in broad bands, and PN model colours
# (hot central star + nebular lines + free-free + dust; Be/B-star comparison).
# Inventory + models only. No survivor from any colour box is counted here.
import numpy as np, pandas as pd, re, collections, os.path
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcpn"
os.makedirs(W,exist_ok=True)
lines=[]
def p(s=""):
    print(s,flush=True); lines.append(str(s))
e=pd.read_csv(f"{ROOT}/data/index/exposures_1018.csv")
p(f"1018 exposures_1018.csv rows={len(e)} filters={e.filt.value_counts().to_dict()}")
p(f"1018 dates={e.start.str[:10].value_counts().to_dict()}")
p(f"1018 target centre approx ra={e.target_ra.median():.4f} dec={e.target_dec.median():.4f}")
cnt=collections.Counter(); cnt3=collections.Counter()
for line in open(f"{ROOT}/data/index/keys.tsv"):
    if "/1018/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"_(f\d+)_cat",line); cnt[m.group(1) if m else "?"]+=1
    if "/1006/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"_(f\d+)_cat",line); cnt3[m.group(1) if m else "?"]+=1
p(f"1018 L4 _cat.parquet by filter: {dict(cnt)}")
p(f"1006 L4 _cat.parquet by filter: {dict(cnt3)}")
p("CONCLUSION: 1018 alone gives NO colour (F146 only). Colours must come from the 1006 eight-filter mosaic of the same field (2026-11-09/10), as in muse_lmcbe (PR929 queue): pointing visit 01001001 idx 047 restricted to the 1018 footprint. PNe do not vary on the 8-20 day gap, unlike Be disks.")
bands={"f062":(480,730,620),"f087":(758,977,868),"f106":(927,1192,1060),"f129":(1130,1454,1293),
 "f146":(966,1934,1468),"f158":(1380,1774,1580),"f184":(1683,2004,1843),"f213":(1893,2380,2132)}
pnlines={"OIII4959":495.9,"OIII5007":500.7,"Hbeta4861":486.1,"NII6548":654.8,"Halpha656.3":656.3,"NII6583":658.3,"SII6717":671.7,"SIII9069":906.9,"HeI1083":1083.,"Pagamma1094":1094.,"Pabeta1282":1282.,"Brgamma2166":2166.}
p("\nBandpass audit (Roman WFI broad bands; NO narrowband filter exists in WFI):")
rows=[]
for f,(lo,hi,piv) in bands.items():
    inside=[n for n,lam in pnlines.items() if lo<=lam<=hi]
    rows.append(dict(filt=f,lo_nm=lo,hi_nm=hi,width_nm=hi-lo,pivot_nm=piv,lines=";".join(inside)))
    p(f" {f}: {lo}-{hi} nm width {hi-lo} pivot {piv} PN_lines_in_band={inside}")
pd.DataFrame(rows).to_csv(f"{W}/bandpass_audit.csv",index=False)
p("\nPN line dilution (flat-continuum approx; flux boost = cumulative EW/width):")
p(" A PN can have cumulative EW of tens of nm in F062 ([OIII]+Hbeta+Halpha+[NII]+[SII] summed)")
p(" and 1-10 nm in F106/F129 (HeI 1083, Pa-gamma, Pa-beta); a Be star has H-alpha EW 0.5-4 nm only.")
drows=[]
for ew_nm in (0.5,2.0,5.0,20.0,50.0,100.0):
    for f,(lo,hi,piv) in bands.items():
        drows.append(dict(EW_nm=ew_nm,filt=f,frac=ew_nm/(hi-lo),dmag=-2.5*np.log10(1+ew_nm/(hi-lo))))
    sel=[r for r in drows if r["EW_nm"]==ew_nm]
    p(f" EW={ew_nm:g} nm: "+" ".join(f"{r['filt']} {r['dmag']:+.3f}" for r in sel))
p(" EW needed for 0.05 mag: "+" ".join(f"{f} {(10**0.02-1)*(hi-lo):.1f}nm" for f,(lo,hi,piv) in bands.items()))
pd.DataFrame(drows).to_csv(f"{W}/pn_dilution.csv",index=False)
def planck_fnu(T,lam_um):
    x=14388.0/(lam_um*T); return lam_um**-3/np.expm1(x)
piv={f:v[2]/1000.0 for f,v in bands.items()}
order=["f062","f087","f106","f129","f146","f158","f184","f213"]
def colours(flux):
    m={f:-2.5*np.log10(np.maximum(flux[f],1e-300)) for f in order}
    return {f"{a}-{b}":m[a]-m[b] for a,b in [("f062","f158"),("f087","f158"),("f106","f158"),("f129","f158"),("f146","f158"),("f158","f184"),("f158","f213")]}
lineboost={
 "lines0":   {f:0.0 for f in order},
 "lines_weak":{ "f062":0.05,"f087":0.01,"f106":0.03,"f129":0.05,"f146":0.03,"f158":0.01,"f184":0.00,"f213":0.01},
 "lines_mod": { "f062":0.20,"f087":0.03,"f106":0.10,"f129":0.15,"f146":0.08,"f158":0.02,"f184":0.01,"f213":0.03},
 "lines_strong":{"f062":0.40,"f087":0.05,"f106":0.20,"f129":0.30,"f146":0.15,"f158":0.03,"f184":0.02,"f213":0.08}}
mrows=[]
def add(kind,flux): mrows.append(dict(kind=kind,**colours(flux)))
for T in (30000,50000,100000,150000,25000,15000,10000,6000):
    base={f:planck_fnu(T,piv[f]) for f in order}
    for Av in (0,0.5,1,2):
        fl={f:base[f]*10**(-0.4*Av*(piv[f]/0.55)**-1.7*0.83) for f in order}
        add(f"BB T={T} Av={Av}",fl)
    if T>=25000:
        norm=base["f158"]
        for lname,lb in lineboost.items():
            for ff_frac in (0.0,0.5,1.0):
                for Td,d213 in ((None,0.0),(200,0.5),(200,2.0),(150,2.0)):
                    fl={}
                    for f in order:
                        v=base[f]*(1+lb[f])+ff_frac*norm
                        if Td is not None:
                            dust213=(base["f213"]*(1+lb["f213"])+ff_frac*norm)*d213
                            v+=dust213*planck_fnu(Td,piv[f])/planck_fnu(Td,piv["f213"])
                        fl[f]=v
                    add(f"PN T={T} {lname} ff={ff_frac} dust{str(Td)}_{d213}",fl)
M=pd.DataFrame(mrows); M.to_csv(f"{W}/model_colours_pn.csv",index=False)
p("\nBB model colours (selected):")
for _,r in M[M.kind.str.startswith("BB")].iterrows():
    if any(r.kind.startswith(x) for x in ("BB T=100000","BB T=30000","BB T=50000","BB T=15000","BB T=10000 Av=0","BB T=6000 Av=0")):
        c062=r["f062-f158"]; c087=r["f087-f158"]; c106=r["f106-f158"]; c129=r["f129-f158"]; c184=r["f158-f184"]; c213=r["f158-f213"]
        p(f" {r.kind:24s} f062-f158={c062:+.2f} f087-f158={c087:+.2f} f106-f158={c106:+.2f} f129-f158={c129:+.2f} f158-f184={c184:+.2f} f158-f213={c213:+.2f}")
p("\nPN flavour extremes (T=50000):")
sub=M[M.kind.str.startswith("PN T=50000")].copy()
for col in ["f062-f158","f087-f158","f106-f158","f129-f158","f158-f184","f158-f213"]:
    p(f" {col}: min {sub[col].min():+.2f} max {sub[col].max():+.2f}")
for _,r in sub.iterrows():
    if ("lines_mod ff=0.5" in r.kind) or ("lines_strong ff=1.0 dust200_2.0" in r.kind) or ("lines0 ff=0.0 dustNone_0.0" in r.kind):
        c062=r["f062-f158"]; c106=r["f106-f158"]; c184=r["f158-f184"]; c213=r["f158-f213"]
        p(f" {r.kind:38s} f062-f158={c062:+.2f} f106-f158={c106:+.2f} f158-f184={c184:+.2f} f158-f213={c213:+.2f}")
p("\nStated degeneracy (plainly): no Roman narrowband exists. The PN signatures above")
p(" (line-boosted F062/F106/F129, free-free/dust IR excess at F184/F213, very blue hot-star")
p(" continuum) are ALSO produced by HII regions (same lines+dust, larger/brighter), Be/Em*")
p(" stars (Pa/HeI lines + disk IR excess), WR stars, YSOs, compact red galaxies and crowded-")
p(" field catalogue mismatches/blends. Broad colours alone cannot prove a source is a PN;")
p(" any box is a candidate proxy whose PN recovery and contaminant (HII/Be*/Em*) pass rates")
p(" must be measured with the same cuts. If controls match the real counts or HII/Be pass")
p(" at PN-like rates, the deliverable is scoped no-go limits with those counts.")
sp=f"{ROOT}/work/muse_lmcbe/sample_01001001_047.parquet"
p(f"\nReused matched sample (read-only from muse_lmcbe): {sp} exists={os.path.exists(sp)} size={os.path.getsize(sp) if os.path.exists(sp) else -1}")
open(f"{W}/stepzero_audit.txt","w").write("\n".join(lines)+"\n")
print("wrote stepzero_audit.txt bandpass_audit.csv pn_dilution.csv model_colours_pn.csv")
