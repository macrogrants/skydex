"""Pull every single-night Rubin DIA detection via TAP, grouping MJD days into <=600k-row queries."""
import sys,io,os,time; sys.path.insert(0,'code')
import pandas as pd, tap
n=pd.read_pickle('data/tap_nights.pkl')
groups=[];cur=[];s=0
for d,nd in zip(n.n.astype(int),n.nd):
    if cur and (s+nd>600000 or d-cur[0]>40): groups.append(cur);cur=[];s=0
    cur.append(d);s+=nd
groups.append(cur)
print(len(groups),'queries',flush=True)
for g in groups:
    a,b=g[0],g[-1]+1; out=f'data/tapall/r{a}_{b}.pkl'
    if os.path.exists(out): continue
    for k in range(4):
        try:
            t=time.time()
            c=tap.run(f"select d.oid,d.mjd,d.ra,d.dec,d.band,o.n_det,o.deltamjd from alerce_tap.detection as d join alerce_tap.object as o on d.oid=o.oid where d.mjd>={a} and d.mjd<{b} and d.sid=1 and o.deltamjd<1.0",verbose=False,wait=6000)
            d=pd.read_csv(io.BytesIO(c)); d.to_pickle(out); print(a,b,len(d),round(time.time()-t),'s',flush=True); break
        except Exception as e:
            print('ERR',a,b,repr(e)[:200],flush=True); time.sleep(60)
print('DONE',flush=True)
