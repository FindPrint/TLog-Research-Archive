"""Independent adversarial audit; no edits to monolith or campaign scripts."""
import copy,hashlib,json,sys,importlib.util,subprocess
from collections import Counter
from fractions import Fraction
from pathlib import Path
from itertools import combinations,product
BASE=Path(__file__).resolve().parents[3]
ROOT=BASE/'s125/root'
P=BASE/'s125/E/public/TLog_V3_6_3_Universel_Candidate.py'
def import_file(p,name):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m;spec.loader.exec_module(m);return m
def main():
 m=import_file(P,'s125_independent_review')
 fixture=import_file(ROOT/'class_fixture.py','fixture_independent_review')
 checks=0
 def ck(x):
    nonlocal checks
    assert x
    checks+=1
 def verify_mc(q,upper,tested,unknown,groupmap):
    r=m.finite_inverse_catalog(q);mc=r['class_mc'];s=mc['queries']['micro']
    no=copy.deepcopy(q);no.pop('class_mc')
    ck(m.finite_inverse_catalog(no)=={k:v for k,v in r.items() if k!='class_mc'})
    ck(mc['class_membership_inferred']==False and mc['used_to_prune']==False)
    n=len(q['catalog']['hypotheses']);d=q['class_mc']['draws'];seed=q['class_mc']['seed']
    ids=sorted(h['id'] for h in q['catalog']['hypotheses'])
    claimed=mc['sampled_catalog_ids'];sample=[]
    for i in range(d):
      for j in range(128):
        digest=hashlib.sha256(b'\0'.join([b'TLOG-S125-CLASS-MC-V1',str(seed).encode(),str(i).encode(),str(j).encode()])).hexdigest()
        v=int(digest,16)
        if v//n < (1<<256)//n:
          sample.append(ids[v%n]);break
    ck(claimed==sample);w=Counter(sample)
    def count(obj,group):
      a,b=len(group),sum(w[h] for h in group)
      ck(obj['exact_count']==a);ck(obj['sample_count']==b)
      ck(obj['exact_denominator']==n);ck(obj['sample_denominator']==d)
      disc=obj['absolute_sampling_discrepancy']
      ck(Fraction(disc['numerator'],disc['denominator'])==abs(Fraction(a,n)-Fraction(b,d)))
    count(s['not_excluded'],upper);count(s['fully_tested_compatible'],tested)
    count(s['unresolved_support'],upper-tested);count(s['unknown_class_membership'],unknown)
    for c,v in s['by_class'].items():
      g={h for h in upper-unknown if c in groupmap[h]}
      count(v['known_member_not_excluded'],g); count(v['known_member_fully_tested'],g&tested)
      count(v['possible_member_with_unknown'],g|unknown)
    gr={}
    label={h['id']:h['labels']['mechanism'] for h in q['catalog']['hypotheses']}
    for h in upper-unknown:gr.setdefault((tuple(sorted(groupmap[h])),label[h]),set()).add(h)
    ck(s['exact_combination_count']==len(gr))
    for row in s['combinations']:
      e=gr[(tuple(row['classes']),row['question_label'])]
      count(row['not_excluded'],e);count(row['fully_tested_compatible'],e&tested)
      ck(row['sample_missed_entire_combination']==(sum(w[h] for h in e)==0))
    ck(s['missed_combinations']==sum(not sum(w[h] for h in g) for g in gr.values()))
    ck(not s['unique_class_certified'] and not s['causal_effect_estimated'])
    return s
 q=fixture.build(False);q['catalog']['hypotheses']=q['catalog']['hypotheses'][:5]
 q['class_mc']['queries']=q['class_mc']['queries'][:1];q['class_mc']['draws']=997
 a=q['class_mc']['queries'][0]
 a['classes_by_hypothesis']={'H00':[],'H01':['C1','C2'],'H02':None,'H03':['C2'],'H04':None}
 h={r['id']:r for r in q['catalog']['hypotheses']}
 h['H01']['predictions'].pop('micro')
 h['H02']['predictions'].pop('micro')
 h['H04']['predictions']['micro']['bounds']=[1,1]
 expected={'H00','H01','H02','H03'};tested={'H00','H03'};unknown={'H02'}
 s=verify_mc(q,expected,tested,unknown,a['classes_by_hypothesis'])
 ck(s['status']=='ABSTAIN_UNRESOLVED_SUPPORT_OR_MEMBERSHIP')
 ck(s['by_class']['C2']['possible_member_with_unknown']['exact_count']==3)
 ck(s['by_class']['C2']['known_member_not_excluded']['exact_count']==2)
 # Excluded unknown membership remains excluded, never reinstated by MC.
 ck(s['unknown_class_membership']['exact_count']==1)
 # Semantic duplicate permitted with new row ID, exact frequencies change but set geometry unchanged.
 r=copy.deepcopy(q);dup=copy.deepcopy(h['H00']);dup['id']='H05';r['catalog']['hypotheses'].append(dup)
 r['class_mc']['queries'][0]['classes_by_hypothesis']['H05']=[]
 t=verify_mc(r,expected|{'H05'},tested|{'H05'},unknown,r['class_mc']['queries'][0]['classes_by_hypothesis'])
 ck(t['by_class']['C2']['known_member_not_excluded']['exact_denominator']==6)
 ck(t['by_class']['C2']['known_member_not_excluded']['exact_count']==2)
 ck(Fraction(2,5)!=Fraction(2,6))
 # Explicit intervention changes metadata only: the finite declared counterfactual rows are not computed by MC.
 v=copy.deepcopy(q);v['class_mc']['queries'][0].update(mode='intervention_conditional',intervention={'model_id':'fixture','action':'do(C1=1)','estimand':'C2','assumptions':'declared only','provenance':'fixture'})
 iv=verify_mc(v,expected,tested,unknown,a['classes_by_hypothesis'])
 ck(iv['combinations']==s['combinations']);ck(iv['intervention']['action']=='do(C1=1)')
 ck(iv['intervention_scope']=='DECLARED_EXTERNAL_MODEL_OUTCOMES_ONLY_NOT_CAUSAL_EFFECT_ESTIMATE')
 # Future data: declared available_at after cutoff. Schema and key validation remain, nested payload ignored.
 future=copy.deepcopy(q);future['class_mc']['available_at_exclusive']=129;future['class_mc']['queries']={'private':'POISON'};future['class_mc']['draws']='POISON'
 f=m.finite_inverse_catalog(future)['class_mc'];ck(f['status']=='FUTURE_DECLARATION_UNAVAILABLE');ck('POISON' not in json.dumps(f))
 # Explicit availability of an observation (future payload not used to exclude).
 z=copy.deepcopy(q);z['observations']['micro']['available_at_exclusive']=129
 f=m.finite_inverse_catalog(z)['class_mc']['queries']['micro'];ck(f['not_excluded']['exact_count']==5);ck(f['fully_tested_compatible']['exact_count']==0);ck(f['unknown_class_membership']['exact_count']==2)
 # Labels are supplied, no inferred labels. Alter one class mapping to incompatible semantic label and verify it is counted, not rejected.
 z=copy.deepcopy(q);z['class_mc']['queries'][0]['classes_by_hypothesis']['H00']=['C6']
 f=m.finite_inverse_catalog(z)['class_mc']['queries']['micro'];ck(f['by_class']['C6']['known_member_not_excluded']['exact_count']==1)
 # Invalid duplication of ID and duplicate class membership rejected.
 for kind in ('row','class'):
    z=copy.deepcopy(q)
    if kind=='row':z['catalog']['hypotheses'].append(copy.deepcopy(z['catalog']['hypotheses'][0]))
    else:z['class_mc']['queries'][0]['classes_by_hypothesis']['H00']=['C1','C1']
    try:m.finite_inverse_catalog(z)
    except ValueError:checks+=1
    else:raise AssertionError(kind)
 # Root mathematical fixture: independent exact event probabilities under true arbitrary permutation.
 rows=list(product((0,1),repeat=6));weights=[[Fraction(1,64)]*64,[Fraction(1,2)]+[Fraction(0)]*62+[Fraction(1,2)]]
 weights.append([(a+b)/2 for a,b in zip(*weights)])
 perm=list(range(0,64,2))+list(range(1,64,2));perm=perm[7:]+perm[:7]
 for k in range(1,7):
  for subset in combinations(range(6),k):
   vals=[sum(w[i] for i,row in enumerate(rows) if all(row[j] for j in subset)) for w in weights]
   ck(vals==[Fraction(1,2**k),Fraction(1,2),(Fraction(1,2**k)+Fraction(1,2))/2])
   ck(vals==[sum(w[i] for i in perm if all(rows[i][j] for j in subset)) for w in weights])
 # Root actual stochastic program replay against archived artifact (executed as a subprocess).
 out=subprocess.check_output([sys.executable,str(ROOT/'mc_joint.py')])
 saved=(ROOT/'mc_joint.json').read_bytes();ck(json.loads(out)==json.loads(saved));ck(out==saved)
 return {'checks':checks,'candidate_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'support_mixed':{'rows':5,'upper':4,'fully_tested':2,'unknown_retained':1,'duplicate_rows':6},'root_mc_byte_identical':True,'root_exact_permutation_subsets':63,'scope':'conditional finite catalogue software, synthetic laws only'}
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,indent=2))
