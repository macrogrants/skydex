import json,gzip,glob,re,math,sys,collections
import numpy as np
hip={}
for l in open("data/hip2.tsv"):
    p=l.rstrip("\n").split("\t")
    if len(p)<7 or not p[0].strip().isdigit(): continue
    try: hip[int(p[0])]=tuple(float(v) for v in p[1:6])
    except ValueError: pass
print("hip",len(hip))
def sep(r1,d1,r2,d2):
    r1,d1,r2,d2=map(math.radians,(r1,d1,r2,d2))
    a=math.sin((d2-d1)/2)**2+math.cos(d1)*math.cos(d2)*math.sin((r2-r1)/2)**2
    return math.degrees(2*math.asin(min(1,math.sqrt(a))))*60
def starpos(h,mjd):
    ra,de,pr,pd,_=hip[h]; y=(mjd-48348.5625)/365.25   # epoch 1991.25
    return ra+pr*y/3.6e6/math.cos(math.radians(de)),de+pd*y/3.6e6
if __name__=="__main__":
    S={}
    for f in glob.glob(sys.argv[1]+"/*.gz"):
        for x in json.load(gzip.open(f)): S.setdefault((x["telescope"],x["target"],round(x["mjd"],5)),x)
    o=[]
    for (t,n,m),x in S.items():
        g=re.fullmatch(r"HIP ?(\d+)[A-Z]{0,3}",n)
        if not g or int(g[1]) not in hip or x["ra"] is None: continue
        r,d=starpos(int(g[1]),m); o.append((sep(x["ra"],x["decl"],r,d),t,n,m,x["ra"],x["decl"],r,d,x["center_freq"]))
    a=np.array([q[0] for q in o]); print(len(o),"scans; offset percentiles arcmin",np.percentile(a,[1,16,50,84,95,99,99.5,99.9]).round(3))
    for th in (0.5,1,2,4,8,60,600): print(">",th,(a>th).sum())
    for q in sorted(o,reverse=True)[:80]: print("%9.2f %s %s %.5f  hdr %.4f %.4f  star %.4f %.4f  f%.0f"%q)
