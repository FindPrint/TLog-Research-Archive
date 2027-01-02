#!/usr/bin/env python3
"""Independent structural and replay check for S119-D."""
import argparse,collections,gzip,hashlib,json,sys
from pathlib import Path
import numpy as np, scipy, sklearn
HERE=Path(__file__).resolve().parent
def main():
    a=argparse.ArgumentParser(); a.add_argument('--replay',type=Path,required=True); a.add_argument('--public',type=Path,default=HERE); a=a.parse_args()
    sha=lambda x:hashlib.sha256(x).hexdigest(); files=[]; checks=collections.Counter()
    def ck(k,b): checks[k]+=1; assert b,k
    for n in ('cells.json.gz','predictions.json.gz','results.json'):
        b=(a.public/n).read_bytes(); c=(a.replay/n).read_bytes(); ck('artifact_replay_exact',b==c); files.append({'name':n,'bytes':len(b),'sha256':sha(b)})
    cells=json.loads(gzip.decompress((a.public/'cells.json.gz').read_bytes())); preds=json.loads(gzip.decompress((a.public/'predictions.json.gz').read_bytes())); results=json.loads((a.public/'results.json').read_bytes())
    by=collections.defaultdict(list)
    for r in cells:
        by[r['group']].append(r)
        ck('three_probes',set(r['probe'])==set('ARC'))
        expected='C' if r['probe']['C']>r['probe']['R'] else 'R'
        ck('pick_probe_only',r['policy_pick']==expected)
        ck('three_acquisitions',set(r['views'])==set('ARC'))
        for v in r['views'].values():
            ck('registry29',len(v['fields'])==29)
            ck('raw_hash',len(v['raw_sha256'])==64)
            for f in v['fields'].values(): ck('numeric_or_categorical',f['value'] is None or isinstance(f['value'],(int,float,str)))
    ck('72_groups',len(by)==72)
    for g,rr in by.items():
        ck('two_targets',len(rr)==2 and {r['target'] for r in rr}=={0,1})
        ck('split',set(r['split'] for r in rr)=={'DEV' if g<36 else 'HELD'})
        ck('matched_probes_and_controls',rr[0]['probe']==rr[1]['probe'] and all(rr[0][k]==rr[1][k] for k in ('rpm','load','context','mechanism','policy_pick')))
    keys=set()
    for p in preds:
        k=(p['group'],p['target'],p['model'])
        ck('unique_prediction',k not in keys); keys.add(k)
        ck('held_only',p['group']>=36); ck('probability',0<=p['prob']<=1)
    bymodel=collections.defaultdict(list)
    for p in preds: bymodel[p['model']].append(p)
    ck('all_models',set(bymodel)==set(results['scores']))
    for k,v in results['scores'].items():
        pp=bymodel[k]; ck('held_rows_each_model',len(pp)==72)
        ck('brier_recomputed',abs(np.mean([(p['prob']-p['target'])**2 for p in pp])-v['brier'])<1e-14)
    result={'replay_equal':True,'files':files,'checks':dict(checks),'total_checks':sum(checks.values()),'environment':{'python':sys.version.split()[0],'numpy':np.__version__,'scipy':scipy.__version__,'scikit_learn':sklearn.__version__}}
    (a.public/'replay_verification.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    print(result['total_checks'],'checks; identical results')
if __name__=='__main__': main()
