"""Short-horizon Newtonian perturbation test. These are illustrative initial
states, not fits of a triple or evidence that the components are present.
Takes clocks.csv and outer.csv. Uses astronomical units, Julian years,
solar mass units with G=4 pi^2 and the same Kepler convention everywhere.
"""
from pathlib import Path
import numpy as np
import csv
import argparse
from datetime import datetime
from itertools import product
from hip13_forecast import EPOCH, write, slots, separation
G=4*np.pi**2
AUYEAR=149597870.7/(365.25*86400)
T0=2739.5  # JD 2457937.0 (near J2017.5), same fractional day as 2027 grid
TAU=2*np.pi

def elements(P,e,T,omega,inc,node,total):
    """Jacobi state at T0. P in years, T in days since 2010. z away from observer."""
    m=TAU*(T0-T)/(365.25*P)
    E=m+.85*e*np.sign(np.sin(m))
    for _ in range(12):
        E-=(E-e*np.sin(E)-m)/(1-e*np.cos(E))
    A=np.array([np.cos(node),np.sin(node),0.])
    B=np.array([-np.sin(node)*np.cos(inc),np.cos(node)*np.cos(inc),np.sin(inc)])
    p=A*np.cos(omega)+B*np.sin(omega)
    q=B*np.cos(omega)-A*np.sin(omega)
    a=(P*P*total)**(1/3)
    v=a*TAU/P/(1-e*np.cos(E))
    return np.array([a*((np.cos(E)-e)*p+np.sqrt(1-e*e)*np.sin(E)*q),
                     v*(-np.sin(E)*p+np.sqrt(1-e*e)*np.cos(E)*q)])

def state(model,orbit,m12,retro,orientation,node):
    P=model['period']/365.25
    a=(P**2*m12)**(1/3)
    ksum=model['K_b']+model['K_n']
    sini=ksum/AUYEAR*np.sqrt(1-model['ecc']**2)*P/(TAU*a)
    inc=np.arcsin(sini)
    if retro:inc=np.pi-inc
    f=model['K_n']/ksum # m_broad / m_inner
    m3=orbit['total']-m12
    assert 0<sini<1 and 0<f<1 and m3>0
    inner=elements(P,model['ecc'],model['t_peri'],model['omega_rad'],inc,node,m12)
    outer=orientation*elements(orbit['P'],orbit['ecc'],(orbit['T']-2010)*365.25,
        *np.radians([orbit[k] for k in ('arg_deg','incl_deg','node_deg')]),orbit['total'])
    # Outer vector from the centre of mass of the inner pair to the third star.
    cm=-(m3/orbit['total'])*outer
    r=np.stack([cm+(1-f)*inner,cm-f*inner,cm+outer])
    return np.array([m12*f,m12*(1-f),m3]),r.transpose(1,0,2)

def invcube(x):
    return x*np.sum(x*x,axis=-1,keepdims=True)**(-1.5)

def deriv(st,m):
    r,v=st[:,0],st[:,1]
    d01=invcube(r[:,1]-r[:,0])
    d02=invcube(r[:,2]-r[:,0])
    d12=invcube(r[:,2]-r[:,1])
    a,b,c=m[:,:,None].transpose(1,0,2)
    acc=G*np.stack([b*d01+c*d02,c*d12-a*d01,-a*d02-b*d12],axis=1)
    return np.stack([v,acc],axis=1)

def energy(st,m):
    k=.5*np.sum(m[:,:,None]*st[:,1]**2,axis=(1,2))
    return k-sum(G*m[:,i]*m[:,j]/np.linalg.norm(st[:,0,i]-st[:,0,j],axis=1)
                 for i,j in [(0,1),(0,2),(1,2)])

def step(st,m,h):
    k1=deriv(st,m)
    k2=deriv(st+h/2*k1,m)
    k3=deriv(st+h/2*k2,m)
    k4=deriv(st+h*k3,m)
    return st+h/6*(k1+2*k2+2*k3+k4)

def read(path):
    with path.open() as f:
        return [{k:(v if k in ('model','name') else float(v)) for k,v in r.items()} for r in csv.DictReader(f)]

def run(directory):
    clocks=[r for r in read(directory/'clocks.csv') if r['model'] in ('split','core')]
    outer=read(directory/'outer.csv')
    labels=[];mass=[];start=[]
    for c,o,mi,retro,orient,node in product(clocks,outer,[2.2,2.7],[0,1],[1,-1],range(0,360,45)):
        m,s=state(c,o,mi,retro,orient,np.deg2rad(node))
        mass.append(m);start.append(s)
        labels.append(dict(clock=c['model'],orbit=o['name'],m_inner=mi,m_outer=m[2],
                      obtuse_inclination=retro,outer_sign=orient,node_deg=node))
    m,st=np.array(mass),np.array(start)
    initial=np.array([separation(c,[T0])[0] for c in clocks])
    np.testing.assert_allclose((st[:,1,0,2]-st[:,1,1,2])*AUYEAR,np.repeat(initial,len(m)//2),atol=1.e-7)
    t=np.arange((datetime(2027,1,1)-EPOCH).days+.5,(datetime(2028,1,1)-EPOCH).days,1.)
    def simulate(nsub,indices):
        local=m[indices];u=st[indices].copy()
        e0=energy(u,local)
        rv=[]
        for i in range(round(t[-1]-T0)):
            for _ in range(nsub):
                u=step(u,local,1/(365.25*nsub))
            if T0+i+1>=t[0]:
                rv.append((u[:,1,0,2]-u[:,1,1,2])*AUYEAR)
        return np.array(rv).T,np.abs(energy(u,local)/e0-1)
    rv,en=simulate(1,slice(None))
    assert rv.shape==(len(labels),365)
    sub=np.arange(0,len(m),13)
    finer,_=simulate(2,sub)
    convergence=np.max(np.abs(finer-rv[sub]))
    ref=np.repeat(np.stack([separation(c,t) for c in clocks]),len(m)//2,axis=0)
    ranges=slots(t)
    for i,r in enumerate(labels):
        for name,mask in ranges.items():
            r[name]=np.mean(rv[i,mask])
            r['res_'+name]=np.mean((rv[i]-ref[i])[mask])
        r['oct_minus_may']=r['October']-r['May']
        r['res_change']=r['res_October']-r['res_May']
        r['max_rv_shift']=np.max(np.abs(rv[i]-ref[i]))
        r['relative_energy_error']=en[i]
    write(directory/'gravity.csv',labels)
    # Predictions of outer separation for a simple visual binary, both node choices.
    rows=[]
    for o in outer:
        vec=np.array([elements(o['P'],o['ecc'],(o['T']-2010)*365.25+T0-ti,
                   *np.radians([o[k] for k in ('arg_deg','incl_deg','node_deg')]),o['total']) for ti in t])
        v=vec[:,1,2]*AUYEAR
        xy=vec[:,0,:2]*o['plx']
        mays,octs=ranges['May'],ranges['October']
        rows.append(dict(name=o['name'],max_change_kms=np.ptp(v),
                change_abs=abs(np.mean(v[octs])-np.mean(v[mays])),
                sep_may_mas=np.linalg.norm(xy[mays],axis=1).mean(),
                sep_oct_mas=np.linalg.norm(xy[octs],axis=1).mean()))
    write(directory/'outer_predictions.csv',rows)
    print('cases',len(m),'energy',max(en),'half-step check',len(sub),convergence)
    for c in clocks:
        for k in ('max_rv_shift','res_change','oct_minus_may'):
            v=[r[k] for r in labels if r['clock']==c['model']]
            print(c['model'],k,min(v),max(v))
    assert max(en)<1.e-5 and convergence<.005

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--dir',type=Path,default=Path(__file__).parent)
    run(parser.parse_args().dir)
