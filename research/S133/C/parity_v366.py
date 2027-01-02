"""Post-freeze V365/V366 parity and declared scope, same archived observations."""
import argparse,copy,hashlib,importlib.util,json,sys,collections
from pathlib import Path
from audit import req
from run import sha,dump
V365='a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4'
V366='6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca'
C=collections.Counter();statuses=collections.Counter()
def ck(k,v):
 assert bool(v),k;C[k]+=1
def load(p,n):
 sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sys.modules[n]=m;sp.loader.exec_module(m);return m
def strip(z):
 x=copy.deepcopy(z);x.pop('decision_scope_alignment',None)
 for k in ('mc_diagnostic','class_mc','acquisition_diagnostic'):
  d=x.get(k)
  if d is None:continue
  d.pop('scope_alignment',None)
  if k=='class_mc':
   for q in d.get('queries',{}).values():q.pop('scope_alignment',None)
  else:
   for v in d.get('views',{}).values():
    v.pop('scope_alignment',None)
    if k=='acquisition_diagnostic':
     for c in v.get('candidates',[]):c.pop('scope_alignment',None)
 return x
def oracle(r):
 v=r['views']['v'];old=set(v['not_excluded_ids']);ou=set(v['unresolved_not_excluded_ids']);u=r['uncertainty']['views']['v'];new=set(u['possible_ids']);nu=set(u['unresolved_possible_ids'])
 return ('DECLARED_SCOPE_CONFLICT' if old!=new or not nu<=ou else 'CATALOG_SCOPE_NOT_ESTABLISHED' if not u['catalog_scope_qualified_declared_only'] else 'ABSTAIN_UNRESOLVED_DECLARED_SUPPORT' if nu or ou else 'CONDITIONAL_SCOPE_CONCORDANT_NOT_CERTIFIED'),old,new,nu-ou
def main():
 p=argparse.ArgumentParser();p.add_argument('--parent',required=True);p.add_argument('--candidate',required=True);p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
 ck('hashes',sha(a.parent)==V365 and sha(a.candidate)==V366)
 m=load(a.parent,'s133_v365');n=load(a.candidate,'s133_v366');E=json.loads(Path(a.evidence).read_text());calls=0
 for g in E['groups']:
  if not ((g['split']==2 and g['rep']<4) or (g['split']==3 and g['rep']%4==0)):continue
  cx=g['context']
  for w in (g['worlds'][0],g['worlds'][-1]):
   for P in ('FIX_CAL','MC8'):
    r=next(r for r in w['policies'] if r['policy']==P);path=r['path']
    if not path:continue
    base=req(m,cx,path,w['observations']);base['acquisition_candidates']=path
    # C1 class tag deliberately identical for all hypotheses, scope fixture only.
    base['class_mc']={'schema':'tlog-class-mc-v1','available_at_exclusive':0,'draws':4,'seed':133,'sampling':'uniform_catalog_rows_with_replacement','catalog_scope_complete_declared':cx!='incomplete','provenance':'scope fixture only, not validated classes','queries':[{'id':'q1','view':'v','level':'micro','scale':'micro','role':'probe','question':'form','mode':'noncausal_resampling','classes_by_hypothesis':{h['id']:['C1'] for h in base['catalog']['hypotheses']}}]}
    for variant in ('valid','support_conflict'):
     x=copy.deepcopy(base)
     if variant=='support_conflict':x['uncertainty_contract']['observation_metadata'][path[0]]['support']='incompatible_support'
     r1=m.finite_inverse_catalog(x);r2=n.finite_inverse_catalog(x);calls+=2
     ck('legacy_exact_parity',strip(r2)==r1)
     st,old,new,extra=oracle(r2);z=r2['decision_scope_alignment']['views']['v'];statuses[st]+=1
     ck('alignment_oracle',z['status']==st and z['legacy_only_ids']==sorted(old-new) and z['uncertainty_only_ids']==sorted(new-old) and z['additional_uncertainty_unresolved_ids']==sorted(extra) and not z['decision_certified'])
     for d in ('mc_diagnostic','class_mc','acquisition_diagnostic'):
      q=r2[d]['scope_alignment'];ck('diagnostic_scope',q['conditioning_set']=='legacy_not_excluded_ids' and not q['uncertainty_contract_applied'] and not q['decision_certified'])
     if 'v' not in r2['acquisition_diagnostic']['views']:
      ck('C10_view_absent_both', 'v' not in r1['acquisition_diagnostic']['views']);continue
     for c in r2['acquisition_diagnostic']['views']['v']['candidates']:
      y=c['scope_alignment'];ck('C10_source',y['uncertainty_observation_scope']=='ALL_DECLARED_UNCERTAINTY_VIEWS' and y['uncertainty_observation_source_views']==['v'] and y['uncertainty_observation_evaluated_in_current_view'])
      if variant=='support_conflict' and c['coordinate']==path[0]:ck('C9_conflict',y['uncertainty_observation_qualification']=='UNRESOLVED_UNDER_UNCERTAINTY_METADATA')
      ck('C10_no_decision',not y['decision_certified'] and not y['uncertainty_contract_applied'])
 dump(a.output,{'checks':dict(C),'assertions':sum(C.values()),'calls':calls,'statuses':dict(statuses),'scope':'post-freeze parity on archived evidence; no recalibration or new causal claim'})
if __name__=='__main__':main()
