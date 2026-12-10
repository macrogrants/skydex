"""Step 9: per-pair summary table (out/per_pair_summary.csv and a markdown table on stdout)."""
from common import *
import glob
rd=lambda n:list(csv.DictReader(open(OUT+"/"+n))) if os.path.exists(OUT+"/"+n) else []
comp=rd("components.csv"); gc=rd("gaia_components.csv"); cw=rd("catwise.csv"); uw=rd("unwise.csv"); phz=rd("euclid_phz.csv")
nsc=rd("nsc_pm.csv"); loc=rd("lensdb_local.csv")
rem=[]; [rem.extend(list(csv.DictReader(open(p)))) for p in glob.glob(OUT+"/lensdb_remote*.csv")]
spe=[]; [spe.extend(list(csv.DictReader(open(p)))) for p in glob.glob(OUT+"/spectra*.csv")]
# a later successful run of a service supersedes an earlier failed one
def best(rows,keyf):
    d={}
    for r in rows:
        k=keyf(r); d.setdefault(k,[]).append(r)
    out=[]
    for k,v in d.items():
        ok=[x for x in v if x["status"]!="LOOKUP_FAILED"]; out+= ok if ok else v[:1]
    return out
rem=best(rem,lambda r:(r["service"],r["target"])); spe=best(spe,lambda r:(r["service"],r["target"]))
out=[]
for p in pairs():
    u=p["uid"]; row={"uid":u,"tier":p["tier"],"ra":p["ra"],"dec":p["dec"],"sep_arcsec":p["sep"]}
    g4=[x for x in gc if x["target"]==u and x["rel"]=="dr4" and x["comp"] in "AB"]; g3=[x for x in gc if x["target"]==u and x["rel"]=="dr3" and x["comp"] in "AB"]
    row["gaia_dr3_components"]="+".join(sorted(x["comp"] for x in g3)) or "none"; row["gaia_dr4_components"]="+".join(sorted(x["comp"] for x in g4)) or "none"
    row["gaia_dr4_detail"]="; ".join(f"{x['comp']}: G={f(x['phot_g_mean_mag']):.2f}, plx/err={x['plx_sig']}, PM={x['pm_tot']} mas/yr (chi2={x['pm_chi2']}, {x['pm_sigma_equiv']} sigma), RUWE={f(x['ruwe']):.2f}" for x in sorted(g4,key=lambda x:x['comp']))
    flag=[x for x in g4 if x["plx3"]=="True" or x["pm3"]=="True"]; rel=[x for x in flag if x["astrometry_reliable"]=="True"]
    if rel: v="star-contaminated (>=3 sigma, reliable astrometry)"
    elif flag: v="PM >=3 sigma but astrometry unreliable: inconclusive"
    elif g4:
        both=len(g4)==2
        v="no evidence of a star (Gaia DR4: "+("both components" if both else "component "+g4[0]["comp"]+" only; other untested")+")"
    else: v="untested by Gaia (both components too faint); no evidence either way"
    row["star_verdict"]=v
    nb=[x for x in gc if x["target"]==u and x["rel"]=="dr4" and x["comp"]=="neighbour"]
    row["gaia_neighbour_star"]="; ".join(f"G={f(x['phot_g_mean_mag']):.2f} at {x['d_comp']}\" PM={x['pm_tot']} mas/yr" for x in nb)
    n=[x for x in nsc if x["target"]==u and x.get("pm_chi2") not in ("",None)]
    row["nsc_dr2_pm"]="; ".join(f"{x['pm_tot']}+-{x['pm_err1d']} mas/yr chi2={x['pm_chi2']} (dA={x['d_A']}\",dB={x['d_B']}\")" for x in n) or "no NSC PM"
    c=[x for x in cw if x["target"]==u and x["status"]=="OK"]; c.sort(key=lambda x:f(x["d"]))
    if c:
        x=c[0]; e=x["w1w2_err"]; row["catwise_w1w2"]=x["w1w2"]; row["catwise_w1w2_err"]=e if e not in ("nan","") else "W2 limit"
        row["catwise_offset_arcsec"]=x["d"]; row["catwise_n_within_6arcsec"]=len(c); row["parent_w12"]=p["w12"]
    uu=[x for x in uw if x["target"]==u and x["status"]=="OK" and f(x["d"])<3]
    row["unwise_w1w2"]="; ".join(str(x.get("w1w2") or "one band only") for x in uu) or "no unWISE source <3\""
    row["wise_resolved"]="no"
    ph=sorted([x for x in phz if x["uid"]==u],key=lambda x:x["comp"]); row["euclid_phz_star_prob_A_B"]="/".join("%.2f"%f(x["phz_star_prob"]) for x in ph)
    l=[x for x in loc if x["target"]==u and x["match"]]
    r=[x for x in rem if x["target"]==u and x["status"]=="MATCH" and not x["service"].startswith("NED") and "qso_candidates" not in x["service"]]
    q=[x for x in rem if x["target"]==u and x["status"]=="MATCH" and "qso_candidates" in x["service"]]
    nd=[x for x in rem if x["target"]==u and x["status"]=="MATCH" and x["service"].startswith("NED")]
    fl=sorted({x["service"] for x in rem if x["target"]==u and x["status"]=="LOOKUP_FAILED"})
    row["catalogued"]="; ".join(f"{x['match']} in {x['list'].split('(')[0].strip()} ({x['d_arcsec']}\")" for x in l)+("; " if l and r else "")+"; ".join(f"{x['name']} in {x['service']} ({x['d_arcsec']}\")" for x in r) or "no"
    row["gaia_qso_candidate"]="; ".join(f"{x['service'].split()[1]} {x['name']} {x['info']}" for x in q) or "no"
    row["ned_entries"]="; ".join(f"{x['name']} type={x['info']}" for x in nd) or "none"
    row["lens_lookup_failed"]="; ".join(fl)
    s=[x for x in spe if x["target"]==u and x["status"]=="SPECTRUM"]; sf=sorted({x["service"] for x in spe if x["target"]==u and x["status"]=="LOOKUP_FAILED"})
    row["public_spectra"]="; ".join(f"{x['service']}: z={x['z']} {x['cls']} (dA={x['d_A']}\", dB={x['d_B']}\")" for x in s) or "none"
    row["spectra_lookup_failed"]="; ".join(sf)
    out.append(row)
wcsv(OUT+"/per_pair_summary.csv",out)
for r in out: print(r["uid"],"|",r["star_verdict"],"|",r["gaia_dr4_detail"],"| cat:",r["catalogued"],"| spec:",r["public_spectra"],"| W1-W2",r.get("catwise_w1w2"),"+-",r.get("catwise_w1w2_err"),"| phz*",r["euclid_phz_star_prob_A_B"],"| FAIL:",r["lens_lookup_failed"],r["spectra_lookup_failed"])
# markdown table for the follow-up
short={"star-contaminated (>=3 sigma, reliable astrometry)":"star-contaminated",
       "PM >=3 sigma but astrometry unreliable: inconclusive":"inconclusive: 5.1σ motion on A, astrometry disturbed",
       "untested by Gaia (both components too faint); no evidence either way":"untested (neither image in Gaia)"}
lines=["| Pair | Sep (″) | Star test (Gaia DR4) | Already catalogued | Public spectrum / redshift | W1−W2 (CatWISE, blend) | Euclid star prob. A/B |","|---|---|---|---|---|---|---|"]
for r in out:
    v=r["star_verdict"]
    if v.startswith("no evidence"):
        v="no evidence of a star: "+("A and B" if "both" in v else "A only, B untested")
    v=short.get(v,v)
    cat="no"
    if "He, Tang" in r["catalogued"]: cat="yes, as a candidate: J1808+7607, He, Tang & Shu (arXiv:2611.39459)"
    elif "Gaia DR4 grav_lens_component" in r["catalogued"] and "ncomp" not in r["catalogued"]:
        cat="Gaia lens-search tables (see text)"
    if r["uid"]=="P355": cat="two-source quasar system in Gaia FPR and DR4 lens-search tables; ungraded"
    if r["uid"] in ("P138","P386"): cat="image A in Gaia quasar lists (single source); not as a pair"
    e=r.get("catwise_w1w2_err","")
    w=f"{f(r.get('catwise_w1w2')):.2f} ± {f(e):.2f}" if e not in ("W2 limit","") else f"{f(r.get('catwise_w1w2')):.2f} (W2 has no error: limit)"
    lines.append(f"| {r['uid']} | {r['sep_arcsec']} | {v} | {cat} | {'none' if r['public_spectra']=='none' else r['public_spectra']} | {w} | {r['euclid_phz_star_prob_A_B']} |")
open(OUT+"/per_pair_table.md","w").write("\n".join(lines)+"\n")
