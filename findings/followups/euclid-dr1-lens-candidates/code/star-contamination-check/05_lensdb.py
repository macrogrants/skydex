"""Step 5: cross-match the 22 pair positions against lens / dual-quasar / quasar lists.
Local lists are files fetched on 2026-12-10 UT into ../raw (see NOTES.md for URLs). Remote lists are cone queries.
Match radius 5" around the parent's catalogue position (pair midpoint; widest pair is 3.4").
Controls: (+) known lensed quasars (validation_targets.json) must be recovered by the lists that should hold them;
          (-) the 22 positions shifted by +3' in Dec must return no lens-list match."""
from common import *
import re, html, glob
R=5.0
def clean(x): return re.sub(r"\s+"," ",html.unescape(re.sub(r"<[^>]+>","",x))).strip()
L={}   # list name -> [(name, ra, dec, extra)]
def add(k,name,ra,dec,extra=""):
    try: ra=float(ra); dec=float(dec)
    except Exception: return
    if ra==ra and dec==dec: L.setdefault(k,[]).append((name,ra,dec,extra))
# 1 lenscat
for r in csv.DictReader(open(RAW+"/lenscat.csv",encoding="utf-8")):
    add("lenscat (github lenscat/lenscat main, all lens types)",r["name"],r["RA [deg]"],r["DEC [deg]"],r["type"]+"/"+r["grading"]+"/"+r["ref"][:60])
# 2 GLQD wayback
t=open(RAW+"/glqd_wayback.html",encoding="utf-8",errors="replace").read()
for row in re.findall(r"<tr.*?</tr>",t,flags=re.S):
    c=[clean(x) for x in re.findall(r"<td.*?</td>",row,flags=re.S)]
    if len(c)>8: add("GLQD Lemon et al. (Wayback snapshot 2024-10-11; live site HTTP 500)",c[1],c[2],c[3],"z_qso="+c[6])
# 3 He, Tang & Shu 2026
t=open(RAW+"/he2026/paper.html",encoding="utf-8",errors="replace").read()
t=re.sub(r"<annotation[^>]*>.*?</annotation>","",t,flags=re.S); rows=[]
for row in re.findall(r"<tr.*?</tr>",t,flags=re.S):
    c=[clean(x).replace("−","-").replace("+","") for x in re.findall(r"<t[dh].*?</t[dh]>",row,flags=re.S)]
    if len(c)>=5 and re.match(r"J\d{4}-?\d{4}$",c[0].replace(" ","")) and re.match(r"^\d+\.\d{5}$",c[1]):
        nm=clean(re.findall(r"<t[dh].*?</t[dh]>",row,flags=re.S)[0]).replace("−","-")
        add("He, Tang & Shu 2026 arXiv:2611.39459 (Euclid DR1-Foundation, 26 cands)",nm,c[1],c[2],"sepmax="+c[4]); rows.append({"name":nm,"ra":c[1],"dec":c[2],"sep_max":c[4]})
wcsv(OUT+"/he2026_table.csv",rows)
# 4 Cooper, Belokurov & Koposov 2026
for r in csv.DictReader(open(RAW+"/cooper2026/final_candidates.csv")):
    add("Cooper, Belokurov & Koposov 2026 arXiv:2611.38152 (436 dual/lensed cands)",r["system_name"],r["primary_ra_deg"],r["primary_dec_deg"],r["tier"]+"/"+r["literature_class"])
# 5 He+2023
for r in csv.DictReader(open(RAW+"/he2023/H22.csv")): add("He et al. 2023 H22 (971 DESI-LS cands)",r["internal_ID"],r["RA"],r["Dec"],"grade "+r["Grade"])
rl=list(csv.DictReader(open(RAW+"/he2023/RLQ.csv")))
for r in rl:
    k={kk.lower():v for kk,v in r.items()}; add("He et al. 2023 RLQ (known lensed QSOs in DESI-LS)",k.get("name",""),k.get("ra"),k.get("dec"))
# 6 ECLIPSE DR1, 7 Q1
for r in csv.DictReader(open(RAW+"/zen/eclipse/ECLIPSE_object_catalogue/ECLIPSE_object_catalogue.csv")):
    add("Euclid DR1 ECLIPSE object catalogue (Zenodo 19654904; grades A/B/C + others)",r["Unique_Identifier"],r["RA_obj"],r["DEC_obj"],"grade "+r["Expert_Grade"])
for r in csv.DictReader(open(RAW+"/zen/q1_discovery_engine_lens_catalog.csv")):
    add("Euclid Q1 Strong Lensing Discovery Engine (Zenodo 15025832)",r["id_str"],r["right_ascension"],r["declination"],"grade "+r["grade"])
# 8 Lemon+2023 (tables in arXiv:2206.07714 source)
for ln in open(RAW+"/ax_2206.07714/main.tex",encoding="utf-8",errors="replace"):
    m=re.match(r"\s*(J\d{4}-{0,2}\+?\d{4}\w*)\s*&\s*([\d.]+)\s*&\s*(-?[\d.]+)\s*&(.*)",ln)
    if m: add("Lemon et al. 2023 (arXiv:2206.07714 TeX tables: observed targets)",m.group(1).replace("--","-"),m.group(2),m.group(3),m.group(4).split("&")[-1].strip()[:50])
# 9 Dawes+2023
for fn in glob.glob(RAW+"/dawes2023/*.csv"):
    for r in list(csv.reader(open(fn,encoding="utf-8")))[1:]:
        m=re.match(r"DESI-(\d+\.\d+)([+-]\d+\.\d+)",r[2])
        if m: add("Dawes et al. 2023 (436 DESI-LS cands; Google Sheets linked from project page)",r[2],m.group(1),m.group(2),"grade "+r[7])
print("LIST SIZES"); [print("  %6d  %s"%(len(v),k)) for k,v in L.items()]
VAL=json.load(open(HERE+"/validation_targets.json"))
P=[(p["uid"],f(p["ra"]),f(p["dec"])) for p in pairs()]
V=[(v["name"],v["ra"],v["dec"]) for v in VAL]
N=[(u+"_shift3arcmin",ra,de+0.05) for u,ra,de in P]
def match(ra,de,rad=R):
    out=[]; cd=math.cos(math.radians(de))
    for k,v in L.items():
        for nm,a,d,ex in v:
            if abs(d-de)*3600<rad+1 and abs((a-ra+180)%360-180)*cd*3600<rad+1:
                s=sep_arcsec(ra,de,a,d)
                if s<=rad: out.append((k,nm,round(s,2),ex))
    return out
res=[]
for grp,T,rad in (("pair",P,R),("positive_control",V,R),("negative_control",N,R)):
    for nm,ra,de in T:
        m=match(ra,de,rad)
        if not m: res.append({"group":grp,"target":nm,"list":"(no match in any local list)","match":"","d_arcsec":"","extra":""})
        for k,n2,s,ex in m: res.append({"group":grp,"target":nm,"list":k,"match":n2,"d_arcsec":s,"extra":ex})
wcsv(OUT+"/lensdb_local.csv",res)
for r in res:
    if r["group"]!="negative_control" and r["match"]: print(r["group"],r["target"],"|",r["list"][:60],"|",r["match"],r["d_arcsec"],r["extra"][:60])
print("pairs with a local-list match:",sorted({r["target"] for r in res if r["group"]=="pair" and r["match"]}))
print("negative-control matches:",sum(1 for r in res if r["group"]=="negative_control" and r["match"]),"of",len(N))
# nearest list entry to each pair (to show the 5" radius is not hiding near misses)
for nm,ra,de in P:
    m=match(ra,de,60.0); m=[x for x in m if x[2]>R]
    if m: print("  within 5-60\" of",nm,":",[(x[0][:25],x[1],x[2],x[3][:20]) for x in m])
# list sanity: how many GLQD (confirmed lensed quasar) positions fall within 5" of an entry of each other list.
# A list whose coordinates were mis-parsed would show 0 here.
g=[v for k,v in L.items() if k.startswith("GLQD")][0]
san=[]
for k,v in L.items():
    if k.startswith("GLQD"): continue
    n=0
    for nm,a,d,ex in g:
        cd=math.cos(math.radians(d))
        if any(abs(d2-d)*3600<6 and abs((a2-a+180)%360-180)*cd*3600<6 and sep_arcsec(a,d,a2,d2)<=5 for _,a2,d2,_ in v): n+=1
    san.append({"list":k,"n_entries":len(v),"n_GLQD_within_5arcsec":n}); print("SANITY %4d of %d GLQD lenses within 5\" of an entry in: %s"%(n,len(g),k))
wcsv(OUT+"/lensdb_list_sanity.csv",san)
# extra sanity for lists that do not hold classical GLQD lenses
def nover(A,B,rad=5):
    n=0
    for nm,a,d,ex in A:
        cd=math.cos(math.radians(d))
        if any(abs(d2-d)*3600<rad+1 and abs((a2-a+180)%360-180)*cd*3600<rad+1 and sep_arcsec(a,d,a2,d2)<=rad for _,a2,d2,_ in B): n+=1
    return n
key=lambda s:[v for k,v in L.items() if k.startswith(s)][0]
h22d=[(r["internal_ID"],float(r["RA"]),float(r["Dec"]),"") for r in csv.DictReader(open(RAW+"/he2023/H22.csv")) if r["in_D22"].strip() in ("1","1.0","True")]
h22l=[(r["internal_ID"],float(r["RA"]),float(r["Dec"]),"") for r in csv.DictReader(open(RAW+"/he2023/H22.csv")) if r["in_L22"].strip() in ("1","1.0","True")]
print("SANITY2 He+2023 entries flagged in_D22: %d, of which within 5\" of a Dawes entry: %d"%(len(h22d),nover(h22d,key("Dawes"))))
print("SANITY2 He+2023 entries flagged in_L22: %d, of which within 5\" of a Lemon+2023 TeX-table entry: %d"%(len(h22l),nover(h22l,key("Lemon"))))
print("SANITY2 Lemon+2023 TeX entries: %d, within 5\" of a lenscat entry: %d"%(len(key("Lemon")),nover(key("Lemon"),key("lenscat"))))
q1=key("Euclid Q1"); print("SANITY2 Euclid Q1 entries: %d, within 5\" of an ECLIPSE DR1 entry: %d"%(len(q1),nover(q1,key("Euclid DR1 ECLIPSE"))))
print("SANITY2 He+2026 entries: 26, within 5\" of an ECLIPSE DR1 entry: %d ; within 5\" of Cooper+2026: %d"%(nover(key("He, Tang"),key("Euclid DR1 ECLIPSE")),nover(key("He, Tang"),key("Cooper"))))
import collections
print("ECLIPSE grades:",collections.Counter(x[3] for x in key("Euclid DR1 ECLIPSE")).most_common(6))
