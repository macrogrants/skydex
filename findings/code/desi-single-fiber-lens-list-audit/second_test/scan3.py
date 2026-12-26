# for rows where one object may be enough: is z_f a real minimum once light at z_s is allowed? chi2 of [galaxy templates at z] + [quasar templates and lines at z_s] for all z from 0 to 1.75
import sys; sys.path.insert(0,'code')
from single3 import *
P=pickle.load(open('out/all.pkl','rb')); R3={}; [R3.update(pickle.load(open(f,'rb'))) for f in glob.glob('out/s3_*_2.pkl')]; s,d=spectra(); w=d['wave']; Z=np.exp(np.arange(np.log(1.002),np.log(2.75),0.0010))-1; out={}
ids=[i for i in sorted(R3) if R3[i][0][0]>-200 and P[i]['chi_pair']-R3[i][0][4]>50 and i%2==int(sys.argv[1])]; print(len(ids),flush=True)
for i in ids:
    o=P[i]; iv=d['ivar'][i].astype(float)/o['k']; sq=np.sqrt(iv); y=d['flux'][i]*sq; D,n,zs,e=R3[i][0][:4]
    X=np.vstack([(lambda q:q/np.abs(q).max(1)[:,None])(TQ(zs,w,.68)*red(w,zs,e)),E2(zs,w,.68)])*sq; X=X[np.abs(X).max(1)>1e-9]; q0,r0=np.linalg.qr(X.T); q0=q0[:,np.abs(np.diag(r0))>1e-8*np.abs(np.diag(r0)).max()]; y1=y-q0@(q0.T@y); base=y1@y1; c=np.empty(len(Z))
    for j,z in enumerate(Z):
        t=T(z,w)*sq; t=t/np.sqrt((t**2).sum(1))[:,None]; t=t-(t@q0)@q0.T; A=t@t.T+1e-8*np.eye(10); b=t@y1; c[j]=base-b@np.linalg.solve(A,b)
    nf=np.abs(Z-o['zf'])<.004*(1+o['zf']); ns=np.abs(Z-zs)<.004*(1+zs); ot=~nf&~ns; k=np.where(ot)[0][c[ot].argmin()]; out[i]=dict(D3=D,rd=n,zs=zs,e=e,base=base,cf=c[nf].min(),cs=c[ns].min(),co=c[k],zo=Z[k]); v=out[i]
    print(i,o['name'],f"zf={o['zf']:.4f} zb={o['zb']:.4f} D3={D:.0f} {n} zs={zs:.4f} E={e} | source light only {base:.0f}, +gal at zf {v['cf']:.0f}, at zs {v['cs']:.0f}, best other {v['co']:.0f} (z={v['zo']:.3f}) | DR1 z {float(d['z'][i]):.4f}",flush=True)
pickle.dump(out,open(f'out/scan3_{sys.argv[1]}.pkl','wb'))
