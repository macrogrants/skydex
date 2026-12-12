import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"):
    os.environ[_v]="1"
# Step-zero filter audit for muse_lmcbe: which filters exist for the 1018 LMC field,
# and can any broad-band colour act as an H-alpha/emission proxy? Inventory + model
# colours only. No survivor counting in this script.
import numpy as np, pandas as pd, re, collections
ROOT="the project root"; W=f"{ROOT}/work/muse_lmcbe"
os.makedirs(W,exist_ok=True)
lines=[]
def p(s=""):
    print(s,flush=True); lines.append(str(s))

# --- inventory from on-disk indexes (no downloads) ---
e=pd.read_csv(f"{ROOT}/data/index/exposures_1018.csv")
p(f"1018 exposures_1018.csv rows={len(e)} filters={e.filt.value_counts().to_dict()}")
p(f"1018 dates={e.start.str[:10].value_counts().to_dict()}")
p(f"1018 target centre approx ra={e.target_ra.median():.4f} dec={e.target_dec.median():.4f} (median of per-exposure targets)")
cnt=collections.Counter(); cnt3=collections.Counter()
for line in open(f"{ROOT}/data/index/keys.tsv"):
    if "/1018/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"_(f\d+)_cat",line); cnt[m.group(1) if m else "?"]+=1
    if "/1006/L4/" in line and "_cat.parquet" in line:
        m=re.search(r"_(f\d+)_cat",line); cnt3[m.group(1) if m else "?"]+=1
p(f"1018 L4 _cat.parquet by filter: {dict(cnt)}")
p(f"1006 L4 _cat.parquet by filter: {dict(cnt3)}")

# --- Roman WFI broad bands (handbook passbands, nm) and emission lines inside them ---
bands={ # filt: (lo_nm, hi_nm, pivot_nm)
 "f062":(480,730,620),"f087":(758,977,868),"f106":(927,1192,1060),"f129":(1130,1454,1293),
 "f146":(966,1934,1468),"f158":(1380,1774,1580),"f184":(1683,2004,1843),"f213":(1893,2380,2132)}
lines_em={"Halpha 656.3":656.3,"Pa_gamma 1094":1094,"Pa_beta 1282":1282,"Br_gamma 2166":2166,"HeI 1083":1083}
p("\nBandpass audit (Roman WFI broad bands; no narrowband filter exists in WFI):")
rows=[]
for f,(lo,hi,piv) in bands.items():
    inside=[n for n,lam in lines_em.items() if lo<=lam<=hi]
    rows.append(dict(filt=f,lo_nm=lo,hi_nm=hi,width_nm=hi-lo,pivot_nm=piv,lines=";".join(inside)))
    p(f" {f}: {lo}-{hi} nm width {hi-lo} pivot {piv} lines_in_band={inside}")
pd.DataFrame(rows).to_csv(f"{W}/bandpass_audit.csv",index=False)

# Dilution: fractional flux boost = EW/width (flat continuum approx); mag shift = -2.5log10(1+EW/width)
p("\nEmission-line dilution (EW in nm; typical classical Be H-alpha EW 0.5-4 nm = 5-40 Angstrom, extreme 10 nm):")
drows=[]
for ew_nm in (0.5,2.0,4.0,10.0):
    for f,(lo,hi,piv) in bands.items():
        frac=ew_nm/(hi-lo); dm=-2.5*np.log10(1+frac)
        drows.append(dict(EW_nm=ew_nm,filt=f,frac=frac,dmag=dm))
    sel=[r for r in drows if r["EW_nm"]==ew_nm]
    p(f" EW={ew_nm} nm: "+" ".join(f"{r['filt']} {r['dmag']:+.3f}mag" for r in sel))
# EW needed for a 0.05 mag brightening (4.7% flux)
p(" EW needed for 0.05 mag: "+" ".join(f"{f} {(10**0.02-1)*(hi-lo):.1f}nm" for f,(lo,hi,piv) in bands.items()))
pd.DataFrame(drows).to_csv(f"{W}/halpha_dilution.csv",index=False)

# --- Model colours: Planck f_nu at pivots (+ reddening approx as in muse_carbonstars:
#     A_lam = Av*(lam/0.55)^-1.7*0.83, lam in um) and a strong Be disk excess ---
def planck_fnu(T,lam_um):
    # B_nu proportional: nu^3/(exp(h nu/kT)-1), nu=c/lam; h nu/kT = 14388/(lam_um*T)
    x=14388.0/(lam_um*T)
    return lam_um**-3/np.expm1(x)
piv={f:v[2]/1000.0 for f,v in bands.items()}
order=["f062","f087","f106","f129","f146","f158","f184","f213"]
def colours(flux):
    m={f:-2.5*np.log10(flux[f]) for f in order}
    return {f"{a}-{b}":m[a]-m[b] for a,b in [("f062","f158"),("f087","f158"),("f106","f158"),("f129","f158"),("f146","f158"),("f158","f184"),("f158","f213"),("f146","f213"),("f106","f184")]}
mrows=[]
disk_strong={"f062":0.0,"f087":0.02,"f106":0.05,"f129":0.10,"f146":0.12,"f158":0.15,"f184":0.25,"f213":0.35}
disk_weak={f:0.4*v for f,v in disk_strong.items()}
for T in (10000,15000,25000,6000,4000):
    base={f:planck_fnu(T,piv[f]) for f in order}
    for Av in (0,1,2):
        fl={f:base[f]*10**(-0.4*Av*(piv[f]/0.55)**-1.7*0.83) for f in order}
        mrows.append(dict(kind=f"BB T={T} Av={Av}",**colours(fl)))
    for nm,dk in (("disk_weak",disk_weak),("disk_strong",disk_strong)):
        fl={f:base[f]*(1+dk[f]) for f in order}
        mrows.append(dict(kind=f"BB T={T} {nm}",**colours(fl)))
M=pd.DataFrame(mrows); M.to_csv(f"{W}/model_colours.csv",index=False)
p("\nModel colours (selected):")
for _,r in M.iterrows():
    p(f" {r.kind:22s} f062-f158={r['f062-f158']:+.2f} f087-f158={r['f087-f158']:+.2f} f106-f158={r['f106-f158']:+.2f} f158-f184={r['f158-f184']:+.2f} f158-f213={r['f158-f213']:+.2f} f146-f213={r['f146-f213']:+.2f}")

# --- choose the 1006 pointing (vis,idx) whose 18-det footprint centroid is nearest the 1018 centre ---
fp=pd.read_csv(f"{ROOT}/work/lmc/ext/p1006_footprints.csv",dtype={"vis":str,"idx":str,"det":str})
ra0,dec0=80.3867,-69.5657
def centroid(s):
    v=[float(x) for x in re.findall(r"[-+]?\d+\.\d+",str(s))]
    if len(v)<6: return (np.nan,np.nan)
    P=np.array(v).reshape(-1,2); return P.mean(axis=0)
cents=[]
for (vis,idx),g in fp.groupby(["vis","idx"]):
    cs=np.array([centroid(s) for s in g.s_region]); m=np.nanmean(cs,axis=0)
    d=np.hypot((m[0]-ra0)*np.cos(np.radians(dec0)),m[1]-dec0)
    cents.append(dict(vis=vis,idx=idx,ndet=len(g),cra=m[0],cdec=m[1],dist_deg=d,start=g.start_time.iloc[0]))
C=pd.DataFrame(cents).sort_values("dist_deg")
C.to_csv(f"{W}/p1006_pointing_choice.csv",index=False)
p("\nNearest 1006 pointings to 1018 centre (80.3867,-69.5657):")
p(C.head(8).to_string())
best=C.iloc[0]
p(f"\nCHOSEN pointing for the matched sample: vis={best.vis} idx={best.idx} centroid=({best.cra:.4f},{best.cdec:.4f}) dist={best.dist_deg:.4f} deg start={best.start}")
with open(f"{W}/chosen_pointing.txt","w") as fh:
    fh.write(f"vis={best.vis} idx={best.idx} cra={best.cra} cdec={best.cdec} dist_deg={best.dist_deg} start={best.start}\n")
open(f"{W}/stepzero_audit.txt","w").write("\n".join(lines)+"\n")
print("wrote stepzero_audit.txt, bandpass_audit.csv, halpha_dilution.csv, model_colours.csv, p1006_pointing_choice.csv, chosen_pointing.txt")
