"""S128-D independent source/contract review, no run.py import."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
import argparse,json,hashlib,math,collections,itertools,importlib.util,sys,zipfile,difflib
from pathlib import Path
from fractions import Fraction as F
import numpy as np
CORE='d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d'
H=['H0','H1','H2','H3'];ROLES=['axis','target','control','flux'];SCALES=['micro','macro']
SC=['nominal','frame_shift','misaligned','hidden_alias','hidden_swap','declared_swap']
METHODS=['RAW_SIGNAL','RAW_ALL','CORRECTED','CORRECTED_ALL']
C=collections.Counter()
def ck(k,v):assert bool(v),k;C[k]+=1
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def latent(label):return np.array([.8 if label&1 else -.8,.8 if label&2 else -.8])
def draw(seed,label):
    rng=np.random.default_rng(np.random.SeedSequence([128,seed]))
    state=latent(label);g=float(rng.normal(0,.35));noise=rng.normal(0,.09,2);u=rng.uniform(-.02,.02,(2,4))
    x=[]
    for i in range(2):
        common=g+float(rng.normal(0,.07))
        x.append([common+rng.normal(0,.04), state[0]+common+noise[0]+rng.normal(0,.08),common+rng.normal(0,.04),state[1]+common+noise[1]+rng.normal(0,.08)])
    return np.array(x),u
def scene(p,u,label,s):
    x=p.copy()
    if s=='frame_shift':x+=1.2
    elif s=='misaligned':x[:,0]+=.7;x[:,2]+=.7
    if s=='hidden_alias':label=label^3
    y=x+u
    if s in ('hidden_swap','declared_swap'):x=x[:,[1,0,3,2]];y=y[:,[1,0,3,2]]
    return x,y,label
def vector(x,method):
    out={}
    for i,scale in enumerate(SCALES):
        v=x[i].copy()
        if method.startswith('CORRECTED'):v[1]-=v[0];v[3]-=v[2]
        for j,r in enumerate(ROLES):
            if method.endswith('ALL') or r in ('target','flux'):out[f'{r}:{scale}']=float(v[j])
    return out
def interval(v,r):
    lo,hi=F.from_float(v)-F.from_float(r),F.from_float(v)+F.from_float(r);a,b=float(lo),float(hi)
    if F.from_float(a)>lo:a=math.nextafter(a,-math.inf)
    if F.from_float(b)<hi:b=math.nextafter(b,math.inf)
    return [a,b]
def radius(method,k):return .04 if method.startswith('CORRECTED') and k.split(':')[0] in ('target','flux') else .02
def catalog(cal,method,mode):return cal['fixed'] if mode=='fixed' else {h:r['bounds'] for h,r in cal['info'][method][mode].items()}
def modelpacket(b,obs=False):
    p={'status':'declared_bound','provenance':'review synthetic bound','bounds':b}
    if obs:p.update(available_at_exclusive=128,resolution_declared=True,independence_declared=False)
    return p
def meta(k,basis,support=None):return {'basis':basis,'unit':'synthetic_unit','support':support or 'declared_'+k,'provenance':'review external declaration'}
def request(vals,method,mode,boxes,declared_swap):
    keys=list(vals)
    co=[]
    for k in keys:
        role,scale=k.split(':');co.append({'id':k,'level':scale,'scale':scale,'role':role,'field':None,'backend':'external','quantity_type':'declared_signed_sensor_coordinate','unit':'synthetic_unit','kind':'numeric','support':'declared_'+k})
    obs={k:modelpacket(interval(x,radius(method,k)),True) for k,x in vals.items()}
    om={k:meta(k,'instrument_interval','SWAPPED_ROLE_SUPPORT' if declared_swap else None) for k in keys}
    hs=[];pm={}
    for h in H:
        hs.append({'id':h,'labels':{'mechanism':h},'predictions':{k:modelpacket(boxes[h][k]) for k in keys}})
        pm[h]={}
        for k in keys:
            if mode=='fixed':pm[h][k]=meta(k,'declared_model_box')
            else:pm[h][k]=meta(k,'group_calibrated_envelope')|{'calibration':{'group_unit':'independent simulated acquisition group','split_provenance':'review recalibration','n_calibration_groups':39,'rank':36,'alpha':'0.1','exchangeability_declared':True,'frozen_before_observation_declared':True,'simultaneous_coordinates':keys if mode=='joint' else [k]}}
    role,scale=keys[0].split(':')
    return {'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'questions':['mechanism'],'coordinates':co,'observations':obs,'views':[{'id':'joint','coordinates':keys,'extends':[]}],
       'catalog':{'id':f'{method}:{mode}','provenance':'review reconstructed frozen inputs','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':hs},
       'uncertainty_contract':{'schema':'tlog-finite-inverse-uncertainty-v1','available_at_exclusive':0,'provenance':'review','catalog_scope_complete_declared':False,'observation_metadata':om,'prediction_metadata':pm},
       'class_mc':{'schema':'tlog-class-mc-v1','available_at_exclusive':0,'draws':8,'seed':128,'sampling':'uniform_catalog_rows_with_replacement','catalog_scope_complete_declared':False,'provenance':'review','queries':[{'id':'query','view':'joint','level':scale,'scale':scale,'role':role,'question':'mechanism','mode':'noncausal_resampling','classes_by_hypothesis':{'H0':['C1'],'H1':['C1','C3'],'H2':['C3','C5'],'H3':None}}]}}
def load(core):
    ck('core_sha',sha(core)==CORE)
    spec=importlib.util.spec_from_file_location('d_independent_core',str(core));m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
def verify_archive(p):
    with zipfile.ZipFile(p) as z:
        ck('zip_crc',z.testzip() is None)
        lines=z.read('ARCHIVE_SHA256SUMS').decode().splitlines();seen=set()
        for line in lines:
            h,n=line.split('  ',1);seen.add(n);ck('zip_hash',hashlib.sha256(z.read(n)).hexdigest()==h)
        ck('zip_member_set',seen|{'ARCHIVE_SHA256SUMS'}==set(z.namelist()))
        prefix='public/' if 'public/SHA256SUMS.txt' in seen else ''
        for line in z.read(prefix+'SHA256SUMS.txt').decode().splitlines():
            h,n=line.split('  ',1);ck('zip_public_manifest',hashlib.sha256(z.read(prefix+n)).hexdigest()==h)
    return {'name':p.name,'sha256':sha(p),'bytes':p.stat().st_size,'archive_payloads':len(lines)}
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--d',type=Path,required=True);ap.add_argument('--core',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);a=ap.parse_args()
    pub=a.d/'public';e=pub/'evidence';priv=a.d/'private';m=load(a.core);cal=read(e/'calibration.json');r=read(pub/'results.json');ledger=read(e/'ledger.json');sig=read(e/'signatures.json')
    ck('gel',sha(pub/'PROTOCOL_S128_D_FR.md')==(pub/'GEL_PROTOCOL.sha256').read_text().split()[0]);ck('run_frozen',sha(pub/'run.py')==(pub/'RUN.sha256').read_text().split()[0])
    ck('calibration_frozen',sha(e/'calibration.json')==r['calibration_sha256'])
    ck('R0_calibration_exact',sha(priv/'first_R0/calibration.json')==sha(e/'calibration.json'))
    # Confirm mechanical variable-shadow fix only using exact string substitution.
    old=(priv/'run_R0.py').read_text();new=old.replace("a,b=float(u['value']),float(v['value']);tol=32*max(math.ulp(a),math.ulp(b))","va,vb=float(u['value']),float(v['value']);tol=32*max(math.ulp(va),math.ulp(vb))").replace("if abs(a-b)<=tol","if abs(va-vb)<=tol")
    ck('R0_only_rename',new==(pub/'run.py').read_text())
    for file in ('calibration.json','example_output.json','example_request.json','ledger.json','signatures.json'):
        ck('replay_byte_exact',sha(e/file)==sha(priv/'replay'/file))
    ck('replay_result',sha(pub/'results.json')==sha(priv/'replay/results.json'));ck('replay_audit',sha(pub/'audit.json')==sha(priv/'replay/audit.json'))
    archives=[verify_archive(x) for x in sorted(a.d.glob('*.zip'))]
    # No use of archived DEV/CAL data to regenerate; independent seed reconstruction.
    for i,h in enumerate(H):
        for split,n,offset in [('DEV',20,1000),('CAL',39,2000)]:
            for k in range(n):
                x,u=draw(offset+i*100+k,i);v=x+u
                ck('regen_calibration_raw',np.array_equal(v,np.array(cal['offline_groups'][h][split][k])))
        for method in METHODS:
            keys=list(cal['info'][method]['joint'][h]['keys'])
            dv=np.array([[vector(np.array(z),method)[k] for k in keys] for z in cal['offline_groups'][h]['DEV']])
            cv=np.array([[vector(np.array(z),method)[k] for k in keys] for z in cal['offline_groups'][h]['CAL']])
            mu=np.array([math.fsum(dv[:,j])/20 for j in range(len(keys))]);sd=np.array([math.sqrt(math.fsum((dv[:,j]-mu[j])**2)/19) for j in range(len(keys))]);scores=np.abs(cv-mu)/sd
            for mode in ('marginal','joint'):
                x=cal['info'][method][mode][h];q=np.full(len(keys),sorted(scores.max(1))[35]) if mode=='joint' else np.sort(scores,axis=0)[35]
                ck('recalibrate_center_sd',np.max(abs(mu-x['mu']))<1e-12 and np.max(abs(sd-x['sd']))<1e-12)
                ck('recalibrate_rank',np.max(abs(q-x['q']))<1e-11 and x['rank']==36)
                ck('recalibrate_scores',np.max(abs(scores-x['scores']))<1e-11)
                for j,k in enumerate(keys):ck('exact_outward_calibration_box',interval(x['mu'][j],x['q'][j]*x['sd'][j])==x['bounds'][k])
    by=collections.defaultdict(list);alias={};api_count=0;max_frame_res=0.;frame={}
    for row in ledger:
        l,j=divmod(row['group'],40);phys,u=draw(3000+l*100+j,l)
        p,y,label=scene(phys,u,l,row['scenario']);method=row['method'];mode=row['calibration'];vs=vector(y,method);pre=vector(p,method)
        ck('regenerate_context_values',vs==row['values'] and pre==row['pre_instrument'] and H[label]==row['truth'])
        bb=catalog(cal,method,mode);obs={k:interval(v,radius(method,k)) for k,v in vs.items()}
        ck('instrument_contains_pre',all(a<=pre[k]<=b for k,(a,b) in obs.items()))
        possible=[h for h in H if all(max(obs[k][0],bb[h][k][0])<=min(obs[k][1],bb[h][k][1]) for k in vs)]
        contain=[h for h in H if all(bb[h][k][0]<=obs[k][0] and obs[k][1]<=bb[h][k][1] for k in vs)]
        if row['scenario']=='declared_swap':possible=H.copy();contain=[]
        ck('sets',row['possible']==possible and row['contained']==contain and row['outside']==sorted(set(H)-set(possible)))
        ck('stat_vs_robust',row['robust']==(contain if mode=='fixed' else []) and row['stat_contained']==(contain if mode!='fixed' else []))
        ck('unknown',row['unknown']==(H if row['scenario']=='declared_swap' else []))
        ck('coverage_point',row['point_covered']==all(bb[H[label]][k][0]<=v<=bb[H[label]][k][1] for k,v in vs.items()))
        key=(row['group'],method,mode)
        if row['scenario']=='nominal':alias[key]=row
        if row['scenario']=='hidden_alias':
            before=alias[key];ck('alias_opposite_label',before['truth']!=row['truth'] and int(before['truth'][1])^3==int(row['truth'][1]))
            ck('alias_ledger_exact',all(before[k]==row[k] for k in ('values','pre_instrument','possible','contained','robust','unknown','outside','mc_status','mc_sample_ids','mc_unknown')))
        if row['scenario']=='frame_shift' and method=='CORRECTED':
            before=alias[key];max_frame_res=max(max_frame_res,max(abs(v-before['values'][k]) for k,v in vs.items()))
            ck('frame_decision_invariance',all(before[k]==row[k] for k in ('possible','contained','robust','unknown','outside')))
        by[(row['scenario'],method,mode)].append(row)
        if j==0:
            q=request(vs,method,mode,bb,row['scenario']=='declared_swap');o=m.finite_inverse_catalog(q);api_count+=1;v=o['uncertainty']['views']['joint'];mc=o['class_mc']['queries']['query']
            ck('real_V364_geometry',v['possible_ids']==row['possible'] and v['contained_declared_box_ids']==row['contained'] and v['robust_contained_ids']==row['robust'] and v['unresolved_possible_ids']==row['unknown'] and v['statistical_envelope_contained_ids']==row['stat_contained'])
            ck('real_V364_MC',mc['status']==row['mc_status'] and mc['unknown_class_membership']['exact_count']==row['mc_unknown'] and o['class_mc']['sampled_catalog_ids']==row['mc_sample_ids'])
            ck('real_no_physical',not v['physical_unique_mechanism_certified'] and not o['class_mc']['used_to_prune'] and o['causal_inference']=='NOT_ESTABLISHED')
            if mode!='fixed':ck('statistical_not_robust',v['robust_contained_ids']==[])
            if row['scenario']=='declared_swap':ck('declared_support_refusal',v['possible_ids']==H and v['unresolved_possible_ids']==H)
    for key,rs in by.items():
        d=r['aggregate'][':'.join(key)]
        checks={'point_covered':lambda z:z['point_covered'],'truth_possible':lambda z:z['truth'] in z['possible'],'truth_contained':lambda z:z['truth'] in z['contained'],'truth_robust':lambda z:z['truth'] in z['robust'],'wrong_robust':lambda z:bool(z['robust']) and z['truth'] not in z['robust'],'singleton_correct':lambda z:z['possible']==[z['truth']],'singleton_wrong':lambda z:len(z['possible'])==1 and z['truth'] not in z['possible'],'ambiguous':lambda z:len(z['possible'])>1,'unknown':lambda z:bool(z['unknown']),'out_of_catalog':lambda z:not z['possible'],'unknown_membership':lambda z:z['mc_unknown']>0}
        ck('aggregate_n',d['n']==len(rs)==160)
        for name,fun in checks.items():ck('aggregate_metric',d[name]==sum(fun(z) for z in rs))
    ag=r['aggregate'];ck('G1',r['gates']['G1']==(ag['nominal:CORRECTED:joint']['point_covered']>=136 and ag['nominal:CORRECTED:joint']['point_covered']>=ag['nominal:CORRECTED:marginal']['point_covered']))
    ck('G2',r['gates']['G2']==(ag['frame_shift:CORRECTED:joint']['truth_possible']>=136 and ag['frame_shift:CORRECTED:joint']['truth_possible']-ag['frame_shift:RAW_ALL:joint']['truth_possible']>=32))
    paired_correct=0;forced=0
    for row in alias.values():
        if len(row['possible'])==1:
            forced+=1;candidate=row['possible'][0];paired_correct+=int(candidate==row['truth'])+int(candidate==H[int(row['truth'][1])^3])
    ck('G3',r['gates']['G3'] and paired_correct<=forced)
    ck('G4',r['gates']['G4']==all(z['unknown']==160 and z['out_of_catalog']==0 for k,z in ag.items() if k.startswith('declared_swap:')))
    ck('G5',r['gates']['G5'] and all(not row['robust'] for row in ledger if row['calibration']!='fixed'))
    # Representative actual F3 batteries independently regenerating signal and moved marker.
    calls=0
    lookup={(row['group'],row['role'],row['scale']):row for row in sig}
    for group in (0,5,10,15):
        rng=np.random.default_rng(np.random.SeedSequence([128,9000+group]));t=np.arange(128,dtype=float)
        for role in ('target','flux'):
            z=np.sin(t*.2+rng.uniform(0,2*np.pi))+.15*rng.normal(size=len(t));marker=.2*np.sin(.05*t)+.03*rng.normal(size=len(t));moved=marker+.8*np.sin(.035*t)
            x={'nominal_raw':z+marker,'transfer_raw':z+moved,'nominal_corrected':(z+marker)-marker,'transfer_corrected':(z+moved)-moved,'hidden_alias_raw':(z+marker).copy()}
            for scale,n in [('micro',64),('macro',128)]:
                ref=lookup[group,role,scale]
                for kind,signal in x.items():
                    b=m.s57_qualified_battery(signal[:n],backend='f3',order='ordered_time',dt=1,clock_provenance='synthetic slots');calls+=1
                    for f,v in b['fields'].items():
                        z0=ref['fields'][kind][f]
                        ck('actual_F3_field',m.clean_json(v['value'])==z0['value'] and v['status']==z0['status'] and v['kind']==z0['kind'] and v['unit']==z0['unit'] and v['quantity_type']==z0['quantity_type'])
    o=m.finite_inverse_catalog(read(e/'example_request.json'));ck('example_import_exact',o==read(e/'example_output.json')==read(priv/'example_cli_output.json'));api_count+=1
    report={'checks':dict(C),'total':sum(C.values()),'actual_V364_calls':api_count,'actual_F3_calls':calls,'forced_pairs':forced,'paired_correct':paired_correct,'max_frame_shift_corrected_residual':max_frame_res,'archives':archives,
      'source_hashes':{'run':sha(pub/'run.py'),'protocol':sha(pub/'PROTOCOL_S128_D_FR.md'),'results':sha(pub/'results.json'),'ledger':sha(e/'ledger.json')}}
    a.output.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(report)
if __name__=='__main__':main()
