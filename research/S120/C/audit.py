import argparse,collections,json
from pathlib import Path
from campaign import CAT,QUESTIONS,COST,INITIAL,MENU,SCENARIOS,worlds,run
def pred(q,h):
 a,b,c,g=CAT[h]
 if q=='complement' and c==1 and g==2:return None
 return 12*{'axis':c,'target':a+b,'control':a*a+b*b,'flux':g*(a+b),'repeat':a+b,'complement':a-b,'standard':b,'scale2':g,'intervene':2*a+b}[q]
def main():
 p=argparse.ArgumentParser();p.add_argument('--private',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 C=collections.Counter()
 def check(k,z):C[k]+=1;assert z,k
 for cohort,seed,n in [('DEV',1200301,64),('HELD',1200399,320)]:
  for f in ('rows.json','summary.json'):check('exact_replay',(a.private/cohort/f).read_bytes()==(a.private/('replay_'+cohort)/f).read_bytes())
  rows=json.loads((a.private/cohort/'rows.json').read_text());ws=worlds(seed,n);check('decision_count',len(rows)==n*24)
  for r in rows:
   L=U=set(CAT);pay=24;w=ws[r['group']]
   for k,t in enumerate(r['trace']):
    q=t['q'];packet=t['packet'];y=packet['value']
    if y is None:L=set()
    else:
     actual=w['truth']
     if w['scenario']=='hidden_sensor' and q in ('complement','standard','intervene'):
      aa,b,c,g=CAT[actual];actual=next(i for i,h in CAT.items() if h==(b,aa,c,g))
     # True generating observation differs from missing catalog prediction.
     vv=pred(q,actual)
     if vv is None:vv=12*(CAT[actual][0]-CAT[actual][1])
     check('observation',y==vv+w['noise'][q])
     U={i for i in U if pred(q,i) is None or max(pred(q,i)-1,y-1)<=min(pred(q,i)+1,y+1)}
     L={i for i in L if pred(q,i) is not None and max(pred(q,i)-1,y-1)<=min(pred(q,i)+1,y+1)}
    check('upper_exact',U==set(t['U']));check('lower_exact',L==set(t['L']))
    check('lower_subset',L<=U);check('bounded_budget',t['cost']<=r['budget'])
    if q in MENU:
     pay+=COST[q];check('permission',r['intervention'] or q!='intervene')
     if w['scenario']=='nonidentifiable':check('restricted_access',q=='repeat')
    if k==3:check('initial_L_U',L==set(r['initial']['L']) and U==set(r['initial']['U']))
   check('terminal_L_U',L==set(r['L']) and U==set(r['U']))
   check('cost_conservation',pay==r['pay'] and r['compute']+pay==r['cost']<=r['budget'])
   if w['scenario']!='hidden_sensor':check('true_upper',w['truth'] in U)
   for j,q in enumerate(QUESTIONS):
    v=r['questions'][q];labs=sorted({CAT[i][j] for i in U});truth=CAT[w['truth']][j]
    check('projection',v['labels']==labs)
    cert=bool(L) and len(labs)==1
    check('certificate',cert==(v['status']=='CONDITIONAL_SINGLE'))
    check('correct_false',v['correct']==(cert and labs==[truth]) and v['false']==(cert and labs!=[truth]))
    if w['scenario']!='hidden_sensor':check('no_false_given_envelope',not v['false'])
 # All rotation permutations preserve exact same logical initial sets if full budget,
 # although actual work and cost may depend on order.
 for w in worlds(1200319,48):
  bases=[]
  for i in range(6):
   r=run(dict(w,rotation=i),'fixed',960,False);bases.append(r['initial'])
  check('logical_rotation',all(x==bases[0] for x in bases))
 out={'assertions':sum(C.values()),'counts':dict(C),'rotation_witness_groups':48,'scope':'independent interval oracle, not independent physical data or timing'}
 a.output.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
