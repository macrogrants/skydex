"""Primary analysis and explicitly exploratory repeat-mode decomposition."""
from core import *
from scipy.optimize import minimize_scalar
from numpy.polynomial.legendre import leggauss
import json

GS=components(pairs())
z=d.zHD.to_numpy()
a,b=np.array(cpairs(GS)).T
assert np.all(z[a]==z[b]) and np.all(cal[a]==cal[b])
assert cpairs(GS)==pairs()
# The release VPEC column appears to also include some redshift measurement error.
# A conservative scale derived only from 240 km/s in the low-z limit is tested too.
pure=5/np.log(10)*240/299792.458/z
keep=(z>.01)&~cal
rng=np.random.default_rng(691613)
def subgroups(mask,gs=GS):
    return [g[mask[g]] for g in gs if mask[g].sum()>=2]
def chis(C,gs=GS,y=y):
    D,i,j=contrasts(gs)
    V=C[np.ix_(i,i)]+C[np.ix_(j,j)]-C[np.ix_(i,j)]-C[np.ix_(j,i)]
    v=y[i]-y[j]
    return len(v),v@la.solve(V,v,assume_a='pos')

def fit_contrasts(C,w,gs=GS):
    D,i,j=contrasts(gs)
    V=C[np.ix_(i,i)]+C[np.ix_(j,j)]-C[np.ix_(i,j)]-C[np.ix_(j,i)]
    v=y[i]-y[j]; X=S[i]-S[j]
    W=la.solve_triangular(la.cholesky(V,lower=True),np.eye(len(i)),lower=True)
    A=W@X; k=W@v
    B=la.pinv(A)@W; g=B@v
    l=w@S
    K=l@B
    rank=np.linalg.matrix_rank(A)
    q=k@k
    qoff=np.linalg.norm(A@g)**2
    noise=np.sqrt(K@V@K)
    beta=K@v
    p=np.array([2*min(stats.chi2.cdf(q,len(k)),stats.chi2.sf(q,len(k))),stats.chi2.sf(qoff,rank),2*stats.norm.sf(abs(beta)/noise)])
    iorder=p.argsort()
    adj=np.zeros(3);adj[iorder]=np.maximum.accumulate(np.minimum(p[iorder]*[3,2,1],1))
    res=dict(dof=len(k),q=q,offset_rank=rank,offset_q=qoff,projection_mag=beta,se_mag=noise,
             p_q=p[0],p_offset=p[1],p_proj=p[2],holm_q=adj[0],holm_offset=adj[1],holm_proj=adj[2],
             null_norm=la.norm(l-l@B@X))
    return res,(D,W,V,X,A,B,K,l,v,g)
def primary():
    C=cov(); T=cov('STATONLY')
    _,_,_,w,_=ladder(C)
    result,aux=fit_contrasts(C,w)
    D,W,V,X,A,B,K,l,v,g=aux
    # Alternative calculation uses one fitted magnitude per object with no contrasts.
    r=np.concatenate(GS); E=np.repeat(np.eye(len(GS)),list(map(len,GS)),axis=0)
    Z=np.column_stack([E,S[r]])
    U=la.cholesky(C[np.ix_(r,r)],lower=True)
    fw=lambda M:la.solve_triangular(U,M,lower=True)
    no_survey=la.lstsq(fw(E),fw(y[r]))[0]
    qcheck=np.sum(fw(y[r]-E@no_survey)**2)
    ffx=la.lstsq(fw(Z),fw(y[r]),cond=1.e-10)[0]
    assert abs(qcheck-result['q'])<1e-8
    assert np.max(abs(X@ffx[len(GS):]-X@g))<1e-8
    # Apply one random sign to each whole explosion. Cross-event correlations
    # make this a sensitivity check, not the exact parametric reference.
    N=10000
    labels=np.repeat(np.arange(len(GS)),[len(t)-1 for t in GS])
    perm=v[:,None]*rng.choice([-1,1],(len(GS),N))[labels]
    pq=np.linalg.norm(A@(B@perm),axis=0)**2
    pb=K@perm
    # Repeat the match after randomizing dates across fixed sky locations.
    ii,jj=near(5).T; time=d.PKMJD.to_numpy(); nc=[]
    for _ in range(N):
        t=rng.permutation(time)
        nc.append(np.sum(abs(t[ii]-t[jj])<=5))
    # Draw at observation level on the measured rows, then contrast.
    Urep=D[:,r]@U
    eps=Urep@rng.normal(size=(len(r),N))
    qsim=np.sum((W@eps)**2,axis=0)
    amplitude=.05
    inj=amplitude*l/la.norm(l)
    plus=(D[:,r]@(S[r]@inj))[:,None]+eps
    truth=l@B@X@inj
    recovered=K@plus
    # Empirical false alarms for a 5% test of the projected contrast.
    zcrit=stats.norm.ppf(.975)*result['se_mag']
    tests=dict(known_pair_rms=np.mean((y[a]-y[b])**2)**.5,pair_sd=np.std(y[a]-y[b],ddof=1),
        pairs=len(a),events=len(GS),independent_contrasts=len(v),same_cid=int((d.CID.values[a]==d.CID.values[b]).sum()),
        wide_pairs=len(pairs(30,10)),n_shuffles=N,n_rand_match_max=int(max(nc)),n_rand_match_mean=np.mean(nc),
        n_rand_match_ge=int(np.sum(np.asarray(nc)>=len(a))),n_offset_sign_ge=int(sum(pq>=result['offset_q'])),
        n_projection_sign_ge=int(sum(abs(pb)>=abs(K@v))),fixed_effects_q=qcheck,sim_mean_q=qsim.mean(),
        n_mock_q_le=int(sum(qsim<=result['q'])),mock_offset_false=int(sum(abs(K@eps)>zcrit)),
        injection_target_mag=truth,injection_recovered_mag=recovered.mean(),injection_sd=recovered.std(),
        injection_95_coverage=np.mean(abs(recovered-truth)<=zcrit),injection_detected=int(sum(abs(recovered)>zcrit)))
    (out/'controls.json').write_text(json.dumps(tests,indent=2)+'\n')
    pd.DataFrame(dict(survey=survey,description=[snames[s] for s in survey],ncal=cal@S,nhf=hf@S,
        h0_mag_weight=l,measurable_weight=l@B@X,unidentified_weight=l-l@B@X,
        gauge_fixed_mag=g,se_mag=np.sqrt(np.maximum(0,np.diag(B@V@B.T))),injected_mag=inj)).to_csv(out/'survey.csv',index=False)
    loo=[]
    for j,G in enumerate(GS):
        rr,_=fit_contrasts(C,w,GS[:j]+GS[j+1:])
        loo.append(dict(name=d.CID.iloc[G[0]],first_row=G[0],**rr))
    pd.DataFrame(loo).to_csv(out/'leave_event_out.csv',index=False)
    return tests
def share(C,v):
    out=C.copy()
    out[a,b]+=v[a]*v[b]*(~cal[a]);out[b,a]=out[a,b]
    return out

def audit_stat(key,T):
    # Negative eigenvalue after removing a rank-one common term means that no
    # independent, positive-semidefinite residual can produce this block.
    clean=np.ones(n,dtype=bool)
    for m in ('meyers','lantesion'):clean &= mapping(m)==np.arange(n)
    rec=[]
    for g in subgroups(~cal):
        x,y2=np.array(list(combinations(g,2))).T
        Tg=T[np.ix_(g,g)]
        def worst(v):return la.eigvalsh(Tg-np.outer(v[g],v[g]))[0]
        same=len(set(d.CID[g]))==1
        clean_g=clean[g].all() and same and np.all(T[x,y2]>0) and np.sum(z==z[g[0]])==len(g)
        cap=1/(vpec[g]@la.solve(Tg,vpec[g],assume_a='pos'))
        rec.append(dict(order=key,first_row=g[0],name=d.CID[g[0]],z=z[g[0]],n=len(g),
            n_pairs=len(x),n_zero=int(np.sum(T[x,y2]==0)),same_cid=same,clean=clean_g,
            n_below_printed=int(sum(T[x,y2]<vpec[x]*vpec[y2])),
            n_below_240=int(sum(T[x,y2]<pure[x]*pure[y2])),
            min_eig_print=worst(vpec),min_eig_240=worst(pure),max_fraction=cap))
    return rec

# Flat LCDM. H0 and the absolute magnitude are a single nuisance intercept.
qnode,qwt=leggauss(48)
def cosmos(C,mask=keep,hel=False,verify=False):
    rows=np.where(mask)[0]; zz=z[rows]; yg=y[rows]; ng=len(rows)
    factor=1+(d.zHEL.to_numpy()[rows] if hel else zz)
    k0=(1+zz[:,None]*(qnode+1)*.5)**3-1
    U=la.cholesky(C[np.ix_(rows,rows)],lower=True)
    def white(u):return la.solve_triangular(U,u,lower=True,check_finite=False)
    one=white(np.ones(ng))
    def resid(om):
        dist=zz*.5*factor*((1+k0*om)**(-.5)@qwt)
        v=white(yg-5*np.log10(dist))
        return v-one*(one@v)/(one@one)
    fit=minimize_scalar(lambda om:np.sum(resid(om)**2),bounds=(.05,.8),method='bounded',options={'xatol':1e-10})
    assert fit.success
    df=ng-2; q=fit.fun; rr=resid(fit.x)
    gs=subgroups(mask)
    if not gs: return dict(n=ng,om=fit.x,df=df,q=q,p_lo=stats.chi2.cdf(q,df))
    D,i,j=contrasts(gs)
    assert np.max(abs(factor[np.searchsorted(rows,i)]-factor[np.searchsorted(rows,j)]))<1e-12
    nu,qrep=chis(C,gs)
    if verify:
        # Independently QR project the whitened Hubble residuals into
        # same-event contrast and complementary subspaces.
        Q,_=la.qr((D[:,mask]@U).T,mode='economic')
        assert abs(np.sum((Q.T@rr)**2)-qrep)<1.e-7
        assert abs(np.sum((rr-Q@(Q.T@rr))**2)-(q-qrep))<1.e-7
    rest=df-nu; qc=q-qrep
    f=(qrep/nu)/(qc/rest)
    return dict(n=ng,om=fit.x,df=df,q=q,p_lo=stats.chi2.cdf(q,df),rep_df=nu,rep_q=qrep,rest_df=rest,rest_q=qc,
        rest_p_lo=stats.chi2.cdf(qc,rest),deficit_share=(nu-qrep)/(df-q),f=f,p_f_low=stats.f.cdf(f,nu,rest),
        ratio_lo=f/stats.f.ppf(.975,nu,rest),ratio_hi=f/stats.f.ppf(.025,nu,rest))
def main():
    controls=primary()
    print(controls,flush=True)
    tests=[]; support=[]; allres=[]; crit=[]; ptab=[]
    for key in ('file','meyers','lantesion'):
        C=ordered(key);T=ordered(key,'STATONLY')
        rec=audit_stat(key,T)
        support+=rec
        for lab,M in [('total',C),('stat',T),('shared_240',share(C,pure)),('shared_printed',share(C,vpec)),('shared_printed_stat',share(T,vpec))]:
            low=la.eigvalsh(M,subset_by_index=[0,0])[0]
            if low<=0: print('nonpositive',key,lab,low);continue
            h,se,mb,w,u=ladder(M); bh=ladder(M,hel=False)[0]
            result,_=fit_contrasts(M,w)
            tests.append(dict(order=key,model=lab,H0=h,sigma_H0=se,MB=mb,H0_no_hel=bh,min_eig=low,**result))
            if lab in ('total','shared_240','shared_printed'):
                for hel in ([False,True] if lab=='total' else [False]):
                    allres.append(dict(order=key,model=lab,hel=hel,**cosmos(M,hel=hel,verify=True)))
            clean=[g for g in GS if g[0] in {v['first_row'] for v in rec if v['clean']}]
            for tag,gs in [('calibrator',subgroups(cal)),('noncal',subgroups(~cal)),('all_ladder',subgroups(cal|hf)),
                           ('flow',subgroups(hf)),('low',subgroups((z<.0233)&~cal)),('high',subgroups((z>=.0233)&~cal)),
                           ('clean',clean),('cosmo_clean',[g for g in clean if z[g[0]]>.01]),
                           ('2row', [g for g in GS if len(g)==2]),('cid',components([(i,j) for i,j in pairs() if d.CID[i]==d.CID[j]]))]:
                df,q=chis(M,gs)
                crit.append(dict(order=key,model=lab,subset=tag,n=len(gs),df=df,q=q,p_low=stats.chi2.cdf(q,df)))
        # Deterministic one-curve checks, with original selection retained.
        for name,scores in [('first',np.arange(n)),('last',-np.arange(n)),('lowest_raw',raw)]:
            masks=[]
            for prev in [keep,cal|hf]:
                mask=prev.copy()
                for g in subgroups(prev):
                    mask[g]=False; mask[g[np.argmin(scores[g])]]=True
                masks.append(mask)
            h,se,mb,w,u=ladder(C,mask=masks[1])
            # cosmos with no repeats uses a zero-row contrast matrix.
            allres.append(dict(order=key,model=name,hel=False,H0=h,sigma_H0=se,**cosmos(C,masks[0])))
        ptab.append(pd.DataFrame(dict(order=key,i=a,j=b,cid1=d.CID.values[a],cid2=d.CID.values[b],survey1=d.IDSURVEY.values[a],survey2=d.IDSURVEY.values[b],
            ra=d.RA.values[a],dec=d.DEC.values[a],z=z[a],is_cal=cal[a],is_hf_i=hf[a],is_hf_j=hf[b],dm=y[a]-y[b],vpec2=vpec[a]*vpec[b],v240sq=pure[a]*pure[b],
            Tii=T[a,a],Tjj=T[b,b],Tij=T[a,b],Cij=C[a,b],contrast_variance=C[a,a]+C[b,b]-2*C[a,b])))
    for name,tab in [('fits',tests),('support',support),('cosmo',allres),('subsets',crit)]:
        pd.DataFrame(tab).to_csv(out/(name+'.csv'),index=False)
    pd.concat(ptab).to_csv(out/'pairs.csv',index=False)
    print(pd.DataFrame(tests).iloc[:5].round(5).to_string(index=False))
    print(pd.DataFrame(allres).round(5).to_string(index=False))
if __name__=='__main__':main()
