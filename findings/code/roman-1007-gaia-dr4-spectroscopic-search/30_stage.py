import os, sys, re, shutil, glob
BASE="skydex/muse_gaiadr41007spec"; SRC=os.path.join(BASE,"attach"); dst=sys.argv[1]
mds=[p for p in glob.glob(os.path.join(BASE,"*.md"))]
if len(mds)!=1: sys.exit("ERROR: expected exactly 1 entry md in %s, found %s"%(BASE,mds))
entryname=os.path.basename(mds[0]); ID=entryname[:-3]
try:
    import yaml
except Exception:
    yaml=None
if not os.path.isdir(os.path.join(dst,"findings")): sys.exit("ERROR: %s is not a Skydex checkout (no findings/)"%dst)
if os.path.realpath(dst)==os.path.realpath("skydex_repo"): sys.exit("ERROR: refusing to stage into skydex_repo itself; use a scratch copy")
A=os.path.join(dst,"findings/assets",ID); Cd=os.path.join(dst,"findings/code",ID)
for d in (A,Cd): shutil.rmtree(d,ignore_errors=True); os.makedirs(d)
shutil.copy(mds[0],os.path.join(dst,"findings",ID+".md"))
for f in os.listdir(BASE):
    if f.endswith((".webp",".png")): shutil.copy(os.path.join(BASE,f),A)
for f in os.listdir(SRC): shutil.copy(os.path.join(SRC,f),Cd)
HOME="/"+ "home"+"/"
if "--plant-bad-file" in sys.argv: open(os.path.join(Cd,"planted.txt"),"w").write("see "+HOME+"someone/file\n")
err=[]; staged=[os.path.join(dst,"findings",ID+".md")]+[os.path.join(d,f) for d in (A,Cd) for f in sorted(os.listdir(d))]
ref=[]
if yaml is not None:
    fm=yaml.safe_load(open(staged[0]).read().split("---\n")[1])
    ref=[c.get("src") for c in fm["images"].get("cutouts",[])]+[fm["images"].get("figure")]+[f["path"] for f in fm["reproduce"]["files"]]
    if len(fm.get("short_description",""))>120: err.append("short_description over 120 characters")
else:
    for line in open(staged[0]):
        m=re.search(r"(findings/(?:assets|code)/\S+)",line)
        if m: ref.append(m.group(1).rstrip('",'))
for p in ref:
    if p and not os.path.exists(os.path.join(dst,p)): err.append("missing file named in the entry: "+str(p))
for p in staged[1:]:
    rel=os.path.relpath(p,dst)
    if rel not in ref: err.append("staged but not named in the entry: "+rel)
    kb=os.path.getsize(p)/1000.0
    if p.endswith((".webp",".png")) and "/assets/" in p and kb>150: err.append("image over 150 KB: %s (%.0f KB)"%(rel,kb))
    if kb>500: err.append("file over 500 KB: %s (%.0f KB)"%(rel,kb))
user=os.environ.get("USER") or os.path.basename(os.path.expanduser("~"))
BAD=re.compile("|".join([re.escape(HOME),"/"+"Users"+"/",re.escape(user),r"\.venv/"+"lib"]))
for p in staged:
    if p.endswith((".webp",".png",".pdf")): continue
    try: s=open(p,errors="replace").read()
    except Exception: err.append("unreadable: "+p); continue
    for m in BAD.finditer(s): err.append("leftover path or account string in %s: ...%s..."%(os.path.relpath(p,dst),s[max(0,m.start()-30):m.end()+30].replace("\n"," "))); break
tot=sum(os.path.getsize(p) for p in staged)
if len(staged)>95: err.append("too many files: %d > 95"%len(staged))
if tot>=4e6: err.append("too large: %.2f MB >= 4 MB"%(tot/1e6))
print("staged %d files, %.2f MB into %s"%(len(staged),tot/1e6,dst))
if err:
    print("\n".join("ERROR: "+e for e in err)); sys.exit(1)
print("limits OK: files <= 95, total < 4 MB, images <= 150 KB, attachments <= 500 KB, no leftover path, every file named in the entry")
