"""Readable extraction of all fixed contrasts, not a selection-based inference."""
import json
from pathlib import Path
p=Path(__file__).resolve().parent
r=json.loads((p/'results.json').read_text())
rows=[]
for name,c in sorted(r['comparisons'].items()):
    d={'contrast':name,'base':c['base'],'alternative':c['candidate'],'subset':c['subset'],'n':c['n'],'pass_both':c['pass_both']}
    for k,q in c['models'].items():
        for field in ['baseline','candidate','gain','relative','wins','losses','ties','p_sign','p_Holm','CI99_mean_descriptive','pass']:
            d[k+'_'+field]=q[field]
    rows.append(d)
out={'gates':r['gates'],'requested_batteries':r['requested_batteries'],'distinct_batteries':r['distinct_batteries'],'requested_fields':r['requested_fields'],'n_exact_tests':r['contrast_test_count'],'contrasts':rows,'passing_both':[x['contrast'] for x in rows if x['pass_both']],'C7':{k:v for k,v in r['C7'].items() if k!='records'},'C8':{k:v for k,v in r['C8'].items() if k!='hidden_LAG_reversal_Brier'}}
(p/'summary.json').write_text(json.dumps(out,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
print(json.dumps({k:v for k,v in out.items() if k!='contrasts'},indent=2))
