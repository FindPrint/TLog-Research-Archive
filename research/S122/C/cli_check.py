import argparse,json,hashlib,subprocess,sys
from pathlib import Path
from campaign import CAT,QUES,pred,label,write
SHA='b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732'
def main():
 p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True);p.add_argument('--rows',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 assert hashlib.sha256(a.core.read_bytes()).hexdigest()==SHA
 rows=json.loads(a.rows.read_text());a.output.mkdir(parents=True,exist_ok=True)
 def choose(sc,extra=lambda x:True):return next(r for r in rows if r['scenario']==sc and r['policy']=='simple' and r['budget']==3600 and r['intervention'] and extra(r))
 for sc,rr in [('nominal',choose('nonuniform')),('hidden',choose('hidden_transfer',lambda x:x['false'])),('incomplete_catalog',choose('unknown_declared'))]:
  obs={t['packet']:t for t in rr['obs'] if t['status']=='QUALIFIED_DECLARED'}
  cal=obs['calibration'];assert all(v is not None for v in cal['w_bounds'])
  coords=list(obs)+['w']
  ctr={'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'declared two-state Markov catalogue',
       'scope_description':'independent Bernoulli samples and transformed stationary confidence interval; w derived from pi, not independent'}
  ctr.update({k:True for k in ('finite_catalog_scope_complete_declared','observation_bounds_valid_declared','exact_rectangular_predictions_declared','outer_envelopes_valid_declared','joint_cartesian_feasibility_declared')})
  if sc=='incomplete_catalog':ctr['finite_catalog_scope_complete_declared']=False
  # w and pi not independent; exact hypothesis predictions are point singletons,
  # confidence interval bounds are deterministic transformation of same sample.
  def coord(q):return {'id':q,'level':'stationary' if q in ('calibration','w') else 'transition','scale':'declared','role':'probe','field':None,
   'backend':'external','quantity_type':'ratio' if q=='w' else 'probability','unit':'dimensionless','kind':'numeric','support':'same independent calibration draw' if q in ('w','calibration') else 'declared transition experiment'}
  j={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':256,'certificate_contract':ctr,'questions':list(QUES),'coordinates':[coord(q) for q in coords],
   'observations':{q:{'status':'declared_bound','provenance':'derived from calibration, not independent' if q=='w' else 'independent synthetic packet',
     'bounds':cal['w_bounds'] if q=='w' else obs[q]['bounds'],'available_at_exclusive':256,'resolution_declared':True,'independence_declared':False} for q in coords},
   'views':[{'id':'pi','coordinates':['calibration'],'extends':[]},{'id':'pi_w','coordinates':['w'],'extends':['pi']},{'id':'final','coordinates':[q for q in coords if q not in ('calibration','w')],'extends':['pi_w']}],
   'catalog':{'id':'S122-C','provenance':'frozen discrete two-state P models','available_at_exclusive':0,'frozen_before_observation_declared':True,
    'hypotheses':[{'id':str(h),'labels':{q:label(p,q0,q) for q in QUES},'predictions':{k:{'status':'declared_bound','provenance':'analytic point prediction',
    'fidelity':'robust_exact','bounds':[q0/p,q0/p] if k=='w' else [pred(k,p,q0),pred(k,p,q0)]} for k in coords}} for h,(p,q0) in CAT.items()]},
   'mc':{'draws':3,'seed':122012}}
  file=a.output/(sc+'.json');write(file,j)
  def run():return subprocess.run([sys.executable,str(a.core),'--inverse-catalog','--input',str(file)],capture_output=True,text=True,check=True).stdout
  raw=run();assert raw==run();out=json.loads(raw);v=out['views']
  assert v['pi']['not_excluded_ids']==v['pi_w']['not_excluded_ids']
  assert set(v['final']['not_excluded_ids'])==set(map(str,rr['U']))
  z=v['final']['questions'][rr['question']]['conditional_certificate']
  assert z['answer']==rr['answer'] and out['causal_inference']=='NOT_ESTABLISHED'
  write(a.output/(sc+'_result.json'),out)
 write(a.output/'summary.json',{'core_sha256':SHA,'strict_cli_replays':3,'stationary_ratio_redundancy':True,'hidden_false_certificate_preserved':True,'incomplete_catalog_blocks':True,'physical_causality':'NOT_ESTABLISHED'})
if __name__=='__main__':main()
