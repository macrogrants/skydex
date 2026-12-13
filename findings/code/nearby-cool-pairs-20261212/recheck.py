"""Recompute the two angular separations, kinematics, and two-epoch comparison."""
import csv, math as m
from pathlib import Path
rows=list(csv.DictReader(Path(__file__).with_name("catalog.csv").open()))
def vector(a,b):
 return [m.cos(a)*m.cos(b),m.sin(a)*m.cos(b),m.sin(b)]
def angle(r,s,x,y):
 a,b,c,d=map(m.radians,map(float,[r[x],r[y],s[x],s[y]]))
 return m.degrees(2*m.asin(m.dist(vector(a,b),vector(c,d))/2))*3600
def velocity(r,plx,radial):
 a,b=m.radians(float(r['ra'])),m.radians(float(r['dec']))
 east=vector(a+m.pi/2,0);north=vector(a,b+m.pi/2);los=vector(a,b)
 return [4.74047*(float(r['pmra'])*e+float(r['pmdec'])*n)/plx+radial*z for e,n,z in zip(east,north,los)]
assert len(rows)==4 and len(set(r['source_id'] for r in rows))==4
for key in sorted(set(r['pair'] for r in rows)):
 a,b=[r for r in rows if r['pair']==key]
 p,q=float(a['parallax']),float(b['parallax'])
 err=m.hypot(float(a['parallax_error']),float(b['parallax_error']))
 plx=(p+q)/2
 d=1000/plx
 theta=angle(a,b,'ra','dec');old=angle(a,b,'RAJ2000','DEJ2000')
 rv=float(a['radial_velocity'] or 0)
 delta=[x-y for x,y in zip(velocity(a,plx,rv),velocity(b,plx,rv))]
 mid=[x+y for x,y in zip(*(vector(m.radians(float(t['ra'])),m.radians(float(t['dec']))) for t in (a,b)))]
 vt=m.sqrt(sum(x*x for x in delta)-sum(x*y for x,y in zip(mid,delta))**2/sum(y*y for y in mid))
 print(f"{key}   DR4 {theta:.4f} arcsec   2MASS {old:.4f} arcsec   {d:.2f} pc   {theta*d:.1f} AU   projected speed {vt:.4f} km/s   parallax gap {abs(p-q):.4f} +/- {err:.4f} mas ({abs(p-q)/err:.2f} sigma)")
