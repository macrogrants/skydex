"""Recheck measurements from frozen tables or from IRSA cutouts."""
from pathlib import Path
import sys,subprocess
import numpy as np,pandas as pd
def run(script):subprocess.run([sys.executable,script+'.py'],check=True)
if __name__=='__main__':
    base=pd.concat([pd.read_csv('detector'+str(i)+'.csv') for i in range(1,7)],ignore_index=True)
    def order(t):return t.sort_values(['file','star']).reset_index(drop=True)
    if '--images' in sys.argv:
        run('archive');run('measure')
        pd.testing.assert_frame_equal(order(pd.read_csv('flux.csv')),order(base),rtol=1e-5,atol=1e-5)
        old=pd.read_csv('apertures.csv')
        run('aperture')
        pd.testing.assert_frame_equal(order(old),order(pd.read_csv('apertures.csv')),rtol=1e-5,atol=1e-5)
    else:
        base.to_csv('flux.csv',index=False,float_format='%.9g')
    before=pd.read_csv('summary.csv')
    assert len(base)==10923 and sum(base.star==0)==349
    run('compare');run('diagnostics');run('common')
    after=pd.read_csv('summary.csv')
    pd.testing.assert_frame_equal(before,after,rtol=1e-5,atol=1e-5)
    p=after.query('d==1 and i==0')
    assert p.n.tolist()==[19,19] and p.same.tolist()==[18,19] and p.larger.tolist()==[0,0]
    assert np.allclose(p.change,[-.3362718,-.2819193],atol=.00001)
    run('figure')
    print('Matched comparisons verified.')
