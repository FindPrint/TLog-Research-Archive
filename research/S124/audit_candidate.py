"""Independent CLI regression and frame-contract test, using only synthetic inputs."""
import json,math,subprocess,tempfile,sys,copy,hashlib,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
PARENT=ROOT/'s120/A/TLog_V3_6_1_Universel_Candidate.py'
CAND=Path(os.environ.get("S124_CANDIDATE",str(ROOT/"s124/E/public/TLog_V3_6_2_Universel_Candidate.py"))).resolve()
OLD='3.6.1-candidate-s120-conditional-inverse-certificates'
NEW='3.6.2-candidate-s124-reference-frame'
ENV=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',PYTHONHASHSEED='0',PYTHONDONTWRITEBYTECODE='1')

MODULES={}
def call(path,req,*,good=True):
    if "--inproc" in sys.argv:
        import importlib.util
        if path not in MODULES:
            name="_audit_"+str(len(MODULES))
            spec=importlib.util.spec_from_file_location(name,path)
            mod=importlib.util.module_from_spec(spec)
            sys.modules[name]=mod
            spec.loader.exec_module(mod); MODULES[path]=mod
        try:
            result=MODULES[path].h8_analyze(copy.deepcopy(req))
        except (TypeError,ValueError,KeyError,OverflowError):
            if not good:return
            raise
        assert good
        return result
    with tempfile.TemporaryDirectory() as d:
        file=Path(d)/'input.json'
        file.write_text(json.dumps(req,allow_nan=False))
        p=subprocess.run([sys.executable,'-O',str(path),'--h8','--input',str(file)],capture_output=True,text=True,env=ENV,timeout=120)
        if not good:
            assert p.returncode!=0,p.stdout
            assert not p.stdout.strip(),p.stdout
            return
        assert p.returncode==0,p.stderr
        return json.loads(p.stdout)

def clean(x):
    if isinstance(x,dict):return {k:clean(v) for k,v in x.items() if k!='candidate'}
    if isinstance(x,list):return [clean(v) for v in x]
    return x

def frame(role,src,backend,*,acq='a'):
    return dict(role=role,frame_id='F',source=src,acquisition_id=acq,value_unit='m',axis_kind='time',axis_unit='s',axis_provenance='clock',orientation='oriented',orientation_provenance='basis',physical_dimension=dict(value=9,provenance='declaration only'),observed_geometry=dict(coordinates=4,rank=3,rank_tolerance=.01,rank_basis='scaled',provenance='external matrix'),coordinate_metric='raw_euclidean',expected_neighbor_metric='raw_euclidean' if backend=='native' else 'column_standardized_euclidean',measurement_bound=dict(absolute_radius=.03,unit='m',provenance='certificate'),marker=dict(frame_id='F',source='marker',acquisition_id='b',value_unit='m',axis_kind='time',axis_unit='s',axis_provenance='clock',orientation='oriented',orientation_provenance='basis',independence_declared=True,measurement_bound=dict(absolute_radius=.01,unit='m',provenance='fixture'),provenance='tested metadata'))

def obs(frames,at=64):
    return dict(schema='tlog-h8-observability-v1',reference_frame=dict(schema='tlog-h8-reference-frame-v1',available_at_exclusive=at,frames=frames))

def mono(backend):
    return dict(schema='tlog-h8-v1',values=[math.sin(i*.43)+.23*math.cos(i*1.113) for i in range(72)],axis=list(range(72)),cutoff=64,axis_kind='time',axis_unit='s',value_unit='m',source='target source',order='ordered',clock_provenance='clock',expected_step=1,backend=backend,windows=[dict(name='macro',start=0,stop=64)])

def joint(backend):
    base=mono(backend)
    names=['axis','target','control','flow']
    return dict(schema='tlog-h8-multiflux-v1',axis=base['axis'],axis_kind='time',axis_unit='s',axis_provenance='clock',order='ordered',expected_step=1,cutoff=64,backend=backend,windows=base['windows'],roles=dict(axis='axis',target='target',controls=['control'],fluxes=['flow']),group='group',members=[dict(name=n,values=[v+math.cos(j*.07*(i+1)) for j,v in enumerate(base['values'])],axis=base['axis'],axis_unit='s',axis_provenance='clock',value_unit='m',source=n+' source',acquisition_id=n+' acq',available_at_exclusive=list(range(1,73)),group='group') for i,n in enumerate(names)])

def stripped(r):
    r=copy.deepcopy(r);r.pop('observability',None);return clean(r)

def main():
    tests=[]
    def ck(label,x):
        assert x,label;tests.append(label)
    for backend in ('native','f3'):
        req=mono(backend);a=call(PARENT,req);b=call(CAND,req)
        ck(backend+' plain parity',clean(a)==clean(b))
        f=frame('signal',req['source'],backend)
        q={**req,'observability':obs([f])}
        r=call(CAND,q);o=r['observability']['reference_frame'];p=o['frames'][0]
        ck(backend+' new component preserves all prior fields',stripped(r)==clean(a))
        ck(backend+' declared dims retained',p['declared_metadata']['physical_dimension']['value']==9 and p['declared_metadata']['observed_geometry']['rank']==3)
        ck(backend+' not inferred',not p['external_rank_verified'] and not p['intrinsic_motion_identified'] and o['physical_qualification']=='NOT_ESTABLISHED')
        ck(backend+' metric match conditional',p['neighbor_metric']['status']=='BACKEND_PATH_MATCHES_DECLARATION_ONLY' and p['neighbor_metric']['basis']=='H8_SCALAR_TAKENS_EMBEDDING_NOT_EXTERNAL_PHYSICAL_COORDINATES')
        ck(backend+' no transform or verified causal claim',not o['coordinate_transform_performed'] and not o['independence_verified'] and o['causal_inference']=='NOT_ESTABLISHED')
        q2=copy.deepcopy(q);q2['values'][64:]=['poison']*8;q2['axis'][64:]=[None]*8
        ck(backend+' suffix poison parity',call(CAND,q2)==r)
        future={**req,'observability':obs('future contents deliberately invalid',65)}
        rr=call(CAND,future);rf=rr['observability']['reference_frame']
        ck(backend+' future unavailable',rf['status']=='FUTURE_DECLARATION_UNAVAILABLE' and rf['frames']==[] and 'deliberately invalid' not in json.dumps(rr))
        ck(backend+' future leaves present data',stripped(rr)==clean(a))
        for k,v,label in [('source','other','source'),('value_unit','mm','unit'),('orientation','unknown','orientation'),('expected_neighbor_metric','raw_euclidean' if backend=='f3' else 'column_standardized_euclidean','metric')]:
            z=copy.deepcopy(q);z['observability']['reference_frame']['frames'][0][k]=v;zz=call(CAND,z)
            pp=zz['observability']['reference_frame']['frames'][0]
            ck(backend+' conflict '+label,bool(pp['reasons']) and not pp['intrinsic_motion_identified'] and stripped(zz)==clean(a))
        for k,v in [('physical_dimension',{'value':True,'provenance':'fake'}),('observed_geometry',{'coordinates':2,'rank':3,'rank_tolerance':0,'rank_basis':'b','provenance':'p'}),('role','unrelated'),('orientation','bogus')]:
            z=copy.deepcopy(q);z['observability']['reference_frame']['frames'][0][k]=v;call(CAND,z,good=False);tests.append(backend+' invalid '+k)
        s=copy.deepcopy(q);s['observability']['reference_frame']['frames'][0]['marker']['acquisition_id']='a';ss=call(CAND,s)['observability']['reference_frame']['frames'][0]['marker']
        ck(backend+' same declared acquisition refused',ss['same_declared_acquisition'] and ss['status']!='CONDITIONAL_MARKER_DECLARATION_ONLY')
        j=joint(backend);ja=call(PARENT,j);jb=call(CAND,j);ck(backend+' multiflux legacy parity',clean(ja)==clean(jb))
        jf=frame('target','target source',backend,acq='target acq')
        jq={**j,'observability':obs([jf])};jr=call(CAND,jq);jz=jr['observability']['reference_frame']['frames'][0]
        ck(backend+' multiflux direct parity',stripped(jr)==clean(ja))
        ck(backend+' multiflux independent declaration only',jz['marker']['status']=='CONDITIONAL_MARKER_DECLARATION_ONLY' and not jz['marker']['independence_verified'])
        jf2=copy.deepcopy(jq);jf2['members'][1]['available_at_exclusive'][63]=65;jr2=call(CAND,jf2);jz2=jr2['observability']['reference_frame']['frames'][0]
        ck(backend+' multiflux unavailable role',jr2['status']=='REFUSED_JOINT_SUPPORT' and not jz2['embedding_diagnostics'] and jz2['neighbor_metric']['status']=='UNAVAILABLE_H8_ROLE_REPORT')
    return dict(parent_sha256=hashlib.sha256(PARENT.read_bytes()).hexdigest(),candidate_sha256=hashlib.sha256(CAND.read_bytes()).hexdigest(),checks=len(tests),tests=tests,scope="independent synthetic regression (in-process)" if "--inproc" in sys.argv else "independent CLI synthetic regression only")
if __name__=='__main__':print(json.dumps(main(),indent=2,sort_keys=True))
