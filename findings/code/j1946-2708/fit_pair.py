"""The nearest pair, from the two attached tables. Run: uv run --with numpy python fit_pair.py   (seconds)
visits.csv     Gaia DR4 per-visit positions of both stars (A = ...421504, brighter; B = ...421376), along the scan direction, mas from A's place at 2017.5
positions.csv  places of the unsplit light of both stars in other surveys: 'plate' = measured here with measure_plates.py, 'catalogue' = plate catalogues, not used in the fits"""
import csv,math,numpy as np
RA,DE=296.61648830168315,27.13804910739685; C=math.cos(math.radians(DE)); GA,GB=17.47,17.69   # zero point; Gaia G of A and B
R=list(csv.DictReader(open('visits.csv')))
def get(s): return np.array([[float(r[k]) for k in('years_from_2017.5','scan_angle_deg','parallax_factor','position_mas')] for r in R if r['star']==s]).T
def fit(s,curved):
    t,a,pf,w=get(s); S,K=np.sin(np.radians(a)),np.cos(np.radians(a)); c=[pf,S,K,S*t,K*t]+([S*t*t/2,K*t*t/2] if curved else []); A=np.column_stack(c)
    rng=np.random.default_rng(0); best=(1e9,None)                                   # some visits belong to the other star: start from the fit with the smallest median miss
    for _ in range(3000):
        i=rng.choice(len(t),A.shape[1]+2,replace=False); p=np.linalg.lstsq(A[i],w[i],rcond=None)[0]; q=np.median(abs(w-A@p))
        if q<best[0]: best=(q,p)
    k=abs(w-A@best[1])<max(9*best[0],1.5)
    for _ in range(10): p=np.linalg.lstsq(A[k],w[k],rcond=None)[0]; r=w-A@p; k=abs(r)<max(6*np.median(abs(r[k])),.5)
    rms=math.sqrt((r[k]**2).sum()/(k.sum()-A.shape[1])); return p,np.sqrt(np.diag(np.linalg.inv(A[k].T@A[k])))*rms,rms,k
if __name__=='__main__':
    P={}
    for curved in(False,True):
        print('\npath with acceleration' if curved else 'straight path plus parallax')
        for s in 'AB':
            p,e,rms,k=P[s]=fit(s,curved); print(f' star {s}: {k.sum()} of {len(k)} visits kept, scatter {rms:.2f} mas; parallax {p[0]:.2f} +- {e[0]:.2f} mas; motion ({p[3]:.1f}, {p[4]:.1f}) mas/yr'+(f'; acceleration ({p[5]:+.2f} +- {e[5]:.2f}, {p[6]:+.2f} +- {e[6]:.2f}) mas/yr2' if curved else ''))
        d=P['B'][0]-P['A'][0]; e=np.hypot(P['A'][1],P['B'][1]); sep=math.hypot(d[1],d[2]); print(f' B minus A: ({d[1]:.1f}, {d[2]:.1f}) mas, {sep:.0f} mas apart; relative motion ({d[3]:.2f}, {d[4]:.2f}) mas/yr')
    u=d[1:3]/sep; al=d[5:7]@u; ea=math.hypot(e[5]*u[0],e[6]*u[1]); plx=27.67; au=sep/plx; v=math.hypot(d[3],d[4])/plx
    print(f'\nat {1000/plx:.1f} pc: {au:.2f} AU apart on the sky, relative speed {4.74*v:.1f} km/s; acceleration along the line between them {al:+.2f} +- {ea:.2f} mas/yr2 (minus = towards each other)')
    lim=max(-al,0)+3*ea
    for s,o in('AB','BA'):   # which visits were dropped: distance between the two stars along the scan
        t,a,pf,w=get(s); z=lambda q: q[0]*pf+np.sin(np.radians(a))*(q[1]+q[3]*t)+np.cos(np.radians(a))*(q[2]+q[4]*t); own,oth=fit(s,False),fit(o,False)[0]; gap=abs(z(oth)-z(own[0])); keep=own[3]
        print(f' star {s}: dropped {(~keep&(gap<100)).sum()} of the {(gap<100).sum()} visits with the stars under 100 mas apart along the scan, and {(~keep&(gap>=100)).sum()} of the other {(gap>=100).sum()}')
    for M in(1.0,1.2,1.4):
        pull=39.478*M/au**2*plx; print(f' total mass {M} suns: pull expected if really {au:.0f} AU apart {pull:.0f} mas/yr2; none above {lim:.2f} seen (3 sigma), so more than {(39.478*M*au*plx/lim)**(1/3):.0f} AU; bound, so less than {2*39.478*M/v**2:.0f} AU')
    r=(39.478*1.2*au*plx/lim)**(1/3); print(f' chance of a line of sight this close to end-on, for one pair: {100*(1-math.sqrt(1-(au/r)**2)):.0f}%')
    print('\nthe same star in other surveys')
    fa,fb=10**(-.4*GA),10**(-.4*GB); w=fb/(fa+fb); A,B=fit('A',False)[0],fit('B',False)[0]; x0,y0,mx,my=[(1-w)*A[i]+w*B[i] for i in(1,2,3,4)]; Q=list(csv.DictReader(open('positions.csv')))
    print(f' light centre in Gaia: motion ({mx:.0f}, {my:.0f}) mas/yr'); T=[];X=[];Y=[];E=[];K=[]
    for q in Q:
        t=float(q['epoch'])-2017.5; x=(float(q['ra_deg'])-RA)*C*3.6e6; y=(float(q['dec_deg'])-DE)*3.6e6; o=lambda a,b: math.hypot(x-x0-a*t,y-y0-b*t)/1000
        print(f"  {q['survey']:38s}{q['epoch']:>9s}: {o(mx,my):5.2f} arcsec from Gaia's path (its error {q['error_arcsec']}); {o(0,0):5.2f} from the 2017.5 place; path turned by 90, 180, 270 deg: {o(-my,mx):.1f}, {o(-mx,-my):.1f}, {o(my,-mx):.1f}")
        T.append(t);X.append(x);Y.append(y);E.append(1000*float(q['error_arcsec']));K.append(q['kind'])
    T,X,Y,E,K=map(np.array,(T,X,Y,E,K))
    for lab,k in(('the six plates and five electronic surveys',K!='catalogue'),('the five electronic surveys, 2003 to 2013',K=='electronic')):
        a=np.c_[np.ones(k.sum()),T[k]]/E[k][:,None]; c=np.linalg.inv(a.T@a); print(f'  motion from {lab}, without Gaia: ({(c@a.T@(X[k]/E[k]))[1]:.0f}, {(c@a.T@(Y[k]/E[k]))[1]:.0f}) +- {math.sqrt(c[1,1]):.0f} mas/yr')
