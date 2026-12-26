# the packing fault: true Dec -(D + M/60 + S/3600) was written as -(D*10000) + (M*100+S) instead of -(D*10000+M*100+S)
import math
def sig_unpack(p):             # what every reader does with a SIGPROC packed angle
    s=-1 if p<0 else 1; p=abs(p); d=math.floor(p/10000); p-=d*10000; m=math.floor(p/100); return s*(d+m/60+(p-m*100)/3600)
def fault(dec):                # value a reader sees for a true southern Dec, if the writer made the fault
    a=abs(dec); d=int(a); m=int((a-d)*60); s=((a-d)*60-m)*60
    return sig_unpack(-d*10000+m*100+s) if dec<0 else dec
def undo(h):                   # invert: header value -> true Dec (southern only)
    a=abs(h); d=int(a+1e-9); f=(a-d)*3600     # seconds past the degree
    # packed value |p| = d*10000+MM*100+SS with MM up to 99 rolls over into minutes; true: D=ceil, frac packed = D*10000-|p|
    out=[]
    for D in (d,d+1,d+2):
        for k in (0,):
            # solve fault(-(D+x))=h by scan of the exact relation: h = -(D-1) - unpack(10000-mmss)
            pass
    best=None
    for D in range(max(0,d-1),d+3):
        lo,hi=0.0,1-1e-9
        # fault is monotonic in x inside a degree except at minute steps of 100-SS: solve by minutes
        for m in range(60):
            # packed fraction q=10000-(m*100+s); reading: (99-m) minutes and (100-s) seconds, s in (0,60)
            s=(D-1+(99-m)/60+100/3600-a)*3600
            if -1e-6<=s<60: best=(D+m/60+s/3600) if best is None else best; out.append(-(D+m/60+s/3600))
    return out
if __name__=="__main__":
    import random
    for t in (-7.5507,-16.996,-17.9478,-0.3,-62.6795): print(t,fault(t),undo(fault(t)))
