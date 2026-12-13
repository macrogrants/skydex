import os
os.environ["OMP_NUM_THREADS"]="1"; os.environ["OPENBLAS_NUM_THREADS"]="1"; os.environ["MKL_NUM_THREADS"]="1"; os.environ["NUMEXPR_NUM_THREADS"]="1"
import json, math, re, collections
import numpy as np, pandas as pd

W3="work/muse_xray"; OUT="work/muse_supersoft"
os.makedirs(OUT,exist_ok=True)
lines=[]
def say(*a):
    s=" ".join(str(x) for x in a); lines.append(s); print(s,flush=True)

XMMROSAT=("XMMC","XMMU","2XMM","1RXS")
CHANDRA=("[CMC2016]","CXOC","COSMOS2015")
def prefix(mid):
    m=mid.strip()
    if m.startswith("[CMC2016]"): return "[CMC2016]"
    tok=m.split()[0]
    return tok
def group_of(p):
    if p in XMMROSAT: return "xmm_rosat_label"
    if p in CHANDRA: return "chandra_label"
    return "other"
def sep_arcsec(ra1,dec1,ra2,dec2):
    return math.hypot((ra1-ra2)*math.cos(math.radians(dec1))*3600.0,(dec1-dec2)*3600.0)

def parse_nearest_simbad_type(cone, maxsep=1.0):
    # wave3 format: NAME(TYPE,sep"); NAME2(TYPE,sep")  -- names may contain spaces/parens/comma? keep simple regex
    if not isinstance(cone,str) or cone.startswith("none") or cone.startswith("FAILED"): return (None,None,None)
    best=None
    for m in re.finditer(r'\(([^,()]+),\s*([0-9.]+)"\)', cone):
        typ=m.group(1).strip(); s=float(m.group(2))
        if best is None or s<best[1]: best=(typ,s,cone[:m.start()])
    if best and best[1]<=maxsep: return best[0],best[1],best[2]
    return (None, best[1] if best else None, best[2] if best else None)

AGN_TYPES={"AGN","AG?","QSO","Sy1","Sy2","BLL","LIN","SyG"}
GAL_TYPES={"G","rG","EmG","Sbc","Sc","S0","E","AGN_G"}  # morphology-ish; SIMBAD galaxy otypes kept explicit below
GAL_EXACT={"G","rG","EmG","rEmG","PaG","BLL_GC"}
STAR_EXACT={"*","PM*","WD*","BD*","**"}

def classify(nearest_type, filtinfo):
    ext_all=None
    if filtinfo:
        vals=[v.get("is_extended") for v in filtinfo.values() if isinstance(v,dict) and "is_extended" in v]
        if vals: ext_all=all(bool(v) for v in vals)
    if nearest_type in AGN_TYPES: return "known-AGN-like",ext_all
    if nearest_type in GAL_EXACT or (nearest_type and nearest_type.endswith("G") and nearest_type not in AGN_TYPES and nearest_type!="X"):
        return "host-galaxy",ext_all
    if nearest_type in STAR_EXACT or (nearest_type and nearest_type.startswith("PM")):
        return "stellar",ext_all
    if nearest_type=="X": return "X-only",ext_all
    if nearest_type is None and ext_all: return "host-galaxy",ext_all
    return "unclassified-counterpart",ext_all

membership=[]; per_source=[]
summary={"fields":{}}
for prog in ["1049","1062"]:
    fp=pd.read_csv(f"{W3}/xray_in_footprint_{prog}.csv")
    fp["prefix"]=fp.main_id.map(prefix); fp["prov_group"]=fp.prefix.map(group_of)
    # nearest Chandra-labelled row (exclude self; prefixes disjoint so no self issue)
    ch=fp[fp.prov_group=="chandra_label"]
    rows=[]
    for _,r in fp.iterrows():
        dmin=None; nid=None
        for _,c in ch.iterrows():
            d=sep_arcsec(float(r.ra),float(r.dec),float(c.ra),float(c.dec))
            if dmin is None or d<dmin: dmin=d; nid=c.main_id
        has3 = (dmin is not None and dmin<=3.0); has5=(dmin is not None and dmin<=5.0)
        if r.prov_group=="xmm_rosat_label":
            subset="C_hardprov" if has3 else "S_softprov"
        elif r.prov_group=="chandra_label":
            subset="C_hardprov"
        else:
            subset="other"
        rows.append(dict(prog=prog,main_id=r.main_id,ra=float(r.ra),dec=float(r.dec),otype=r.otype,
                         prefix=r.prefix,prov_group=r.prov_group,
                         nearest_chandra_main_id=nid,nearest_chandra_sep_arcsec=dmin,
                         has_chandra_3arcsec=bool(has3),has_chandra_5arcsec=bool(has5),
                         subset_S3=subset, is_S_ROSAT=(r.prefix=="1RXS")))
    mem=pd.DataFrame(rows); membership.append(mem)
    say(f"== {prog} n={len(mem)} prefixes={dict(collections.Counter(mem.prefix))}")
    say(f"   S_softprov(S3)={int((mem.subset_S3=='S_softprov').sum())} C_hardprov={int((mem.subset_S3=='C_hardprov').sum())} other={int((mem.subset_S3=='other').sum())}")
    say(f"   S_softprov prefixes={dict(collections.Counter(mem.loc[mem.subset_S3=='S_softprov','prefix']))}")
    say(f"   S_ROSAT n={int(mem.is_S_ROSAT.sum())}; XMM/ROSAT with Chandra<=5 but not <=3: {int(((mem.prov_group=='xmm_rosat_label')&mem.has_chandra_5arcsec&~mem.has_chandra_3arcsec).sum())}")
    # sensitivity: S at 5arcsec definition would be xmm/rosat without chandra<=5
    say(f"   S_softprov@5arcsec={int(((mem.prov_group=='xmm_rosat_label')&~mem.has_chandra_5arcsec).sum())}")
    # wave3 dedup real + all shifts
    real=pd.read_csv(f"{W3}/match_dedup_real_{prog}.csv")
    allm=pd.read_csv(f"{W3}/match_dedup_all_{prog}.csv")
    lab=dict(zip(mem.main_id,mem.subset_S3)); labros=dict(zip(mem.main_id,mem.is_S_ROSAT)); labpre=dict(zip(mem.main_id,mem.prefix))
    # classification lookup
    cls=pd.read_csv(f"{W3}/classification_match3.csv"); cls=cls[cls.prog.astype(str)==prog]
    clsidx={r.main_id:r for r in cls.itertuples()}
    def tier_counts(df, mask):
        d=df[mask]
        return dict(n_infro=int(d.in_footprint.astype(str).str.lower().eq("true").sum()) if "in_footprint" in d else len(d),
                    le1=int((d.sep_nearest<=1.0).sum()), le3=int((d.sep_nearest<=3.0).sum()), n=len(d))
    fsum={}
    for gname, gmmap in [("S_softprov",lab),("C_hardprov",lab)]:
        m=allm.main_id.map(gmmap)==gname
        sh={}
        for s in sorted(allm.loc[allm.main_id.map(gmmap)==gname,"shift"].unique()) if m.any() else []:
            mm=m & (allm["shift"]==s)
            # in-footprint restriction for shifted (wave3 flag); real (shift0) all in footprint by construction
            d=allm[mm]
            din=d[d.in_footprint.astype(str).str.lower().eq("true")] if s!=0 else d
            sh[int(s)]=dict(n=int(len(din)), le1=int((din.sep_nearest<=1.0).sum()), le3=int((din.sep_nearest<=3.0).sum()))
        fsum[gname]=dict(shifted=sh,
                         real_le1=sh.get(0,{}).get("le1"), real_le3=sh.get(0,{}).get("le3"))
        if sh.get(0):
            sl=[v["le1"] for k,v in sh.items() if k!=0]; sl3=[v["le3"] for k,v in sh.items() if k!=0]
            fsum[gname].update(shifted_le1_mean=float(np.mean(sl)) if sl else None, shifted_le3_mean=float(np.mean(sl3)) if sl3 else None,
                               excess_le1=float(sh[0]["le1"]-np.mean(sl)) if sl else None,
                               real_gt_all_shifted_le1=bool(sl and sh[0]["le1"]>max(sl)))
    # S_ROSAT (subset of S or C depending on co-listing; report raw)
    mros=allm.main_id.map(labros)==True
    sh={}
    for s in sorted(allm.loc[mros,"shift"].unique()):
        d=allm[mros & (allm["shift"]==s)]
        din=d[d.in_footprint.astype(str).str.lower().eq("true")] if s!=0 else d
        sh[int(s)]=dict(n=int(len(din)), le1=int((din.sep_nearest<=1.0).sum()), le3=int((din.sep_nearest<=3.0).sum()))
    fsum["S_ROSAT_1RXS"]=dict(shifted=sh, subset_labels=dict(collections.Counter([lab[m] for m in mem.loc[mem.is_S_ROSAT,'main_id']])))
    summary["fields"][prog]=fsum
    say(f"   tier counts: {json.dumps(fsum,default=str)}")
    # per-source rows for S_softprov (and flag C for context in membership file only)
    realidx={r.main_id:r for r in real.itertuples()}
    for _,mr in mem.iterrows():
        if mr.subset_S3!="S_softprov": continue
        rr=realidx.get(mr.main_id)
        rec=dict(prog=prog,main_id=mr.main_id,prefix=mr.prefix,ra=mr.ra,dec=mr.dec,is_S_ROSAT=bool(mr.is_S_ROSAT),
                 nearest_chandra_main_id=mr.nearest_chandra_main_id,nearest_chandra_sep_arcsec=mr.nearest_chandra_sep_arcsec)
        if rr is None:
            rec.update(sep_nearest=None,match3=None,roman_ra=None,roman_dec=None,colour_f062_f158=None,
                       is_extended_all=None,nearest_simbad_type_le1=None,classification="no-roman-match-row")
        else:
            try: fi=json.loads(rr.filtinfo_json) if isinstance(rr.filtinfo_json,str) else {}
            except Exception: fi={}
            col=None
            if "f062" in fi and "f158" in fi and fi["f062"].get("mag") is not None and fi["f158"].get("mag") is not None:
                col=float(fi["f062"]["mag"])-float(fi["f158"]["mag"])
            cr=clsidx.get(mr.main_id)
            nt,nsep,nname=(None,None,None)
            nedcone=None
            if cr is not None:
                nt,nsep,nname=parse_nearest_simbad_type(cr.simbad_cone,1.0); nedcone=cr.ned_cone
            klass,ext_all=classify(nt,fi)
            if rr.sep_nearest>3.0: klass="no-counterpart-le3"
            elif rr.sep_nearest>1.0: klass=klass+";tier-1to3arcsec-lowconf"
            rec.update(sep_nearest=float(rr.sep_nearest),match3=bool(rr.match3),roman_ra=float(rr.roman_ra),roman_dec=float(rr.roman_dec),
                       roman_filt_nearest=rr.roman_filt_nearest,colour_f062_f158=col,is_extended_all=ext_all,
                       filtinfo_json=rr.filtinfo_json,nearest_simbad_type_le1=nt,nearest_simbad_sep=nsep,
                       simbad_cone_wave3=(cr.simbad_cone if cr is not None else None),
                       ned_cone_wave3=nedcone,classification=klass)
        per_source.append(rec)
mem_all=pd.concat(membership,ignore_index=True)
mem_all.to_csv(f"{OUT}/subset_membership.csv",index=False)
ps=pd.DataFrame(per_source); ps.to_csv(f"{OUT}/subset_matches.csv",index=False)
say(f"TOTAL membership {len(mem_all)} S={int((mem_all.subset_S3=='S_softprov').sum())} C={int((mem_all.subset_S3=='C_hardprov').sum())} other={int((mem_all.subset_S3=='other').sum())}")
say(f"S by field/prefix: {mem_all[mem_all.subset_S3=='S_softprov'].groupby(['prog','prefix']).size().to_dict()}")
say(f"S tie-1 classifications: {collections.Counter(ps.loc[ps.sep_nearest<=1.0,'classification']) if len(ps) else {}}")
with open(f"{OUT}/subset_summary.json","w") as f: json.dump(summary,f,indent=1,default=str)
with open(f"{OUT}/01_log.txt","w") as f: f.write("\n".join(lines)+"\n")
say("done")
