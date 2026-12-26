"""Geometry step of the model: real binaries with P = 900-1100 d are moved to other periods; for each, and for its mirror twin (i -> 180-i, turning the other way),
the 12-parameter error matrix is built from the star's own Gaia visits. No inclination or direction from any catalogue is read.
usage: model_geometry.py dr4|dr3 NDRAW NTHREAD SEED -> data/geom_<release>_<seed>.npz ; one row per star x period step x draw.
Columns: star, step, P, e, cos i, then for twin 0 (own) and twin 1 (mirror): g_plx, g_a0, g_e, g_i(rad), rms, f3, f35 (share of what the 5-parameter fit leaves that cos/sin 3 psi, or 3 and 5 psi, can take up: what ESA's scan-angle filter sees). All g are errors for a visit error of 1 and a0 = 1; rms = what a 5-parameter fit leaves of an a0 = 1 orbit."""
import sys,os,time; rel,nd,nt,seed=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]); os.environ['NUMBA_NUM_THREADS']=str(nt)
import numpy as np; from numba import njit,prange
D='data/'; rng=np.random.default_rng(2000+seed+(rel=='dr3')*500)
EDGES=np.array([32,46,68,100,147,200,215,250,280,310,330,345,356,365,374,385,400,420,450,490,540,600,660,700,730,760,800,860,930,1000,1100,1250,1468.])
SPAN=dict(dr4=(1793.98,1e9),dr3=(2455197.5*0+1694.9,2704.5))[rel]        # days since 2010-01-01 (TCB): DR4 pipeline start 2014-11-29; DR3 2014-08-22 to 2017-05-28
V=np.load(D+'visits_anchor.npz'); idx,t,psi=V['idx'],V['t'],np.radians(V['psi'].astype(float)); ok=(t>SPAN[0])&(t<SPAN[1]); idx,t,psi=idx[ok],t[ok],psi[ok]; ra,dec=np.radians(V['ra']),np.radians(V['dec']); N=len(ra); st=np.searchsorted(idx,np.arange(N+1))
n_=t+2455197.5-2451545.0; g=np.radians(357.528+.9856003*n_); l=np.radians(280.460+.9856474*n_)+np.radians(1.915)*np.sin(g)+np.radians(.02)*np.sin(2*g); r_=1.00014-.01671*np.cos(g)-.00014*np.cos(2*g); ob=np.radians(23.4393)
X,Y,Z=-r_*np.cos(l),-r_*np.sin(l)*np.cos(ob),-r_*np.sin(l)*np.sin(ob); a,d=ra[idx],dec[idx]; pf=(X*np.sin(a)-Y*np.cos(a))*np.sin(psi)+(X*np.cos(a)*np.sin(d)+Y*np.sin(a)*np.sin(d)-Z*np.cos(d))*np.cos(psi); T0=t.min()/2+t.max()/2
@njit(cache=False)
def one(S,C,C3,S3,C5,S5,pf,tt,P,e,ci,w,O,ph,res):
    n=len(tt); J=np.zeros((12,n)); se=np.sqrt(1-e*e); cw,sw,cO,sO=np.cos(w),np.sin(w),np.cos(O),np.sin(O); A=cw*cO-sw*sO*ci;B=cw*sO+sw*cO*ci;F=-sw*cO-cw*sO*ci;G=-sw*sO+cw*cO*ci; orb=np.zeros(n)
    for q in range(n):
        M=2*np.pi*(tt[q]/P+ph); m=M-2*np.pi*np.floor(M/(2*np.pi)); E=m+e*np.sin(m)
        for _ in range(12): E-=(E-e*np.sin(E)-m)/(1-e*np.cos(E))
        cE,sE=np.cos(E),np.sin(E); r=1-e*cE; x=cE-e; y=se*sE; xM=-sE/r; yM=se*cE/r; xe=-1-sE*sE/r; ye=-e/se*sE+se*cE*sE/r; ax=B*S[q]+A*C[q]; ay=G*S[q]+F*C[q]; k=ax*xM+ay*yM
        J[0,q]=S[q];J[1,q]=C[q];J[2,q]=pf[q];J[3,q]=S[q]*tt[q]/900;J[4,q]=C[q]*tt[q]/900;J[5,q]=x*C[q];J[6,q]=x*S[q];J[7,q]=y*C[q];J[8,q]=y*S[q];J[9,q]=k*tt[q]/P;J[10,q]=ax*xe+ay*ye;J[11,q]=k; orb[q]=ax*x+ay*y
    Fm=J@J.T
    for i in range(12): Fm[i,i]+=1e-9
    Ci=np.linalg.inv(Fm); b=J[:5]@orb; sol=np.linalg.solve(Fm[:5,:5],b); rr=orb-sol@J[:5]; K_=np.zeros((9,n)); K_[:5]=J[:5]; K_[5]=C3; K_[6]=S3; K_[7]=C5; K_[8]=S5
    for i in range(9):
        for rep in range(2):
            for j in range(i): K_[i]-=np.sum(K_[i]*K_[j])*K_[j]
        K_[i]/=np.sqrt(np.sum(K_[i]**2))
    p3=np.sum(rr*K_[5])**2+np.sum(rr*K_[6])**2; p5=np.sum(rr*K_[7])**2+np.sum(rr*K_[8])**2; tt_=np.sum(rr*rr)+1e-12; res[5]=p3/tt_; res[6]=(p3+p5)/tt_
    u=(A*A+B*B+F*F+G*G)/2; v=A*G-B*F; q_=np.sqrt(max((u+v)*(u-v),1e-12)); a2=u+q_; a0=np.sqrt(a2); th=np.array([A,B,F,G]); dv=np.array([G,-F,-B,A]); da2=th+(u*th-v*dv)/q_; ga=da2/(2*a0); c=v/a2; gc=(dv-c*da2)/a2; K=Ci[5:9,5:9]
    res[0]=np.sqrt(max(Ci[2,2],0));res[1]=np.sqrt(max(ga@K@ga,0));res[2]=np.sqrt(max(Ci[10,10],0));res[3]=np.sqrt(max(gc@K@gc,0))/np.sqrt(max(1-c*c,1e-6));res[4]=np.sqrt(np.mean(rr*rr))
@njit(parallel=True,cache=False)
def run(star,P,e,ci,w,O,ph,st,t,psi,pf,T0,out):
    for m in prange(len(star)):
        a,b=st[star[m]],st[star[m]+1]
        if b-a<14: continue
        q=psi[a:b];S=np.sin(q);C=np.cos(q);C3=np.cos(3*q);S3=np.sin(3*q);C5=np.cos(5*q);S5=np.sin(5*q);tt=t[a:b]-T0
        for h in range(2): one(S,C,C3,S3,C5,S5,pf[a:b],tt,P[m],e[m],ci[m]*(1-2*h),w[m],O[m],ph[m],out[m,h])
def draw(star,P,e): m=len(star); out=np.full((m,2,7),np.nan); ci=rng.uniform(-1,1,m); w,O=rng.random((2,m))*2*np.pi; ph=rng.random(m); run(star,P,e,ci,w,O,ph,st,t,psi,pf,T0,out); return ci,out
if __name__=='__main__':
    ecl=np.arcsin(np.clip(-np.cos(dec)*np.sin(ra)*np.sin(ob)+np.sin(dec)*np.cos(ob),-1,1)); e0=np.clip(V['eccentricity'],.02,.9); t0=time.time(); print(N,'stars',len(t)/N,'visits per star, span',t.min(),t.max(),flush=True)
    s4=np.repeat(np.arange(N),4); ci,o=draw(s4,V['period'][s4],e0[s4]); gp0=np.nanmedian(o[:,:,0].reshape(N,8),1); ga0=np.nanmedian(o[:,:,1].reshape(N,8),1)       # own period, random orientation: gives the visit noise (dr4 run only)
    nb=len(EDGES)-1; star=np.tile(np.repeat(np.arange(N),nb),nd); step=np.tile(np.arange(nb),N*nd); P=EDGES[step]+(EDGES[step+1]-EDGES[step])*rng.random(len(step)); ci,o=draw(star,P,e0[star]); print('%d orbits x 2, %.0f s'%(len(P),time.time()-t0),flush=True)
    np.savez_compressed(D+f'geom_{rel}_{seed}.npz',edges=EDGES,star=star.astype(np.int32),step=step.astype(np.int16),P=P.astype(np.float32),ci=ci.astype(np.float32),g=o.astype(np.float32),gp0=gp0,ga0=ga0,b=ecl,nv=np.diff(st),**{k:V[k] for k in ('source_id','period','eccentricity','semi_major_axis','semi_major_axis_error','parallax','parallax_error','significance')})
