"""Every number in the entry, from the tables in this folder. Needs numpy only; about a minute. Writes numbers.json."""
import csv,json,math,os,numpy as np
from braking import Table
D=os.path.dirname(os.path.abspath(__file__)); rng=np.random.default_rng(7); N={}
def load(f):
    r=list(csv.DictReader(open(os.path.join(D,f)))); o={k:np.array([float(x[k]) if x[k] else np.nan for x in r]) for k in r[0] if k!='gaia_dr4'}; o['id']=np.array([int(x['gaia_dr4']) for x in r]); return o
def cut(s,q): return {k:v[q] for k,v in s.items()}
def join(a,b): return {k:np.r_[a[k],b[k]] for k in a if k in b}
def rank(x): u,i,c=np.unique(x,return_inverse=True,return_counts=True); e=np.cumsum(c); return (e-(c-1)/2)[i]
def rest(y,covs,deg):                       # what is left of y after removing polynomials (degree deg) in the other quantities
    X=[np.ones(len(y))]
    for c in covs: z=(c-c.mean())/c.std(); X+=[z**k for k in range(1,deg+1)]
    X=np.array(X).T; return y-X@np.linalg.lstsq(X,y,rcond=None)[0]
def partial(s,x,y,covs,deg=1): c=[rank(s[k]) for k in covs]; return float(np.corrcoef(rest(rank(s[x]),c,deg),rest(rank(s[y]),c,deg))[0,1])
def pval(r,n,k): return math.erfc(abs(math.atanh(r))*math.sqrt(n-k-3)/math.sqrt(2))
def shuffled(s,y,deg,n=20000,block=8):      # the ages change places only among stars next to each other in colour
    o=np.argsort(s['colour']); m=len(o); c=[rank(s['colour'])]; e=rest(rank(s[y]),c,deg); e/=np.sqrt(e@e); a=rank(s['age_myr'])[o]; R=[]
    for _ in range(n): b=(np.arange(m)+rng.integers(0,block))//block; v=np.empty(m); v[o]=a[np.argsort(b+.999*rng.random(m))]; v=rest(v,c,deg); R.append(e@v/np.sqrt(v@v))
    return np.array(R)
def say(name,**k): N[name]=k; print(f'{name}:',', '.join(f'{a} {b:.3g}' if isinstance(b,float) else f'{a} {b}' for a,b in k.items()))
def trend(name,s,y='period_d',covs=('colour',),deg=1,x='age_myr'): r=partial(s,x,y,covs,deg); say(name,stars=len(s['id']),correlation=round(r,3),p=pval(r,len(s['id']),len(covs)*deg))
def growth(name,s):                         # log P = a + b log(age) + colour (cubic or lower)
    z=(s['colour']-s['colour'].mean())/s['colour'].std(); X=np.array([np.log10(s['age_myr']),z**0,z,z**2]).T; y=np.log10(s['period_d']); f=lambda i:np.linalg.lstsq(X[i],y[i],rcond=None)[0][0]
    b=[f(rng.integers(0,len(y),len(y))) for _ in range(2000)]; say(name,power=round(float(f(np.arange(len(y)))),2),low=round(float(np.quantile(b,.025)),2),high=round(float(np.quantile(b,.975)),2))
med=lambda x:round(float(np.median(x)),2)
one,two,oth,far,chk,act=[load(f) for f in ('sample_1.csv','sample_2.csv','other_masses.csv','far_stars.csv','ztf_check.csv','fast_rotators.csv')]
new=cut(two,~np.isin(two['id'],one['id'])); lim=lambda s:cut(s,s['abs_G']>4.4); big=cut(two,two['abs_G']<=4.4); o1,o2=cut(oth,oth['analysis']==1),cut(oth,oth['analysis']==2); light=cut(o2,o2['wd_mass']<=.45)
i=np.argsort(two['id']); j=i[np.searchsorted(two['id'][i],one['id']).clip(0,len(i)-1)]; k=two['id'][j]==one['id']
say('stars',first=len(one['id']),second=len(two['id']),shared=int(k.sum()),only_in_second=len(new['id']),together=len(set(one['id'])|set(two['id'])),up_to_1p05_suns=len(set(one['id'])|set(lim(two)['id'])),largest_difference_of_shared_periods=float(abs(two['period_d'][j]/one['period_d']-1)[k].max()))
trend('first',one); trend('first, distance, brightness and dust removed too',one,covs=('colour','distance_pc','G','reddening')); trend('first, volume-limited (300 pc, M_FUV<12.5)',cut(one,(one['distance_pc']<300)&(one['abs_FUV']<12.5))); trend('first, M_FUV<12',cut(one,one['abs_FUV']<12)); trend('first, M_FUV in place of age',one,x='abs_FUV')
trend('second',two,deg=2); trend('second, colour removed as in the first',two); trend('second, distance and brightness removed too',two,covs=('colour','distance_pc','G'),deg=2); trend('second, M_FUV<12',cut(two,two['abs_FUV']<12),deg=2); trend('second, M_FUV 12-13',cut(two,two['abs_FUV']>=12),deg=2); trend('second, M_FUV in place of age',two,deg=2,x='abs_FUV')
trend('second, no other TESS star in the way',cut(two,two['tess_neighbours']==0),deg=2); trend('second, without periods doubled by TARS',cut(two,two['tars_doubled']==0),deg=2); say('second, flagged by TARS as possible binaries',stars=int(two['tars_possible_binary'].sum()))
trend('second, hosts with M_G>4.4 as in the first',lim(two)); trend('only in second',new); trend('only in second, curved',new,deg=2); trend('only in second, M_G>4.4',lim(new)); trend('only in second, M_G>4.4, curved',lim(new),deg=2)
trend('second, the hosts above 1.05 Suns (M_G<=4.4)',big); say('their masses',low=round(float(big['host_mass'].min()),2),high=round(float(big['host_mass'].max()),2),highest_below_the_line=round(float(lim(two)['host_mass'].max()),2))
print('\ncompanions outside the mass range fixed beforehand'); trend('second, all companion masses',join(two,o2),deg=2); trend('second, companions up to 0.45 Suns',light,deg=2); trend('the same, M_FUV in place of age',light,deg=2,x='abs_FUV'); trend('first, all companion masses',join(one,o1)); trend('first, companions under 0.47 Suns',o1)
for n,s in (('0.45-1.3 Suns',two),('up to 0.45 Suns',light)): say('second, companions of '+n,median_eccentricity=med(s['eccentricity']),median_offset_from_main_sequence=med(s['ms_offset']),at_M_FUV_12_to_13=int((s['abs_FUV']>=12).sum()))
print('\nthird stars: listed as an eclipsing or otherwise double star (Gaia DR4 table of eclipsing binaries, VSX), or a separate white-dwarf-like Gaia source within 3 arcsec')
third=lambda s:(s['eclipsing']==1)|np.isfinite(s['wd_neighbour_arcsec']); pool=join(one,lim(new)); trend('the 487 stars up to 1.05 Suns, both analyses pooled',pool)
for n,s in (('first',one),('second',two),('the 487',pool),('second, above 1.05 Suns',big),('second, companions up to 0.45 Suns',light),('second, all left out',o2)): say('third stars, '+n,stars=len(s['id']),eclipsing=int((s['eclipsing']==1).sum()),separate_white_dwarf_like=int(np.isfinite(s['wd_neighbour_arcsec']).sum()))
trend('first, without them',cut(one,~third(one))); trend('second, without them',cut(two,~third(two)),deg=2); trend('the 487, without them',cut(pool,~third(pool))); trend('second above 1.05 Suns, without the eclipsing ones',cut(big,big['eclipsing']==0)); trend('second above 1.05 Suns, without them',cut(big,~third(big))); trend('second, companions up to 0.45 Suns, without them',cut(light,~third(light)),deg=2)
fast=cut(lim(two),lim(two)['period_d']<.35); say('second, up to 1.05 Suns, periods under 0.35 d',stars=len(fast['id']),companion_mass_p16_p50_p84=[round(float(q),2) for q in np.quantile(fast['wd_mass'],(.16,.5,.84))],median_eccentricity=med(fast['eccentricity']))
print()
for n,s,g in (('first',one,1),('second',two,2)): R=shuffled(s,'period_d',g); say(n+', ages shuffled among stars of the same colour',mean=round(float(R.mean()),3),scatter=round(float(R.std()),3),highest=round(float(R.max()),2),shuffles=len(R))
growth('growth, first',one); growth('growth, second',two)
for m in (10,60): growth(f'growth, first, over {m} Myr',cut(one,one['age_myr']>m)); growth(f'growth, second, over {m} Myr',cut(two,two['age_myr']>m))   # tested afterwards
for n,s in (('first',one),('second',two)): say('age against far-UV brightness, '+n,rank_correlation=round(float(np.corrcoef(rank(s['age_myr']),rank(s['abs_FUV']))[0,1]),3)); y=cut(s,s['age_myr']<60); trend(f'under 60 Myr only, {n}',y); say('ages, '+n,median=round(float(np.median(s['age_myr']))),p95=round(float(np.quantile(s['age_myr'],.95))),oldest=round(float(s['age_myr'].max())),over_400_myr=int((s['age_myr']>400).sum()))
say('white dwarf mass, second',p16=round(float(np.quantile(two['wd_mass'],.16)),2),median=med(two['wd_mass']),p84=round(float(np.quantile(two['wd_mass'],.84)),2))
seen=np.isfinite(act['abs_FUV']); say('ordinary fast rotators within 200 pc',stars=len(seen),seen_in_far_uv=int(seen.sum()),brighter_than_13=int((act['abs_FUV'][seen]<13).sum()),brightest=[round(float(x),1) for x in np.sort(act['abs_FUV'][seen])[:3]],unseen_with_a_limit_brighter_than_13=int((~seen&(act['abs_FUV_limit']<13)).sum()))
print('\nmedian period (days) by colour (BP-RP)0 and white dwarf age, hosts with M_G>4.4 (up to 1.05 Suns), first / second analysis'); steps=((0,60),(60,200),(200,2000))
for a,b in ((.7,1.0),(1.0,1.5),(1.5,2.3)):
    for lo,hi in steps: m=[cut(s,(s['colour']>=a)&(s['colour']<b)&(s['age_myr']>=lo)&(s['age_myr']<hi))['period_d'] for s in (one,lim(two))]; say(f'colour {a}-{b}, {lo}-{hi} Myr',first=med(m[0]),n_first=len(m[0]),second=med(m[1]),n_second=len(m[1]),quartiles=[[round(float(q),1) for q in np.quantile(x,(.25,.75))] for x in m])
for lo,hi in steps: m=big['period_d'][(big['age_myr']>=lo)&(big['age_myr']<hi)]; say(f'above 1.05 Suns, {lo}-{hi} Myr',second=med(m),n_second=len(m))
print('\nbraking law: which starting period (days) leaves the least scatter in log period?'); S=(.1,.15,.2,.25,.3,.4,.5,.6,.8,1.,1.2,1.4,1.6,2.); L={(c,p):Table(p,chi=c) for c in (10.,14.) for p in S}; within=lambda q:round(float((abs(q)<math.log10(2)).mean()),2); rms=lambda q:round(float(np.sqrt((q**2).mean())),3)
for a,b in ((.3,.65),(.65,.85),(.85,1.1)):
    for n,s in (('first',one),('second, M_G>4.4',lim(two))):
        h=cut(s,(s['host_mass']>=a)&(s['host_mass']<b)); y=np.log10(h['period_d']); young=h['age_myr']<60; say(f'hosts {a}-{b}, {n}',stars=len(y),under_60_myr=int(young.sum()),median_period_under_60_myr=med(h['period_d'][young]),one_period_for_all_ages_scatter=rms(y-y.mean()),within_factor_2=within(y-np.median(y)))
        for c in (10.,14.): r={p:y-np.log10(L[c,p](h['host_mass'],h['age_myr'])) for p in S}; p=min(S,key=lambda p:rms(r[p])); say(f'   law, chi {c:.0f}',best_start=p,scatter=rms(r[p]),within_factor_2=within(r[p]),started_at_0p3=[rms(r[.3]),within(r[.3])],started_at_1p0=[rms(r[1.]),within(r[1.])]); N[f'hosts {a}-{b}, {n}, law, chi {c:.0f}']=N.pop(f'   law, chi {c:.0f}')
print('\nGaia periods, stars at 465-729 pc'); trend('far stars, Gaia periods',far,'gaia_period_d')
z=cut(far,np.isfinite(far['ztf_period_d'])); say('far stars with a ZTF period',stars=len(z['id']),gaia_agrees_with_ztf_10pc=int((abs(z['gaia_period_d']/z['ztf_period_d']-1)<.1).sum()),median_gaia_over_ztf=med(z['gaia_period_d']/z['ztf_period_d'])); trend('far stars, ZTF periods',z,'ztf_period_d')
say('ZTF against TESS',stars=len(chk['id']),agree_5pc=int((abs(chk['ztf_period_d']/chk['tess_period_d']-1)<.05).sum()))
g=chk['gaia_period_d']; k=np.isfinite(g); say('the same nearer stars, Gaia against TESS',stars=int(k.sum()),agree_10pc=int((abs(g/chk['tess_period_d']-1)<.1)[k].sum()))
json.dump(N,open(os.path.join(D,'numbers.json'),'w'),indent=1)
