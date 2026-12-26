"""How the 42 pairs were chosen, from three archive tables (the queries are in queries.adql; save the answers as parquet under the names below).
Run: uv run --with numpy,polars python select_pairs.py resolved_pairs.parquet comparison.parquet dr3.parquet     (seconds)
Prints the number of pairs left after each step, compares the result with pairs.csv and writes every pair that passes the quality cuts, with its fate, to all_pairs.csv"""
import sys,csv,math,numpy as np,polars as pl
F=sys.argv[1:4]; YR2=4*np.pi**2; SUNS=1.2
# single white dwarfs: 1st, 50th and 99th percentile of absolute G along BP-RP, and G-RP against BP-RP
s=pl.read_parquet(F[1]).with_columns(M=pl.col('phot_g_mean_mag')+5*pl.col('parallax').log10()-10).filter((pl.col('phot_bp_n_obs')>12)&(pl.col('ruwe')<1.2)&(pl.col('M')>3.25*pl.col('bp_rp')+9.63))
w=s.filter(pl.col('parallax')>12); X,Y=w['bp_rp'].to_numpy(),w['M'].to_numpy(); grid=np.arange(-.5,1.9,.05); near=lambda g:Y[abs(X-g)<.08]
L=np.array([[np.percentile(near(g),p) if len(near(g))>15 else np.nan for p in(1,99)] for g in grid]); ok=np.isfinite(L[:,0]); bright_edge=lambda c:np.interp(c,grid[ok],L[ok,0]); faint_edge=lambda c:np.interp(c,grid[ok],L[ok,1])
middle=lambda c:np.median(Y[abs(X-c)<.05]) if (abs(X-c)<.05).sum()>8 else np.nan
c=s.filter(pl.col('bp_rp').is_between(-.4,1.7)&(pl.col('phot_g_mean_mag')<19.5)&(pl.col('ipd_frac_multi_peak')==0)); x=c['bp_rp'].to_numpy(); y=(c['phot_g_mean_mag']-c['phot_rp_mean_mag']).to_numpy(); k=np.ones(len(x),bool)
for _ in range(6): q=np.polyfit(x[k],y[k],4); z=y-np.polyval(q,x); k=abs(z)<4*1.48*np.median(abs(z[k]))
def quality(r):   # moving, well measured
    return r['parallax']>=9 and r['parallax']/r['parallax_error']>=20 and r['parallax_error']<=.6 and (r['astrometric_jitter'] or 0)<=1 and min(r['num_used_primary'],r['num_used_secondary'])>=9 and math.hypot(r['pmra_primary'],r['pmdec_primary'])>=25
def colour_route(r,M):   # both stars near the band of single white dwarfs at the BP-RP of the blended light. The band is wide and lopsided on purpose: the blended colour is not that of the fainter star
    o=[(r[f'nbp{i}'] or 0,r[f'bp{i}']-r[f'rp{i}']) for i in(1,2) if r[f'bp{i}'] is not None and r[f'rp{i}'] is not None]; n,c=max(o) if o else (0,None)
    if c is None or n<5: return None,c
    return (-.5<c<1.7 and bright_edge(c)-.8<min(M)<faint_edge(c)+.5 and bright_edge(c)-.3<max(M)<faint_edge(c)+2.5),c
def pseudo_route(r,M):   # only when BP or RP are missing; none of the 42 came this way
    o=[(r[f'epc{i}'],r[f'pc{i}']) for i in(1,2) if r[f'pc{i}'] is not None]; e,p=min(o) if o else (9,0); return p-2*e>1.30 and p+2*e<2.1 and min(M)>10.8 and max(M)<16.8
def dr3_distances(r):    # DR3 sources at the place of the pair in 2016 whose parallax agrees within 30%
    for d in D.get(r['source_id'],[])+D.get(r['source_id_secondary'],[]):
        a=(d['ra']-r['ra'])*math.cos(math.radians(r['dec']))*3.6e6+1.5*r['pmra_primary']; b=(d['dec']-r['dec'])*3.6e6+1.5*r['pmdec_primary']
        if math.hypot(a,b)<r['separation']+500 and d['parallax'] is not None and d['parallax']>5*d['parallax_error'] and abs(d['parallax']/r['parallax']-1)<.3: seen.setdefault(r['source_id'],set()).add(d['dr3_source_id'])
    return len(seen.get(r['source_id'],()))
D={}; seen={}
for d in pl.read_parquet(F[2]).iter_rows(named=True): D.setdefault(d['dr4_source_id'],[]).append(d)
ORBIT={975968340910692608,4485114023716013440,4938213694541826304,2326992566348026624}                    # orbits published by the Gaia team (Babusiaux et al. 2026)
RED={527734318266378496:'second star has the pseudocolour of a red dwarf, light too red',2560009007605193984:'SIMBAD: white dwarf with M dwarf',1546167683732138368:'light of a K8 star, too red'}   # taken out by hand
R=[]; T=pl.read_parquet(F[0]); print(len(T),'resolved pairs in the archive answer (parallax 9 mas or more, under 1.5 arcsec, both stars fainter than absolute G 9.5)')
for r in T.iter_rows(named=True):
    if not quality(r): continue
    m=5*math.log10(r['parallax'])-10; M=(r['g1']+m,r['g2']+m); p,c=colour_route(r,M); way='BP-RP'
    if p is None: p=pseudo_route(r,M); way='pseudocolour'
    if not p: continue
    au=r['separation']/r['parallax']; v=None if r['pmra_diff'] is None else math.hypot(r['pmra_diff'],r['pmdec_diff'])/r['parallax']/math.sqrt(2*YR2*SUNS/au); n=dr3_distances(r); i=r['source_id']
    fate='faster than escape speed' if v is not None and v>1 else 'orbit already published' if i in ORBIT else 'wider than 0.7 arcsec' if r['separation']>=700 else 'DR3 had both distances' if n>1 else 'red dwarf: '+RED[i] if i in RED else 'in the list'
    if i in ORBIT and fate!='orbit already published': fate+='; orbit already published'
    R.append([i,r['source_id_secondary'],1000/r['parallax'],r['separation'],*M,c,way,v,r['solution_type'],None if fate.startswith('faster') else min(n,2),fate])
R.sort(key=lambda r:r[2]); print(len(R),'pass the quality, colour and brightness cuts'); N={}
for r in R: k=r[-1].split(':')[0]; N[k]=N.get(k,0)+1
print(N); mine={str(r[0]) for r in R if r[-1]=='in the list'}; page={r['star_1'] for r in csv.DictReader(open('pairs.csv'))}; print('same as pairs.csv:',mine==page,'; chosen by BP-RP:',sum(r[7]=='BP-RP' for r in R if r[-1]=='in the list'))
W=csv.writer(open('all_pairs.csv','w'),lineterminator='\n'); W.writerow('star_1,star_2,distance_pc,separation_mas,abs_g_1,abs_g_2,bp_rp_both,colour_from,relative_speed_over_escape,gaia_solution,stars_with_dr3_distance,fate'.split(','))
f=lambda v,n:'' if v is None else f'{v:.{n}f}'
for r in R: W.writerow([r[0],r[1],f(r[2],1),f(r[3],0),f(r[4],2),f(r[5],2),f(r[6],2),r[7],f(r[8],2),r[9],'' if r[10] is None else r[10],r[11]])
z=[r[8] for r in R if r[8] is not None and r[3]<700]; print('under 0.7 arcsec, relative speed over escape speed above 1:',sorted(round(v,1) for v in z if v>1))
for a,b in((1.5,5),(2,10),(1.5,10)): n=sum(a<v<b for v in z); print(f'  unrelated stars, spread evenly over relative velocity ({n} between {a} and {b}), would put {n/(b*b-a*a):.2f} below escape speed')
