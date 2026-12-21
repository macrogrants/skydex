import xml.etree.ElementTree as E, base64, struct, json,numpy as np
ns={'v':'http://www.ivoa.net/xml/VOTable/v1.3'};root=E.parse('hipcov-heasarc.xml').getroot()
fs=[x.attrib for x in root.findall('.//v:FIELD',ns)];raw=base64.b64decode(root.find('.//v:STREAM',ns).text);pos=0;rows={}
def read(n):
 global pos
 b=raw[pos:pos+n]; pos+=n;return b
while pos<len(raw):
 d={}
 for f in fs:
  n=f['name'];dt=f['datatype'];arr=f.get('arraysize')
  if dt=='char':
   k=struct.unpack('>I',read(4))[0] if arr=='*' else int(arr or 1);v=read(k).decode('ascii')
  else:
   fmt={'double':'d','float':'f','short':'h','int':'i','long':'q'}[dt];v=struct.unpack('>'+fmt,read(struct.calcsize('>'+fmt)))[0]
  d[n]=v
 u=np.array([float(x) for x in d['ut_weight_matrix'].split()]);U=np.zeros((5,5));k=0
 for j in range(5):
  for i in range(j+1):U[i,j]=u[k];k+=1
 C=np.linalg.inv(U.T@U);errors=np.array([d[x] for x in ('ra_error','dec_error','parallax_error','pm_ra_error','pm_dec_error')]);sd=np.sqrt(np.diag(C));print(d['hip_number'],'solution',d['new_solution_type'],'U',u,'diag',sd,'expected',errors)
 # Catalog data sometimes normalized weight matrix: use reconstructed correlations only, with published errors exactly.
 corr=C/np.outer(sd,sd);C=corr*np.outer(errors,errors);d['cov']=C.tolist();d['corr']=corr.tolist();rows[str(d['hip_number'])]=d
assert len(rows)==3 and pos==len(raw)
json.dump(rows,open('hipcov-heasarc-0800.json','w'),indent=2)
# Michalik et al. (2014) Appendix B.5-B.7, CDS format; rescale tiny rounding discrepancy to published diag.
import pandas as pd
for h,n in [(37284,'HD63454'),(91258,'HIP91258'),(113421,'HD217107')]:
 r=rows[str(h)];t=pd.read_csv(n+'-hipcov.tsv',sep='\t',comment='#',skipinitialspace=True);s=t[pd.to_numeric(t.HIP,errors='coerce')==h].iloc[0];nu=float(s.Ntr)-5;u=(np.sqrt(2/(9*nu))*float(s.F2)+1-2/(9*nu))**1.5
 e=np.array([r[k] for k in ('ra_error','dec_error','parallax_error','pm_ra_error','pm_dec_error')]);dat=list(map(float,r['ut_weight_matrix'].split()));U=np.zeros((5,5));k=0
 for j in range(5):
  for i in range(j+1):U[i,j]=dat[k];k+=1
 U[np.diag_indices(5)]*=u/e;C=np.linalg.inv(U.T@U)*u*u;sd=np.sqrt(np.diag(C));cor=C/np.outer(sd,sd);r['cov_michalik']=C.tolist();r['cov_rescaled_diag']=(cor*np.outer(e,e)).tolist();assert np.max(abs(sd-e))<.007
json.dump(rows,open('hipcov-heasarc-0800-correct.json','w'),indent=2)
