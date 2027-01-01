"""Strict coarsened first-crossing atlas, frozen before HELD; descriptive only."""
import json,gzip,itertools as it
from pathlib import Path
import numpy as np
from study import ROLES,W,NUM,REG,STAGES,delta,rank,dump
HERE=Path(__file__).resolve().parent
def main():
 cal=json.loads((HERE/'calibration.json').read_text())
 cs=cal['scales']; null=cal['group_max_null']['joint']
 worlds=[json.loads(gzip.decompress(p.read_bytes())) for p in sorted((HERE/'worlds/HELD').glob('*.gz'))]
 assert len(worlds)==64
 slots=list(it.product(ROLES,W,NUM)); ns=len(slots)
 details={}; pair_atlas={}; reversals=0
 for arm in ('N','P','I'):
  stage_mat=np.full((len(worlds),ns),-1,dtype=int)
  sign_mat=np.zeros((len(worlds),ns),dtype=int)
  center_sign=np.zeros((len(worlds),ns),dtype=int)
  for i,g in enumerate(worlds):
   for j,(role,w,k) in enumerate(slots):
    prior_valid=True; certain=True; first=None
    for stage in STAGES[1:]:
     d=delta(g,arm,role,stage,w,k)
     mid,scale,_,q=cs[f'{role}|{stage}|{w}|{k}']
     if d is None or scale is None:
      prior_valid=False; certain=False; continue
     z=(d-mid)/scale
     if rank(abs(z),null)<=.05:
      if prior_valid:
       first=stage; sign_mat[i,j]=int(np.sign(d)); center_sign[i,j]=int(np.sign(z))
      break
    stage_mat[i,j]=first if first is not None else (0 if certain and prior_valid else -1)
  details[arm]=[]
  for j,(role,w,k) in enumerate(slots):
   item={'role':role,'width':w,'field':k,'class':REG[k]['h8_class'],'by_family':{}}
   for family in sorted({g['family'] for g in worlds}):
    ix=np.array([g['family']==family for g in worlds])
    s=stage_mat[ix,j]; raw=sign_mat[ix,j]; centered=center_sign[ix,j]
    item['by_family'][family]={'world_count':int(ix.sum()),'unknown':int(np.sum(s==-1)),'no_crossing':int(np.sum(s==0)),
      'first_32':int(np.sum(s==32)),'first_64':int(np.sum(s==64)),'first_96':int(np.sum(s==96)),
      'raw_positive':int(np.sum((s>0)&(raw>0))),'raw_negative':int(np.sum((s>0)&(raw<0))),
      'centered_positive':int(np.sum((s>0)&(centered>0))),'centered_negative':int(np.sum((s>0)&(centered<0)))}
   details[arm].append(item)
  a=stage_mat[:,:,None]; b=stage_mat[:,None,:]
  both=(a>0)&(b>0)
  unknown=(a<0)|(b<0)
  early=np.sum(both&(a<b),axis=0); late=np.sum(both&(a>b),axis=0)
  same=np.sum(both&(a==b),axis=0); unk=np.sum(unknown,axis=0)
  neither=np.sum(~unknown&~both,axis=0)
  opposite=np.sum(both&((sign_mat[:,:,None]*sign_mat[:,None,:])<0),axis=0)
  assert np.array_equal(early,late.T) and np.array_equal(same,same.T) and np.array_equal(opposite,opposite.T)
  for i,j in it.permutations(range(ns),2):
   counts=[int(q[i,j]) for q in (early,late,same,unk,neither,opposite)]
   assert sum(counts[:5])==len(worlds)
   key=f'{arm}|'+ '|'.join(map(str,slots[i]))+'|'+ '|'.join(map(str,slots[j]))
   pair_atlas[key]=counts
   reversals+=1
 out={'schema':'counts in order earlier,later,tie,unknown,qualified without two crossings,opposite raw sign among both crossings',
      'slot_details':details,'pair_records':pair_atlas,'all_ordered_reverse_checks':reversals,
      'limitation':'after controlled event; repeated windows and shared estimands not independent; no cause inferred'}
 dump(HERE/'strict_crossing_atlas.json.gz',out)
 print('ordered crossing pairs',reversals)
 for arm in details:
  print(arm, {k:sum(v[k] for item in details[arm] for v in item['by_family'].values()) for k in ('unknown','no_crossing','first_32','first_64','first_96')})
if __name__=='__main__':main()
