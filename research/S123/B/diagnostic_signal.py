#!/usr/bin/env python3
"""Post-HELD synthetic oracle: perturbation/background displacement dominance, not a deployable predictor."""
import argparse, json
from pathlib import Path
import numpy as np
def main():
    p=argparse.ArgumentParser();p.add_argument('raw',type=Path);p.add_argument('output',type=Path);a=p.parse_args();z=np.load(a.raw,allow_pickle=False)
    rows=[]
    for g in range(54):
      for n in (32,64,128):
        drift=np.array([z[k][g,n-1]-z[k][g,0] for k in ('S0','C0','I0')]);q=z['Q'][g,n-1]-z['Q'][g,0]
        norms=np.linalg.norm(drift,axis=1);normq=np.linalg.norm(q)
        for l in range(3):
            other=max(norms[j] for j in range(3) if j!=l)
            d=drift.copy();d[l]+=q;candidate=int(np.argmax(np.linalg.norm(d,axis=1)))
            bound=bool(normq>norms[l]+other)
            if bound:assert candidate==l
            rows.append({'g':g,'n':n,'label':l,'q_norm':float(normq),'background_norms':norms.tolist(),'q_over_largest_background':float(normq/max(norms)),
                         'sufficient_dominance':bound,'noiseless_layer_displacement_rule_correct':candidate==l})
    m={}
    for split in ('DEV','HELD'):
      for n in (32,64,128):
        x=[r for r in rows if (r['g']<24)==(split=='DEV') and r['n']==n]
        m[f'{split}|{n}']={'worlds':len(x),'median_q_over_largest_background':float(np.median([r['q_over_largest_background'] for r in x])),
                          'sufficient_dominance':sum(r['sufficient_dominance'] for r in x),'ideal_noiseless_rule_correct':sum(r['noiseless_layer_displacement_rule_correct'] for r in x)}
    a.output.write_text(json.dumps({'scope':'descriptive oracle after held primary; known latent simulated backgrounds alone, not deployable or new confirmation','metrics':m,'rows':rows},sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':main()
