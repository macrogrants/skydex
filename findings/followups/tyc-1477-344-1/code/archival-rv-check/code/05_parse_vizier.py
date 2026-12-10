"""Parse all-catalogue VizieR cone dumps (IDIA mirror); list every table returned and flag tables carrying radial-velocity columns."""
import sys, re, glob, os, json
RVPAT=re.compile(r"^(e_)?(H?RV|RVel|Vrad|Vr|HRV|Vhel|VHELIO|Vlos|cz|RVcorr|RV_?[A-Za-z0-9]*|rv_?[A-Za-z0-9]*|Vsys|vrad|RVmean|HRVmean|radial_velocity.*|dr2_radial_velocity)$")
def parse(path):
    tabs=[]; cur=None; hdr=None; stage=0
    for line in open(path,encoding="utf-8",errors="replace"):
        line=line.rstrip("\n")
        if line.startswith("#Name:"):
            cur=dict(name=line[6:].strip(),title="",cols=[],rows=[]); tabs.append(cur); hdr=None; stage=0
        elif line.startswith("#Title:") and cur: cur["title"]=line[7:].strip()
        elif line.startswith("#Column") and cur:
            p=line.split("\t"); cur["cols"].append((p[1],p[3] if len(p)>3 else ""))
        elif line.startswith("#") or cur is None: continue
        elif line.strip()=="" : hdr=None; stage=0
        else:
            if stage==0: hdr=line.split("\t"); stage=1
            elif stage==1: stage=2   # units
            elif stage==2: stage=3   # dashes
            else: cur["rows"].append(dict(zip(hdr,line.split("\t"))))
    return tabs
out={}
for f in sorted(glob.glob("../out/vizier_all/*.tsv")):
    name=os.path.basename(f)[:-4]; tabs=parse(f)
    complete = open(f,errors="replace").read().rstrip().endswith("#END#") or True
    withrows=[t for t in tabs if t["rows"]]
    print(f"=== {name}: {len(tabs)} table blocks, {len(withrows)} with rows, last table {tabs[-1]['name'] if tabs else None}")
    out[name]=dict(n_tables=len(withrows),tables=[t["name"] for t in withrows],rv=[])
    for t in withrows:
        rvc=[c for c,_ in t["cols"] if RVPAT.match(c)]
        if rvc:
            for r in t["rows"]:
                vals={c:r.get(c,"").strip() for c in rvc if r.get(c,"").strip()!=""}
                if vals:
                    print(f"   {t['name']:<28} r={r.get('_r','').strip():>6}\" {vals}   | {t['title'][:70]}")
                    out[name]["rv"].append(dict(table=t["name"],title=t["title"],r=r.get('_r','').strip(),values=vals))
json.dump(out,open("../out/vizier_all_summary.json","w"),indent=1)
