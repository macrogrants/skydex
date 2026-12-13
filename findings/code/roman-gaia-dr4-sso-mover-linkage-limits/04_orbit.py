import os
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[_v]='1'
import numpy as np, pandas as pd, requests, io, time, re
EP='https://gea.esac.esa.int/tap-server/tap/sync'
UA={'User-Agent':'sky-muse_gaiadr4sso/1.0 public-data research read-only TAP'}
MU=1.32712440018e11  # km^3/s^2 ; work in AU/day: mu_AU = mu * (86400^2) / AUkm^3
AU_KM=1.495978707e8
MU_AU_DAY=MU*(86400.0**2)/(AU_KM**3)
OBL=np.radians(23.4392811)
def kepler_propagate(r0,v0,dt_days):
    """Universal-variable Kepler propagation, AU & AU/day. Returns r,v."""
    r0=np.asarray(r0,float); v0=np.asarray(v0,float)
    r0n=np.linalg.norm(r0); v0n=np.linalg.norm(v0)
    vr0=np.dot(r0,v0)/r0n
    alpha=2.0/r0n - v0n**2/MU_AU_DAY  # 1/a
    chi=np.sqrt(MU_AU_DAY)*abs(alpha)*dt_days if alpha>1e-9 else np.sqrt(MU_AU_DAY)*dt_days/r0n
    if chi==0: chi=1e-6
    for _ in range(100):
        z=alpha*chi*chi
        if z>1e-6:
            C=(1-np.cos(np.sqrt(z)))/z; S=(np.sqrt(z)-np.sin(np.sqrt(z)))/(np.sqrt(z)**3)
        elif z<-1e-6:
            C=(1-np.cosh(np.sqrt(-z)))/z; S=(np.sinh(np.sqrt(-z))-np.sqrt(-z))/(np.sqrt(-z)**3)
        else:
            C=0.5-z/24+z*z/720; S=1/6-z/120+z*z/5040
        F=(r0n*vr0/np.sqrt(MU_AU_DAY))*chi*chi*C + (1-alpha*r0n)*chi**3*S + r0n*chi - np.sqrt(MU_AU_DAY)*dt_days
        dF=(r0n*vr0/np.sqrt(MU_AU_DAY))*chi*(1-z*S) + (1-alpha*r0n)*chi*chi*C + r0n
        dchi=-F/dF; chi+=dchi
        if abs(dchi)<1e-12: break
    z=alpha*chi*chi
    if z>1e-6:
        C=(1-np.cos(np.sqrt(z)))/z; S=(np.sqrt(z)-np.sin(np.sqrt(z)))/(np.sqrt(z)**3)
    elif z<-1e-6:
        C=(1-np.cosh(np.sqrt(-z)))/z; S=(np.sinh(np.sqrt(-z))-np.sqrt(-z))/(np.sqrt(-z)**3)
    else:
        C=0.5-z/24+z*z/720; S=1/6-z/120+z*z/5040
    f=1-chi*chi*C/r0n; g=dt_days-chi**3*S/np.sqrt(MU_AU_DAY)
    r=f*r0+g*v0; rn=np.linalg.norm(r)
    gdot=1-chi*chi*C/rn; fdot=np.sqrt(MU_AU_DAY)/(rn*r0n)*chi*(z*S-1)
    v=fdot*r0+gdot*v0
    return r,v
def parse_vec(s):
    nums=[float(x) for x in re.findall(r'[-+0-9.eE]+',str(s))]
    return nums
def ecl_to_eq(v):
    x,y,z=v; c,s=np.cos(OBL),np.sin(OBL)
    return np.array([x, c*y-s*z, s*y+c*z])
def eq_to_radec(v):
    ra=np.degrees(np.arctan2(v[1],v[0]))%360; dec=np.degrees(np.arcsin(v[2]/np.linalg.norm(v)))
    return ra,dec
def sep_as(ra1,dc1,ra2,dc2):
    ra1,dc1,ra2,dc2=map(np.radians,(ra1,dc1,ra2,dc2))
    c=np.sin(dc1)*np.sin(dc2)+np.cos(dc1)*np.cos(dc2)*np.cos(ra1-ra2)
    return np.degrees(np.arccos(np.clip(c,-1,1)))*3600
# self-test: circular orbit propagation
r0=np.array([40.0,0,0]); v0=np.array([0,np.sqrt(MU_AU_DAY/40.0),0])
r1,_=kepler_propagate(r0,v0,365.25*164.0)  # ~1 period (P~253 yr? a=40 P=253y) -> use 253y below instead if fails
print('kepler selftest (partial arc) |r|=',np.linalg.norm(r1))
assert abs(np.linalg.norm(r1)-40.0)<1e-6
def fetch_sources(sids):
    out=[]
    for i in range(0,len(sids),100):
        chunk=sids[i:i+100]
        lst=','.join(chunk)
        q=(f"SELECT source_id,denomination,number_mp,h_state_vector,epoch_state_vector,n_observations,type "
           f"FROM gaiadr4.sso_source WHERE source_id IN ({lst})")
        name=f'sso_source_batch_{i//100}'
        open(f'work/muse_gaiadr4sso/queries/{name}.adql.txt','w').write(q+'\n')
        for a in range(2):
            try:
                r=requests.post(EP,data=dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',MAXREC='500000',QUERY=q),headers=UA,timeout=300)
                if r.status_code==200 and r.text.splitlines() and r.text.splitlines()[0].startswith('source_id'):
                    open(f'work/muse_gaiadr4sso/queries/{name}.csv','w').write(r.text)
                    out.append(pd.read_csv(io.StringIO(r.text),dtype={'source_id':str}))
                    break
                print(name,'attempt',a+1,r.status_code,r.text[:200],flush=True)
                open(f'work/muse_gaiadr4sso/queries/{name}_FAILED.txt','w').write(r.text[:3000]+'\n'+q)
            except Exception as e:
                print(name,'ERR',repr(e)[:200],flush=True)
            time.sleep(5*(a+1))
    return pd.concat(out,ignore_index=True) if out else pd.DataFrame()
EPH_CACHE={}
def earth_hel_au(mjd):
    if mjd in EPH_CACHE: return EPH_CACHE[mjd]
    from astropy.time import Time
    from astropy.coordinates import get_body_barycentric_posvel, solar_system_ephemeris
    solar_system_ephemeris.set('builtin')
    tt=Time(float(mjd),format='mjd',scale='utc')
    v=(get_body_barycentric_posvel('earth',tt)[0].xyz.to_value('AU')
       -get_body_barycentric_posvel('sun',tt)[0].xyz.to_value('AU'))
    EPH_CACHE[mjd]=v; return v
def main():
    import sys
    cand_path=sys.argv[1] if len(sys.argv)>1 else 'work/muse_gaiadr4sso/stagec_candidates.csv'
    out_path=sys.argv[2] if len(sys.argv)>2 else 'work/muse_gaiadr4sso/stagec_results.csv'
    tag='_ctrl' if 'ctrl' in cand_path else ''
    sc=pd.read_csv(cand_path,dtype={'source_id':str})
    tr=pd.read_csv('work/muse_gaiadr4sso/tracklets.csv').set_index('id')
    if len(sc)==0:
        print('no Stage C candidates'); return
    src=fetch_sources(sorted(sc.source_id.unique().tolist()))
    src.to_csv(f'work/muse_gaiadr4sso/sso_source_fetched{tag}.csv',index=False)
    print('fetched sso_source rows',len(src),'for',sc.source_id.nunique(),'sources')
    rows=[]
    for _,c in sc.iterrows():
        t=tr.loc[c.tracklet]
        s=src[src.source_id==str(c.source_id)]
        if len(s)==0:
            rows.append(dict(tracklet=c.tracklet,source_id=c.source_id,n_obs_in_cone=int(c.n_obs_in_cone),verdict='NO-SSO_SOURCE-ROW')); continue
        s=s.iloc[0]; nums=parse_vec(s['h_state_vector'])
        if len(nums)!=6:
            rows.append(dict(tracklet=c.tracklet,source_id=c.source_id,n_obs_in_cone=int(c.n_obs_in_cone),verdict=f'BAD-VECTOR-{len(nums)}')); continue
        a=np.array(nums[:3]); b=np.array(nums[3:])
        # position components have |v| in AU (order 0.5..100), velocity AU/day (order 0.001..0.05)
        if np.linalg.norm(a)<np.linalg.norm(b): r0,v0=b,a; order='v0r0(first3=vel)'
        else: r0,v0=a,b; order='r0v0(first3=pos)'
        ep=float(s['epoch_state_vector'])
        # epoch_state_vector scale: days since 2010-01-01 if <10000 else JD
        ep_mjd=ep+55197.0 if ep<10000 else ep-2400000.5
        dt_days=float(t.mjd_utc)-ep_mjd
        try:
            r_hel_ecl,v_hel=kepler_propagate(r0,v0,dt_days)
            r_hel_eq=r_hel_ecl  # A2: state vector is equatorial ICRS (sanity-validated), no rotation
            earth_hel=earth_hel_au(float(t.mjd_utc))
            geo=r_hel_eq-earth_hel; dist=np.linalg.norm(geo)
            ra_p,dec_p=eq_to_radec(geo)
            sep=sep_as(ra_p,dec_p,float(t.ra_deg),float(t.dec_deg))
            # modelled rate: propagate +-1h, geocentric short arc (Earth held fixed over 2h: stated approx, Earth moves ~2.5e-4 AU/h -> for 40AU ~1.3as/h error; recompute Earth at +-1h)
            rates=[]
            for sgn in (-1,1):
                r2,_=kepler_propagate(r0,v0,dt_days+sgn/24.0)
                g2=r2-earth_hel_au(float(t.mjd_utc)+sgn/24.0); rates.append(eq_to_radec(g2))
            def xy(p,ref_ra,ref_dec):
                return ((p[0]-ref_ra+180)%360-180)*3600*np.cos(np.radians(ref_dec)), (p[1]-ref_dec)*3600
            (ex1,ey1),(ex2,ey2)=xy(rates[0],float(t.ra_deg),float(t.dec_deg)),xy(rates[1],float(t.ra_deg),float(t.dec_deg))
            mrateE=(ex2-ex1)/2.0; mrateN=(ey2-ey1)/2.0
            tol=60.0+(0.01/max(dist,1e-9))*206265.0
            drE=abs(mrateE-float(t.rateE_as_h)); drN=abs(mrateN-float(t.rateN_as_h))
            verdict='CANDIDATE-ORBIT' if (sep<=tol and drE<=0.5 and drN<=0.5) else 'no-orbit-pass'
            rows.append(dict(tracklet=c.tracklet,source_id=c.source_id,n_obs_in_cone=int(c.n_obs_in_cone),
                denomination=s.get('denomination',''),number_mp=s.get('number_mp',''),vec_order=order,
                epoch_state_mjd=ep_mjd,dt_days=dt_days,geo_dist_au=float(dist),pred_ra=float(ra_p),pred_dec=float(dec_p),
                sep_as=float(sep),tol_as=float(tol),model_rateE=float(mrateE),model_rateN=float(mrateN),
                drateE=float(drE),drateN=float(drN),verdict=verdict))
        except Exception as ex:
            rows.append(dict(tracklet=c.tracklet,source_id=c.source_id,n_obs_in_cone=int(c.n_obs_in_cone),verdict=f'PROP-FAIL {ex!r}'[:200]))
        print(rows[-1],flush=True)
    pd.DataFrame(rows).to_csv(out_path,index=False)
    print(pd.DataFrame(rows).groupby('verdict').size().to_string())
if __name__=='__main__': main()
