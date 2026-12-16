"""Offline replay. Pass --full to include the slower trajectory and error checks."""
from pathlib import Path
import argparse,os,subprocess,sys
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS']:
    os.environ[k]='1'
os.environ['MPLBACKEND']='Agg'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import pandas as pd
from conservation import BASE, load, test

def catalog(folder):
    g=load()
    y=test(g)
    e=pd.read_csv(folder/'errors_1024.csv')
    n=pd.read_csv(folder/'nominal.csv')
    f=pd.read_csv(folder/'fine.csv')
    s=pd.read_csv(folder/'substitutions.csv')
    c=pd.read_csv(folder/'clusters.csv').query('cut==0.8')
    r=g[['row','source_id','host','label','pesc','tesc','dmin','dv']].copy()
    for b in [y,e,n,f,s]:
        assert (g.row==b.row).all() and (g.source_id==b.source_id).all()
    r['linear_rv']=n.rv
    for k in ['mw','log']:
        assert (n[k+'_pass']==f[k+'_pass']).all()
        flag=y[k+'_margin']>1e-5
        assert not (flag&n[k+'_pass']).any()
        r[k+'_margin']=y[k+'_margin']
        r[k+'_fixed_pass']=n[k+'_pass']
    r['excluded_both']=y.joint
    r['n_excluded_1024']=e.joint
    r['n_linear_1024']=e.linear
    r['n_both_1024']=e.both_reselected_excluded
    r['dr4_star_flag']=s.dr4_corr.astype('Int64')
    r=r.merge(c[['row','n_ast','n_rv','excluded','boot_excluded']],how='left',on='row',
              validate='one_to_one').rename(columns={'excluded':'dr4_members_flag'})
    for k in ['n_ast','n_rv','boot_excluded']:
        r[k]=r[k].astype('Int64')
    r.to_csv(folder/'catalog.csv',index=False)
    a=pd.read_csv(folder/'by_draw.csv')
    for k in ['mw','log']:
        q=pd.read_csv(folder/('mc-'+k+'.csv'))
        assert a[['row','draw','linear']].equals(q[['row','draw','linear']])
        a[k]=q[k+'_joint']
        assert not (a[k]&(a[k+'_margin']>1e-5)).any()
    a['overlap']=a.mw&a.log
    tbl=a.groupby('draw')[['linear','mw','log','overlap','joint']].sum()
    tbl.to_csv(folder/'counts_128.csv')
    print('Medians over 128 joint draws',tbl.median().to_dict())
    print('Nominal common exclusions',sum(y.joint),'at >=99% of 1024 draws',sum(y.joint&(e.joint>=.99*1024)))
    return r

def run(out,full):
    out=out.resolve()
    if out==BASE:raise ValueError('Use a separate output directory')
    out.mkdir(exist_ok=True,parents=True)
    def go(file,*args):
        subprocess.run([sys.executable,'-B',str(BASE/(file+'.py')),*map(str,args)],check=True)
    go('conservation',out/'limits.csv')
    go('checks',out/'substitutions.csv')
    go('figure',out/'figure.png')
    if full:
        go('clusters',out/'clusters.csv')
        go('uncertainty',1024,out)
        go('uncertainty',128,out)
        go('orbit_audit','--out',out/'nominal.csv')
        go('orbit_audit','--step',.125,'--out',out/'fine.csv')
        go('orbit_audit','--future','--out',out/'future.csv')
        go('orbit_audit','--models','m17','--out',out/'m17.csv')
        go('injections',out/'simulation.csv')
        for key in ['mw','log']:
            go('orbit_audit','--draws',128,'--models',key,'--out',out/('mc-'+key+'.csv'))
        r=catalog(out)
        if (BASE/'catalog.csv').exists():
            pd.testing.assert_frame_equal(pd.read_csv(BASE/'catalog.csv'),pd.read_csv(out/'catalog.csv'),rtol=1e-8,atol=1e-7)
    print('Replay checks passed.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--full',action='store_true')
    p.add_argument('--out',type=Path,default=Path('replay'))
    a=p.parse_args()
    run(a.out,a.full)
