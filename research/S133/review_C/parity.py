"""Independent representative V365/366 parity; fixed integer-microtick boxes from archived C."""
import argparse,copy,hashlib,importlib.util,json,sys
from pathlib import Path
from collections import Counter
import audit_C as a
C=Counter()
def ck(v,k):assert bool(v),k;C[k]+=1
def load(p,n):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def txt(i):
    sg='-' if i<0 else '';j=abs(i);return f'{sg}{j//1000000}.{j%1000000:06}'
def req(cx,path,o):
    obs={k:dict(status='declared_bound',provenance='independent microtick replay',bounds=[txt(o[k]['z']-o[k]['delta']),txt(o[k]['z']+o[k]['delta'])],available_at_exclusive=128,resolution_declared=True,independence_declared=False) for k in path}
    def meta(b):return dict(basis=b,unit='u',support='slots',provenance='independent synthetic declaration')
    pm={};rows=[]
    for i in sorted(a.initial(cx)):
        prop={};mm={}
        for k in path:
            b=a.box(cx,i,k)
            if b is not None:
                lo,hi,exact=b;prop[k]=dict(status='declared_bound',provenance='independent model',bounds=[txt(lo),txt(hi)],fidelity='robust_exact' if exact else 'fast_outer_envelope');mm[k]=meta('declared_model_box')
        hid=f'H{i:02}';rows.append(dict(id=hid,labels=dict(zip(('p','form','gain','phase','joint'),a.LAB[i])),predictions=prop));pm[hid]=mm
    cert=dict(schema='tlog-finite-inverse-certificate-v1',scope='DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY',provenance='synthetic evidence',scope_description='rectangular finite observations',finite_catalog_scope_complete_declared=cx!='incomplete',observation_bounds_valid_declared=True,exact_rectangular_predictions_declared=True,outer_envelopes_valid_declared=True,joint_cartesian_feasibility_declared=True)
    return dict(schema='tlog-finite-inverse-v1',cutoff_exclusive=128,questions=['p','form','gain','phase','joint'],coordinates=[dict(id=k,level='micro',scale='micro',role='probe',field=None,backend='external',kind='numeric',quantity_type='contrast',unit='u',support='slots') for k in path],observations=obs,views=[dict(id='v',coordinates=path,extends=[])],catalog=dict(id='independent',provenance='synthetic finite boxes',available_at_exclusive=0,frozen_before_observation_declared=True,hypotheses=rows),certificate_contract=cert,uncertainty_contract=dict(schema='tlog-finite-inverse-uncertainty-v1',available_at_exclusive=0,provenance='synthetic intervals',catalog_scope_complete_declared=cx!='incomplete',observation_metadata={k:meta('instrument_interval') for k in path},prediction_metadata=pm),mc=dict(draws=8,seed=133),acquisition_candidates=path)
def strip(r):
    z=copy.deepcopy(r);z.pop('decision_scope_alignment',None)
    for key in ('mc_diagnostic','acquisition_diagnostic'):
        d=z[key];d.pop('scope_alignment',None)
        for v in d.get('views',{}).values():
            v.pop('scope_alignment',None)
            for c in v.get('candidates',[]):c.pop('scope_alignment',None)
    return z
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--evidence',type=Path,required=True);ap.add_argument('--parent',type=Path,required=True);ap.add_argument('--candidate',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);x=ap.parse_args()
    ck(a.sha(x.parent)=='a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4','V365_SHA');ck(a.sha(x.candidate)=='6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca','V366_SHA')
    p=load(x.parent,'ind_C365');q=load(x.candidate,'ind_C366');E=json.loads(x.evidence.read_text());statuses=Counter();calls=0
    for g in E['groups']:
        if not (g['split']==2 and g['rep']<4 or g['split']==3 and g['rep']%4==0):continue
        cx=g['context']
        for w in (g['worlds'][0],g['worlds'][29]):
            for pol in ('GREEDY','MC8'):
                r=next(v for v in w['policies'] if v['policy']==pol);path=r['path']
                if not path:continue
                req0=req(cx,path,w['observations']);z=p.finite_inverse_catalog(req0);zz=q.finite_inverse_catalog(req0);calls+=2
                ck(strip(zz)==z,'V366_legacy_parity');v=zz['views']['v'];u=zz['uncertainty']['views']['v'];t=r['trace'][-1];fmt=lambda v:[f'H{i:02}' for i in sorted(v)]
                ck(v['not_excluded_ids']==fmt(t['U']) and u['possible_ids']==fmt(t['U']),'U_exact_microticks')
                ck(v['fully_tested_compatible_ids']==fmt(t['L']),'L_exact_microticks')
                ck(u['robust_contained_ids']==([] if cx=='incomplete' else fmt(t['K'])),'K_exact_microticks')
                s=zz['decision_scope_alignment']['views']['v'];statuses[s['status']]+=1;ck(not s['decision_certified'] and s['set_agreement'],'condition_scope')
                ck(zz['physical_qualification']=='NOT_ESTABLISHED' and zz['causal_inference']=='NOT_ESTABLISHED','no_physical_claim')
    x.out.write_text(json.dumps(dict(assertions=sum(C.values()),checks=dict(C),calls=calls,statuses=dict(statuses)),sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
