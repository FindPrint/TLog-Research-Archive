#!/usr/bin/env python3
"""External exact interval sensitivity; no instrument uncertainty invented."""
import argparse,json,math
from fractions import Fraction as F
from pathlib import Path
def fr(x):
    return F.from_float(x) if type(x) is float else F(x)
def ready(s):return s['status'].startswith('AVAILABLE') and s['value'] is not None
def num(s):return fr(s['value'])
def main():
    p=argparse.ArgumentParser();p.add_argument('--run',type=Path,required=True);a=p.parse_args()
    ca=json.loads((a.run/'calibration.json').read_text());sigs=json.loads((a.run/'signatures.json').read_text())
    data=json.loads((a.run/'results.json').read_text())
    dev=[str(i) for k,v in ca['seed_lists'].items() if k.endswith(':DEV') for i in v]
    keys=sigs[dev[0]];width={}
    for k in keys:
        vals=[num(sigs[g][k]) for g in dev if ready(sigs[g][k]) and sigs[g][k]['kind']=='numeric']
        width[k]=max(vals)-min(vals) if vals else None
    h={}
    check=0
    for method,rows in data['records'].items():
        hs=ca['catalogs'][method]['hypotheses'];records=[]
        for row in rows:
            s=sigs[row['group']];groups=[]
            for radius in [F(0),F(1,100),F(1,10)]:
                possible=[];contained=[];unknown=[];margins={}
                for hyp in hs:
                    hid=hyp['id'];unresolved=[];disjoint=[];partial=[];details={}
                    for k,pred in hyp['predictions'].items():
                        obs=s[k]
                        if pred['status']!='declared_bound' or not ready(obs):
                            unresolved.append(k);continue
                        if obs['kind']=='categorical':
                            if obs['value'] not in pred['categories']:disjoint.append(k)
                            continue
                        if width[k] is None:unresolved.append(k);continue
                        x=num(obs);lo,hi=map(fr,pred['bounds']);r=radius*width[k]
                        lower,upper=x-r,x+r
                        if upper<lo or lower>hi:disjoint.append(k)
                        if lower<lo or upper>hi:partial.append(k)
                        details[k]={'center_signed_margin':str(min(x-lo,hi-x)),'hypothetical_radius':str(r),
                                    'unit':obs['unit'],'contained':lower>=lo and upper<=hi,
                                    'overlap':not (upper<lo or lower>hi)}
                        check+=1
                    if not disjoint:
                        possible.append(hid)
                        if unresolved:unknown.append(hid)
                        elif not partial:contained.append(hid)
                    margins[hid]={'unresolved_count':len(unresolved),'disjoint_count':len(disjoint),
                                  'partial_count':len(partial),'field_margins':details}
                z={'radius_DEV_global_span_fraction':str(radius),'possible':sorted(possible),'contained':sorted(contained),'unknown':sorted(unknown),'margins':margins}
                assert set(contained)<=set(possible) and set(unknown)<=set(possible);check+=2
                if groups:
                    assert set(groups[-1]['possible'])<=set(possible) and set(contained)<=set(groups[-1]['contained']);check+=2
                else:
                    assert z['possible']==row['views']['joint']['not_excluded'];check+=1
                groups.append(z)
            records.append({'group':row['group'],'truth_family':row['truth_family'],'radii':groups})
        h[method]=records
    agg={}
    for method,rows in h.items():
        agg[method]=[]
        for i in range(3):
            a=[r['radii'][i] for r in rows]
            agg[method].append({'radius':a[0]['radius_DEV_global_span_fraction'],'true_possible':sum(x['truth_family'] in z['possible'] for x,z in zip(rows,a)),
                                'true_contained':sum(x['truth_family'] in z['contained'] for x,z in zip(rows,a)),
                                'singleton_possible':sum(len(z['possible'])==1 for z in a),'ambiguous_possible':sum(len(z['possible'])>1 for z in a),
                                'no_possible':sum(not z['possible'] for z in a),'unknown_support':sum(bool(z['unknown']) for z in a)})
    print(json.dumps({'checks':check,'aggregate':agg,'records':h,'scope':'HYPOTHETICAL_RADIUS_NOT_MEASURED_RESOLUTION; CONTAINMENT_NOT_PHYSICAL_CERTIFICATION'},sort_keys=True,indent=2))
if __name__=='__main__':main()
