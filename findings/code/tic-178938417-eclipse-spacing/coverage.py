"""Alternative selection based only on coverage of a single ephemeris."""
from spacing import *
def test():
    rows=[]
    for s in slist:
        t,y=readraw(s)
        for n in range(490):
            # One approximate ephemeris and exactly the same separation everywhere.
            c=1442.996+5.97535*n
            if not t[0]<c<t[-1]:continue
            a=estimate(t,y,'A',c,False);b=estimate(t,y,'B',c-2.53,False)
            if np.isfinite(a+b):rows.append([s,n,a,b,a-b,1440*(a-b-2.53)])
    q=pd.DataFrame(rows,columns='sector cycle t_A t_B gap_days offset_min'.split())
    q.to_csv(out/'coverage.csv',index=False,float_format='%.9f')
    print(q.groupby('sector').offset_min.agg(['size','min','median','max']).round(2))
    print('coverage change',q[q.sector>=106].offset_min.median()-q[q.sector==32].offset_min.median())
if __name__=='__main__':test()
