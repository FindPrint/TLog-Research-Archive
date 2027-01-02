"""Separate categorical transitions and unavailable numeric reasons without refitting."""
import argparse,collections,itertools,json,hashlib
from pathlib import Path
def main():
    p=argparse.ArgumentParser();p.add_argument('measurements',type=Path);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
    rows=json.loads(a.measurements.read_text());r={tuple(v['key']):v for v in rows}
    by=collections.defaultdict(collections.Counter);categories=collections.defaultdict(collections.Counter);unavailable=collections.defaultdict(collections.Counter)
    for i,j,k,l in itertools.product(range(2),range(2),range(12),range(2)):
        aa,bb=r[i,j,k,l],r[i,j,k,l+1]
        for v in aa['views']:
            f,g=aa['views'][v]['fields'],bb['views'][v]['fields']
            for name,one in f.items():
                two=g[name];key=(i,j,l,v,name)
                if name=='SpectralRegime':
                    assert one['status']==two['status']=='AVAILABLE_CATEGORY'
                    c=str(one['value'])+'→'+str(two['value']);categories[key][c]+=1
                    by[key]['unchanged_category' if one['value']==two['value'] else 'changed_category']+=1
                elif one['status']=='AVAILABLE_POINT' and two['status']=='AVAILABLE_POINT':
                    by[key]['numeric_available_both']+=1
                else:
                    reason='|'.join(str(x) for x in (one['status'],one['support'],one['temporal'],two['status'],two['support'],two['temporal']))
                    by[key]['numeric_unavailable']+=1;unavailable[key][reason]+=1
    totals=collections.Counter()
    for q in by.values():totals.update(q)
    assert sum(totals.values())==19488 and totals['numeric_unavailable']+totals['changed_category']+totals['unchanged_category']==1726
    assert totals['changed_category']+totals['unchanged_category']==672
    out={'measurements_sha256':hashlib.sha256(a.measurements.read_bytes()).hexdigest(),'numeric_fields':28,'categorical_field':'SpectralRegime','totals':dict(totals),
         'by_field_orientation':{'|'.join(map(str,k)):dict(v) for k,v in by.items()},
         'categorical_transitions':{'|'.join(map(str,k)):dict(v) for k,v in categories.items()},
         'unavailable_status_support_temporal_reasons':{'|'.join(map(str,k)):dict(v) for k,v in unavailable.items()}}
    a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n');print(totals)
if __name__=='__main__':main()
