import argparse,collections,json
from pathlib import Path
from campaign import CAT,Q,COST,center,lab,worlds,req_cost
def main():
 p=argparse.ArgumentParser();p.add_argument('--private',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 count=collections.Counter();coststats={}
 def check(name,x):count[name]+=1;assert x,name
 for co,seed,n in [('DEV',1210301,25),('HELD',1210399,100)]:
  for f in ('rows.json','summary.json'):check('exact_replay',(a.private/co/f).read_bytes()==(a.private/('replay_'+co)/f).read_bytes())
  rr=json.loads((a.private/co/'rows.json').read_text());ww=worlds(seed,n);check('decision_count',len(rr)==n*32)
  for r in rr:
   w=ww[r['group']];prior=0;eng=0;prior_coords=[];prior_exact=set()
   for t in r['trace']:
    k=len(t['coords']);eng+=req_cost(k);ex={tuple(x) for x in t['exact']};L=[];U=[];E=[]
    for h in CAT:
     possible=True;fully=True;exact_possible=True
     for q in t['coords']:
      v=center(q,CAT[h]);lo,hi=t['obs'][q];rad=1 if (h,q) in ex else 3
      overlap=max(lo,v-rad)<=min(hi,v+rad)
      eo=max(lo,v-1)<=min(hi,v+1);exact_possible&=eo
      if not t['blocked']:possible&=overlap
      fully&=overlap and (h,q) in ex and not t['blocked'] and w['scenario']!='unqualified_joint'
     if possible:U.append(h)
     if possible and fully:L.append(h)
     if exact_possible:E.append(h)
    check('lower_oracle',L==t['L']);check('upper_oracle',U==t['U'])
    if not t['blocked'] and w['scenario']!='unqualified_joint':
     check('sandwich',set(L)<=set(E)<=set(U))
     if w['scenario']!='hidden_swap':check('retained_truth',w['truth'] in E)
    for q in Q:
     labels={lab(h,q) for h in U};lower={lab(h,q) for h in L}
     z=t['cert'][q];blocked=t['blocked'] or w['scenario']=='unqualified_joint'
     expected='ABSTAIN_UNVALIDATED_DECLARATIONS' if blocked else 'CONDITIONAL_CATALOG_REFUTED' if not U else 'CONDITIONAL_PROVEN_LABEL_AMBIGUITY' if len(lower)>=2 else 'CONDITIONAL_UNIQUE_LABEL' if L and len(labels)==1 else 'NO_EXACT_COMPATIBILITY_WITNESS' if not L else 'CONDITIONAL_LABEL_UNDETERMINED'
     check('certificate',z['status']==expected)
     check('answer',z['answer']==(next(iter(labels)) if expected=='CONDITIONAL_UNIQUE_LABEL' else None))
     if not blocked and w['scenario']!='hidden_swap' and z['answer'] is not None:check('no_false_valid',z['answer']==lab(w['truth'],q))
    check('budget',prior<=t['cost']<=r['budget']);prior=t['cost']
    check('monotone_coordinates',set(prior_coords)<=set(t['coords']));prior_coords=t['coords']
    check('monotone_refinement',prior_exact<=ex);prior_exact=ex
    check('available_action',r['intervention'] or 'intervention' not in t['coords'])
   ch=r['charges'];check('engine_charges',ch['certificate_engine']==eng)
   check('fast_charges',ch['fast_bounds']==len(CAT)*len(prior_coords))
   check('exact_charges',ch.get('exact_bounds',0)==4*len(prior_exact))
   check('measurement_charges',ch['acquisition']==24+sum(COST[q] for q in prior_coords if q in COST))
   check('total',sum(ch.values())==r['cost']==prior)
   v=r['trace'][-1]['cert'][r['question']]
   check('endpoint',v['answer']==r['answer'])
   if r['stop']=='question' and r['first'] is not None:check('question_stop',r['first']['cost']==r['cost'])
  if co=='HELD':
   lookup={(r['group'],r['policy'],r['budget'],r['intervention'],r['stop']):r for r in rr}
   for r in rr:
    if r['stop']!='question':continue
    key=(r['scenario'],r['policy'],r['budget'],r['intervention'])
    other=lookup[(r['group'],r['policy'],r['budget'],r['intervention'],'all')]
    check('matched_prefix',other['trace'][:len(r['trace'])]==r['trace'])
    st=coststats.setdefault('|'.join(map(str,key)),{'n':0,'saved':0,'saved_sum':0,'first_same':0,'final_answer_lost':0})
    st['n']+=1;st['saved']+=other['cost']>r['cost'];st['saved_sum']+=other['cost']-r['cost'];st['first_same']+=other['first']==r['first'];st['final_answer_lost']+=r['answer'] is not None and other['answer'] is None
 out={'assertions':sum(count.values()),'checks':dict(count),'question_stop_vs_all':coststats,'scope':'independent interval oracle for generated bounds; not proof of physical envelopes'}
 a.output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
