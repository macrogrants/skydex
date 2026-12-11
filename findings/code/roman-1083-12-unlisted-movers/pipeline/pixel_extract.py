#!/usr/bin/env python
# extract.py DET : stream all 120 pass-01 L2 cal frames for one detector, cut boxes for every target epoch + templates
import sys, os, json, numpy as np, subprocess, threading, queue, time, asdf, gc
DET=sys.argv[1]; H=25; S=2*H+1
J=json.load(open('/workspace/roman-verify/targets.json'))
exps=J['exps'][DET]; tg=[t for t in J['targets'] if t['det']==DET]
OUT='/var/tmp/roman-verify/boxes'; os.makedirs(OUT,exist_ok=True)
TMP='/var/tmp/roman-verify/l2tmp/'+DET; os.makedirs(TMP,exist_ok=True)
LOCAL='/var/tmp/roman-s3-big/data/L2cal/'
AWS='/var/tmp/roman-s3-big/venv/bin/aws'
mjd=np.array([e['mjd'] for e in exps]); filt=np.array([e['filt'] for e in exps]); th=(mjd-mjd[0])*24
log=open('/workspace/roman-verify/logs/extract_%s.log'%DET,'a')
def L(*a):
    print(time.strftime('%H:%M:%S'),*a,file=log,flush=True)
def fetch(base):
    loc=LOCAL+base+'_cal.asdf'
    if os.path.exists(loc): return loc,False
    dst=TMP+'/'+base+'_cal.asdf'
    for k in range(3):
        r=subprocess.run([AWS,'s3','cp','--no-sign-request','--only-show-errors','s3://stpubdata/roman/public/1083/L2/'+base+'_cal.asdf',dst])
        if r.returncode==0 and os.path.exists(dst): return dst,True
        time.sleep(5)
    return None,False
# predicted sky positions per target per exposure (tangent plane fit to CLAIMED detections)
def predict(t):
    ra0,de0=np.radians(t['ra0']),np.radians(t['dec0'])
    ra,de=np.radians(np.array(t['ra'])),np.radians(np.array(t['dec']))
    cc=np.sin(de)*np.sin(de0)+np.cos(de)*np.cos(de0)*np.cos(ra-ra0)
    xi=np.cos(de)*np.sin(ra-ra0)/cc*206265; et=(np.sin(de)*np.cos(de0)-np.cos(de)*np.sin(de0)*np.cos(ra-ra0))/cc*206265
    tt=(np.array(t['mjd'])-mjd[0])*24; span=tt.max()-tt.min()
    deg=2 if (span>3 and len(tt)>=8) else 1
    px=np.polyfit(tt,xi,deg); py=np.polyfit(tt,et,deg)
    pl=np.polyfit(tt,xi,1); ql=np.polyfit(tt,et,1)
    inside=(th>=tt.min()-0.25)&(th<=tt.max()+0.25)
    X=np.where(inside,np.polyval(px,th),np.polyval(pl,th)); Y=np.where(inside,np.polyval(py,th),np.polyval(ql,th))
    # back to ra/dec
    x,y=np.radians(X/3600),np.radians(Y/3600)
    rho=np.hypot(x,y); c=np.arctan(rho)
    dec=np.arcsin(np.cos(c)*np.sin(de0)+np.where(rho>0,y*np.sin(c)*np.cos(de0)/np.where(rho>0,rho,1),0))
    rr=ra0+np.arctan2(x*np.sin(c),rho*np.cos(de0)*np.cos(c)-y*np.sin(de0)*np.sin(c))
    return np.degrees(rr),np.degrees(dec),inside,X,Y,tt,deg
P={}
for t in tg: P[t['obj_id']]=predict(t)
q=queue.Queue(maxsize=2)
def producer():
    for e in exps:
        q.put((e,)+fetch(e['base']))
    q.put(None)
threading.Thread(target=producer,daemon=True).start()
wref=None; pix={}; plan={}; store={}
n=0
while True:
    it=q.get()
    if it is None: break
    e,path,tmp=it; j=exps.index(e)
    if path is None: L('FAILED',e['base']); continue
    try:
        f=asdf.open(path,lazy_load=True,memmap=False); r=f.tree['roman']
        if wref is None:
            wref=r['meta']['wcs']
            for t in tg:
                o=t['obj_id']; ra,dec=P[o][0],P[o][1]
                x,y=wref.world_to_pixel_values(ra,dec); x=np.asarray(x); y=np.asarray(y)
                on=np.isfinite(x)&(x>-5)&(x<4092)&(y>-5)&(y<4092)
                pix[o]=(x,y,on)
                sep=np.hypot(P[o][3][:,None]-P[o][3][None,:],P[o][4][:,None]-P[o][4][None,:])
                pl={}
                for i in np.where(on)[0]:
                    cand=np.where((filt==filt[i])&(sep[i]>0.6)&(np.arange(120)!=i))[0]
                    cand=cand[np.argsort(np.abs(th[cand]-th[i]))][:10]
                    pl[i]=set(cand.tolist())
                plan[o]=pl
                store[o]=dict(sci={},tm={},dq={},err={})
            cen=wref.pixel_to_world_values(2044.,2044.)
        wj=r['meta']['wcs']; xx,yy=wj.world_to_pixel_values(*cen); shift=(float(xx)-2044.,float(yy)-2044.)
        data=np.asarray(r['data'],dtype=np.float32); dq=np.asarray(r['dq']); err=np.asarray(r['err'],dtype=np.float32)
        pad=lambda a,fill: np.pad(a,H+5,constant_values=fill)
        D=pad(data,np.nan); Q=pad(dq,1<<31); E=pad(err,np.nan)
        for t in tg:
            o=t['obj_id']; x,y,on=pix[o]
            for i,tj in plan[o].items():
                cx,cy=int(round(x[i]))+H+5,int(round(y[i]))+H+5
                if i==j:
                    store[o]['sci'][i]=D[cy-H:cy+H+1,cx-H:cx+H+1].copy(); store[o]['dq'][i]=Q[cy-H:cy+H+1,cx-H:cx+H+1].copy(); store[o]['err'][i]=E[cy-H:cy+H+1,cx-H:cx+H+1].copy()
                if j in tj:
                    store[o]['tm'].setdefault(i,[]).append(D[cy-H:cy+H+1,cx-H:cx+H+1].copy())
        f.close(); del data,dq,err,D,Q,E; gc.collect()
        n+=1; L('ok',j,e['base'],'shift_px %.3f %.3f'%shift)
    except Exception as ex:
        L('ERR',e['base'],repr(ex))
    if tmp: os.remove(path)
for t in tg:
    o=t['obj_id']; x,y,on=pix[o]; st=store[o]; idx=sorted(st['sci'])
    if not idx: continue
    tm=np.array([np.nanmedian(np.array(st['tm'][i]),axis=0) if i in st['tm'] and len(st['tm'][i])>=3 else np.full((S,S),np.nan) for i in idx],dtype=np.float32)
    ntm=np.array([len(st['tm'].get(i,[])) for i in idx])
    np.savez_compressed(OUT+'/%s_%s.npz'%(o,DET),idx=np.array(idx),sci=np.array([st['sci'][i] for i in idx]),tm=tm,ntm=ntm,
        dq=np.array([st['dq'][i] for i in idx]),err=np.array([st['err'][i] for i in idx]),x=x[idx],y=y[idx],mjd=mjd[idx],filt=filt[idx],
        ra=P[o][0][idx],dec=P[o][1][idx],inside=P[o][2][idx],deg=P[o][6])
L('DONE',n)
print('DONE',DET,n)
