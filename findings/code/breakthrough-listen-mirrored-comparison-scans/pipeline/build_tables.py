# makes the small csv tables from the set list, the second set list and the hydrogen fits
import json,pickle,csv,re,collections,numpy as np
ID="breakthrough-listen-mirrored-comparison-scans"; K=f"pkg/findings/code/{ID}/"
C=[c for c in json.load(open("data/cadences_L.json")) if c["ok"]]
sets,full,both,part,ordi,evf=pickle.load(open("second/out/sets.pkl","rb"))
def kind(c):
    k=sum(q=="sign" for q in c["off_cls"]); return "star_and_comparisons_mirrored" if "sign" in c["on_cls"] else {0:"ordinary",3:"all_comparisons_mirrored"}.get(k,"some_comparisons_mirrored")
F=[r for r in csv.DictReader(open("cache/coldcase/cold-case-seti-HEAD/paper/cases.csv")) if r["set"]=="flagged" and 1000<float(r["freq_mhz"])<1950]
fl=collections.Counter(); used=0
for r in F:
    m=float(r["mjd"]); c=[c for c in C if c["target"]==r["target"] and -0.005<m-c["mjd"]<0.035]; assert len(c)==1,(r,len(c)); fl[id(c[0])]+=1; r["set"]=c[0]
rows=[]
for c in sorted(C,key=lambda c:c["mjd"]):
    s=next((s for s in sets if s["name"].upper()==c["target"].upper() and abs(s["mjd"]-c["mjd"])<.003),None); n=c["n"]
    if s and s["n"]!=n: print("count corrected (two sets shared a scan number)",c["target"],c["mjd"],n,"->",s["n"]); n=s["n"]
    rows.append([c["target"],f"{c['mjd']:.4f}",f"{c['dec']:.2f}" if isinstance(c["dec"],float) else c["dec"],kind(c),*[f"{x:.1f}" for x in c["off_sep"]],n,fl[id(c)],f"{np.mean(s['gap']) if s else (c['off_mjd'][2]-c['off_mjd'][0])*86400/4:.1f}"]); c["row"]=rows[-1]  # mean of the five steps; for 15 sets missing from the second list, the four steps between the first and last comparison scan
w=csv.writer(open(K+"sets.csv","w"),lineterminator="\n"); w.writerow("star start_mjd star_dec_deg class comparison1_deg comparison2_deg comparison3_deg events_only_on_star flagged_for_follow_up mean_step_between_scan_starts_s".split()); w.writerows(rows)
print(len(rows),collections.Counter(r[3] for r in rows),sum(r[7] for r in rows))
w=csv.writer(open(K+"flagged_events.csv","w"),lineterminator="\n"); w.writerow("star start_mjd freq_mhz class_of_set cold_case_seti_result".split())
for r in sorted(F,key=lambda r:(r["set"]["mjd"],float(r["freq_mhz"]))): w.writerow([r["target"],r["set"]["row"][1],r["freq_mhz"],kind(r["set"]),r["class"]])
# all events of the survey's L-band table, with a mark for the seven sets
ev=[]
for r in csv.DictReader(open("cache/papers/lband2019_events.csv")):
    g=re.search(r"guppi_(\d{5})_(?:(\d{5})_)?",r["FileID"]); ev.append((re.sub(r"\W","",r["Source"].upper()),int(g[1]),float(r["FreqMid"])))
A=[c for c in C if kind(c)=="all_comparisons_mirrored"]; seven={(c["target"].upper(),int(c["mjd"])) for c in A}
w=csv.writer(open(K+"events.csv","w"),lineterminator="\n"); w.writerow("star day_mjd freq_mhz in_the_seven_sets".split())
for e in sorted(ev,key=lambda e:(e[1],e[0],e[2])): w.writerow([e[0],e[1],f"{e[2]:.6f}","yes" if (e[0],e[1]) in seven else "no"])
print("events",len(ev),"in the seven",sum((e[0],e[1]) in seven for e in ev))
# 42 scans
H=pickle.load(open("second/out/hi_res.pkl","rb")); w=csv.writer(open(K+"scans_7_sets.csv","w"),lineterminator="\n")
w.writerow("set_star role scan_label file_time_stamp seconds_since_previous_scan_start supported_dec_deg star_dec_deg misfit_at_star_K misfit_at_mirror_place_K difference_between_the_two_places".split()); k42=0
for c in sorted(A,key=lambda c:c["mjd"]):
    R=sorted([h for h in H if h["role"][0]=="full" and h["role"][1].upper()==c["target"].upper()],key=lambda h:h["mjd"]); p=None; assert len(R)==6
    for h in R:
        on=h["role"][2]=="ON"; w.writerow([c["target"],"star" if on else "comparison",h["name"],f"{h['k'][0]}_{h['k'][1]:05d}","" if p is None else f"{(h['mjd']-p)*86400:.0f}",f"{h['dec'] if on else -h['dec']:.2f}",f"{h['dec']:.2f}",f"{h['rs']:.2f}",f"{h['rm']:.2f}",f"{h['inf']:.2f}"]); p=h["mjd"]; k42+=(h["rm"]<h["rs"])!=on
print("scans that fit the expected place",k42)
