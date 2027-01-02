"""Prospective SHORT-R1 comparison of predeclared menu omission."""
import argparse,json
from pathlib import Path
from run import dump,sha
def main():
 p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args();E=json.loads(Path(a.evidence).read_text());out={'source_sha':sha(a.evidence),'comparisons':[]}
 for P,Q in [('MC8','MC8_PRUNED'),('GREEDY','GREEDY_PRUNED')]:
  equal_path=equal_ans=equal_labels=0;cost=[];acquisition=[]
  for g in E['groups']:
   if g['split']!=2:continue
   for w in g['worlds']:
    u=next(x for x in w['policies'] if x['policy']==P);v=next(x for x in w['policies'] if x['policy']==Q)
    equal_path+=u['path']==v['path'];equal_ans+=u['ans']==v['ans'];equal_labels+=u['labels']==v['labels'];cost.append(u['total']-v['total']);acquisition.append(u['acq']-v['acq'])
  out['comparisons'].append({'P':P,'Q':Q,'n':len(cost),'equal_path':equal_path,'equal_answers':equal_ans,'equal_possible_labels':equal_labels,'cost_saved_min':min(cost),'cost_saved_max':max(cost),'cost_saved_mean':sum(cost)/len(cost),'mean_acquisition_cost_difference':sum(acquisition)/len(acquisition)})
 dump(a.output,out)
if __name__=='__main__':main()
