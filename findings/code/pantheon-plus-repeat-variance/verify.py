"""Regression checks against saved inputs and main scientific claims."""
import pandas as pd
import json
from pathlib import Path
r=Path(__file__).resolve().parent/'results'
table=lambda f:pd.read_csv(r/(f+'.csv'))
x=table('cosmo').iloc[0]
assert x.n==1580 and x.df==1578 and abs(x.q-1387.099)<.001
assert x.rep_df==122 and x.rest_df==1456 and abs(x.rep_q-31.217835)<1.e-5
assert abs(x.q-x.rep_q-x.rest_q)<1.e-7
assert .475<x.deficit_share<.476 and .274<x.f<.275
t=table('fits')
assert abs(t.iloc[0].H0-73.529)<.001
assert abs(t.iloc[0].q-52.577122)<.00001
assert (t.min_eig>0).all()
fs=table('support')
for o in ['meyers','lantesion']:
    s=fs[fs.order==o]
    assert len(s)==111 and s.n_pairs.sum()==156 and s.n_zero.sum()==13
    assert (s.min_eig_print<0).sum()==22 and (s.min_eig_240<0).sum()==9
    assert (s.clean & (s.min_eig_240<0)).sum()==6
    assert s.n_below_printed.sum()==81
    g=t[t.order==o].set_index('model')
    assert -.05<g.loc['shared_printed'].H0-g.loc['total'].H0<-.03
s=fs[fs.order=='lantesion']
phot=table('photometry_pairs')
confirmed=phot[(phot.survey1!=phot.survey2)&(phot.separate_a>0)&(phot.separate_b>0)]
assert set(s[s.min_eig_print<0].first_row)==set(confirmed.first_row)
assert (table('photometry').N==table('photometry').Nheader).all()
assert table('leave_event_out').p_q.max()<3e-18
assert json.loads((r/'followup.json').read_text())['control_le']==0
print('Verified both decompositions, all row maps, control samples, and the H0 sensitivity range.')
