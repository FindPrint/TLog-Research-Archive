"""Post-result audit of sparse graph feature loss, not model retraining."""
import argparse,json
from pathlib import Path
import numpy as np

def main():
    p=argparse.ArgumentParser();p.add_argument('--derived',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    rows=json.load(open(a.derived))['rows'];tr=[r for r in rows if r['group']<10];he=[r for r in rows if r['group']>=10]
    out={'scope':'post-result diagnostic, not new validation or model selection','DEV_rows':len(tr),'HELD_rows':len(he),'features':{}}
    for key in ('GRAPH_degree_min','GRAPH_degree_max','GRAPH_edges','GRAPH_spectral_gap','GRAPH_line_metric_edge_total'):
        v=np.array([r['independent'][key] for r in tr]);vv,nn=np.unique(v,return_counts=True)
        iqr=float(np.quantile(v,.75)-np.quantile(v,.25));out['features'][key]={'IQR':iqr,'values':vv.tolist(),'counts':nn.tolist(),'would_be_removed_by_frozen_IQR_guard':bool(iqr<=32*np.spacing(np.max(abs(v))))}
    pred=np.asarray([r['independent']['GRAPH_degree_min']==4 for r in he]);y=np.asarray([bool(r['target']['C3']) for r in he])
    out['degree_rule_declared_graph_truth']={'correct':int((pred==y).sum()),'n':len(y),'Brier':float(np.mean((pred.astype(float)-y)**2))}
    Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
