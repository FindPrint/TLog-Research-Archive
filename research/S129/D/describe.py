"""Secondary signed individual response diagnostics, no model selection."""
import argparse,json,collections,math
from pathlib import Path
import numpy as np
from run import FIELDS,WORLDS
p=argparse.ArgumentParser();p.add_argument('--evidence',required=True);p.add_argument('--output',required=True);a=p.parse_args()
j=json.loads(Path(a.evidence).read_text());groups=j['groups'];out={};clock_stats=collections.Counter()
def num(x):return isinstance(x,(float,int)) and not isinstance(x,bool) and math.isfinite(x)
for split in ('HELD','TRANSFER'):
    for name in WORLDS:
      w=[q for g in groups if g['split']==split for q in g['worlds'] if q['world']==name]
      for step in range(3):
       for role in ('TIME29','MIX29'):
        d={}
        for f in FIELDS:
          c=collections.Counter()
          for r in w:
            x=r['stages'][step][role]['fields'][f];y=r['stages'][step+1][role]['fields'][f]
            u,v=x['value'],y['value']
            if not x['status'].startswith('AVAILABLE') or not y['status'].startswith('AVAILABLE'):c['unavailable']+=1
            elif isinstance(u,str) and isinstance(v,str):c['category_same' if u==v else 'category_changed']+=1
            elif num(u) and num(v):
                c['paired_numeric']+=1;tol=32*max(math.ulp(u),math.ulp(v))
                c['unresolved' if abs(v-u)<=tol else 'up' if v>u else 'down']+=1
                if f in ('TwoNN','LevinaBickel','CorrelationD2','InformationD1'):c['sign4_flip']+=int(np.sign(u-4)!=np.sign(v-4))
            else:c['other']+=1
          d[f]=dict(c)
        out[f'{split}|{name}|{step}->{step+1}|{role}']=d
for g in groups:
    if not g['clock_alias']:continue
    null=next(w for w in g['worlds'] if w['world']=='NULL')
    for i in (2,3):
        alias=g['clock_alias']['stages'][i];no=null['stages'][i]
        for role,declared in [('TIME29','declared_clock_time29'),('MIX29','declared_clock_mix29')]:
            for f in FIELDS:
                x=alias[role]['fields'][f];z=alias[declared]['fields'][f];y=no[role]['fields'][f]
                assert x==y
                clock_stats['hidden_alias_fields_exact']+=1
                if z['unit']!=x['unit']:clock_stats['declared_clock_unit_changed']+=1
                if z['status']!=x['status']:clock_stats['declared_clock_status_changed']+=1
                if z['value']!=x['value']:clock_stats['declared_clock_value_changed']+=1
# Direct lag1 and spatial spectral normalized ratios before/at/after physical change
direct={}
for split in ('HELD','TRANSFER'):
 for name in WORLDS:
    w=[q for g in groups if g['split']==split for q in g['worlds'] if q['world']==name]
    direct[f'{split}|{name}']={'n':len(w),'acf1_median_by_epoch':[float(np.median([q['stages'][i]['TIME']['acf1'] for q in w])) for i in range(4)],
       'spatial_axis0_mode1_power_median_by_epoch':[float(np.median([q['stages'][i]['SPACE']['axis0_mode1_power'] for q in w])) for i in range(4)],
       'return_lambda_mean_by_epoch':[float(np.mean([q['stages'][i]['pulse']['measured_lambda'] for q in w])) for i in range(4)],
       'return_length_mean_by_epoch':[float(np.mean([q['stages'][i]['pulse']['measured_ell'] for q in w])) for i in range(4)]}
Path(a.output).write_text(json.dumps({'scope':'descriptive individual changes only; no confirmatory gate','signed':out,'clock':dict(clock_stats),'direct':direct},sort_keys=True,indent=2)+'\n');print(clock_stats)
