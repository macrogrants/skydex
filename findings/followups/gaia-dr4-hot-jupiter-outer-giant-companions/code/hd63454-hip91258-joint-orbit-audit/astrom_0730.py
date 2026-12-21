"""Raw Gaia DR4 per-transit AL model; primary ESA data-model theta, nanosecond time, parallax, centroid/colour. AGIS-used AF CCDs only. Collapse correlated CCDs to one normal point with configurable fixed per-transit floor. No Gaia summary data in likelihood."""
import pandas as pd,numpy as np
from pathlib import Path
J2010=2455197.5; REF=J2010+7.5*365.25

def arr(x): return np.fromstring(str(x).strip('()').replace('NaN','nan'),sep=',') if pd.notna(x) else np.array([])
def boolarr(x): return np.array([e.strip()=='true' for e in str(x).strip('()').split(',')])
def jd_tdb(j):return j-1.550519768e-8*(j-2443144.5003725)-6.55e-5/86400

def extract(name,floor=.05,strict=True,ccd=False):
 d=pd.read_csv(name+'-epoch.csv',dtype={'transit_id':str,'source_id':str}); assert d.source_id.nunique()==1
 tuples=[]
 for _,r in d.iterrows():
  if strict and (r.multipeak or r.blended):continue
  a=arr(r.centroid_pos_al);err=arr(r.centroid_pos_error_al);ang=arr(r.scan_pos_angle);t=arr(r.obs_time_tcb);col=arr(r.colour_factor_al);used=boolarr(r.used_by_agis_al)
  if not all(len(x)==10 for x in [a,err,ang,t,col,used]) or not np.isfinite(r.parallax_factor_al) or not np.isfinite(r.obs_time_bary_corr):continue
  m=used & np.isfinite(a)&np.isfinite(err)&(err>0)&np.isfinite(ang)&np.isfinite(t)&np.isfinite(col)&(np.arange(10)>0)&(abs(a)<1e5)
  if m.sum()<3:continue
  time=J2010+(t[m]+r.obs_time_bary_corr)/1e9/86400;td=(time-REF)/365.25;theta=np.deg2rad(ang[m]);S=np.sin(theta);C=np.cos(theta);F=np.repeat(r.parallax_factor_al,m.sum());E=err[m];y=a[m];co=col[m];fov=1+((int(r.transit_id)>>15)&3)
  if ccd:
   E=np.hypot(E,r.agis_source_excess_noise)
   for j in range(len(E)):tuples.append((td[j],time[j],y[j],E[j],S[j],C[j],F[j],co[j],fov,r.transit_id))
  else:
   w=1/E**2;W=w.sum();avg=lambda z:np.dot(w,z)/W
   tuples.append((avg(td),avg(time),avg(y),np.hypot(W**-.5,floor),avg(S),avg(C),avg(F),avg(co),fov,r.transit_id))
 out=pd.DataFrame(tuples,columns=['t','jd_tcb','al','err','s','c','parallax_factor','color_factor','fov','transit']);return out,d

def design(d,degree=1,color=True,step=False,harmonics=False):
 t=d.t.to_numpy();s=d.s.to_numpy();c=d.c.to_numpy();cols=[s,c,d.parallax_factor,s*t,c*t]
 if color:cols.append(d.color_factor)
 if degree>=2:cols += [s*t*t/2,c*t*t/2]
 if degree>=3:cols += [s*t**3/6,c*t**3/6]
 if step: # 2018 Dec 03 JD2458455.5, fov-specific offset + common refocus step
  cols += [(d.fov==1).astype(float),(d.jd_tcb>2458455.5).astype(float)]
 if harmonics:cols += [2*s*c,c*c-s*s]
 return np.column_stack(cols)

def lfit(X,y,e):
 W=X/e[:,None];b,_,rank,_=np.linalg.lstsq(W,y/e,rcond=None);cov=np.linalg.pinv(W.T@W);r=y-X@b;return b,cov,float(np.sum((r/e)**2)),r,rank

def kepler(j,P,e,tp): # P days; j and tp TDB-like
 M=((j-tp)/P*2*np.pi+np.pi)%(2*np.pi)-np.pi;E=M.copy()
 for _ in range(30):
  d=(E-e*np.sin(E)-M)/(1-e*np.cos(E));E-=d
  if np.max(abs(d))<1e-12:break
 return np.cos(E)-e,np.sqrt(1-e*e)*np.sin(E),E

def orbit_columns(d,P,e,tp):
 X,Y,_=kepler(jd_tdb(d.jd_tcb.to_numpy()),P,e,tp);return np.c_[d.s*X,d.s*Y,d.c*X,d.c*Y]

def physical_shape(j,P,e,tp,i,omega,node):
 X,Y,E=kepler(j,P,e,tp);co=np.cos(omega);so=np.sin(omega);cN=np.cos(node);sN=np.sin(node);ci=np.cos(i)
 # RA east, Dec north. convention matches ESA model (node PA east of north).
 ra=(co*X-so*Y)*sN+(so*X+co*Y)*cN*ci
 dec=(co*X-so*Y)*cN-(so*X+co*Y)*sN*ci
 return ra,dec

def test(name):
 for mode in ['ccd',.025,.05,.1,.2]:
  d,raw=extract(name,ccd=mode=='ccd',floor=.05 if mode=='ccd' else mode);print(name,mode,'points',len(d),'transits',d.transit.nunique(),'ref',raw.ra0.unique()[:5],raw.dec0.unique()[:5]);y=d.al.to_numpy();s=d.err.to_numpy();
  for degree in [1,2,3]:
   X=design(d,degree);b,v,c,res,rank=lfit(X,y,s);print('degree',degree,'chi2/dof',round(c,2),len(y)-rank,'RMS',np.sqrt(np.mean(res*res)),'astrometry',b[:6].round(4),'acc/jerk',b[6:].round(5),'se',np.sqrt(np.diag(v))[6:].round(5))
  if mode=='ccd':continue
  if mode==.05:
   d.to_csv(name+'-al-normal-0730.csv',index=False)
   # step, harmonics and FoV consistency for acceleration; 2-day residual sign null on chi2 difference.
   for st,ha in [(True,False),(False,True),(True,True)]:
    a=lfit(design(d,1,step=st,harmonics=ha),y,s);b=lfit(design(d,2,step=st,harmonics=ha),y,s);print('nuisance',st,ha,'delta chi2',a[2]-b[2],'acc',b[0][6:8])
   for f in [1,2]:
    m=d.fov==f;b,v,chi,r,rank=lfit(design(d[m],2),y[m],s[m]);print('fov',f,m.sum(),'acc',b[6:8],np.sqrt(np.diag(v))[6:8])
   rng=np.random.default_rng(63454);A=design(d,1);B=design(d,2);a=lfit(A,y,s);b=lfit(B,y,s);g=np.cumsum(np.r_[True,np.diff(d.jd_tcb.to_numpy())>2]);# sort handled below
   # use grouping based on chronological order, not archive order
   order=np.argsort(d.jd_tcb.to_numpy());gg=np.cumsum(np.r_[True,np.diff(d.jd_tcb.to_numpy()[order])>2]);g=np.empty(len(order),int);g[order]=gg-1
   sims=(A@a[0])[None,:]+rng.choice([-1,1],(2000,g.max()+1))[:,g]*a[3];aw=A/s[:,None];bw=B/s[:,None];R1=np.eye(len(y))-aw@np.linalg.pinv(aw);R2=np.eye(len(y))-bw@np.linalg.pinv(bw);z=sims/s[None,:];im=np.sum((z@R1)**2,axis=1)-np.sum((z@R2)**2,axis=1);print('block null p',(1+sum(im>=a[2]-b[2]))/2001,'chi2 improvement',a[2]-b[2], 'clusters',g.max()+1)
   if name=='HD217107':
    per=14.069*365.25;tp=2455911.;e=.3918;X=np.c_[A,orbit_columns(d,per,e,tp)];b,v,c,res,rank=lfit(X,y,s);mat=np.array([[b[-4],b[-3]],[b[-2],b[-1]]]);sv=np.linalg.svd(mat,compute_uv=False);print('known orbit free TI',mat,'alpha',sv[0],'cos i abs',sv[1]/sv[0],'delta chi2',a[2]-c)
    ra,dec=physical_shape(jd_tdb(d.jd_tcb.to_numpy()),per,e,tp,np.deg2rad(88),np.deg2rad(205),np.deg2rad(178));shape=d.s*ra+d.c*dec;alpha=294.8*.003991/(1+.003991)
    for sign in [1,-1]:
     b0=lfit(A,y-sign*alpha*shape,s);b1=lfit(np.c_[A,sign*shape],y,s);print('published orbit sign',sign,'alpha',alpha,'fixed chi2',b0[2],'scale fit',b1[0][-1],np.sqrt(b1[1][-1,-1]),'chi2',b1[2])
if __name__=='__main__':
 for n in ['HD217107','HD63454','HIP91258']:test(n)
