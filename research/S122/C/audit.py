import argparse,collections,math,json
from pathlib import Path
from campaign import CAT,QUES,SC,POL,BUD,N,COST,RAD,label,pred
def main():
 p=argparse.ArgumentParser();p.add_argument('--private',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 C=collections.Counter()
 def check(k,v):C[k]+=1;assert v,k
 held=None;cal_stats=collections.defaultdict(collections.Counter)
 for co,n in [('DEV',64),('HELD',320)]:
  for f in ('worlds.json','rows.json','summary.json'):check('exact_replay',(a.private/co/f).read_bytes()==(a.private/('replay_'+co)/f).read_bytes())
  rows=json.loads((a.private/co/'rows.json').read_text());ws=json.loads((a.private/co/'worlds.json').read_text());check('decision_count',len(rows)==16*n)
  for w in ws:
   c=w['count']['calibration'];sc=w['scenario']
   if co!='HELD' or c is None:continue
   lo=max(0,c/N-RAD);hi=min(1,c/N+RAD);pi=w['q']/(w['p']+w['q'])
   st=cal_stats[sc];st['n']+=1;st['pi_true_covered']+=lo<=pi<=hi
   if w['true'] is not None:
    nearest=min(abs(c/N-pred('calibration',*v)) for v in CAT.values())
    st['point_projection_excludes_true']+=abs(c/N-pred('calibration',*CAT[w['true']]))>nearest+1e-15
   wl=lo/(1-lo) if lo<1 else None;wh=hi/(1-hi) if hi<1 else None
   st['w_finite_upper']+=wh is not None
   if wh is not None:st['w_width_sum']+=wh-wl
   check('w_coverage_equivalence',(lo<=pi<=hi)==((wl is None or wl<=w['q']/w['p']+1e-12) and (wh is None or w['q']/w['p']<=wh+1e-12)))
  for r in rows:
   w=ws[r['group']];U=list(CAT);pay=0;qual=False
   for o in r['obs']:
    k=o['packet'];cnt=w['count'][k];check('observation_count',cnt==o['count'])
    if cnt is not None:
     pay+=COST;lo=max(0,cnt/N-RAD);hi=min(1,cnt/N+RAD)
     check('uncertainty_bounds',o['bounds']==[lo,hi])
     if o['status']=='QUALIFIED_DECLARED':
      qual=True
      # Independent arithmetic: P^2 row X, Y entry via matrix multiplication.
      def probability(h):
       p,q=CAT[h]
       return {'calibration':q/(p+q),'repeat':q/(p+q),'xlag':p,'ylag':q,'lag2':(1-p)*p+p*(1-q),'action':p/2}[k]
      U=[h for h in U if lo<=probability(h)<=hi]
      if k in ('repeat','calibration'):
       wb=o['w_bounds']
       actual={h for h in CAT if lo<=probability(h)<=hi}
       ratio={h for h,(p,q) in CAT.items() if (wb[0] is None or wb[0]-1e-15<=q/p) and (wb[1] is None or q/p<=wb[1]+1e-15)}
       check('ratio_equivalent',actual==ratio)
     else:check('qualified_refusal',k=='calibration' and w['scenario']=='nonstationary_declared')
    check('exact_upper',o['U']==U)
    check('intervention_access',r['intervention'] or k!='action')
   check('terminal_U',U==r['U']);check('cost_conservation',pay==r['charges']['acquisition'] if pay else r['charges'].get('acquisition',0)==0)
   check('budget',sum(r['charges'].values())==r['cost']<=r['budget'])
   for q in QUES:check('labels',r['all_labels'][q]==sorted({label(*CAT[h],q) for h in U}))
   labs=r['all_labels'][r['question']]
   answer=labs[0] if qual and len(labs)==1 and w['scenario']!='unknown_declared' else None
   check('certificate',answer==r['answer'])
   if w['true'] in U:check('conditional_label',not r['false'])
  if co=='HELD':held=rows
 nominal=[r for r in held if r['scenario'] in ('uniform','nonuniform')]
 def sel(p,i=True):return [r for r in nominal if r['policy']==p and r['budget']==3600 and r['intervention']==i]
 def metric(z):return {'n':len(z),'correct':sum(r['correct'] for r in z),'false':sum(r['false'] for r in z),'retained':sum(r['retained'] for r in z),'mean_cost':sum(r['cost'] for r in z)/len(z)}
 simple,mc=map(metric,(sel('simple'),sel('mc')))
 g1=sum(x['retained'] for x in nominal)/len(nominal)>=.95 and not any(x['false'] and x['retained'] for x in nominal)
 g2=mc['correct']/mc['n']-simple['correct']/simple['n']>=.05 and mc['mean_cost']<=simple['mean_cost']
 act={p:{str(i):metric([r for r in sel(p,i) if r['question']=='action_effect']) for i in (False,True)} for p in POL}
 g3=any(z['True']['correct']/z['True']['n']-z['False']['correct']/z['False']['n']>=.05 and z['True']['false']<=z['False']['false'] for z in act.values())
 g4=all(r['answer'] is None for r in held if r['scenario']=='unknown_declared') and all(o['status']!='QUALIFIED_DECLARED' for r in held if r['scenario']=='nonstationary_declared' for o in r['obs'] if o['packet']=='calibration')
 hidden_action={}
 for p in POL:
  z=[r for r in held if r['scenario']=='hidden_action' and r['question']=='action_effect' and r['budget']==3600 and r['policy']==p and r['intervention']]
  # Actual intervention delta is -p/4, not the model-defined action label -p/2.
  hidden_action[p]={'n':len(z),'model_label_correct':sum(r['correct'] for r in z),'actual_action_effect_correct':sum(r['answer']==str(-r['p']/4) for r in z),
    'actual_action_effect_false':sum(r['answer'] is not None and r['answer']!=str(-r['p']/4) for r in z),
    'action_acquired':sum(any(o['packet']=='action' for o in r['obs']) for r in z)}
 out={'assertions':sum(C.values()),'checks':dict(C),'gates':{'G1':g1,'G2':g2,'G3':g3,'G4':g4},'nominal_high_budget':{p:metric(sel(p)) for p in POL},
 'action_question_nominal':act,'hidden_action_actual_intervention_effect':hidden_action,'stationary_calibration':{k:dict(v) for k,v in cal_stats.items()},
 'scope':'finite synthetic probability model, no empirical causal law or universal w'}
 a.output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
