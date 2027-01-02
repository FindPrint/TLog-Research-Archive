"""S124-D, original study, not the authors' benchmark code."""
import argparse, hashlib, json, math
from pathlib import Path
import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation
ROOT=Path(__file__).resolve().parent
G=9.80665
METHODS=('dense_gyro','sparse_gyro','dense_acc','fusion','gated_fusion')
HORIZONS=(280,1120,4480)
def sha(b): return hashlib.sha256(b).hexdigest()
def dump(x,p): Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def check_metadata():
    pb=(ROOT/'protocol.json').read_bytes()
    assert sha(pb)==(ROOT/'protocol.sha256').read_text().split()[0]
    p=json.loads(pb)
    sb=(ROOT/'source_metadata.json').read_bytes()
    assert sha(sb)==p['source_sha256']
    return p,json.loads(sb)
def unit(v):
    n=np.linalg.norm(v,axis=-1,keepdims=True)
    if np.any(n<=0) or not np.all(np.isfinite(n)): raise ValueError('unresolved vector')
    return v/n
def angle(a,b):
    return np.degrees(np.arctan2(np.linalg.norm(np.cross(a,b),axis=-1),np.sum(a*b,axis=-1)))
def gravity(q):
    # Author's earth-frame error formula q_est * inv(q_opt) means q maps
    # sensor coordinates into earth coordinates in active scipy convention.
    return Rotation.from_quat(q[:,[1,2,3,0]]).inv().apply([0.,0.,1.])
def load(path,x):
    b=path.read_bytes()
    assert len(b)==x['size'] and hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==x['sha']
    d=loadmat(path)
    a,g,q,pos=(np.asarray(d[k],float) for k in ('imu_acc','imu_gyr','opt_quat','opt_pos'))
    n=len(a); move=np.asarray(d['movement']).ravel()
    assert a.shape==g.shape==pos.shape==(n,3) and q.shape==(n,4) and len(move)==n
    assert set(np.unique(move)).issubset({0,1})
    rate=float(d['sampling_rate'].item()); assert abs(rate-2000/7)<1e-8
    return a,g,q,move.astype(bool),rate,sha(b)
def method_predictions(g,a,v0,dt):
    # g and a [window, step, 3]; start orientation [window, 3].
    rows,h,_=g.shape
    flat=g.reshape(-1,3)
    m=Rotation.from_rotvec(-dt*flat).as_matrix().reshape(rows,h,3,3)
    sparse=Rotation.from_rotvec(-2*dt*g[:,::2,:].reshape(-1,3)).as_matrix().reshape(rows,h//2,3,3)
    vp=v0.copy(); sp=v0.copy(); f=v0.copy(); gated=v0.copy()
    am=np.linalg.norm(a,axis=-1); au=unit(a)
    alpha= -math.expm1(-2*dt/2)
    mask=np.abs(am[:,1::2]-G)<=.1*G
    def advance(m,v): return np.einsum('nij,nj->ni',m,v)
    for i in range(h):
        vp=advance(m[:,i],vp)
    for i in range(h//2):
        mi=sparse[:,i]; ai=au[:,2*i+1]
        sp=advance(mi,sp)
        f=unit((1-alpha)*advance(mi,f)+alpha*ai)
        tmp=advance(mi,gated)
        blend=alpha*mask[:,i,None]
        gated=unit((1-blend)*tmp+blend*ai)
    return dict(zip(METHODS,(unit(vp),unit(sp),au[:,-1],f,gated))),mask
def analyze(d,h):
    a,g,q,move,rate,_=d
    starts=np.arange(0,len(a)-h,h)
    good=[]; reasons={'insufficient_motion':0,'nonfinite':0,'invalid_quaternion':0,'zero_acc':0}
    for s in starts:
        if np.mean(move[s:s+h])<.8: reasons['insufficient_motion']+=1; continue
        if not all(np.all(np.isfinite(x[s:s+h+1])) for x in (a,g,q)): reasons['nonfinite']+=1; continue
        if np.max(np.abs(np.linalg.norm(q[s:s+h+1],axis=1)-1))>1e-4: reasons['invalid_quaternion']+=1; continue
        if np.any(np.linalg.norm(a[s:s+h],axis=1)<=0): reasons['zero_acc']+=1; continue
        good.append(int(s))
    if len(good)<2: return {'candidate_windows':len(starts),'used':len(good),'refusals':reasons,'qualified':False}
    ix=np.asarray(good)[:,None]+np.arange(h)
    v0=gravity(q[np.asarray(good)]); truth=gravity(q[np.asarray(good)+h])
    predictions,mask=method_predictions(g[ix],a[ix],v0,1/rate)
    errors={k:angle(v,truth) for k,v in predictions.items()}
    baseline_angle=angle(v0,truth)
    norms=np.linalg.norm(a[ix],axis=2)
    acc_error=angle(unit(a[ix].reshape(-1,3)),gravity(q[ix.reshape(-1)])).reshape(ix.shape)
    context={'acc_norm_deviation_mean':np.mean(np.abs(norms-G),axis=1).tolist(),'acc_direction_truth_mean_deg':np.mean(acc_error,axis=1).tolist(),'gravity_change_deg':baseline_angle.tolist(),'accepted_corrections':np.mean(mask,axis=1).tolist(),'gyro_rms_rad_s':np.sqrt(np.mean(np.sum(g[ix]**2,axis=2),axis=1)).tolist()}
    return {'candidate_windows':len(starts),'used':len(good),'refusals':reasons,'qualified':True,
            'starts':good,'costs':{k:int(h*1.5 if k=='sparse_gyro' else h*3) for k in METHODS}, 'errors_deg':{k:v.tolist() for k,v in errors.items()},'rmse_deg':{k:float(np.sqrt(np.mean(v*v))) for k,v in errors.items()},'context':context}
def summary(rows):
    out={}
    for split in ('DEV','HELD'):
        for h in HORIZONS:
            subset=[r for r in rows if r['split']==split and r['h']==h]
            valid=[r for r in subset if r['qualified']]
            if not valid: continue
            def summarize(xs):
                return {k:float(np.mean([r['rmse_deg'][k] for r in xs])) for k in METHODS}
            means=summarize(valid)
            wins=sum(r['rmse_deg']['gated_fusion']<r['rmse_deg']['dense_gyro'] for r in valid)
            out[f'{split}/{h}']={'qualified':len(valid),'total':len(subset),'windows':sum(r['used'] for r in valid),'macro_mean_rmse_deg':means,'median_rmse_deg':{k:float(np.median([r['rmse_deg'][k] for r in valid])) for k in METHODS},'fusion_wins':wins,'groups':{cond:summarize([r for r in valid if r['condition']==cond]) for cond in sorted(set(r['condition'] for r in valid))},'gate':len(valid)==len(subset)==19 and means['gated_fusion']<=.9*means['dense_gyro'] and wins>len(valid)/2 and means['gated_fusion']<=.9*means['dense_acc'] if split=='HELD' else None}
    return out
def run(data,split):
    p,source=check_metadata(); rows=[]; files=[]
    for x in source['files']:
        name=Path(x['path']).stem; num=int(name[:2]); label='DEV' if num%2 else 'HELD'
        if split!='ALL' and label!=split: continue
        d=load(Path(data)/Path(x['path']).name,x)
        groups=source['groups'][name]['groups']; condition=next(c for c in groups if c in ('rotation','translation','combined','tapping','vibration','stationary_magnet','attached_magnet','office_environment','mixed'))
        files.append({'name':name,'hash':d[-1],'n':len(d[0]),'split':label})
        for h in HORIZONS:
            result=analyze(d,h)
            rows.append({'name':name,'trial':num,'split':label,'condition':condition,'h':h,**result})
    return {'source_files':files,'summary':summary(rows),'rows':rows}
def selftest():
    h=280; g=np.zeros((3,h,3)); a=np.tile([0.,0.,G],(3,h,1)); v=np.tile([0.,0.,1.],(3,1))
    pred,mask=method_predictions(g,a,v,.0035)
    assert all(np.allclose(x,v) for x in pred.values())
    assert mask.all()
    # sign of sensor-frame rotating gravity, exact gyro spin
    g[:,:,0]=1.; v1=np.tile([0.,0.,1.],(3,1))
    pred,_=method_predictions(g,a,v1,.0035)
    expect=Rotation.from_rotvec([-h*.0035,0,0]).apply(v1)
    assert np.allclose(pred['dense_gyro'],expect,atol=1e-13)
    assert np.allclose(pred['sparse_gyro'],expect,atol=1e-13)
    q=np.array([[math.sqrt(.5),math.sqrt(.5),0,0]])
    assert np.allclose(gravity(q),[[0,1,0]],atol=1e-13)
    assert np.allclose(angle(v,-v),180)
    check_metadata()
    print('selftest PASS')
if __name__=='__main__':
    pa=argparse.ArgumentParser();pa.add_argument('--data');pa.add_argument('--split',choices=['DEV','HELD','ALL'],default='ALL');pa.add_argument('--output');pa.add_argument('--selftest',action='store_true')
    args=pa.parse_args()
    if args.selftest: selftest()
    else: dump(run(args.data,args.split),args.output)
