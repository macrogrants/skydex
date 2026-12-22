from pathlib import Path
import numpy as np,sys
for name in sys.argv[1:]:
    with open(name+'.dat') as f,open(name+'.cross','w') as g:
        g.write(f.readline())
        for line in f:
            a,b,*c=map(float,line.split())
            print(a,b,*[u for w in c for u in (w-1e-11,w+1e-11)],file=g)
