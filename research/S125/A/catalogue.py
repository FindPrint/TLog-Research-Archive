"""Exploratory finite whole-profile catalogue; no new holdout."""
import argparse,json,collections
from pathlib import Path
import numpy as np
from analyze import NAMES
from diagnostic import delta
from measure import dump
def main():
 p=argparse.ArgumentParser();p.add_argument('meas',type=Path);p.add_argument('output',type=Path);a=p.parse_args();rows=json.loads(a.meas.read_text());dev=[r for r in rows if r['split']=='DEV'];he=[r for r in rows if r['split']=='HELD']
 fields=[];den=[];vec=[]
 for n in (48,80,128):
  for f in NAMES:
   vs=[delta(r,n,f) for r in dev]
   if not all(isinstance(v,(int,float)) for v in vs):continue
   u=np.asarray(vs);s=np.ptp(u)
   if s<=32*np.spacing(max(abs(u))):continue
   fields.append((n,f));den.append(float(s));vec.append(u)
 mat=np.array(vec).T/np.array(den);labs=np.array([r['label'] for r in dev]);rng=np.random.default_rng(125020711)
 # Same random catalogue indices for all records (especially alias)
 samples={k:np.stack([rng.choice(len(dev),size=k,replace=False) for _ in range(256)]) for k in (8,16,32)}
 out=[]
 for r in he:
  vals=[delta(r,n,f) for n,f in fields];rec={'record':r['record'],'group':r['group'],'true_label':r['label'],'context':r['context'],'kind':r['kind']}
  if any(not isinstance(v,(int,float)) for v in vals):
   rec['status']='REFUSED_PROFILE_SUPPORT';out.append(rec);continue
  x=np.asarray(vals)/den;d=np.max(abs(mat-x),axis=1);best=d.min();exact=sorted(set(labs[d==best].tolist()));rec.update(status='AVAILABLE',distance=float(best),exact=exact,contains_true=r['label'] in exact if r['kind']!='mixture' else None,sample={})
  for k,s in samples.items():
   matches=0;dist_match=0;true_match=0
   for idx in s:
    dd=d[idx];mn=dd.min();labels=sorted(set(labs[idx][dd==mn].tolist()));matches+=labels==exact;dist_match+=mn==best;true_match+=r['label'] in labels
   rec['sample'][k]={'exact_label_set_agreement':matches,'exact_distance_agreement':int(dist_match),'true_label_in_set':true_match if r['kind']!='mixture' else None,'replicates':256}
  out.append(rec)
 for j in range(120,128):
  ap=[o for o in out if o['group']==j]
  assert len(ap)==2 and ap[0]['status']==ap[1]['status']
  if ap[0]['status']=='AVAILABLE':assert ap[0]['distance']==ap[1]['distance'] and ap[0]['exact']==ap[1]['exact'] and all(ap[0]['sample'][k]['exact_label_set_agreement']==ap[1]['sample'][k]['exact_label_set_agreement'] for k in samples)
 summary={}
 for c in ('ALL','nominal','orientation_declared','hidden_gain_drift','quantized','alias','mixture'):
  rr=[o for o in out if c=='ALL' or (o['context']==c and o['kind']=='principal') or o['kind']==c];ok=[o for o in rr if o['status']=='AVAILABLE']
  summary[c]={'n':len(rr),'qualified':len(ok),'exact_true_in_set':sum(o['contains_true']==True for o in ok),'mc':{k:{'exact_set_agreement':sum(o['sample'][k]['exact_label_set_agreement'] for o in ok),'distance_agreement':sum(o['sample'][k]['exact_distance_agreement'] for o in ok),'denominator':256*len(ok)} for k in samples}}
 dump(a.output,{'status':'EXPLORATORY_ONLY','coordinates':[{'scale':n,'field':f,'DEV_range':s} for (n,f),s in zip(fields,den)],'catalogue_rows':len(dev),'summary':summary,'rows':out})
if __name__=='__main__':main()
