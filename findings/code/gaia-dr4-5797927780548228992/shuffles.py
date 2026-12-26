"""Highest gain of shuffled copies of the Gaia G data, on the same fine grid as the real search (80 s to 90 min). Fast version of search() in check_period.py, with non-uniform FFTs.  Run in this folder:  uv run --with numpy,finufft python shuffles.py 100   (about 5 to 20 minutes)"""
import sys,time,numpy as np,finufft
z=np.genfromtxt('gaia.csv',delimiter=',',names=True,dtype=None,encoding='utf8'); z=z[z['band']=='G']; m=np.median(z['flux']); y=z['flux']/m-1; t=z['day']-z['day'].mean(); w=1/np.hypot(z['flux_error']/m,.012); n=len(t)
lo,hi,df=16.,1080.,.2/np.ptp(t); N=2**19; C0=np.arange(lo+df*N/2,hi+df*N/2,df*N)
wr=lambda x:(x+np.pi)%(2*np.pi)-np.pi; x1,x2=wr(2*np.pi*df*t),wr(4*np.pi*df*t); E=[(np.exp(2j*np.pi*fc*t),np.exp(4j*np.pi*fc*t)) for fc in C0]
P1=finufft.Plan(1,(N,),2,1e-8,1); P1.setpts(x1); P2=finufft.Plan(1,(N,),1,1e-8,1); P2.setpts(x2)
def top(y,w):
    W=w**2/(w**2).sum(); y=y-(W*y).sum(); yy=(W*y*y).sum(); best=(0,0)
    for fc,(e1,e2) in zip(C0,E):
        a,c=P1.execute(np.array([W*y*e1,W*e1])); d=P2.execute(W*e2); C,Q=c.real,c.imag; cc=.5*(1+d.real)-C*C; ss=.5*(1-d.real)-Q*Q; cs=.5*d.imag-C*Q; A,B=a.real,a.imag; p=(A*A*ss+B*B*cc-2*A*B*cs)/(cc*ss-cs*cs)/yy; i=p.argmax(); best=max(best,(p[i],fc+df*(i-N//2)))
    return -n*np.log(1-best[0]),best[1]
M=int(sys.argv[1]) if len(sys.argv)>1 else 100; t0=time.time(); print('real',top(y,w),N*len(C0),'frequencies',flush=True); rng=np.random.default_rng(11); r=[]
for i in range(M):
    k=rng.permutation(n); r.append(top(y[k],w[k])[0])
    if i%20==19: print(i+1,round(time.time()-t0),'s, highest so far',round(max(r),1),flush=True)
print(M,'shuffles: median %.1f, highest five'%np.median(r),np.round(np.sort(r)[-5:],1))
