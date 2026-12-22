from fit import *
from astropy.io import fits
def coords(x,t):
 tt,o=observer(np.array(t),['705']*len(t))
 xyz=propagate(x,tt,o)[:,0]
 return np.degrees(np.arctan2(xyz[:,1],xyz[:,0])), np.degrees(np.arcsin(xyz[:,2]))
def inverse(t,a,d):
 B=np.array([[t['b'],t['c']],[t['e'],t['f']]])
 y,x=np.linalg.solve(B,np.array([(a-t['a']+180)%360-180,d-t['d']]))
 xi=x
 for _ in range(4):
  xx=x-sum(t['dCol'+str(m)]*xi**m for m in range(4))
  yy=y-sum(t['dRow'+str(m)]*xi**m for m in range(4))
  xi=xx
 return xx-.5,yy-.5
def extract(t,n,c,b,f):
 row=t[(c-1)*5+'riuzg'.index(b)+1].data
 return row[row['field']==f][0]
