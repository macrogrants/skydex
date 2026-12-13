import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS"): os.environ[_v]="1"
import numpy as np, pandas as pd, re
h=pd.read_csv("work/muse_deepwidebin/headline_candidates.csv")
summ=pd.read_csv("work/muse_deepwidebin/summary_counts.csv")
sim=pd.read_csv("work/muse_deepwidebin/simbad_headline.csv")
sim4=pd.read_csv("work/muse_deepwidebin/simbad_dr4pos_headline.csv")
pix=pd.read_csv("work/muse_deepwidebin/pixel_log.csv")
sky=pd.read_csv("work/muse_deepwidebin/skydex_matches.csv")
# pixel visual adjudication (stamps viewed 2026-12-13): FAIL_PEAK stamps are saturated
# centred cores except 1084_1_comp1 (core offset SE of cross) ; 1084_2_comp2 NO_PANEL.
def pix_verdict(pair,who):
    r=pix[(pix.pair==pair)&(pix.who==who)]
    if len(r)==0: return "not stamped (outside top-10 pixel subset)"
    st=r.status.values[0]
    if st=="OK": return "PASS centred"
    if st=="NO_PANEL": return "FAIL no panel"
    if pair=="1084_1" and who=="comp1": return "FAIL saturated core offset"
    return "PASS saturated centred (peakfrac void: centre saturated)"
def simbad_names(pair):
    out={}
    for who in ("comp1","comp2"):
        a=sim[(sim.pair==pair)&(sim.who==who)].simbad.values
        b=sim4[(sim4.pair==pair)&(sim4.who==who)].simbad_dr4pos.values
        txt=(a[0] if len(a) else "")+" || "+(b[0] if len(b) else "")
        m=re.search(r"\"([^\"]+)\"",txt)
        out[who]=m.group(1) if (m and "no rows" not in txt.split("||")[0]) else ("no SIMBAD row" if "no rows" in txt else (m.group(1) if m else "no SIMBAD row"))
        # nearest named: prefer first quoted id that is a star-like entry at small distance
        ids=re.findall(r"\"([^\"]+)\",\"(\w+\*?|G|PM\*|WD\*)\"",txt)
        star=[i for i,t in ids if t in ("*","PM*","WD*")]
        out[who]=star[0] if star else ("no SIMBAD row" if "no rows" in txt else (ids[0][0] if ids else "no SIMBAD row"))
    return out
rows=[]
for _,r in h.iterrows():
    lab=f"{int(r.prog)}_{int(r.rank_in_field)}"
    sn=simbad_names(lab)
    pv=pix_verdict(lab,"comp1")+" / "+pix_verdict(lab,"comp2")
    sk=sky[sky[chr(113)+chr(117)+chr(101)+chr(114)+chr(121)].str.startswith(lab+"_")] if "query" in sky else sky.iloc[0:0]
    skn="; ".join(sorted(set(sk.finding_id.astype(str)))) if len(sk) else "none within 10arcsec"
    rows.append(dict(pair=lab,prog=int(r.prog),ra_mid=round(r.ra_mid,5),dec_mid=round(r.dec_mid,5),sep=round(r.sep,1),
      pm1=f"{r.pmra1:.1f},{r.pmdec1:.1f}",pm2=f"{r.pmra2:.1f},{r.pmdec2:.1f}",dmu=round(r.dmu,2),
      plx1=f"{r.plx1:.3f}+-{r.plx_e1:.3f}",plx2=f"{r.plx2:.3f}+-{r.plx_e2:.3f}",
      G1=round(r.gmag1,1),G2=round(r.gmag2,1),m158_1=round(r.m158_1,1),m158_2=round(r.m158_2,1),
      simbad1=sn["comp1"],simbad2=sn["comp2"],pixel=pv,skydex=skn))
tab=pd.DataFrame(rows); tab.to_csv("work/muse_deepwidebin/headline_table.csv",index=False)
# tables.txt bundle
parts=[]
parts.append("# muse_deepwidebin tables\n")
parts.append("### summary_counts.csv (frozen gates; real vs 20 shifted catalogues, per field and density stratum)\n"+summ.to_csv(index=False))
parts.append("### pool_stats.csv\n"+open("work/muse_deepwidebin/pool_stats.csv").read())
parts.append("### planted_test.txt\n"+open("work/muse_deepwidebin/planted_test.txt").read())
parts.append("### headline_table.csv (ranked top-10 per field, Tier A min parallax SNR>=5, unique components)\n"+tab.to_csv(index=False))
p=pd.read_parquet("work/muse_deepwidebin/pairs_all.parquet")
ta=p[p.tier=="A"].sort_values(["prog","sep"])
parts.append(f"### tierA_all.csv ({len(ta)} Tier A pairs, frozen gates; headline is the ranked subset above)\n"+ta[["prog","ra_mid","dec_mid","sep","dmu","sig_vec","plx1","plx_e1","plx2","plx_e2","pmra1","pmdec1","pmra2","pmdec2","gmag1","gmag2","m158_1","m158_2","dens_stratum"]].round(4).to_csv(index=False))
for fn in ("simbad_headline.csv","simbad_dr4pos_headline.csv","simbad_control.txt","skydex_matches.csv","pixel_log.csv","controls_shifted.csv"):
    parts.append(f"### {fn}\n"+open(f"work/muse_deepwidebin/{fn}").read())
open("work/muse_deepwidebin/tables_bundle.txt","w").write("\n".join(parts))
print("headline rows",len(tab),"tables bytes",os.path.getsize("work/muse_deepwidebin/tables_bundle.txt"))
print(tab.to_string(index=False))
