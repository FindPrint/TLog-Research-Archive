#!/usr/bin/env python3
"""Audit source data structures; no physical predictor or estimate fitted. Requires scipy for MAT metadata."""
import argparse,ast,hashlib,io,json,re,urllib.request,zipfile
from pathlib import Path
from collections import Counter
import numpy as np
from scipy.io import loadmat
ROOT=Path(__file__).resolve().parent
FILES=[
('anderson_zenodo_api_all_data.zip','https://zenodo.org/api/records/14278774/files/all_data.zip/content',12098156,'c8b95177d175a0cfc9a5986c1a640357','7ee290cd67c0be625ad49a7cbde902512fda33dd15aac7e2c3220fcbf82a5a04'),
('boson_zenodo_final_dataset_Dimensional_crossover.txt','https://zenodo.org/api/records/10557145/files/dataset_Dimensional_crossover.txt/content',15388,'81c98fb6e22469ff56caa6fef50014da','1273d3875aa1b592a60914cbe28242354bc0df8cb9d857d07330406fa287de6c'),
('boson_zenodo_preprint_exp-data.txt','https://zenodo.org/api/records/8167239/files/exp-data.txt/content',8074,'4bc735a8497e3f6f1ce5e50d8ae6d3eb','de2a8a8ab27e70276c33c58c8f85dd57618f162d226f0c9729366aca312be562')]
def run(source,out,download):
    source.mkdir(parents=True,exist_ok=True); records=[]
    for fn,url,n,md5,sha in FILES:
        p=source/fn
        if not p.exists():
            if not download:raise FileNotFoundError(f'{p}; provide --download to retrieve the public source')
            req=urllib.request.Request(url,headers={'User-Agent':'TLog reproducibility source qualification'})
            with urllib.request.urlopen(req,timeout=60) as r:data=r.read(n+1)
            if len(data)!=n or hashlib.sha256(data).hexdigest()!=sha:raise ValueError('Unexpected payload')
            p.write_bytes(data)
        data=p.read_bytes();assert len(data)==n and hashlib.md5(data).hexdigest()==md5 and hashlib.sha256(data).hexdigest()==sha
        records.append(dict(file=fn,url=url,size=n,provider_md5=md5,sha256=sha,license='CC-BY-4.0'))
    with zipfile.ZipFile(source/FILES[0][0]) as z:
        assert z.testzip() is None
        x=loadmat(io.BytesIO(z.read('all_data_set.mat')),simplify_cells=True)['data']
        with zipfile.ZipFile(io.BytesIO(z.read('Figure_data.zip'))) as zz:
            assert zz.testzip() is None
            members=sorted(zz.namelist())
    t=np.asarray(x['kickN'],dtype=int)
    assert len(t)==37 and np.all(np.diff(t)>0)
    recs=x['res'];controls=[];lengths=[];keys=set()
    for z,k,e in zip(recs,x['K'],x['Eps'],strict=True):
        assert z['K']==k and z['Eps']==e and np.array_equal(z['t'],t)
        assert z['pIndexN'].shape==z['psi2N'].shape and z['pIndexN'].shape[1]==len(t)
        controls.append([float(k),float(e)]);lengths.append(int(z['pIndexN'].shape[0]));keys.update(z)
    post=t[t>30]; ratios=[(int(v),int(post[0])) for v in post[1:]]
    # This certificate uses only the declared design geometry and time; not psi² values.
    signs={str(R):(1 if R<4 else 0 if R==4 else -1) for R in range(2,7)}
    for r in range(2,7):assert all(np.sign((4-r)*np.log(num/den))==signs[str(r)] for num,den in ratios)
    arr=[]
    for fn,*_ in FILES[1:]:
        text=(source/fn).read_text();a={};counts=Counter();sections=[]
        for line in text.splitlines():
            if line.startswith('#'):sections.append(line)
            m=re.fullmatch(r'\s*([A-Za-z_]\w*)\s*=\s*(\[.*\])\s*',line)
            if m:
                key,v=m.group(1),ast.literal_eval(m.group(2));assert isinstance(v,list) and all(isinstance(n,(float,int)) for n in v)
                counts[key]+=1
                a[(key,counts[key])]=v
        arr.append(a)
    overlap=sorted(set(arr[0])&set(arr[1]));identical=[f'{a}#{b}' for a,b in overlap if arr[0][(a,b)]==arr[1][(a,b)]]
    result={'scope':'SOURCE_QUALIFICATION_ONLY_NO_FIT_NO_PREDICTION_SCORE','source_files':records,
      'anderson':{'paper':'https://doi.org/10.1038/s41467-025-57396-3','dataset':'https://doi.org/10.5281/zenodo.14278774','synthetic_hamiltonian_D':4,'direct_spatial_axis_count':1,'synthetic_dimensions':3,'outer_zip_members':['all_data_set.mat','Figure_data.zip'],'nested_figure_members':members,'mat_fields':sorted(x),'mat_record_fields':sorted(keys),'source_records':len(recs),'unique_declared_control_pairs':len(set(map(tuple,controls))),'controls_K_epsilon':controls,'times_kicks':t.tolist(),'profile_rows_range': [min(lengths),max(lengths)],'profiles_total':len(recs)*len(t),'posttransient_profiles':len(recs)*len(post),'posttransient_times':post.tolist(),'anchor_time_kicks':int(post[0]),'ratios_to_anchor':ratios,'actual_design_contrasts':len(recs)*len(ratios),'unique_control_design_contrasts':len(set(map(tuple,controls)))*len(ratios),'T4_zero_design_contrasts':len(recs)*len(ratios),'sign_by_fixed_R_for_all_K_at_same_b':signs,'gates':{'Q1':'PASS_BYTES_AND_LICENSE','Q2':'FAIL_REPETITION_IDS_AND_INDEPENDENT_ACQUISITIONS_NOT_RESOLVED_IN_MAT','Q3':'PASS_DESIGN_ONLY','Q4':'FAIL_NO_MATCHED_CALIBRATION_CHANNEL_OR_POINTWISE_UNCERTAINTY_ARRAYS_IN_MAT','Q5':'FAIL_FIXED_SYNTHETIC_D4'},'decision':'NO_GO_EMPIRICAL_REFERENCE_SELECTION; STRUCTURAL_T4_ALIAS_ONLY'},
      'boson':{'paper':'https://doi.org/10.1038/s41567-024-02459-3','dataset_final':'https://doi.org/10.5281/zenodo.10557145','dataset_preprint':'https://doi.org/10.5281/zenodo.8167239','array_counts':[len(a) for a in arr],'array_lengths':[{f'{a}#{b}':len(v) for (a,b),v in sorted(k.items())} for k in arr],'shared_named_array_occurrences':len(overlap),'identical_shared_occurrences':len(identical),'identical_arrays':identical,'gates':{'Q1':'PASS_BYTES_AND_LICENSE','Q2':'FAIL_NO_INDEPENDENT_ACQUISITION_IDS_IN_PROCESSED_TEXT','Q3':'PARTIAL_MULTIPLE_SPATIAL_SCALES_AND_LATTICE_DEPTHS_NOT_TIME_SERIES','Q4':'FAIL_CORRELATION_FROM_MOMENTUM_TRANSFORM_NOT_INDEPENDENT_AND_NO_MATCHED_CALIBRATION_CHANNEL','Q5':'FAIL_D1_TO_D2_ONLY'},'decision':'NO_GO_EMPIRICAL_REFERENCE_SELECTION; SOURCE_QUALIFIED_FOR_FUTURE_EXPLORATORY_SPATIAL_CORRELATION_WORK_ONLY'},
      'physical_training_or_held_prediction_scores':0}
    out.mkdir(parents=True,exist_ok=True);(out/'source_structure.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
    print(json.dumps({'anderson_records':len(recs),'unique_controls':len(set(map(tuple,controls))),'total_profiles':len(recs)*len(t),'posttransient_profiles':len(recs)*len(post),'T4_zero_contrasts':len(recs)*len(ratios),'boson_arrays':[len(a) for a in arr],'identical_shared':len(identical),'shared':len(overlap)},indent=2))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=ROOT/'sources');p.add_argument('--out',type=Path,default=ROOT/'results');p.add_argument('--download',action='store_true');a=p.parse_args();run(a.source,a.out,a.download)
