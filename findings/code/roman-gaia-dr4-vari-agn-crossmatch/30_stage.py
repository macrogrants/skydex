import os, sys, shutil
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..","..")); ID="roman-gaia-dr4-vari-agn-crossmatch"
SRC=os.path.join(ROOT,"skydex/muse_gaiadr4agnvar"); WORK=os.path.join(ROOT,"work/muse_gaiadr4agnvar")
dest=sys.argv[1]; plant=len(sys.argv)>2 and sys.argv[2]=="--plant-bad-file"
entry=os.path.join(SRC,ID+".md"); assert os.path.exists(entry), entry
os.makedirs(os.path.join(dest,"findings","code",ID),exist_ok=True)
os.makedirs(os.path.join(dest,"findings","assets",ID),exist_ok=True)
shutil.copy(entry,os.path.join(dest,"findings",ID+".md"))
attach=os.path.join(SRC,"attach")
for fn in sorted(os.listdir(attach)):
    p=os.path.join(attach,fn)
    if fn.endswith(".png"): shutil.copy(p,os.path.join(dest,"findings","assets",ID,fn))
    else: shutil.copy(p,os.path.join(dest,"findings","code",ID,fn))
if plant:
    bad=os.path.join(dest,"findings","code",ID,"planted.txt")
    with open(bad,"w") as f: f.write("see "+"/"+"home"+"/"+"someone/file\n")
    print("PLANTED bad file in staged copy (test only)")
files=[]; total=0
for dp,_,fns in os.walk(os.path.join(dest,"findings")):
    for fn in fns:
        p=os.path.join(dp,fn)
        if ID in p:
            files.append(p); total+=os.path.getsize(p)
            assert os.path.getsize(p)<=500*1024, "file >500KB: "+p
print("staged files=%d bytes=%d"%(len(files),total))
assert len(files)<=95, "too many files"
assert total<4*1024*1024, "too large"
for p in files:
    if p.endswith(".png"): assert os.path.getsize(p)<=150*1024, "image >150KB: "+p
print("stage limits PASS")
