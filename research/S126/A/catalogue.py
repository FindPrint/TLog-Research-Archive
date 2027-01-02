"""Measured, external catalogue; labels from parameter-defined simulators."""
import argparse,json,collections
from pathlib import Path
import numpy as np
from measure import dump,AVAILABLE
from analyze import NAMES
def signature(r):
    sig={}
    for n in (48,80,128):
        p=r['views']['PRE'][str(n)]['fields'];q=r['views']['POST'][str(n)]['fields']
        for f in NAMES:
            a,b=p[f],q[f];x,y=a['value'],b['value'];d=None
            status='UNQUALIFIED_OR_MISSING'
            if a['status'] in AVAILABLE and b['status'] in AVAILABLE:
                if isinstance(x,(float,int)) and isinstance(y,(float,int)) and not isinstance(x,bool) and not isinstance(y,bool):d=float(y-x);status='NUMERIC'
                elif isinstance(x,str) and isinstance(y,str):d=x+'->'+y;status='CATEGORICAL_TRANSITION'
            sig[n,f]={'pre':x,'post':y,'pre_status':a['status'],'post_status':b['status'],'class':a['class'],'unit':a['unit'],'delta':d,'status':status}
    return sig
def main():
 p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('out',type=Path);p.add_argument('prototype',type=Path);a=p.parse_args();rows=json.loads(a.input.read_text());dev=[r for r in rows if r['split']=='DEV'];he=[r for r in rows if r['split']!='DEV'];sigs=[signature(r) for r in dev]
 coords=[];center=[];den=[];vec=[]
 for k in sigs[0]:
  vs=[s[k]['delta'] for s in sigs]
  if not all(isinstance(v,(int,float)) for v in vs):continue
  u=np.asarray(vs);s=np.ptp(u)
  if not s>32*np.spacing(max(abs(u))):continue
  coords.append(k);center.append(float(np.median(u)));den.append(float(s));vec.append(u)
 mat=(np.array(vec).T-np.array(center))/np.array(den);labs=np.array([r['label'] for r in dev]);rng=np.random.default_rng(126020722)
 samples={k:np.stack([rng.choice(len(dev),size=k,replace=False) for _ in range(128)]) for k in (8,16,32)}
 records=[]
 for r in he:
  sg=signature(r);vals=[sg[k]['delta'] for k in coords];rec={k:r[k] for k in ('record','group','split','label','family','context','kind')}
  missing=[f'{n}|{f}' for (n,f),v in zip(coords,vals) if not isinstance(v,(int,float))]
  if missing:rec.update(status='REFUSED_SUPPORT',missing_coordinates=missing);records.append(rec);continue
  xx=(np.array(vals)-center)/den;d=np.max(abs(mat-xx),axis=1);best=d.min();exact=sorted(set(labs[d==best].tolist()))
  others=d[~np.isin(labs,exact)];margin=float(others.min()-best) if len(others) else None
  rec.update(status='AVAILABLE',distance=float(best),exact=exact,margin_to_other_label=margin,contains_true=r['label'] in exact if r['kind']!='mixture' else None,sample={})
  for k,ss in samples.items():
   labels_match=dist_match=true_match=0
   for ix in ss:
    dd=d[ix];mn=dd.min();ll=sorted(set(labs[ix][dd==mn].tolist()))
    labels_match+=ll==exact;dist_match+=mn==best;true_match+=r['label'] in ll
   rec['sample'][k]={'exact_set_agreement':int(labels_match),'exact_distance_agreement':int(dist_match),'true_in_set':int(true_match) if r['kind']!='mixture' else None,'trials':128}
  records.append(rec)
 cal=[r for r in records if r['split']=='CAL' and r['status']=='AVAILABLE' and len(r['exact'])==1]
 cand=[]
 for t in sorted(set(r['distance'] for r in cal)):
  accept=[r for r in cal if r['distance']<=t];err=sum(not r['contains_true'] for r in accept)
  if accept and err/len(accept)<=.2:cand.append((len(accept),-t,err))
 th=-max(cand)[1] if cand else None
 for r in records:r['accepted']=bool(r['status']=='AVAILABLE' and len(r['exact'])==1 and th is not None and r['distance']<=th)
 summary={}
 for sp in ('CAL','HELD','TRANSFER','alias','mixture'):
  rr=[r for r in records if (r['split']==sp and r['kind']=='principal') or r['kind']==sp];ok=[r for r in rr if r['status']=='AVAILABLE'];ac=[r for r in ok if r['accepted']]
  summary[sp]={'n':len(rr),'qualified':len(ok),'exact_truth_count':sum(r['contains_true']==True for r in ok),'accepted':len(ac),'errors_accepted':sum(r['contains_true']==False for r in ac),'risk':sum(r['contains_true']==False for r in ac)/len(ac) if ac and sp!='mixture' else None,
   'MC':{k:{'exact_set_agreement':sum(r['sample'][k]['exact_set_agreement'] for r in ok),'distance_agreement':sum(r['sample'][k]['exact_distance_agreement'] for r in ok),'trials':128*len(ok)} for k in samples}}
 for g in sorted(set(r['group'] for r in records if r['kind']=='alias')):
  x,y=[r for r in records if r['group']==g];assert x['status']==y['status'] and x.get('distance')==y.get('distance') and x.get('exact')==y.get('exact') and x['accepted']==y['accepted']
 proto={'declared_scope':'synthetic DEV parameter labels; external measured catalogue; no causal certification','calibration_DEV':[{'scale':n,'field':f,'center':m,'range':s} for (n,f),m,s in zip(coords,center,den)],'profiles':[]}
 for r,sg in zip(dev,sigs):
  v={k:r[k] for k in ('group','record','label','family','level','context','kind','split','resolution')};v['fields']={f'{n}|{f}':s for (n,f),s in sg.items()};proto['profiles'].append(v)
 dump(a.prototype,proto);dump(a.out,{'catalogue_rows':len(dev),'n_coordinates':len(coords),'threshold_CAL_distance':th,'summary':summary,'records':records})
if __name__=='__main__':main()
