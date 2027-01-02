"""Independent S124-B/root review; reads frozen synthetic inputs; no source mutation."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS'):os.environ[k]='1'
from pathlib import Path
import argparse,hashlib,json,math,itertools,collections,importlib.util,sys
from fractions import Fraction as F
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def load(p,name):
    spec=importlib.util.spec_from_file_location(name,str(p))
    m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
counts=collections.Counter()
def check(k,val):
    if not bool(val):raise AssertionError(k)
    counts[k]+=1

def root_check(root):
    frozen=root/'PROTOCOL_ROOT_FR.md'; results=root/'reference_loss_results.json'
    check('root_protocol_digest',sha(frozen)==(root/'GEL_ROOT.sha256').read_text().split()[0])
    j=read(results);check('root_exact_replay',results.read_bytes()==(root/'reference_loss_replay.json').read_bytes())
    check('root_counts',j['groups']==45 and j['worlds']==225 and len(j['examples'])==45)
    labels=[F(k,4) for k in range(5)]
    mismatch=0
    for w in j['examples']:
        rho,sig,A=map(F,(w['rho'],w['sigma'],w['amplitude']))
        # Explicit four outcomes; enumerate independently.
        r=(-A,-A,A,A); e=(-1,1,-1,1);x=tuple(rho*rr+sig*ee for rr,ee in zip(r,e))
        square=lambda seq:sum((v*v for v in seq),F(0))/4
        check('root_centered',sum(r)==sum(x)==0)
        check('root_observed_var',square(tuple(xx-rho*rr for xx,rr in zip(x,r)))==F(w['residual_variance'])==sig*sig)
        check('root_cov_opt',sum(xx*rr for xx,rr in zip(x,r))/sum(rr*rr for rr in r)==rho==F(w['residual_opt']))
        for a in [F(k,8) for k in range(-16,17)]:
            for l in labels:
                S=tuple(xx-l*rr for xx,rr in zip(x,r));est=tuple(xx-a*rr for xx,rr in zip(x,r))
                check('root_observation_alias',tuple(ss+l*rr for ss,rr in zip(S,r))==x)
                check('root_mse_identity',square(tuple(y-z for y,z in zip(est,S)))==(a-l)**2*A*A)
            check('root_residual_risk_identity',square(tuple(xx-a*rr for xx,rr in zip(x,r)))==sig*sig+(a-rho)**2*A*A)
            check('root_minimax_lower_bound',max((a-l)**2*A*A for l in (F(0),F(1)))>=A*A/4)
        check('root_minimax',F(w['minimax_opt'])==F(1,2) and F(w['minimax_risk'])==A*A/4)
        check('root_risk_residual_opt',F(w['residual_opt_max_physical_loss'])==max(rho*rho,(rho-1)**2)*A*A)
        check('root_wrong_cert',F(w['wrong_cert_loss'])==F(w['always_subtract_max_physical_loss'])==A*A)
        mismatch+=rho!=F(1,2)
    check('root_mismatch',mismatch==j['groups_residual_opt_not_minimax']==36)
    return {'groups':45,'latent_worlds':225,'mismatch':mismatch,'scope':'centered variables; squared error, external interval; not causal and not a proof of reference4'}

def available(field):
    return field['value'] if field['status'] in ('AVAILABLE_POINT','AVAILABLE_ZERO','AVAILABLE_CATEGORY') else None

def scalar(x):
    return isinstance(x,(float,int)) and not isinstance(x,bool) and math.isfinite(x)

def diff(x,y):
    if scalar(x) and scalar(y):
        return y-x if math.isfinite(y-x) else None
    return x+'->'+y if isinstance(x,str) and isinstance(y,str) else None

def feats(row):
    out={};batch=row['views'];direct=set();names=set()
    for view,ns in batch.items():
        for n,axes in ns.items():
            for axis,b in axes.items():
                for f,v in b['direct'].items():
                    direct.add(f);out[('view',view,n,axis,f)]=v
                for f,q in b['fields'].items():
                    names.add(f);out[('view',view,n,axis,f)]=available(q)
    for f in direct|names:
        for n,axis,(a,b) in itertools.product(('48','80','128'),('0','1'),(('RAW','REL'),('REL','RES'),('RAW','RES'))):
            out[('acq',a+'->'+b,n,axis,f)]=diff(out[('view',a,n,axis,f)],out[('view',b,n,axis,f)])
        for view,axis,(a,b) in itertools.product(('RAW','REL','RES'),('0','1'),(('48','80'),('80','128'))):
            out[('scale',view,a+'->'+b,axis,f)]=diff(out[('view',view,a,axis,f)],out[('view',view,b,axis,f)])
    return out,direct,names

def make_design(data,cols,train,test):
    x=[];z=[]
    for k in cols:
        a=[data[i][k] for i in train];b=[data[i][k] for i in test]
        if k[-1]=='SpectralRegime':
            cats=sorted(set(q for q in a if isinstance(q,str)))
            for cat in cats:
                x.append([q==cat for q in a]);z.append([q==cat for q in b])
            x.append([isinstance(q,str) and q not in cats for q in a]);z.append([isinstance(q,str) and q not in cats for q in b])
            x.append([q is None for q in a]);z.append([q is None for q in b])
        else:
            x.append([not scalar(q) for q in a]);z.append([not scalar(q) for q in b])
            va=np.array([q for q in a if scalar(q)],float)
            if not len(va):continue
            floor=32*np.spacing(float(np.max(np.abs(va))))
            lo,hi=np.percentile(va,[25,75]);ds=(hi-lo,np.std(va),np.max(va)-np.min(va))
            den=next((q for q in ds if np.isfinite(q) and q>floor),None)
            if den is None:continue
            center=np.median(va)
            x.append([(q-center)/den if scalar(q) else 0 for q in a]);z.append([(q-center)/den if scalar(q) else 0 for q in b])
    return np.array(x,float).T,np.array(z,float).T

def brier(y,p):
    return ((np.eye(3)[y]-p)**2).sum(1)
def b_check(root,core):
    b=root.parent/'B';pub=b/'public';priv=b/'private'
    check('b_protocol_digest',sha(pub/'PROTOCOL_S124_B_FR.md')==(pub/'GEL_PROTOCOL.sha256').read_text().split()[0])
    j=read(pub/'results.json');sm=read(pub/'measurement_summary.json');rows=read(priv/'measurements.json');raw=np.load(priv/'raw.npz',allow_pickle=False)
    check('b_source_hash',sha(core)==sm['core_sha256'])
    check('b_measures_digest',sha(priv/'measurements.json')==sm['measurements_sha256']==j['input_sha256'])
    check('b_replay_exact',sha(priv/'measurements_replay.json')==sha(priv/'measurements.json'))
    check('b_group_partition',[(r['group'],r['label']) for r in rows]==list(itertools.product(range(64),range(3))))
    check('b_dimensions',len(rows)==192 and len(j['results'])==j['n_variants']==53)
    training=[i for i,r in enumerate(rows) if r['group']<32 and r['rep']!=3];cal=[i for i,r in enumerate(rows) if r['group']<32 and r['rep']==3]
    dev=training+cal;dev.sort();held=[i for i,r in enumerate(rows) if r['group']>=32]
    check('b_group_disjoint',len(set(rows[i]['group'] for i in training))==24 and len(set(rows[i]['group'] for i in cal))==8 and len(set(rows[i]['group'] for i in held))==32)
    check('b_no_leak',not (set(dev)&set(held) or set(cal)&set(training)))
    for g in range(64):
        r=rows[g*3:g*3+3]
        check('b_raw_exact_alias',np.array_equal(raw['raw'][g,0],raw['raw'][g,1]) and np.array_equal(raw['raw'][g,1],raw['raw'][g,2]))
        check('b_raw_fields_alias',r[0]['views']['RAW']==r[1]['views']['RAW']==r[2]['views']['RAW'])
        check('b_factorial',raw['ratio'][g]==(0,.5,2,8)[(g%32)//8] and raw['background'][g]==((g%32)//4)%2 and raw['rep'][g]==g%4)
        expected='nominal' if g<32 else ('nominal','rotation_declared','missing_marker','hidden_bias')[g%4]
        check('b_context',str(raw['context'][g])==expected and all(x['context']==expected for x in r))
        if raw['ratio'][g]==0:
            check('b_null_alias',r[0]['views']==r[1]['views']==r[2]['views'])
        for l in range(3):
            if expected=='missing_marker':
                check('b_missing_marker',not raw['valid'][g,l,1])
                for axes in r[l]['views']['RES'].values():
                    for q in axes.values():
                        check('b_missing_field',all(v['value'] is None and v['status']=='REFUSED_MISSING_REFERENCE' for v in q['fields'].values()))
            a=(l+1)%3 if expected=='hidden_bias' else l
            check('b_fixed_allocation',np.array_equal(raw['fixed'][g,l],raw['I0'][g]+raw['noise_f'][g]+(raw['Q'][g] if a==2 else 0)))
            if expected!='missing_marker':
                check('b_mobile_allocation',np.array_equal(raw['mobile'][g,l],raw['C0'][g]+raw['I0'][g]+raw['noise_m'][g]+(raw['Q'][g] if a!=0 else 0)))
    # Deliberately different representative groups in each context. Recompute 3 views ×2 axes × 3 scales.
    m=load(core,'independent_s124_ab_core')
    for g,l,v,n,axis in itertools.product((5,26,40,49,54,63),(0,1,2),('RAW','REL','RES'),(48,80,128),(0,1)):
        y=raw['raw'][g,l]
        if v!='RAW':
            if v=='RES' and not raw['valid'][g,l,1]:continue
            y=y-raw['fixed' if v=='REL' else 'mobile'][g,l]
        q=m.s57_qualified_battery(np.ascontiguousarray(y[:n,axis]),backend='f3',order='ordered_time',dt=1.,clock_provenance='synthetic declared dt=1; not physical sensor clock')
        prev=rows[g*3+l]['views'][v][str(n)][str(axis)]
        check('b_core_battery_status',q['status']==prev['status'])
        for f,t in q['fields'].items():
            value=t['value'];value=value.item() if isinstance(value,np.generic) else value
            if isinstance(value,float) and not np.isfinite(value):value=None
            check('b_recomputed_field',value==prev['fields'][f]['value'] and t['status']==prev['fields'][f]['status'] and t['unit']==prev['fields'][f]['unit'])
    yh=np.array([rows[i]['label'] for i in held]);gh=np.array([rows[i]['group'] for i in held])
    mask=np.array([rows[i]['context'] in ('nominal','rotation_declared') and rows[i]['ratio']>0 for i in held])
    check('b_primary_mask',mask.sum()==36 and len(set(gh[mask]))==12)
    for mode,vals in j['results'].items():
        for t,r in vals['models'].items():
            p=np.array(r['held_probabilities'])
            check('b_probabilities',p.shape==(96,3) and np.all(p>=0) and np.allclose(np.sum(p,1),1))
            check('b_held_brier',abs(np.mean(brier(yh,p))-r['HELD']['brier'])<1e-12)
            check('b_held_accuracy',np.mean(np.argmax(p,axis=1)==yh)==r['HELD']['accuracy'])
            for cx,score in r['contexts'].items():
                sel=np.array([rows[i]['context']==cx for i in held]);check('b_context_brier',abs(np.mean(brier(yh[sel],p[sel]))-score['brier'])<1e-12)
                check('b_context_acc',np.mean(np.argmax(p[sel],axis=1)==yh[sel])==score['accuracy'])
            for g in range(32,64):
                pp=p[gh==g]
                if mode.startswith('RAW') or raw['ratio'][g]==0:
                    check('b_prediction_alias',np.array_equal(pp[0],pp[1]) and np.array_equal(pp[1],pp[2]))
                    check('b_brier_alias_lower',np.mean(brier(np.array([0,1,2]),pp))>=2/3-1e-12)
    gates={}
    for pair in ('RAW_BASE->ALL_BASE','ALL_BASE->ALL29','ALL29->ALL29_SIGNED'):
        a,b0=pair.split('->');gates[pair]={}
        for typ in ('LR','ET'):
            p=np.array(j['results'][a]['models'][typ]['held_probabilities']);q=np.array(j['results'][b0]['models'][typ]['held_probabilities'])
            dif=brier(yh,p)-brier(yh,q)
            per=np.array([dif[(gh==g)&mask].mean() for g in sorted(set(gh[mask]))])
            rng=np.random.default_rng(1240218)
            boot=per[rng.integers(12,size=(2000,12))].mean(1)
            ci=np.percentile(boot,[100*.05/12,100*(1-.05/12)])
            out=j['gates_nominal_and_declared_rotation'][pair][typ]
            check('b_gate_gain',abs(per.mean()-out['gain'])<1e-12)
            check('b_gate_ci',np.max(np.abs(ci-np.array(out['ci_simultaneous_per_contrast'])))<1e-12)
            check('b_gate_pass',bool(ci[0]>0)==out['passes'])
            gates[pair][typ]=out['passes']
        check('b_gate_joint',all(gates[pair].values())==j['gates_nominal_and_declared_rotation'][pair]['joint'])
    for typ in ('LR','ET'):
        select=min((mode for mode in j['results'] if mode.startswith(('IND_','FAM_'))),key=lambda mode:(j['results'][mode]['models'][typ]['CAL']['brier'],mode))
        check('b_selected_cal',select==j['selected_only_CAL'][typ])
    # Refit six models independently, without importing analyse.py.
    data=[];direct=names=None
    for r in rows:
        feat,direct,names=feats(r);data.append(feat)
    for mode in ('ALL_BASE','ALL29_SIGNED','IND_FisherInfo'):
        cols=sorted(data[0])
        if mode=='ALL_BASE':cols=[k for k in cols if k[-1] in direct]
        if mode=='IND_FisherInfo':cols=[k for k in cols if k[-1] in direct]+[k for k in cols if k[0]=='view' and k[-1]=='FisherInfo']
        check('b_rebuilt_columns',len(cols)==j['results'][mode]['n_columns_unprocessed'])
        for tr,te,stage in ((training,cal,'CAL'),(dev,held,'HELD')):
            x,z=make_design(data,cols,tr,te);yt=np.array([rows[i]['label'] for i in tr]);ye=np.array([rows[i]['label'] for i in te])
            for typ in ('LR','ET'):
                model=LogisticRegression(C=.2,max_iter=2000,random_state=123) if typ=='LR' else ExtraTreesClassifier(n_estimators=64,min_samples_leaf=2,max_features=1.,random_state=123,n_jobs=1)
                model.fit(x,yt);p=model.predict_proba(z);out=j['results'][mode]['models'][typ]
                check('b_refit_score',abs(np.mean(brier(ye,p))-out[stage]['brier'])<1e-10)
                if stage=='HELD':check('b_refit_probabilities',np.max(np.abs(p-np.array(out['held_probabilities'])))<1e-9)
    # independent CSD implementation check and interpretation mismatch count
    inter=read(pub/'intervention.json');return_mismatches=0;peak_eligible=0
    for row in inter['rows']:
        g,l,n=row['group'],row['label'],row['n']
        if row['status']!='AVAILABLE':continue
        for mode in ('OBS','CTRL'):
            def layers(prefix):
                x=raw[prefix+'raw'][g,l,:n];f=raw[prefix+'fixed'][g,l,:n];m=raw[prefix+'mobile'][g,l,:n]
                return np.stack((x-m,m-f,f))
            v=layers('') if mode=='OBS' else layers('')-layers('control_')
            y=v@raw['direction'][g]
            for k,line in enumerate(y):
                z=line[12:]-line[:12].mean()
                initial=np.flatnonzero(z<=z[0]/math.e) if z[0]>0 else []
                result=int(initial[0]) if len(initial) else None
                check('b_reported_return_initial',result==row[mode]['return_1e_ticks'][k])
                i=int(np.argmax(z));peak=z[i]
                ii=np.flatnonzero(z[i:]<=peak/math.e) if peak>0 else []
                actual=int(ii[0]) if len(ii) else None
                return_mismatches+=actual!=result;peak_eligible+=1
    return {'gates':gates,'selected_CAL':j['selected_only_CAL'],'return_peak_vs_initial_mismatches':return_mismatches,'return_slots_compared':peak_eligible,
            'primary_groups':12,'scope':'all probabilities/contexts/gates checked; independent 12 model fits, subset actual frozen core; simulation only'}
def main():
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,required=True);p.add_argument('--core',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    root=root_check(a.root);b=b_check(a.root,a.core)
    out={'root':root,'B':b,'checks':dict(counts),'total':sum(counts.values()),'inputs':{str(x.name):sha(x) for x in (a.root/'reference_loss_results.json',a.root.parent/'B'/'public'/'results.json',a.root.parent/'B'/'public'/'PROTOCOL_S124_B_FR.md')}}
    a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out,sort_keys=True))
if __name__=='__main__':main()
