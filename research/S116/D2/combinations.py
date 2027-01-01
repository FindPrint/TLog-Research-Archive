#!/usr/bin/env python3
"""Frozen S116-D models on the complete family powerset; exploratory same HELD."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'):
    os.environ[k]='1'
import argparse,itertools,json,importlib.util,hashlib,sys
from pathlib import Path
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.ensemble import ExtraTreesRegressor

def load_module(p):
    spec=importlib.util.spec_from_file_location('s116d',p)
    m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
    return m

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def run(derived,original_code,original_result):
    frozen=json.loads(Path(derived).read_text());orig=json.loads(Path(original_result).read_text())
    rows=frozen['rows'];m=load_module(original_code)
    train=[i for i,r in enumerate(rows) if r['experiment'] in (231205,231207)]
    held=[i for i,r in enumerate(rows) if r['experiment']==231215]
    assert len(rows)==70 and len(train)==47 and len(held)==23
    assert [rows[i]['key'] for i in held]==frozen['held_keys']
    base=['condition','dt','target_time','area_ratio','last','first','median5','mean','sd','acf1','acf1_residual','linear_slope','difference_mean','monoexp_forecast']
    # JSON used sorted keys; restore exact original feature order for parity.
    for row in rows: row['base']={k:row['base'][k] for k in base}
    y=np.array([r['target'] for r in rows])
    table={};delta_positive=[]
    conditions=sorted({rows[i]['condition'] for i in held})
    held_conditions=np.asarray([rows[i]['condition'] for i in held])
    # Empty-set comparator, all 15 distinct nonempty combinations and all individual fields.
    subsets=[c for i in range(5) for c in itertools.combinations(m.FAMILIES,i)]
    assert len(subsets)==16
    for fam in subsets:
        name='+'.join(fam) if fam else 'BASE'
        cols=base+[n for c in fam for n in m.FAMILIES[c]]
        x,z,di=m.features(rows,train,held,cols)
        tab={'families':list(fam),'number_of_fields':len(cols)-len(base),'design':di}
        for label,mod in [('Ridge',Ridge(alpha=10)),('ExtraTrees',ExtraTreesRegressor(n_estimators=128,min_samples_leaf=3,max_features=1.0,random_state=116,n_jobs=1))]:
            mod.fit(x,y[train]);p=mod.predict(z);err=float(np.mean(abs(y[held]-p)))
            tab[label]={'MAE':err,'delta_MAE':float(orig['results']['BASE'][label]['MAE']-err)}
            tab[label]['by_held_condition']={}
            for condition in conditions:
                mask=held_conditions==condition
                conditional_err=float(np.mean(abs(y[held][mask]-p[mask])))
                ref=conditional_err if not fam else table['BASE'][label]['by_held_condition'][condition]['MAE']
                tab[label]['by_held_condition'][condition]={'n':int(mask.sum()),'MAE':conditional_err,'delta_MAE':float(ref-conditional_err)}
            if name=='BASE':check='BASE'
            elif len(fam)==1:check='BASE_PLUS_'+fam[0]
            elif len(fam)==4:check='BASE_PLUS_29'
            else:check=None
            if check: assert err==orig['results'][check][label]['MAE'], (check,label,err)
        if fam and all(tab[x]['delta_MAE']>0 for x in ('Ridge','ExtraTrees')):delta_positive.append(name)
        table[name]=tab
    # Also independently reproduce the 29 individual additions under exact frozen D.
    reread,_=m.score(rows,train,held)
    individual={}
    for n in m.NAMES:
        k='BASE_PLUS_'+n
        individual[n]={}
        for label in ('Ridge','ExtraTrees'):
            assert reread[k][label]['MAE']==orig['results'][k][label]['MAE']
            individual[n][label]=reread[k][label]
    return {'status':'EXPLORATORY_REUSED_HELD_NO_SELECTION','train_cells':len(train),'held_cells':len(held),
            'independent_held_occasions':1,'original_code_sha256':sha(original_code),
            'original_result_sha256':sha(original_result),'protocol_sha256':sha(Path(__file__).with_name('PROTOCOL.md')),
            'subsets_tested':15,'subset_model_evaluations':30,'base_model_evaluations':2,'families':m.FAMILIES,
            'subsets':table,'apparent_joint_gain_count':len(delta_positive),'apparent_joint_gain_subsets':delta_positive,
            'individual_reproduced':29,'individual_model_checks':58,'individual':individual,
            'availability_by_held_condition':{condition:{'n':int((held_conditions==condition).sum()),'available_per_estimator':{n:sum(rows[i]['features'][n] is not None for i in held if rows[i]['condition']==condition) for n in m.NAMES}} for condition in conditions}}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--derived',required=True);p.add_argument('--original-code',required=True);p.add_argument('--original-result',required=True);p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(run(a.derived,a.original_code,a.original_result),indent=2,sort_keys=True,allow_nan=False)+'\n')
