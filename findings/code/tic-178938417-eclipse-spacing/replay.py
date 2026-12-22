"""Use supplied derived photometry to remeasure the coverage-only timing test."""
from spacing import *
a=pd.read_csv(out/'windows.csv'); gaps=[]
for (s,n),g in a.groupby(['s','n']):
    ans={}
    for k,h in g.groupby('k'):
        ans[k]=estimate(h.dt.to_numpy(),1+h.rel.to_numpy(),k,0.,False)
    gaps.append((s,n,2.53+ans['A']-ans['B']))
d=pd.DataFrame(gaps,columns=['sector','cycle','gap'])
baseline=pd.read_csv(out/'coverage.csv')
assert len(d)==len(baseline)==19
assert np.allclose(d.gap,baseline.gap_days,rtol=0,atol=1e-6)
print('Coverage-only late minus S32, minutes',1440*(d[d.sector>=106].gap.median()-d[d.sector==32].gap.median()))
def calc(b):
    v=b[b.kind!='other'].pivot(index=['sector','cycle'],columns='kind',values='center').dropna()
    return (v.A-v.B).rename('sep').reset_index()
m=pd.read_csv(out/'pairs.csv');raw=pd.read_csv(out/'raw.csv');e=pd.read_csv(out/'events.csv')
for col,name in [('free',raw),('weighted',e)]:
    assert np.allclose(m[col],m.merge(calc(name),on=['sector','cycle']).sep,atol=2e-8,rtol=0)
assert np.isclose((m[m.sector>=106].free.median()-m[m.sector==32].free.median())*1440,23.6553,atol=.001)
report(m,pd.read_csv(out/'injections.csv'))
j=pd.read_csv(out/'tests.csv')
for k,h in j.groupby('clock'):
    print(k,len(h),sum(h.depth>2000),sum(h.sap>2000))
print('Largest reference-centroid separation (pix)',pd.read_csv(out/'pixels.csv').ref_offset_pix.max())
print('Primary linear fit',fitg(e[e.kind=='A']))
print('Survey context',pd.read_csv(out/'survey.csv').query("subset=='all' and clock=='integer'").to_string(index=False))
