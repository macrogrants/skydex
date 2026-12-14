"""Re-evaluate the earlier diagnostic from target-only tables, without downloads."""
import pandas as pd,numpy as np
from fitold import fit
f=pd.read_csv("fit57.csv")
d=pd.read_csv("light57.csv")
p=pd.read_csv("frame.csv")
z=pd.read_csv("receipt.csv")
assert len(z)==62 and z.status.eq("ok").all() and set(z.key)==set(p.key)
for m in f.query("primary and selection=='main'").itertuples():
    b=d[(d.epoch==m.epoch)&(d.selection==m.selection)&(d.method==m.method)&(d['mask']==m.mask)].merge(p,on=['epoch','i'],validate='one_to_one')
    assert len(b)==(p.epoch==m.epoch).sum()
    assert abs(b.t-(b.mjd-61361.67598699074)).max()*86400<5
    tm=z.set_index('key').loc[b.key].t.values
    r=fit(tm,b.corrected.values,b.chip.values,b.group.values,m.rate,m.peak)
    for k in ('n','n_groups','amp','se'):
        np.testing.assert_allclose(r[k],getattr(m,k),rtol=1.e-5,atol=1.e-6)
    if m.mask=="main": print(m.epoch,m.method,r['n'],r['n_groups'],r['amp'],r['se'])
