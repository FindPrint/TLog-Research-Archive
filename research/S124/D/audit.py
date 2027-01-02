"""Audit independent of study.py: raw hashes, arithmetic, budgets, context aggregates."""
import argparse, hashlib,json, math
from pathlib import Path
import numpy as np
from scipy.io import loadmat
P=Path(__file__).resolve().parent
M=('dense_gyro','sparse_gyro','dense_acc','fusion','gated_fusion')
def check(data,allfile,devfile,heldfile):
    s=json.loads((P/'source_metadata.json').read_text()); r=json.loads(Path(allfile).read_text()); dev=json.loads(Path(devfile).read_text()); held=json.loads(Path(heldfile).read_text())
    count=0
    def test(cond):
        nonlocal count
        assert cond
        count+=1
    test(sorted(r['rows'],key=lambda x:(x['trial'],x['h']))==sorted(dev['rows']+held['rows'],key=lambda x:(x['trial'],x['h'])))
    test(r['summary']=={**dev['summary'],**held['summary']})
    test(len({x['trial'] for x in dev['rows']}&{x['trial'] for x in held['rows']})==0)
    fmap={Path(x['path']).stem:x for x in s['files']}
    for item in r['source_files']:
        x=fmap[item['name']]; b=(Path(data)/Path(x['path']).name).read_bytes()
        test(len(b)==x['size']);test(hashlib.sha1(f'blob {len(b)}\0'.encode()+b).hexdigest()==x['sha']); test(hashlib.sha256(b).hexdigest()==item['hash'])
    context={}
    for x in r['rows']:
        h=x['h'];test(x['candidate_windows']==x['used']+sum(x['refusals'].values()));test(x['qualified']==(x['used']>=2))
        if not x['qualified']: continue
        test(x['costs']=={k:(h*3//2 if k=='sparse_gyro' else h*3) for k in M})
        test(all(b-a>=h for a,b in zip(x['starts'],x['starts'][1:])))
        for k in M:
            z=x['errors_deg'][k];test(len(z)==x['used'])
            test(all(0<=a<=180 for a in z))
            test(abs(math.sqrt(math.fsum(a*a for a in z)/len(z))-x['rmse_deg'][k])<1e-11)
        # Independent direct accelerometer endpoint + optical gravity via quaternion algebra.
        f=loadmat(Path(data)/Path(fmap[x['name']]['path']).name)
        for i,start in enumerate(x['starts']):
            end=start+h
            w,xx,y,z=(float(v) for v in f['opt_quat'][end]); norm2=w*w+xx*xx+y*y+z*z
            v=np.array([2*(xx*z-w*y),2*(y*z+w*xx),w*w-xx*xx-y*y+z*z])/norm2
            a=np.array(f['imu_acc'][end-1],float); a/=np.linalg.norm(a)
            deg=math.degrees(math.acos(min(1,max(-1,float(np.dot(v,a))))))
            test(abs(deg-x['errors_deg']['dense_acc'][i])<1e-8)
        test(all(len(v)==x['used'] for v in x['context'].values()))
        if x['split']=='HELD':
            c=context.setdefault(str(h),{'windows':0,'majority_gate_accept':0,'majority_gate_accept_and_mean_acc_angle_gt10':0,'sum_mean_acc_angle':0.,'sum_norm_deviation':0.,'sum_gate':0.,'sum_gyro_rms':0.,'sum_gravity_change':0.})
            for accept,err,nd,gyro,chg in zip(*(x['context'][k] for k in ('accepted_corrections','acc_direction_truth_mean_deg','acc_norm_deviation_mean','gyro_rms_rad_s','gravity_change_deg'))):
                c['windows']+=1;c['majority_gate_accept']+=accept>.5;c['majority_gate_accept_and_mean_acc_angle_gt10']+=accept>.5 and err>10
                c['sum_mean_acc_angle']+=err;c['sum_norm_deviation']+=nd;c['sum_gate']+=accept;c['sum_gyro_rms']+=gyro;c['sum_gravity_change']+=chg
    for k,v in r['summary'].items():
        split,h=k.split('/'); cells=[x for x in r['rows'] if x['split']==split and x['h']==int(h)]; good=[x for x in cells if x['qualified']]
        test(len(cells)==v['total']);test(len(good)==v['qualified']);test(sum(x['used'] for x in good)==v['windows'])
        for m in M:
            test(abs(math.fsum(x['rmse_deg'][m] for x in good)/len(good)-v['macro_mean_rmse_deg'][m])<1e-11)
        wins=sum(x['rmse_deg']['gated_fusion']<x['rmse_deg']['dense_gyro'] for x in good);test(wins==v['fusion_wins'])
        if split=='HELD':
            z=v['macro_mean_rmse_deg'];expected=len(good)==19 and z['gated_fusion']<=.9*z['dense_gyro'] and wins>len(good)/2 and z['gated_fusion']<=.9*z['dense_acc']
            test(expected==v['gate'])
    for c in context.values():
        for k in list(c):
            if k.startswith('sum_'): c[k.replace('sum_','mean_')]=c.pop(k)/c['windows']
    return {'assertions':count,'derived_context_exploratory':context,'file_count':len(r['source_files']),'rows':len(r['rows']),'split_exact_replay':True,'summary':r['summary'],'source_files':r['source_files'],'refused_cells':[{'trial':x['trial'],'h':x['h'],'reason':x['refusals'],'used':x['used'],'split':x['split']} for x in r['rows'] if not x['qualified']]}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    for key in ('data','all','dev','held','output'): p.add_argument('--'+key,required=True)
    a=p.parse_args();out=check(a.data,a.all,a.dev,a.held);Path(a.output).write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
