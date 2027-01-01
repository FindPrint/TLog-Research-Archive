"""S115-B: descriptive reanalysis of author-provided snap-through data.
No network or source redistribution. Supply downloaded original archive as input.
"""
import argparse, io, zipfile, hashlib, json, re, collections
from pathlib import Path
import numpy as np
from scipy.stats import spearmanr

SHA='72fc416372649453ead23eb3993d975162ece895e7c8730a22af2361df377803'
STEMS=['PET1','PET2','PET3','steel1','steel2']
DIRS={
 'PET1':'ORA_Data/FigS5_AllTrajectories/PET1Trajectories/',
 'PET2':'ORA_Data/Fig3_TrajectoriesData/',
 'PET3':'ORA_Data/FigS5_AllTrajectories/PET3Trajectories/',
 'steel1':'ORA_Data/FigS5_AllTrajectories/steel1Trajectories/',
 'steel2':'ORA_Data/FigS5_AllTrajectories/steel2Trajectories/'}
FIELDS={
 'C2':['Higuchi','Katz','Petrosian','Sevcik','BoxCounting','DFA_Dim','PermutationEntropy'],
 'C3':['CorrelationD2','InformationD1','TwoNN','VisibilityGraph','FisherInfo'],
 'C5':['LevinaBickel','PCAIntrinsic95','LocalPCA','GraphDimension','MFA_Dim','LZ76_Witness'],
 'C6':['SpectralBeta','SpectralR2','SpectralDimension','SpectralDimensionBruteInfo','SpectralRegime','Hurst','HurstRS_Raw','SampleEn','MaxLyapunov','MultifractalDeltaAlpha','SingularityFmax']}
RES_M={'PET1':0.0003153,'PET2':0.0003171,'PET3':0.0003364,'steel1':0.0003159,'steel2':0.0002277}

def fit_predict(x,y,xt,name):
    if name=='constant': return np.repeat(y.mean(),len(xt)),0.
    if name=='free_power':
        slope, intercept=np.polyfit(x,y,1)
        return intercept+slope*xt,float(slope)
    slope={'fold_power_-0.25':-.25,'alternative_-0.5':-.5}[name]
    return (y-slope*x).mean()+slope*xt,slope

def main():
    p=argparse.ArgumentParser()
    p.add_argument('source',type=Path)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--private',type=Path)
    a=p.parse_args()
    assert hashlib.sha256(a.source.read_bytes()).hexdigest()==SHA
    z=zipfile.ZipFile(a.source); assert z.testzip() is None
    detail=[]
    summary={}
    for specimen,d in DIRS.items():
        rows=[]
        for f in sorted(z.namelist()):
            if f.startswith(d) and re.fullmatch(r'Results\d+[abc]\.csv',f.rsplit('/',1)[-1]):
                ar=np.loadtxt(io.BytesIO(z.read(f)),delimiter=',')
                assert ar.ndim==2 and ar.shape[1]==2 and np.isfinite(ar).all()
                ds=np.diff(ar[:,0]); monotone=bool((ds>0).all())
                row={'strip':specimen,'file':f,'n_rows':len(ar),'clock_strict':monotone,
                  'dt_unique':sorted(set(ds.tolist())),'span_s':float((ar[-1,0]-ar[0,0])/1000),
                  'resolution_m':RES_M[specimen], 'regular_frames_all':bool(monotone and np.all(ds==ds[0])),
                  'contiguous_frames':bool(monotone and np.all(ds==1))}
                rows.append(row)
        assert rows
        detail.extend(rows)
        n=[r['n_rows'] for r in rows]; spans=[r['span_s'] for r in rows]
        summary[specimen]={'runs':len(rows),'min_n':min(n),'max_n':max(n),
          'clock_strict_count':sum(r['clock_strict'] for r in rows),
          'regular_frames_all_count':sum(r['regular_frames_all'] for r in rows),
          'contiguous_frames_count':sum(r['contiguous_frames'] for r in rows),
          'resolution_m':RES_M[specimen],'span_s_min':min(spans),'span_s_max':max(spans),
          'raw_rows_at_least_32_64_128':[sum(i>=m for i in n) for m in [32,64,128]]}
    table=[]
    for specimen in STEMS:
        path=f'ORA_Data/Fig4_SnappingTimesData/{specimen}tndsnaps.txt'
        ar=np.loadtxt(io.BytesIO(z.read(path)))
        assert ar.ndim==2 and ar.shape[0]==2
        for i,(x,y) in enumerate(ar.T):
            if np.isfinite(x) and np.isfinite(y) and x>0 and y>0:
                table.append({'strip':specimen,'setting':i+1,'delta_mu':float(x),'delay_dimensionless':float(y),'status':'DESCRIPTIVE_ONLY'})
            else:table.append({'strip':specimen,'setting':i+1,'status':'REFUSED_NONPOSITIVE_NONFINITE'})
    valid=[r for r in table if r['status']=='DESCRIPTIVE_ONLY']
    results={}; observations={}
    for st in STEMS:
        rr=[r for r in valid if r['strip']==st]
        x=np.log([r['delta_mu'] for r in rr]); y=np.log([r['delay_dimensionless'] for r in rr])
        observations[st]={'n_settings':len(rr),'slope_descriptive':float(np.polyfit(x,y,1)[0]),
          'spearman_descriptive':float(spearmanr(x,y).statistic)}
    for model in ['constant','fold_power_-0.25','free_power','alternative_-0.5']:
        errors=[]; blocks={}
        for test in STEMS:
            tr=[r for r in valid if r['strip']!=test]; te=[r for r in valid if r['strip']==test]
            xx=np.log([r['delta_mu'] for r in tr]); yy=np.log([r['delay_dimensionless'] for r in tr])
            xt=np.log([r['delta_mu'] for r in te]); yt=np.log([r['delay_dimensionless'] for r in te])
            pred,slope=fit_predict(xx,yy,xt,model)
            err=pred-yt; errors.extend(err.tolist())
            blocks[test]={'n':len(err),'log_mae':float(np.mean(abs(err))),'log_rmse':float(np.sqrt(np.mean(err**2))),'train_slope':slope}
        e=np.asarray(errors)
        results[model]={'n':len(e),'log_mae':float(np.mean(abs(e))),'log_rmse':float(np.sqrt(np.mean(e**2))),'blocks':blocks}
    report={'source_sha256':SHA,'n_strips':len(STEMS),'n_materials':2,'n_runs':len(detail),'n_fig4_aggregated_settings':len(table),'n_positive_settings':len(valid),
      'trajectory_structure':summary,'no_go':True,
      'C1':'NO_INDEPENDENT_CONFINEMENT_RESPONSE','C4':'NO_INDEPENDENT_RELAXATION_MEASURE','C7':'NO_QUALIFIED_STATIONARY_OR_EXCHANGEABLE_NULL','C8':'INSUFFICIENT_SPECIMENS_INDEPENDENT_TARGET_CLOCK_AND_SCALE_SUPPORT',
      'typed_fields':{k:{n:'NOT_EVALUATED_FAILED_SUPPORT' for n in names} for k,names in FIELDS.items()},
      'reference4':'REFUSED_INCOMPATIBLE_ESTIMAND','descriptive_fig4':observations,'descriptive_leave_one_strip_out':results}
    a.out.write_text(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+'\n')
    if a.private:
        a.private.write_text(json.dumps({'trajectory_qualification':detail},indent=2,sort_keys=True,allow_nan=False)+'\n')
if __name__=='__main__':main()
