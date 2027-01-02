"""Separate declared matched intervention from observational projection."""
import argparse,json,math
from pathlib import Path
import numpy as np
from measure import dump
SCALES=(48,80,128)
def layers(r,f,m):return np.stack((r-m,m-f,f))
def score(x,d,n):
    t=np.arange(n);v=x[:,:n]@d
    h=np.array([np.where(t>=12,np.exp(-np.maximum(t-12,0)/tc),0.) for tc in (12,32)])
    # Normalize only by template norm; this is a matched-filter amplitude score.
    scores=v@h.T/np.linalg.norm(h,axis=1)
    peak=np.max(scores,axis=1)
    return peak, v
def csd(x,d,n):
    t=x[:,:n]@d
    z=t[:,12:];baseline=t[:,:12].mean(axis=1);a=z-baseline[:,None]
    lag=[];variance=[];recovery=[]
    for row,r in zip(z,a):
        a0=row[:-1]-row[:-1].mean();b=row[1:]-row[1:].mean();den=np.linalg.norm(a0)*np.linalg.norm(b)
        lag.append(float(a0@b/den) if den else None)
        variance.append(float(np.var(row)))
        idx=np.where(r<=r[0]/math.e)[0] if r[0]>0 else []
        recovery.append(int(idx[0]) if len(idx) else None)
    return {'lag1':lag,'variance':variance,'return_1e_ticks':recovery}
def main():
    p=argparse.ArgumentParser();p.add_argument('raw',type=Path);p.add_argument('output',type=Path);a=p.parse_args();z=np.load(a.raw,allow_pickle=False)
    rows=[];threshold={}
    for g in range(64):
      for l in range(3):
        for n in SCALES:
          row={'group':g,'label':l,'ratio':float(z['ratio'][g]),'context':str(z['context'][g]),'background':int(z['background'][g]),'n':n,'status':'REFUSED_MISSING_REFERENCE' if not z['valid'][g,l].all() else 'AVAILABLE'}
          if row['status']=='AVAILABLE':
            x=layers(z['raw'][g,l],z['fixed'][g,l],z['mobile'][g,l]);c=layers(z['control_raw'][g,l],z['control_fixed'][g,l],z['control_mobile'][g,l]);d=z['direction'][g]
            # OBS only: no counterfactual, no q/background input.
            for mode,v in (('OBS',x),('CTRL',x-c)):
                peak,proj=score(v,d,n)
                net=proj[:,-1]-proj[:,0]
                met=csd(v,d,n)
                # Invert or rotate the declared intervention direction, not the observed data.
                inverted,_=score(v,-d,n);orthogonal,_=score(v,np.array([-d[1],d[0]]),n)
                csd_predictions={}
                for key in ('lag1','variance','return_1e_ticks'):
                    values=met[key]
                    csd_predictions[key]=int(np.argmax(values)) if all(t is not None for t in values) else None
                row[mode]={'inverted_prediction':int(np.argmax(inverted)),'orthogonal_prediction':int(np.argmax(orthogonal)),'csd_predictions':csd_predictions,'score':peak.tolist(),'prediction':int(np.argmax(peak)),'net_signed':net.tolist(),'net_prediction':int(np.argmax(net)),**met}
            q=z['Q'][g,:n];true=z['S0'][g,:n],z['C0'][g,:n],z['I0'][g,:n]
            # sufficient criterion under projection: q score exceeds own and other-nuisance maxima.
            h=np.where(np.arange(n)>=12,np.exp(-np.maximum(np.arange(n)-12,0)/int(z['tau'][g])),0.)
            qs=float((q@d)@h/np.linalg.norm(h));ds=x-c;ds[l]-=z['Q'][g] # actual relative truth; hidden marker violates this partition
            nuisance,_=score(ds,d,n);neg,_=score(ds,-d,n);nuisance=np.maximum(nuisance,neg)
            row['diagnostic_true_q_score']=qs
            row['diagnostic_q_dominance_actual_allocation']=bool(qs>abs(nuisance[l])+max(abs(nuisance[j]) for j in range(3) if j!=l))
          rows.append(row)
    for mode in ('OBS','CTRL'):
      threshold[mode]={}
      for n in SCALES:
        r=[x for x in rows if x['group']<32 and x['ratio']==0 and x['n']==n and x['status']=='AVAILABLE']
        threshold[mode][n]=max(max(x[mode]['score']) for x in r)
    summary={}
    for mode in ('OBS','CTRL'):
      for r in rows:
        if r['status']=='AVAILABLE':r[mode]['detected']=max(r[mode]['score'])>threshold[mode][r['n']]
      for split in ('DEV','HELD'):
        for cx in ('ALL','nominal','rotation_declared','missing_marker','hidden_bias'):
          for n in SCALES:
            for ratio in (0,.5,2,8):
              rr=[r for r in rows if (r['group']<32)==(split=='DEV') and (cx=='ALL' or r['context']==cx) and r['n']==n and r['ratio']==ratio]
              if not rr:continue
              ok=[r for r in rr if r['status']=='AVAILABLE'];det=[r for r in ok if r[mode]['detected']]
              summary[f'{mode}|{split}|{cx}|{n}|{ratio}']={'worlds':len(rr),'qualified':len(ok),'detected':len(det),'correct_all':sum(r[mode]['prediction']==r['label'] for r in ok),'correct_detected':sum(r[mode]['prediction']==r['label'] for r in det),'net_correct':sum(r[mode]['net_prediction']==r['label'] for r in ok),'inverted_correct':sum(r[mode]['inverted_prediction']==r['label'] for r in ok),'orthogonal_correct':sum(r[mode]['orthogonal_prediction']==r['label'] for r in ok),'csd':{k:{'qualified':sum(r[mode]['csd_predictions'][k] is not None for r in ok),'correct':sum(r[mode]['csd_predictions'][k]==r['label'] for r in ok)} for k in ('lag1','variance','return_1e_ticks')},'csd_return_available':sum(v is not None for r in ok for v in r[mode]['return_1e_ticks'])}
    dump(a.output,{'thresholds_DEV_null':threshold,'rows':rows,'summary':summary})
if __name__=='__main__':main()
