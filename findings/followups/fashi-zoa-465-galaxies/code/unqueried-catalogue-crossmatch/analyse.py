"""Build the per-catalogue summary and the per-object match tables from the saved query results."""
import json,glob,os,sys,csv,re,collections,statistics
sys.path.insert(0,os.path.dirname(__file__)); import vz
W=vz.W; R=os.path.join(W,'out','res'); T=os.path.join(W,'out','tables'); os.makedirs(T,exist_ok=True)
cat=vz.load(); N=len(cat); byk={x['FASHI_DR2']:i for i,x in enumerate(cat)}
rule=lambda x: max(12.0,0.6*float(x['size_arcsec']))
def fl(v):
    try: return float(str(v).strip())
    except Exception: return None
summary=[]   # dict rows
matches=[]   # per-object entries on or near the galaxy
neigh=[]     # neighbours with a velocity (HI / redshift catalogues)
def add_match(i,catalogue,name,sep,kind,vel=None,note=''):
    x=cat[i]; dv=None if vel is None else round(vel-float(x['cz_kms']),1)
    matches.append({'FASHI_DR2':x['FASHI_DR2'],'class':x['class'],'cz_FASHI':x['cz_kms'],'size_arcsec':round(float(x['size_arcsec']),1),'rule_arcsec':round(rule(x),1),
        'catalogue':catalogue,'entry':name,'sep_arcsec':round(sep,1),'on_galaxy':'yes' if sep<=rule(x) else 'no','entry_type':kind,'entry_velocity_kms':'' if vel is None else round(vel,1),'dv_kms':'' if dv is None else dv,'note':note})
def summ(catalogue,service,radius,n_proven,control,n_on,n_near,note='',status='ok'):
    summary.append({'catalogue':catalogue,'service':service,'radius_arcsec':radius,'positions_with_proven_answer':n_proven,'failed_or_unproven':N-n_proven,'positive_control':control,'objects_with_entry_on_galaxy':n_on,'objects_with_entry_within_radius':n_near,'status':status,'note':note})

# ---------- 1. VizieR cone runs
TITLES={}
def cone(tab,mirror):
    fn=os.path.join(R,tab.replace('/','_')+'__gal_'+mirror+'.json')
    return json.load(open(fn)) if os.path.exists(fn) else None
def ctrl_txt(d):
    ok=all(c.get('ctrl_ok') and c.get('ack') and not c.get('errs') for c in d.get('chunks',[])) and d.get('chunks')
    return ('%d control rows of the table itself re-found in every request (%d requests)'%(len(d.get('controls',[])),len(d['chunks']))) if ok else 'CONTROL FAILED'
def best(tab):
    c=[(m,cone(tab,m)) for m in ('idia','cfa')]
    c=[(m,d) for m,d in c if d and d.get('n_ok')]
    return c
cone_tabs=sorted(set(re.sub(r'__gal_(idia|cfa)(_off\d+)?\.json$','',os.path.basename(f)) for f in glob.glob(os.path.join(R,'*__gal_*.json'))))
conedata={}
for tu in cone_tabs:
    files=[f for f in glob.glob(os.path.join(R,tu+'__gal_*.json')) if '_off' not in f]
    ds=[json.load(open(f)) for f in files]
    good=[d for d in ds if d.get('n_ok')]
    tab=ds[0]['table']
    if not good:
        summ(tab,'VizieR mirrors (IDIA, CfA)',ds[0].get('radius',''),0,'none: the mirror returned no rows of this table even for the control query',0,0,'NOT QUERIED: '+'; '.join(sorted(set(str(d.get('error','')) for d in ds))),'failed'); continue
    d=max(good,key=lambda d:d['n_ok']); conedata[tab]=d
    rows=d['rows']; on=set(); near=set()
    for r in rows:
        i=r['_idx']; s=fl(r['_r']); near.add(i)
        if s<=rule(cat[i]): on.add(i)
    mir='+'.join(sorted(g['mirror'] for g in good))
    note=''
    if len(good)>1:
        k=[len(g['rows']) for g in good]; note='both mirrors: %s rows'%('/'.join(map(str,k)))
    summ(tab,'VizieR asu-tsv, mirror '+mir,d['radius'],d['n_ok'],ctrl_txt(d),len(on),len(near),note)

# detail extraction for specific cone tables
def rows_of(tab): return conedata.get(tab,{}).get('rows',[])
# APM-North
apm_on=collections.defaultdict(list)
for r in rows_of('I/267/out'):
    i=r['_idx']; s=fl(r['_r'])
    if s<=rule(cat[i]): apm_on[i].append(r)
for i,rs in apm_on.items():
    for r in rs:
        rc=r.get('rClass','').strip(); bc=r.get('bClass','').strip()
        kind='APM class r=%s b=%s (1 = non-stellar, -1 = stellar, 2 = merged, 0 = noise); rmag %s bmag %s'%(rc or '-',bc or '-',r.get('rmag','').strip() or '-',r.get('bmag','').strip() or '-')
        add_match(i,'APM-North (I/267/out)','APM '+r.get('APM-ID','').strip(),fl(r['_r']),kind)
# SDSS DR16
sd_on=collections.defaultdict(list)
for r in rows_of('V/154/sdss16'):
    i=r['_idx']; s=fl(r['_r'])
    if s<=rule(cat[i]) and r.get('mode','').strip()=='1': sd_on[i].append(r)
for i,rs in sd_on.items():
    gal=[r for r in rs if r.get('class','').strip()=='3']
    for r in sorted(gal,key=lambda r: fl(r.get('rPmag')) or 99)[:1]:
        add_match(i,'SDSS DR16 photoObj (V/154/sdss16)',r.get('SDSS16','').strip() or r.get('objID','').strip(),fl(r['_r']),'primary, class=3 (galaxy), r_Petro %s (r_PSF %s), zph %s, zsp %s; brightest of %d primary class-3 rows on the galaxy'%(r.get('rPmag','').strip(),r.get('rpmag','').strip(),r.get('zph','').strip() or '-',r.get('zsp','').strip() or '-',len(gal)))
# LAMOST
for tab in conedata:
    if tab.startswith(('V/164','V/156','V/162')):
        for r in conedata[tab]['rows']:
            i=r['_idx']; s=fl(r['_r'])
            cl=(r.get('Class') or '').strip()
            if cl and cl!='STAR' and s<=30:
                add_match(i,'LAMOST (%s)'%tab,(r.get('Target') or r.get('LAMOST') or r.get('ObsID') or '').strip(),s,'LAMOST class %s, z %s'%(cl,(r.get('z') or '').strip() or '-'))
            elif cl=='STAR' and s<=3.0:
                add_match(i,'LAMOST (%s)'%tab,(r.get('Target') or r.get('LAMOST') or r.get('ObsID') or '').strip(),s,'LAMOST class STAR %s within 3 arcsec of the candidate position'%((r.get('SubClass') or '').strip()))
# Gaia FPR lens
for tab in ('I/361/lenscand','I/361/lenscatn','I/361/lensout'):
    for r in rows_of(tab):
        add_match(r['_idx'],'Gaia FPR lens (%s)'%tab,(r.get('Name') or r.get('Source') or '').strip(),fl(r['_r']),'Gaia source in the field of a quasar candidate')
# GLADE+, XSC, PGC, SGA, 2MRS, 2MZoA: anything within the rule or 30"
for tab in ('VII/291/gladep','VII/233/xsc','VII/237/pgc','J/ApJS/269/3/sga2020','J/ApJS/199/26/table3','J/A+A/704/A252/tablea1a','J/A+A/704/A252/tablea1b','J/A+A/704/A252/tablea1c','J/MNRAS/506/1651/bass_dr3'):
    for r in rows_of(tab):
        s=fl(r['_r'])
        if s<=max(30,rule(cat[r['_idx']])): add_match(r['_idx'],tab,str({k:v for k,v in r.items() if k in('GLADE+','PGC','2MASX','SGA','ID')}),s,'galaxy catalogue entry')

# ---------- 2. whole tables
VEL=['HRV50','HRV','HV','HVel','Vhel','Vsys','cz','RVmom','czA','RVopt','Vcmb']
NAME=['Name','EZOA','HIPASS','2MASX','AGC','Apertif','ZOAG','IRAS','ID','PGC','FASHI','GID','Galaxy']
whole_ok=0
for f in sorted(glob.glob(os.path.join(R,'*__whole.json'))):
    d=json.load(open(f)); tab=d['table']
    if d.get('error') or 'nrows_got' not in d:
        summ(tab,'VizieR mirror, whole table','',0,'none',0,0,'NOT QUERIED: '+str(d.get('error')),'failed'); continue
    if not d.get('nrows_with_pos'):
        continue  # tables without coordinates (notes, references, name-keyed): handled by name below where relevant
    rows=d.get('rows',[]); on=set(); near=set()
    for r in rows:
        i=r['_idx']; x=cat[i]
        nm=next((str(r[k]).strip() for k in NAME if r.get(k) not in (None,'')),'recno '+str(r.get('recno','')).strip())
        v=next((fl(r[k]) for k in VEL if fl(r.get(k)) is not None),None)
        if 'SCPMA' in tab and tab.endswith('table6'): v=None
        if r['_sep_gal']<=rule(x): on.add(i)
        if r['_sep_gal']<=90: near.add(i)
        if r['_sep_gal']<=max(30,rule(x)) and 'SCPMA' not in tab: add_match(i,tab,nm,r['_sep_gal'],'catalogue entry',v)
        if 'SCPMA/67.19511/table2' in tab: continue
        neigh.append({'FASHI_DR2':x['FASHI_DR2'],'cz_FASHI':x['cz_kms'],'W50_FASHI':x['W50_kms'],'catalogue':tab,'entry':nm,'sep_from_galaxy_arcsec':r['_sep_gal'],'sep_from_HI_arcsec':r['_sep_hi'],'entry_velocity_kms':'' if v is None else v,'dv_kms':'' if v is None else round(v-float(x['cz_kms']),1),'velocity_consistent':'' if v is None else ('yes' if abs(v-float(x['cz_kms']))<max(300,0.75*float(x['W50_kms'])) else 'no')})
    comp=d.get('complete') and d.get('selftest_ok')
    summ(tab,'VizieR asu-tsv, mirror %s, whole table matched locally'%d['mirror'],'90 (galaxy) / 600 (H I position)',N if comp else 0,'%s of %s rows downloaded; shifted-row self-test %s; Dec range %.1f to %.1f'%(d['nrows_got'],d['nrows_meta'] if d['nrows_meta'] is not None else 'n/a',('passed' if d.get('selftest_ok') else 'FAILED'),d['dec_range'][0],d['dec_range'][1]),len(on),len(near),'%d rows within 600 arcsec of an H I or galaxy position'%len(rows),'ok' if comp else 'failed')

# 2MZoA velocity tables (no coordinates): join by 2MASX name to tablea1a/b/c neighbours
try:
    a2=vz.parse(open(os.path.join(W,'out','whole','J_A+A_704_A252_tablea2.tsv')).read())[0]; a3=vz.parse(open(os.path.join(W,'out','whole','J_A+A_704_A252_tablea3.tsv')).read())[0]
    def namepos(n):
        m=re.match(r'(\d\d)(\d\d)(\d\d)(\d\d)([+-])(\d\d)(\d\d)(\d\d)(\d)',n.strip())
        if not m: return None
        h,mi,s,cs,sg,d,dm,ds,dd=m.groups(); ra=15*(int(h)+int(mi)/60+(int(s)+int(cs)/100)/3600); de=(int(d)+int(dm)/60+(int(ds)+int(dd)/10)/3600)*(-1 if sg=='-' else 1); return ra,de
    for lab,tabrows,vc in (('J/A+A/704/A252/tablea2',a2,'v(opt)'),('J/A+A/704/A252/tablea3',a3,'v(HI)')):
        npos=0; on=set(); near=set(); nn=0
        for r in tabrows:
            p=namepos(r.get('2MASX',''))
            if not p: continue
            npos+=1
            for i,x in enumerate(cat):
                if abs(p[1]-float(x['Dec_gal']))>0.2: continue
                sg=vz.sep(p[0],p[1],float(x['RA_gal']),float(x['Dec_gal'])); sh=vz.sep(p[0],p[1],float(x['RA_HI']),float(x['Dec_HI']))
                if min(sg,sh)<=600:
                    nn+=1; v=fl(r.get(vc))
                    if sg<=rule(x): on.add(i)
                    if sg<=90: near.add(i)
                    neigh.append({'FASHI_DR2':x['FASHI_DR2'],'cz_FASHI':x['cz_kms'],'W50_FASHI':x['W50_kms'],'catalogue':lab+' ('+r.get('r_'+vc,'').strip()+')','entry':'2MASX J'+r['2MASX'].strip(),'sep_from_galaxy_arcsec':round(sg,1),'sep_from_HI_arcsec':round(sh,1),'entry_velocity_kms':'' if v is None else v,'dv_kms':'' if v is None else round(v-float(x['cz_kms']),1),'velocity_consistent':'' if v is None else ('yes' if abs(v-float(x['cz_kms']))<max(300,0.75*float(x['W50_kms'])) else 'no')})
        summ(lab,'VizieR mirror idia, whole table; positions decoded from the 2MASX designation','90 / 600',N,'%d of %d rows downloaded and decoded; every 2MASX name in it is also a row of tablea1a-c, which were cone-searched with controls'%(npos,len(tabrows)),len(on),len(near),'%d rows within 600 arcsec'%nn)
except Exception as e:
    summ('J/A+A/704/A252/tablea2+a3','VizieR mirror','',0,'none',0,0,'NOT QUERIED: '+repr(e)[:100],'failed')

# FASHI DR1 self-match = end-to-end positive control of the position+velocity comparison
d=json.load(open(os.path.join(R,'J_other_SCPMA_67.19511_table2__whole.json')))
bestm={}
for r in d['rows']:
    i=r['_idx']
    if r['_sep_hi']<=30 and (i not in bestm or r['_sep_hi']<bestm[i]['_sep_hi']): bestm[i]=r
dvs=[fl(r['cz'])-float(cat[i]['cz_kms']) for i,r in bestm.items()]
fashi_ctrl={'n_in_DR1_within_30arcsec':len(bestm),'median_abs_dv':round(statistics.median(abs(v) for v in dvs),2),'max_abs_dv':round(max(abs(v) for v in dvs),1),'n_abs_dv_lt_50':sum(abs(v)<50 for v in dvs),'median_sep_hi':round(statistics.median(r['_sep_hi'] for r in bestm.values()),1)}
# FASHI DR1 table 6 SDSS identifications: compare the SDSS position with the candidate
d6=json.load(open(os.path.join(R,'J_other_SCPMA_67.19511_table6__whole.json')))
for r in d6['rows']:
    i=r['_idx']; x=cat[i]
    if r['_sep_hi']>60: continue
    s=vz.sep(fl(r['RASdeg']),fl(r['DESdeg']),float(x['RA_gal']),float(x['Dec_gal']))
    hit=[q for q in rows_of('V/154/sdss16') if q['_idx']==i and q.get('objID','').strip()==r['objid'].strip()]
    if hit:
        q=hit[0]; s=fl(q['_r']); kind='SDSS object that FASHI DR1 (Zhang+ 2024) paired with this H I source (FASHI ID %s); found in SDSS DR16 as %s, primary, class %s (3 = galaxy), r_Petro %s, zph %s; separation from the DR16 position'%(r['FASHI'].strip(),q.get('SDSS16','').strip(),q.get('class','').strip(),q.get('rPmag','').strip(),q.get('zph','').strip() or '-')
    else: kind='SDSS object that FASHI DR1 (Zhang+ 2024) paired with this H I source (FASHI ID %s); not within 30 arcsec of the candidate; separation from the table coordinates (0.001 deg precision)'%r['FASHI'].strip()
    add_match(i,'FASHI DR1 Table 6, SDSS identification (J/other/SCPMA/67.19511/table6)','SDSS objid '+r['objid'].strip(),s,kind)

# ---------- 3. NED, SIMBAD
for nm,lab,namek,typek in (('NED_objdir','NED (TAP, NEDTAP.objdir)','prefname','prefphytype'),('SIMBAD_cfa_basic','SIMBAD (CfA mirror TAP, basic)','main_id','otype')):
    fn=os.path.join(R,nm+'.json')
    if not os.path.exists(fn): summ(lab,'TAP',90,0,'none',0,0,'NOT QUERIED','failed'); continue
    d=json.load(open(fn)); on=set(); near=set(); galon=set(); nrows=0
    BOR=('WISEA','2MASS J','SSTSL2','Gaia','UGPS','SDSS J','GALEXASC','GALEXMSC','IRAS')
    STAR=('*','PM*','IR','NIR','MIR','Y*?','LP*','LP?','EB*','V*','RR*','HB*','RG*','C*','Em*','Y*O','dS*','')
    GALT=('G','GPair','GTrpl','GGroup','GClstr','QSO','GiG','GiC','LSB','H2G','EmG','AGN','SBG','BiC','IG','PaG','rG','Sy1','Sy2','SyG','LIN','bCG','HI','GrG','ClG','PCG','SCG','QGroup')
    for k,rows in d['res'].items():
        i=byk[k]; x=cat[i]
        for r in rows:
            nrows+=1
            s=vz.sep(float(r['ra']),float(r['dec']),float(x['RA_gal']),float(x['Dec_gal']))
            z=fl(r.get('z')) if nm.startswith('NED') else fl(r.get('rvz_redshift'))
            typ=(r.get(typek) or '').strip()
            isgal = typ in GALT or (nm.startswith('NED') and z is not None and abs(z)>0.001 and typ not in('*','PM*','Nova','SN'))
            if s<=rule(x):
                on.add(i)
                if isgal: galon.add(i)
                pn=r[namek]
                notable = isgal or pn.startswith(('2MASX','2MASXi','PGC','UGC','NVSS','2CXO','AT ','SN ','PS1','ZOAG','IRAS','GALEXASC')) or typ in('SN',) or (nm.startswith('SIMBAD') and typ not in STAR)
                if notable: add_match(i,lab,pn,s,'type "%s"'%typ+(', z=%s'%r.get('z') if z is not None else ', no redshift'),None if z is None else z*299792.458)
            elif s<=90 and isgal:
                near.add(i); add_match(i,lab,r[namek],s,'type "%s"'%typ+(', z=%s'%z if z is not None else ''),None if z is None else z*299792.458,'not on the galaxy')
    cl=d.get('ctrl_log',[]); cok=all(isinstance(c[1],int) and c[1]>0 for c in cl) and cl
    summ(lab,'TAP cone per candidate',90,len(d['res']),('control cone (Maffei 1, 39.1478 +59.6549) returned %s rows on each of %d calls'%(cl[0][1],len(cl))) if cok else 'CONTROL FAILED',len(galon),len(near),'%d objects returned in all; %d candidates have any NED/SIMBAD object inside the rule radius (mostly WISE/2MASS point sources); the count on the left is galaxy-type or redshift entries only'%(nrows,len(on)) ,'ok' if not d['fail'] else 'partial')

# ---------- 4. Gaia DR4
fn=os.path.join(R,'GaiaDR4_galaxy_qso_candidates.json')
if os.path.exists(fn):
    d=json.load(open(fn)); on=set(); near=set()
    for k,rows in d['res'].items():
        i=byk[k]; x=cat[i]
        for r in rows:
            s=vz.sep(float(r['ra']),float(r['dec']),float(x['RA_gal']),float(x['Dec_gal'])); near.add(i)
            if s<=rule(x): on.add(i)
            if s<=max(rule(x),30): add_match(i,'Gaia DR4 galaxy_candidates / qso_candidates','Gaia DR4 '+r['source_id'],s,'G=%s; in galaxy_candidates: %s (DSC combmod P_galaxy %s); in qso_candidates: %s (DSC combmod P_quasar %s)'%(r.get('phot_g_mean_mag','')[:5],'yes' if r.get('gal_sid') else 'no',('%.3g'%float(r['pgal'])) if r.get('pgal') else '-','yes' if r.get('qso_sid') else 'no',('%.3g'%float(r['pqso'])) if r.get('pqso') else '-'))
    cl=d.get('ctrl_log',[]); cok=all(isinstance(c[1],int) and c[1]>0 for c in cl) and cl
    summ('Gaia DR4 galaxy_candidates + qso_candidates','ESA Gaia archive TAP, cone per candidate',30,len(d['res']),('control cone on a known galaxy_candidates source returned %s row on each of %d calls'%(cl[0][1],len(cl))) if cok else 'CONTROL FAILED',len(on),len(near),'%d failed queries'%len(d['fail']),'ok' if len(d['res'])==N else 'partial')
else: summ('Gaia DR4 galaxy_candidates + qso_candidates','ESA Gaia archive TAP',30,0,'none',0,0,'NOT QUERIED','failed')
for nm in ('GaiaFPR_lens_observation',):
    summ('Gaia FPR lens_observation (= I/361/lensobs)','ESA Gaia archive TAP upload; VizieR mirrors',30,0,'none',0,0,'NOT QUERIED: archive upload join timed out (HTTP 408) and a single cone takes 40 s on this unindexed table; neither VizieR mirror serves it. Its parent component table (lens_candidates = I/361/lenscand) was queried.','failed')

# ---------- 5. literature lists
fn=os.path.join(R,'literature_lists.json')
if os.path.exists(fn):
    d=json.load(open(fn))
    for k,v in d.items():
        on=set()
        for (fid,name,s_hi,s_gal) in v['hits_within_300arcsec']:
            i=byk[fid]
            if s_gal<=rule(cat[i]): on.add(i)
        summ(k,'arXiv e-print source tables, coordinate names parsed','300',N,'%d coordinate names parsed from the source'%v['n_names'],len(on),len(v['hits_within_300arcsec']),'only the rows printed in the paper source; full electronic tables not available','ok' if v['n_names'] else 'failed')
# Nazarova entry with velocity (table row: FASHI ID 20230057490, optical J061001.06-053315.0, V_LG 568, cz 719, W50 39)
i=byk['J060959.71-053313.5']; x=cat[i]
add_match(i,'Nazarova, Makarov, Karachentsev & Zhang 2026 (arXiv:2604.09082), table of new Local Volume candidates','FASHI ID 20230057490, optical J061001.06-053315.0',vz.sep(92.504417,-5.554167,float(x['RA_gal']),float(x['Dec_gal'])),'published optical identification of this FASHI source as a new dwarf galaxy candidate',719.0,'cz 719, W50 39 km/s in that table')

# ---------- 6. WISExSCOS, LS DR10
fn=os.path.join(R,'wxscos_hits.json')
if os.path.exists(fn):
    d=json.load(open(fn)); h=d['header']; on=set(); near=set(); ctrl=[x for x in d['hits'] if x['FASHI_DR2'].startswith('CONTROL')]
    for hrow in d['hits']:
        if hrow['FASHI_DR2'].startswith('CONTROL'): continue
        i=byk[hrow['FASHI_DR2']]; x=cat[i]; row=dict(zip(h,hrow['row']))
        if hrow['sep_gal']<=90: near.add(i)
        if hrow['sep_gal']<=rule(x): on.add(i)
        if hrow['sep_gal']<=max(30,rule(x)): add_match(i,'WISExSCOS photo-z (Bilicki+ 2016)',row['wiseX'],hrow['sep_gal'],'photometric redshift %s; W1 %s, B %s, R %s'%(row['zPhoto_Corr'],row['w1mCorr'],row['bCalCorr'],row['rCalCorr']))
    summ('WISExSCOS photometric redshift catalogue (Bilicki+ 2016)','WFAU/SSA bulk file wiseScosPhotoz160708.csv.gz, streamed and matched locally',120,N if len(ctrl)>=2 and d['n']>18e6 else 0,'%d rows read; both control positions (rows 1 and 2 of the file, one shifted 5 arcsec) re-found: %s'%(d['n'],len(ctrl)>=2),len(on),len(near),'catalogue is masked at |b|<10 deg and in high-extinction areas','ok' if len(ctrl)>=2 else 'failed')
else: summ('WISExSCOS photometric redshift catalogue (Bilicki+ 2016)','WFAU/SSA bulk file','120',0,'none',0,0,'NOT QUERIED (download not finished)','failed')
fn=os.path.join(R,'LSDR10_viewer_tractor.json')
if os.path.exists(fn):
    d=json.load(open(fn)); on=set(); near=set()
    for k,rows in d['res'].items():
        i=byk[k]; x=cat[i]
        if rows: near.add(i)
        bestr=None
        for r in rows:
            s_=vz.sep(float(r['ra']),float(r['dec']),float(x['RA_gal']),float(x['Dec_gal']))
            if s_<=rule(x) and r['type'] not in ('PSF','DUP'):
                if bestr is None or float(r.get('shape_r') or 0)>float(bestr[1].get('shape_r') or 0): bestr=(s_,r)
        if bestr:
            on.add(i); r=bestr[1]
            add_match(i,'Legacy Surveys DR10 tractor (legacysurvey.org viewer, layer ls-dr10)','brick %s objid %d (release %d)'%(r.get('brickname'),int(r.get('objid',0)),int(r.get('release',0))),bestr[0],'tractor type %s (extended), half-light radius %.1f arcsec; largest extended source on the galaxy'%(r['type'],float(r.get('shape_r') or 0)))
    cl=d.get('ctrl_log',[]); okc=[c for c in cl if isinstance(c[1],int) and c[1]>0]
    summ('Legacy Surveys DR10 tractor catalogue (the source of VII/300 "LS-DR10-photoz")','legacysurvey.org viewer cat.fits box query, 60 arcsec box',30,len(d['res']),'control box in COSMOS returned %d rows on %d of %d calls; the other %d control calls failed at the TLS handshake and were not empty answers'%(okc[0][1] if okc else 0,len(okc),len(cl),len(cl)-len(okc)),len(on),len(near),'%d of %d candidates lie inside the DR10 footprint (any tractor row in the box). Photometric redshifts themselves were NOT obtained: NOIRLab Data Lab refused connections all session'%(len(near),N),'ok' if len(d['res'])==N and not d['fail'] else 'partial')
else: summ('Legacy Surveys DR10 tractor catalogue','legacysurvey.org viewer',30,0,'none',0,0,'NOT QUERIED','failed')
summ('Legacy Surveys DR10 photo_z table (NOIRLab Data Lab ls_dr10.photo_z)','NOIRLab Data Lab query service',30,0,'control cone worked once (92 rows), then the database refused connections ("too many clients already")',0,0,'NOT QUERIED: 1 of 465 positions answered before the service failed','failed')
for lab,why in (('HyperLEDA (live database)','both hosts (atlas.obs-hp.fr, leda.univ-lyon1.fr) answered HTTP 403 "Forbidden" to scripted requests; the 2003 PGC snapshot VII/237 was queried instead'),
                ('VizieR at CDS Strasbourg (TAPVizieR, X-Match, asu)','connection timeouts or "Page unavailable" all session; two mirrors used instead'),
                ('UKIDSS GPS source table (II/316/gps6)','not served by either mirror; no published GPS galaxy catalogue is known to us'),
                ('SDSS DR7 photometric classes (II/294/sdss7)','not served by either mirror; SDSS DR16 photoObj (queried) contains the same imaging'),
                ('Legacy Surveys DR8 photo-z, Duncan 2022 (VII/292/north, /south)','not served by either mirror'),
                ('Legacy Surveys DR10 photo-z (VII/300/desils10)','not served by either mirror (not found on IDIA; empty on CfA)'),
                ('Yuan & Wen 2026 FASHI DR2 group members, full table (arXiv:2609.24060)','full table is at CDS only; CDS was down. The 18 rows printed in the paper were checked')):
    summ(lab,'-','',0,'none',0,0,'NOT QUERIED: '+why,'failed')

# ---------- offset control
offc={}
for tab,key in (('I/267/out','APM'),('V/154/sdss16','SDSS')):
    fn=os.path.join(R,tab.replace('/','_')+'__gal_idia_off180.json')
    if not os.path.exists(fn): continue
    d=json.load(open(fn))
    if d.get('n_ok')!=N: continue
    real=conedata[tab]
    def count(dd,pred):
        s=set()
        for r in dd['rows']:
            i=r['_idx']
            if fl(r['_r'])<=rule(cat[i]) and pred(r): s.add(i)
        return len(s)
    if key=='APM':
        preds={'any APM entry':lambda r:True,'APM non-stellar in r or b (class 1)':lambda r:(r.get('rClass','').strip()=='1' or r.get('bClass','').strip()=='1')}
    else:
        preds={'any primary row':lambda r:r.get('mode','').strip()=='1','primary class=3 (galaxy)':lambda r:r.get('mode','').strip()=='1' and r.get('class','').strip()=='3','primary class=3 with r_Petro<20':lambda r:r.get('mode','').strip()=='1' and r.get('class','').strip()=='3' and (fl(r.get('rPmag')) or 99)<20,
               'primary class=3 with r_Petro<18.5':lambda r:r.get('mode','').strip()=='1' and r.get('class','').strip()=='3' and (fl(r.get('rPmag')) or 99)<18.5}
    cov_real=len(set(r['_idx'] for r in real['rows'])); cov_off=len(set(r['_idx'] for r in d['rows']))
    offc[tab]={'positions_with_any_row_within_30arcsec':{'candidates':cov_real,'offset_180arcsec_north':cov_off}}
    for k,p in preds.items(): offc[tab][k]={'candidates':count(real,p),'offset_180arcsec_north':count(d,p)}

# APM offset control: the full rerun could not be completed (mirror stopped answering); use the one request that was
# answered in full with its control rows (first 240 positions) if the complete result is absent
if 'I/267/out' not in offc:
    rawf=os.path.join(W,'out','raw','I_267_out__gal_off180_idia','chunk0000.tsv')
    if os.path.exists(rawf) and 'I/267/out' in conedata:
        rws,ncon,errs=vz.parse(open(rawf).read())
        if ncon==242 and not errs and {241,242}<=set(int(r['_q']) for r in rws):
            offrows=[dict(r,_idx=int(r['_q'])-1) for r in rws if int(r['_q'])<=240]
            realrows=[r for r in conedata['I/267/out']['rows'] if r['_idx']<240]
            def cnt(rr,pred):
                return len(set(r['_idx'] for r in rr if fl(r['_r'])<=rule(cat[r['_idx']]) and pred(r)))
            offc['I/267/out (first 240 positions only)']={'positions_with_any_row_within_30arcsec':{'candidates':len(set(r['_idx'] for r in realrows)),'offset_180arcsec_north':len(set(r['_idx'] for r in offrows))},
              'any APM entry':{'candidates':cnt(realrows,lambda r:True),'offset_180arcsec_north':cnt(offrows,lambda r:True)},
              'APM non-stellar in r or b (class 1)':{'candidates':cnt(realrows,lambda r:(r.get('rClass','').strip()=='1' or r.get('bClass','').strip()=='1')),'offset_180arcsec_north':cnt(offrows,lambda r:(r.get('rClass','').strip()=='1' or r.get('bClass','').strip()=='1'))},
              'APM class 1 or 2 in r or b':{'candidates':cnt(realrows,lambda r:(r.get('rClass','').strip() in('1','2') or r.get('bClass','').strip() in('1','2'))),'offset_180arcsec_north':cnt(offrows,lambda r:(r.get('rClass','').strip() in('1','2') or r.get('bClass','').strip() in('1','2')))}}
fn2=os.path.join(R,'GaiaDR4_galaxy_qso_candidates_off180.json'); fn1=os.path.join(R,'GaiaDR4_galaxy_qso_candidates.json')
if os.path.exists(fn2) and os.path.exists(fn1):
    keys_off=set(json.load(open(fn2))['res'].keys())
    def gcount(fn,off):
        d=json.load(open(fn)); a=set(); b=set()
        d['res']={k:v for k,v in d['res'].items() if k in keys_off}
        for k,rows in d['res'].items():
            i=byk[k]; x=cat[i]
            for r in rows:
                s_=vz.sep(float(r['ra']),float(r['dec']),float(x['RA_gal']),float(x['Dec_gal'])+off/3600.)
                if s_<=rule(x):
                    if r.get('gal_sid'): a.add(i)
                    if r.get('qso_sid'): b.add(i)
        return len(d['res']),len(a),len(b)
    c1=gcount(fn1,0); c2=gcount(fn2,180)
    offc['Gaia DR4 (positions answered in both runs)']={'positions_answered':{'candidates':c1[0],'offset_180arcsec_north':c2[0]},'galaxy_candidates source inside rule radius':{'candidates':c1[1],'offset_180arcsec_north':c2[1]},'qso_candidates source inside rule radius':{'candidates':c1[2],'offset_180arcsec_north':c2[2]}}
# ---------- final accounting (one flag set per object)
flags=collections.defaultdict(set)
for m in matches:
    if m['on_galaxy']!='yes': continue
    c=m['catalogue']; k=m['FASHI_DR2']; t=m['entry_type']
    if c.startswith('Nazarova'): flags[k].add('A:published optical identification (Nazarova+ 2026)')
    elif c.startswith('FASHI DR1 Table 6'): flags[k].add('A:SDSS counterpart already listed in FASHI DR1 Table 6')
    elif c.startswith('NED') and m['entry'].startswith('2MASXi'): flags[k].add('A:2MASXi extended source (NED)')
    elif c.startswith('NED') and 'type "G' in t: flags[k].add('A:NED galaxy-type entry')
    elif c.startswith('SIMBAD'): flags[k].add('A:SIMBAD galaxy-type entry')
    elif c.startswith('SDSS DR16'):
        rp=fl(t.split('r_Petro ')[1].split(' ')[0]) if 'r_Petro ' in t else None
        flags[k].add('B:SDSS DR16 primary class-3 object, r_Petro<20' if (rp is not None and rp<20) else 'B:SDSS DR16 primary class-3 object, r_Petro>=20')
    elif c.startswith('APM'):
        if 'r=1 ' in t or 'b=1 ' in t: flags[k].add('B:APM-North non-stellar (class 1) image')
        elif 'r=2 ' in t or 'b=2 ' in t: flags[k].add('B:APM-North merged (class 2) image')
        else: flags[k].add('C:APM-North stellar or noise image only')
    elif c.startswith('Legacy Surveys DR10'): flags[k].add('B:LS DR10 extended tractor source')
    elif c.startswith('Gaia DR4'):
        flags[k].add('B:Gaia DR4 galaxy_candidates source' if 'galaxy_candidates: yes' in t else 'C:Gaia DR4 qso_candidates source')
    elif c.startswith('WISExSCOS'): flags[k].add('B:WISExSCOS galaxy')
    elif c.startswith('LAMOST'): flags[k].add('C:LAMOST spectrum, class %s'%('STAR' if 'STAR' in t else 'Unknown'))
    elif c.startswith('NED'):
        e=m['entry']; flags[k].add('C:NED %s'%('GALEX ASC UV source' if e.startswith('GALEXASC') else 'NVSS radio source' if e.startswith('NVSS') else 'Chandra source' if e.startswith('2CXO') else 'transient (AT 2017juj / PS17gcd)' if e.startswith(('AT ','PS1')) else 'other'))
    else: flags[k].add('C:other entry (%s)'%c[:40])
# remove the weaker APM/SDSS duplicates of the same kind
for k,f in flags.items():
    if 'B:APM-North non-stellar (class 1) image' in f: f.discard('B:APM-North merged (class 2) image'); f.discard('C:APM-North stellar or noise image only')
    if 'B:APM-North merged (class 2) image' in f: f.discard('C:APM-North stellar or noise image only')
A=set(k for k,f in flags.items() if any(x.startswith('A:') for x in f)); B=set(k for k,f in flags.items() if any(x.startswith('B:') for x in f)); C=set(k for k,f in flags.items() if any(x.startswith('C:') for x in f))
Bstrong=set(k for k,f in flags.items() if any(x in ('B:SDSS DR16 primary class-3 object, r_Petro<20','B:APM-North non-stellar (class 1) image','B:LS DR10 extended tractor source','B:Gaia DR4 galaxy_candidates source','B:WISExSCOS galaxy') for x in f))
fc=collections.Counter(x for f in flags.values() for x in f)
final={'n_candidates':N,'A_prior_identification_or_galaxy_catalogue_entry':sorted(A),'n_A':len(A),'n_B_survey_galaxy_flag_any':len(B),'n_B_excluding_faint_SDSS_and_APM_merged':len(Bstrong),'n_C_other_source_at_position_only':len(C-A-B),
 'n_A_or_B':len(A|B),'n_unmatched_no_A_no_B':N-len(A|B),'n_A_or_Bstrong':len(A|Bstrong),'n_unmatched_no_A_no_Bstrong':N-len(A|Bstrong),'n_no_entry_of_any_kind_A_B_C':N-len(A|B|C),'flag_counts':dict(sorted(fc.items()))}
cls={x['FASHI_DR2']:x['class'] for x in cat}
final['split_by_parent_class']={c:{'n':sum(1 for x in cat if x['class']==c),'A':sum(1 for k in A if cls[k]==c),'B_any':sum(1 for k in B if cls[k]==c),'B_strong':sum(1 for k in Bstrong if cls[k]==c)} for c in ('A','B')}
half=N//2; order=[x['FASHI_DR2'] for x in cat]
final['split_half_by_catalogue_order']={'first_%d'%half:{'A':sum(1 for k in A if order.index(k)<half),'B_any':sum(1 for k in B if order.index(k)<half)},'last_%d'%(N-half):{'A':sum(1 for k in A if order.index(k)>=half),'B_any':sum(1 for k in B if order.index(k)>=half)}}
with open(os.path.join(T,'per_object_status.csv'),'w',newline='') as f:
    w=csv.writer(f); w.writerow(['FASHI_DR2','class','cz_kms','RA_gal','Dec_gal','size_arcsec','tier','flags'])
    for x in cat:
        k=x['FASHI_DR2']; fset=sorted(flags.get(k,[]))
        tier='A' if k in A else ('B' if k in B else ('C' if k in C else 'none'))
        w.writerow([k,x['class'],x['cz_kms'],x['RA_gal'],x['Dec_gal'],round(float(x['size_arcsec']),1),tier,' | '.join(fset)])
json.dump(final,open(os.path.join(T,'final_counts.json'),'w'),indent=1)
print('FINAL',json.dumps({k:v for k,v in final.items()},indent=1))
# ---------- write
def wcsv(fn,rows,cols=None):
    if not rows: open(os.path.join(T,fn),'w').write(''); return
    cols=cols or list(rows[0].keys())
    with open(os.path.join(T,fn),'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=cols); w.writeheader(); [w.writerow(r) for r in rows]
manual=('II/294/sdss7','II/316/gps6','VII/292/north','VII/292/south','VII/300/desils10','I/361/lensobs','I/361/ssosour','J/A+A/704/A252/tablea2','J/A+A/704/A252/tablea3','J/A+A/704/A252/tablea4')
okn=set(s_['catalogue'] for s_ in summary if s_['status']=='ok')
summary=[s_ for s_ in summary if not (s_['status']=='failed' and (s_['catalogue'] in okn or any(o.startswith(s_['catalogue']+'/') for o in okn) or (s_['catalogue'] in manual and s_['service'].startswith('VizieR mirrors'))))]
summary.sort(key=lambda s_:(s_['status']!='ok',s_['catalogue']))
matches.sort(key=lambda m:(m['FASHI_DR2'],m['catalogue'],m['sep_arcsec']))
wcsv('catalogue_summary.csv',summary); wcsv('per_object_matches.csv',matches)
neigh.sort(key=lambda m:(m['FASHI_DR2'],m['sep_from_galaxy_arcsec'])); wcsv('neighbours_with_velocity.csv',neigh)
json.dump({'fashi_dr1_selfmatch_control':fashi_ctrl,'offset_control':offc},open(os.path.join(T,'controls.json'),'w'),indent=1)
print('summary rows',len(summary),'ok',sum(s['status']=='ok' for s in summary),'failed',sum(s['status']=='failed' for s in summary),'partial',sum(s['status']=='partial' for s in summary))
print('FASHI DR1 control',fashi_ctrl); print('offset control',json.dumps(offc,indent=1))
onm=[m for m in matches if m['on_galaxy']=='yes']
print('per-object on-galaxy entries',len(onm),'objects',len(set(m['FASHI_DR2'] for m in onm)))
print(collections.Counter(m['catalogue'][:60] for m in onm))
vc=[n for n in neigh if n['velocity_consistent']=='yes']
print('neighbours w/ velocity',sum(1 for n in neigh if n['dv_kms']!=''),'consistent',len(vc))
print('   objects with a velocity-consistent neighbour:',len(set(n['FASHI_DR2'] for n in vc)),'min sep from galaxy',min(n['sep_from_galaxy_arcsec'] for n in vc),'min sep from HI',min(n['sep_from_HI_arcsec'] for n in vc))
