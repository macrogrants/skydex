"""Write MPC 80-column files from the ADES PSV files (for independent orbit tools)."""
import os,sys,math,datetime as dt
C='submission/skydex/findings/code/rubin-alerce-cap25a'
def conv(name):
    out=[];hdr=None
    for line in open(f'{C}/{name}_X05_Rubin.ades.psv'):
        if line.startswith(('#','!')) or '|' not in line: continue
        c=[x.strip() for x in line.split('|')]
        if 'obsTime' in c: hdr=c; continue
        d=dict(zip(hdr,c)); t=dt.datetime.strptime(d['obsTime'],'%Y-%m-%dT%H:%M:%S.%fZ')
        day=t.day+(t.hour*3600+t.minute*60+t.second+t.microsecond/1e6)/86400
        ra=float(d['ra'])/15; h=int(ra); m=int((ra-h)*60); s=(ra-h-m/60)*3600
        de=float(d['dec']); sg='-' if de<0 else '+'; a=abs(de); D=int(a); M=int((a-D)*60); S=(a-D-M/60)*3600
        l=f"     {name:<7}  {'C'}{t.year:4d} {t.month:02d} {day:09.6f}{h:02d} {m:02d} {s:06.3f}{sg}{D:02d} {M:02d} {S:05.2f}         {float(d['mag']):5.2f}{d['band'][-1]}      X05"
        assert len(l)==80,(len(l),l); out.append(l)
    open(f'{C}/{name}_mpc80.txt','w').write('\n'.join(out)+'\n'); return out
for n in ('CAP25A',): print(n,len(conv(n)))
