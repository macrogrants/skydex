from modes import *
f=10.235967370625051;g=10.182142407476512
z=pd.read_csv(next(Path('ds').glob('*040137*csv')))
for band in ['zr','zg']:
 t,y=data(z,band);t+=1000.0008
 for m in [np.ones(len(t),bool),t<2300,t>=2300]:
  freqs=np.array([f,2*f,3*f,4*f,g,2*f-g,f+g,f-g])
  a=2*np.pi*t[m,None]*freqs;X=np.column_stack([np.ones(m.sum()),np.sin(a),np.cos(a)])
  b=np.linalg.lstsq(X,-y[m],rcond=None)[0];q=b[1:9]+1j*b[9:]
  print(band,m.sum(),'amplitudes',np.round(abs(q)*1000,2),'phases',np.round(np.angle(q)/2/np.pi,4),'err',round(1000*np.std(y[m]+X@b)*np.sqrt(2/m.sum()),3))
for path in sorted(Path('ds').glob('00*.zip.npz')):
 dataz=np.load(path);B=dataz['B'];t=dataz['t'];r=dataz['partial']
 print(path,'map cos',np.abs(np.vdot(B[0,:49],B[-1,:49]))/np.linalg.norm(B[0,:49])/np.linalg.norm(B[-1,:49]))
 l=LombScargle(t,r);fs=np.arange(9.5,11,.0005);p=l.power(fs)
 print('peak',fs[np.argmax(p)],'pred',l.power(g),'mirror',l.power(2*f-g))
