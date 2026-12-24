import pandas as pd
s=pd.read_parquet('flares.parquet').sort_values('psnr',ascending=False).reset_index(drop=True); r=pd.read_parquet('obj.parquet')
k=(r.pb!='y')&(r.sig>4)&(r.ratio>2)&(s.thalf<60); print('rule keeps',k.sum()); print('eye rejects still in',r[k&r.eye].n.tolist(),' newly dropped',r[~k&~r.eye].n.tolist())
s['sheet_n']=s.index; s=s[k]; print(s.groupby([pd.cut(s.b.abs(),[0,5,10,15,30,90]),'cls'],observed=True).size().unstack(fill_value=0)); print('half-fade',s.thalf.median(),'red',(s.cls=='red').sum()); s.to_parquet('flares2.parquet')
