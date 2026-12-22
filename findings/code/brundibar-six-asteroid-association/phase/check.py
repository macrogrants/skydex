"""Illustrative 5D single-linkage calculation for six objects. Python 3, standard library."""
import csv
from itertools import combinations
from math import sqrt,pi
from pathlib import Path

here = Path(__file__).resolve().parent
rows = list(csv.DictReader((here/'inputs.csv').open()))
ids = [r['id'] for r in rows]
grid = [i/10 for i in range(101)]
cut = 10
def coefficients(triple,phase,rates,scale):
    """For each pair d^2(t) = A t^2 + B t + C for positive lookback t in Myr."""
    for u,v in combinations(rows,2):
        def diff(key):
            return float(u[key])-float(v[key])
        a = (float(u[triple+'a'])+float(v[triple+'a']))/2
        factor = 30000**2/a
        d3sq = factor*(1.25*(diff(triple+'a')/a)**2+
                       2*(diff(triple+'e')**2+diff(triple+'sini')**2))
        A,B,C = 0.,0.,d3sq
        for angle,rate in [('peri','g'),('node','s')]:
            offset = (diff(phase+angle)+180)%360-180
            slope = -diff(rates+rate)*1e6/3600
            # No pairwise angle reaches the +/-180 degree cut in this sample.
            assert max(abs(offset+slope*t) for t in (0,10))<180
            k = factor*1e-7*scale**2
            A += k*slope*slope
            B += k*2*slope*offset
            C += k*offset**2
        yield (u['id'],v['id']),(A,B,C),d3sq

def evaluate(edges,t):
    """Kruskal merges. Earliest links that give components of at least five and six."""
    groups = {i:{i} for i in ids}
    limits = {}
    for d,u,v in sorted((sqrt((A*t+B)*t+C),u,v) for (u,v),(A,B,C),_ in edges):
        if groups[u] == groups[v]: continue
        g = groups[u]|groups[v]
        for i in g: groups[i] = g
        for n in (5,6):
            if len(g)>=n and n not in limits: limits[n]=(d,t,sorted(g,key=int))
    return limits

def critical_times(edges):
    """Between pairwise crossings the limiting edge is fixed. Test all
    crossings, all quadratic minima, and both endpoints to check the grid."""
    times = {0.,10.}
    polys = [q for _,q,_ in edges]
    for A,B,C in polys:
        if A: times.add(-B/(2*A))
    for f,g in combinations(polys,2):
        a,b,c = [x-y for x,y in zip(f,g)]
        if not a:
            if b: times.add(-c/b)
        elif b*b>=4*a*c:
            for s in (1,-1): times.add((-b+s*sqrt(b*b-4*a*c))/(2*a))
    return [t for t in times if 0<=t<=10]

def timestring(ts):
    if not ts: return 'none'
    if len(ts)==len(grid): return 'all'
    return ' '.join(f'{t:.1f}' for t in ts)

def run():
    models = [('PDS','','',''),('AstDyS','A_','','A_'),('forward','','','forward_'),
              ('backward_4Myr','','fit_','fit_')]
    with (here/'summary.csv').open('w') as fp, (here/'links.csv').open('w') as fl:
        wr=csv.writer(fp,lineterminator='\n')
        wr.writerow('model units d3 d5_now_six grid_six grid_t6 continuous_six continuous_t6 grid_five_or_more grid_t5 t_under10_five_or_more t_under10_six excluded_from_five'.split())
        links=csv.writer(fl,lineterminator='\n')
        links.writerow('i j d3_mps min_d5_deg_mps min_t_Myr d5_deg_3.3Myr d5_deg_4.4Myr'.split())
        for name,triple,phase,rates in models:
            d3=evaluate(list(coefficients(triple,phase,rates,0)),0)[6][0]
            for units,scale in [('deg',1),('rad',pi/180)]:
                edges=list(coefficients(triple,phase,rates,scale))
                tests=[evaluate(edges,t) for t in grid]
                six,t6,_ = min(q[6] for q in tests)
                c6,ct,_ = min(evaluate(edges,t)[6] for t in critical_times(edges))
                five,t5,_ = min(q[5] for q in tests)
                passes = {n:[q[n][1] for q in tests if q[n][0]<cut] for n in (5,6)}
                excluded = sorted(set(i for q in tests if q[5][0]<cut<=q[6][0] for i in set(ids)-set(q[5][2])))
                wr.writerow([name,units,round(d3,5),round(tests[0][6][0],5),round(six,5),t6,
                             round(c6,5),round(ct,6),round(five,5),t5,
                             timestring(passes[5]),timestring(passes[6]),' '.join(excluded)])
                if name=='PDS' and units=='deg':
                    for (u,v),(A,B,C),d3sq in edges:
                        t=min(10,max(0,-B/(2*A)))
                        def dist(x): return sqrt((A*x+B)*x+C)
                        links.writerow([u,v,*[round(x,5) for x in (sqrt(d3sq),dist(t),t,dist(3.3),dist(4.4))]])
if __name__=='__main__': run()
