"""S116-C descriptive transfer using author-provided physical geometry / recovery fits.
The archive source is CC BY-NC 4.0, DOI 10.5683/SP3/D7SBYN. No raw redistribution.
"""
import argparse, csv, hashlib, json, math, pathlib, collections
import numpy as np
from scipy.stats import spearmanr

def dump(path, data):
    path.write_text(json.dumps(data,sort_keys=True,indent=2,allow_nan=False)+'\n')
def numeric(raw):
    try:
        x=float(raw);return x if math.isfinite(x) else None
    except (TypeError, ValueError):return None
def fit(x,y,xt,model):
    slope={'constant':0.,'geometry_L_squared':2.}.get(model)
    if slope is None:
        slope,intercept=np.polyfit(x,y,1)
    else:intercept=float(np.mean(y-slope*x))
    return intercept+slope*xt,float(slope)
def main():
    p=argparse.ArgumentParser();p.add_argument('source',type=pathlib.Path);p.add_argument('--out',type=pathlib.Path,required=True)
    a=p.parse_args()
    receipt=json.loads((a.source/'tables_receipt.json').read_text())
    records=[]; rejected=collections.Counter(); counts={}
    for item in receipt['members']:
        f=a.source/'members'/item['name'];assert hashlib.sha256(f.read_bytes()).hexdigest()==item['sha256']
        group=f.parent.parent.name; method='ROI_difference' if 'BleachRegion' in f.name else 'Fourier_profile'
        counts[group,method]=0
        for r in csv.DictReader(f.open()):
            counts[group,method]+=1
            L,tau=numeric(r['Cell length']),numeric(r['Absolute Tau'])
            if L is None or tau is None or L<=0 or tau<=0:
                rejected[group,method]+=1;continue
            records.append({'group':group,'method':method,'L_um':L,'tau_source':tau})
    group_stats={}
    for group,method in sorted(counts):
        rr=[r for r in records if r['group']==group and r['method']==method]
        x=np.log([r['L_um'] for r in rr]);y=np.log([r['tau_source'] for r in rr])
        group_stats.setdefault(group,{})[method]={'n_source_rows':counts[group,method],'n_positive':len(rr),'n_refused':rejected[group,method],
          'log_slope':float(np.polyfit(x,y,1)[0]),'rank_corr':float(spearmanr(x,y).statistic)}
    methods=['ROI_difference','Fourier_profile']
    groups=sorted(set(r['group'] for r in records if not r['group'].startswith('FRAP1 ')))
    cv={}
    for method in methods:
        cv[method]={}
        for model in ('constant','geometry_L_squared','free_power'):
            errors=[];blocks={}
            for group in groups:
                tr=[r for r in records if r['group'] in groups and r['group']!=group and r['method']==method]
                te=[r for r in records if r['group']==group and r['method']==method]
                x,y=np.log([r['L_um'] for r in tr]),np.log([r['tau_source'] for r in tr])
                xt,yt=np.log([r['L_um'] for r in te]),np.log([r['tau_source'] for r in te])
                pred,slope=fit(x,y,xt,model);err=pred-yt;errors.extend(err.tolist())
                blocks[group]={'n':len(err),'log_mae':float(np.mean(abs(err))),'log_rmse':float(np.sqrt(np.mean(err**2))),'train_slope':slope}
            E=np.asarray(errors)
            cv[method][model]={'n':len(E),'log_mae':float(np.mean(abs(E))),'log_rmse':float(np.sqrt(np.mean(E**2))),'condition_balanced_log_mae':float(np.mean([x['log_mae'] for x in blocks.values()])), 'blocks':blocks}
    dump(a.out,{'source':'10.5683/SP3/D7SBYN','table_receipt_sha256':hashlib.sha256((a.source/'tables_receipt.json').read_bytes()).hexdigest(),
      'n_positive_rows_across_two_methods':len(records),'group_aggregates':group_stats,'leave_one_condition_out_descriptive':cv,
      'pilot_group_excluded_cv':True,'pairwise_same_cell_claim_refused_no_ids':True,
      'qualifications':{'transport_ground_truth_independent':False,'culture_ids_certified':False,'reference4_eligible':False,'confirmatory_test':False}})
if __name__=='__main__':main()
