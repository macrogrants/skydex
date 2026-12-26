"""If the AstroSat N242W light (27.16 mag) is real, how bright must the same light be in Hubble's F225W?  Linear programme over every non-negative spectrum, and simple spectra.  Filter curves: SVO Filter Profile Service."""
import numpy as np; from scipy.optimize import linprog
g=np.arange(1700,3700,5.); rd=lambda f:np.interp(g,*np.loadtxt('dl/aux/'+f).T,left=0,right=0)
N=rd('svo_UVIT_N242W.dat'); A=(rd('svo_HST_WFC3_UVIS1.F225W.dat')+rd('svo_HST_WFC3_UVIS2.F225W.dat'))/2; B=rd('svo_HST_WFC3_UVIS1.F275W.dat'); C=(rd('svo_HST_WFC3_UVIS1.F336W.dat')+rd('svo_HST_WFC3_UVIS2.F336W.dat'))/2
W=lambda T:T/g/np.sum(T/g)   # weights for the photon-count mean of f_nu
f=lambda m:10**(-.4*(m-27.16)); mag=lambda q:27.16-2.5*np.log10(q); piv=lambda T:np.sqrt(np.sum(T*g)/np.sum(T/g))
for n,T in (('N242W',N),('F225W',A),('F275W',B),('F336W',C)): print(n,f'pivot {piv(T):.0f} A, half of the counts between {np.interp(.25,np.cumsum(W(T)),g):.0f} and {np.interp(.75,np.cumsum(W(T)),g):.0f} A')
print('share of N242W counts of a flat f_nu source below 2000 A: %.3f, above 3000 A: %.3f'%(W(N)[g<2000].sum(),W(N)[g>3000].sum()))
for lo in (2000,2050):
    k=g>=lo
    for nm,b75,b36 in (('no other limit',None,None),("the paper's own F275W 28.32 and F336W 28.52",28.32,28.52),('F275W < 28.8 (about our 3-sigma limit, r=0.2) and F336W < 30',28.8,30.)):
        Aub=[];bub=[]
        if b75: Aub=[W(B)[k],W(C)[k]]; bub=[f(b75),f(b36)]
        r=linprog(W(A)[k],A_ub=Aub or None,b_ub=bub or None,A_eq=[W(N)[k]],b_eq=[1.],bounds=(0,None)); x=r.x; print(f'any non-negative spectrum above {lo} A, {nm}: faintest possible F225W {mag(r.fun):.2f} mag ({r.fun:.2f} of the N242W flux density); spectrum then sits at',g[k][x>1e-6*x.max()][:6]) if r.status==0 else print(lo,nm,'impossible',r.message)
for al in (-2,0,2,4,-6,-10):   # f_nu ~ lambda^al ; the paper: f_lambda ~ lambda^-2.3 -> f_nu ~ lambda^-0.3 before intergalactic absorption
    s=(g/2400)**al; q=lambda T:np.sum(W(T)*s); print(f'f_nu ~ lambda^{al:+d}: F225W {mag(q(A)/q(N)):.2f}, F275W {mag(q(B)/q(N)):.2f}, F336W {mag(q(C)/q(N)):.2f}')
# power law through the paper's three points
x=np.log([2418.,2704,3355]); y=-.4*np.array([27.16,28.32,28.52])*np.log(10); al=np.polyfit(x,y,1)[0]; print('slope of f_nu through the three published points: %.1f'%al)
for al in (-7,-8.,-9): s=(g/2400)**al; q=lambda T:np.sum(W(T)*s); print(f'f_nu ~ lambda^{al}: F225W {mag(q(A)/q(N)):.2f}, F275W {mag(q(B)/q(N)):.2f}, F336W {mag(q(C)/q(N)):.2f}')
