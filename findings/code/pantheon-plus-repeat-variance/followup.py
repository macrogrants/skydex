"""Additional empirical controls and numerical invariance checks for the catalog audit."""
from audit import *
import hashlib, json

def experiment():
    rng=np.random.default_rng(517901)
    C=cov()
    # Use a single pair from each repeat event in the Keeley selection.
    gs=subgroups(keep)
    pairs1=np.array([g[:2] for g in gs])
    i,j=pairs1.T
    groups=np.concatenate(gs)
    singleton=keep.copy();singleton[groups]=False
    pool=np.flatnonzero(singleton)
    # Hubble residuals computed identically for the two classes, arbitrary zero point.
    zint=1+(qnode+1)*z[:,None]*.5
    model=5*np.log10((1+z)*z*.5*((1+.33*(zint**3-1))**(-.5)@qwt))
    residual=y-model
    def pair_q(i,j):
        V=C[np.ix_(i,i)]+C[np.ix_(j,j)]-C[np.ix_(i,j)]-C[np.ix_(j,i)]
        v=residual[i]-residual[j]
        return v@la.solve(V,v,assume_a='pos')
    q=pair_q(i,j)
    # Preserve the first curve of each event. Replace each second curve by a
    # distinct singleton with similar log redshift and quoted marginal error.
    # No use of brightness residuals to select controls. Each is a diagnostic,
    # since quasirandom rematching does not generate independent universes.
    dz=np.abs(np.log(z[j,None]/z[None,pool]))
    err=np.sqrt(C.diagonal())
    ds=np.abs(np.log(err[j,None]/err[None,pool]))
    score=(dz/.25)**2+(ds/.25)**2
    rank=np.argsort(score,axis=1)
    trials=[]
    for k in range(1000):
        selected=np.zeros(len(i),int)
        used=np.zeros(len(pool),bool)
        for x in rng.permutation(len(i)):
            inds=rank[x,:len(i)+5]
            val=inds[~used[inds]][rng.integers(5)]
            selected[x]=pool[val]
            used[val]=True
        assert len(np.unique(selected))==len(selected)
        trials.append((k,pair_q(i,selected),np.median(abs(np.log(z[j]/z[selected]))),
           np.median(abs(np.log(err[j]/err[selected])))))
    tab=pd.DataFrame(trials,columns=['trial','chi2','median_abs_dlogz','median_abs_dlogsigma'])
    tab.to_csv(out/'singleton_trials.csv',index=False)
    res=dict(n=len(i),q=q,control_min=tab.chi2.min(),control_med=tab.chi2.median(),control_max=tab.chi2.max(),
        control_le=int(sum(tab.chi2<=q)),median_logz=tab.median_abs_dlogz.median(),median_logsigma=tab.median_abs_dlogsigma.median())
    # Independent two-row block test, using the error on the mean rather
    # than eigenvalues. No common term can exceed the variance of the mean.
    T=ordered('lantesion','STATONLY')
    cases=[]
    for g in subgroups(~cal):
        p=g[0]
        cases.append([p,d.CID[p],z[p],len(g),np.mean(T[np.ix_(g,g)]),np.mean(vpec[g])**2,np.mean(pure[g])**2])
    df=pd.DataFrame(cases,columns=['first_row','name','z','N','mean_variance','shared_printed','shared_240'])
    df.to_csv(out/'mean_variance.csv',index=False)
    res['means_lt_printed']=int(sum(df.mean_variance<df.shared_printed))
    res['means_lt_240']=int(sum(df.mean_variance<df.shared_240))
    # Whole-event jackknife of the exploratory repeat statistic on 1580 rows.
    rows=[]
    for remove in ('file','meyers','lantesion'):
        mat=ordered(remove)
        for ix,g in enumerate(gs):
            nu,val=chis(mat,gs[:ix]+gs[ix+1:])
            rows.append(dict(order=remove,omit=d.CID[g[0]],nu=nu,chi2=val,ratio=val/nu))
    pd.DataFrame(rows).to_csv(out/'cosmo_jackknife.csv',index=False)
    # Simulated shared-scale null, varying overall error scale cancels from F.
    ratio=pd.read_csv(out/'cosmo.csv').iloc[0]
    draws=rng.f(ratio.rep_df,ratio.rest_df,100000)
    res['n_f_le']=int(sum(draws<=ratio.f))
    res['sim_f_95pct']=np.quantile(draws,[.025,.975]).tolist()
    # Multiple indicators of identity quality.
    res['samesky_different_id']=int(sum(d.CID.values[a]!=d.CID.values[b]))
    res['one_survey']=int(sum(idx[a]==idx[b]))
    res['projected_df_pct']=100*ratio.rep_df/ratio.df
    res['expected_2002ha']=(pure[136]**2)
    print(res)
    (out/'followup.json').write_text(json.dumps(res,indent=2)+'\n')

if __name__=='__main__':experiment()
