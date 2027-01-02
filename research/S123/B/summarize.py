#!/usr/bin/env python3
import argparse, json, collections
from pathlib import Path
def main():
    p=argparse.ArgumentParser();p.add_argument('input',type=Path);p.add_argument('output',type=Path);a=p.parse_args();x=json.loads(a.input.read_text())
    field=collections.defaultdict(collections.Counter);pair=collections.defaultdict(collections.Counter);sequences=collections.defaultdict(collections.Counter)
    for k,v in x['field_sign_counts'].items():
        sp,cx,view,n,d,l,r,f=k.split('|')
        field[(sp,cx,view,n,f)].update(v)
    for k,v in x['pair_sign_counts'].items():
        sp,cx,view,n,d,l,r,f1,f2=k.split('|')
        if sp=='HELD' and cx in ('nominal','rotation_declared'):pair[(view,n,f1,f2)].update(v)
    for k,v in x['prefix_sign_paths'].items():
        sp,cx,view,d,l,r,f=k.split('|')
        if sp=='HELD' and cx in ('nominal','rotation_declared'):sequences[(view,f)].update(v)
    def export(o):return {'|'.join(k):dict(v) for k,v in o.items()}
    a.output.write_text(json.dumps({'field_counts_across_axes_and_label_pairs':export(field),'all_pair_counts_nominal_rotated_held':export(pair),'prefix_path_counts_nominal_rotated_held':export(sequences),'scope':'counts of signed typed responses, not pooled dimension or causal ordering; detailed per-axis/label-pair counts in private/field_responses.json (synthetic and distributed inside public ZIP)'},sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
if __name__=='__main__':main()
