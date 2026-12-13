from test import *
from pixels import run
import pandas as pd
_,f,g,p=targets['czev']
a=run(root/'s1751.zip',f,g,87.12292,29.79228)
print('sector',*a[1:],'ratio',a[5]/a[4],'day SNR',a[5]/a[11])
z=pd.read_csv(root.parent/'fifth/dr24.csv')
z=z[(z.filtercode=='zi')&(z.magerr>0)&(z.magerr<.06)&(z.catflags==0)].drop_duplicates('expid')
print('i',calc(z.hjd.values-2456999.9992,-1000*(z.mag-z.groupby('oid').mag.transform('median')).values,f,g,p))
