"""Independent rational spectral audit; synthetic fixtures only."""
from pathlib import Path
import argparse, copy, hashlib, json, math, re, runpy, subprocess, sys, tempfile
from fractions import Fraction as F
from itertools import product

HERE=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('--parent',type=Path,required=True)
p.add_argument('--output',type=Path,required=True)
p.add_argument('--candidate',type=Path,required=True)
a=p.parse_args()
candidate=a.candidate
old=runpy.run_path(str(a.parent)); new=runpy.run_path(str(candidate))
count=0
def ck(v):
    global count
    assert v
    count+=1
def read(i): return tuple(F(x) for x in i)
def write(v,e=F(0)): return [str(max(F(0),v-e)),str(v+e)]
run=lambda r:new['_h8_response_fluctuation'](r,cutoff=64)
fixture=new['_s130_response_fluctuation_fixture']()
n=0
for rates, lam, hfrac, q, err in product([(0,), (0,1,3),(2,5),(0,0,0,8),(1,2,4,6,8)], [F(1,32),F(1),F(4),F(100)], [F(1,128),F(1,4),F(9,10)], [F(1,7),F(1),F(25)], [F(0),F(1,500)]):
    h=lam*hfrac
    def rn(k,c): return sum(F(1)/(F(x)+c)**k for x in rates)/len(rates)
    r0,r1=rn(1,lam),rn(2,lam)
    vm,v0,vp=[q*rn(1,c) for c in (lam-h,lam,lam+h)]
    r=copy.deepcopy(fixture)
    r['model'].update({'lambda':str(lam),'h':str(h),'state_dimension':len(rates)})
    r['response'].update({'lambda':str(lam),'r0':write(r0,err*r0),'r1':write(r1,err*r1)})
    r['fluctuations'].update({'minus':write(vm,err*vm),'center':write(v0,err*v0),'plus':write(vp,err*vp),'lambda_minus':str(lam-h),'lambda_center':str(lam),'lambda_plus':str(lam+h)})
    r['noise']['q']=write(q,err*q)
    res=run(r)
    ck(res['status']=='NOT_EXCLUDED_BY_OUTER_BOUNDS')
    f=res['fluctuation_outer_bounds']
    lo,hi=read(f['R0']); ck(lo<=r0<=hi)
    lo,hi=read(f['R1_raw_secant_bracket']); ck(lo<=r1<=hi)
    lo,hi=read(f['R1_with_model_nonnegative_upper']); ck(lo<=r1<=hi)
    lo,hi=read(f['forward_secant']); ck(lo<=(v0-vp)/(q*h)<=hi)
    lo,hi=read(f['backward_secant']); ck(lo<=(vm-v0)/(q*h)<=hi)
    for name in ('R0','R1'):
        lo,hi=read(res['comparisons'][name]['difference_outer_bounds'])
        ck(lo<=0<=hi)
    ck(res['automatic_dimension_or_reference'] is False)
    ck(res['independence_verified'] is False)
    n+=1

# Refusals and malformed metadata, no future content parsing.
refusal=[]
for packet,key,val,expected in [
    ('model','law','nonsymmetric','MODEL_OUTSIDE_CONDITIONAL_IDENTITY'),
    ('model','normalized_full_state_trace_declared',False,'FULL_STATE_NORMALIZED_TRACE_NOT_DECLARED'),
    ('model','k_fixed_declared',False,'MODEL_OUTSIDE_CONDITIONAL_IDENTITY'),
    ('model','h','2','CONTROL_GRID_NOT_POSITIVE'),
    ('response','basis','derived_from_variance','RESPONSE_NOT_INDEPENDENT_FULL_INTEGRAL'),
    ('response','full_time_integral_declared',False,'RESPONSE_NOT_INDEPENDENT_FULL_INTEGRAL'),
    ('response','support','other','SUPPORT_MISMATCH'),
    ('response','lambda',1,'RESPONSE_CONTROL_MISMATCH'),
    ('response','r0_unit','ms','UNIT_MISMATCH'),
    ('response','r0',['1','1'],'DECLARED_RESPONSE_BOUNDS_INCOMPATIBLE_WITH_MODEL'),
    ('response','r1',['1/9','1/9'],'DECLARED_RESPONSE_BOUNDS_INCOMPATIBLE_WITH_MODEL'),
    ('fluctuations','clock','other','AVAILABILITY_CLOCK_MISMATCH'),
    ('fluctuations','stationary_declared',False,'FLUCTUATIONS_NOT_QUALIFIED_OR_INDEPENDENCE_NOT_DECLARED'),
    ('fluctuations','independent_from_response_declared',False,'FLUCTUATIONS_NOT_QUALIFIED_OR_INDEPENDENCE_NOT_DECLARED'),
    ('fluctuations','acquisition_id','pulse','ACQUISITION_IDS_NOT_DISTINCT'),
    ('fluctuations','lambda_minus',0,'FLUCTUATION_CONTROL_GRID_MISMATCH'),
    ('fluctuations','plus',[2,2],'DECLARED_FLUCTUATION_BOUNDS_INCOMPATIBLE_WITH_MODEL'),
    ('noise','law','unknown','NOISE_NOT_QUALIFIED_FIXED_ISOTROPIC'),
    ('noise','law','anisotropic_same_trace','NOISE_NOT_QUALIFIED_FIXED_ISOTROPIC'),
    ('noise','fixed_across_controls_declared',False,'NOISE_NOT_QUALIFIED_FIXED_ISOTROPIC'),
    ('noise','independently_calibrated_declared',False,'NOISE_NOT_QUALIFIED_FIXED_ISOTROPIC'),
    ('noise','q',[0,3],'NOISE_INTENSITY_LOWER_NOT_POSITIVE'),
]:
    x=copy.deepcopy(fixture); x[packet][key]=val; y=run(x)
    ck(y['status']=='REFUSED' and y['reasons']==[expected] and y['comparisons'] is None)
    refusal.append(expected)
for name in ('model','response','fluctuations','noise'):
    x=copy.deepcopy(fixture); x[name]={'available_at_exclusive':65,'malformed':'ignored'}
    ck(run(x)['reasons']==['EXTERNAL_AVAILABILITY_OUTSIDE_DECLARED_PAST'])
for name,key,val in [('model','state_dimension',True),('model','k_fixed_declared',1),
                     ('noise','q',[3,2]),('response','r1',[False,1]),
                     ('response','r1',[0,0]),('response','r0',['NaN','1']),
                     ('response','r0',[0.5,0.5]),('noise','available_at_exclusive',0),
                     ('fluctuations','minus',['x','y'])]:
    x=copy.deepcopy(fixture);x[name][key]=val
    try:run(x)
    except ValueError:ck(True)
    else:ck(False)
# Tiny spacing exact rational arithmetic does not collapse distinct controls.
x=copy.deepcopy(fixture)
lam=F(2);q=F(3)
# h=10^-100 is far below binary64 spacing, within the exact input grammar.
h=F(1,10**100)
x['model']['h']=str(h)
for label,control in [('minus',lam-h),('center',lam),('plus',lam+h)]:
    v=q/control
    x['fluctuations'][label]=[str(v),str(v)]
    x['fluctuations']['lambda_'+label]=str(control)
t=run(x);ck(t['status']=='NOT_EXCLUDED_BY_OUTER_BOUNDS')
lo,hi=read(t['fluctuation_outer_bounds']['R1_raw_secant_bracket'])
ck(lo<F(1,4)<hi and hi-lo<F(1,10**99))
# Hidden forcing/covariance alias: A=2 and A'=4, Q=2A versus Q'=2A'.
# The full stationary covariance of each scalar system equals 1, while
# independent impulse moments differ. Unknown forcing remains ineligible.
ck(F(4)/(2*2)==F(8)/(2*4)==1)
ck(F(1,2)!=F(1,4) and F(1,4)!=F(1,16))
# Misdeclared noise can produce exact compatibility for aliases if the
# fluctuation values are actually driven by varying q controls, chosen so
# V mimics the declared stationary law. This is an external claim limitation.
hidden_rates=(3,4,5); reported_v=(F(3),F(3,2),F(1))
hidden_q=tuple(v*k for v,k in zip(reported_v,hidden_rates))
ck(len(set(hidden_q))==3)
ck(tuple(q/k for q,k in zip(hidden_q,hidden_rates))==reported_v)
# Disjoint but individually physically admissible direct data.
x=copy.deepcopy(fixture);x['response'].update(r0=['1/4','1/4'],r1=['1/16','1/16'])
ck(run(x)['status']=='DISJOINT_CONDITIONAL')
# Same stationary covariance obtained by scale-dependent anisotropic or varying
# noise: model q declaration fails rather than inventing calibration.
x=copy.deepcopy(fixture);x['noise']['fixed_across_controls_declared']=False
ck(run(x)['direct_response'] is not None and run(x)['fluctuation_outer_bounds'] is None)

# Verify actual machine entrypoint, no changes in old report.
h8={'schema':'tlog-h8-v1','values':[math.sin(.31*i)+.2*math.cos(.91*i) for i in range(64)],'axis':list(range(64)),
    'axis_kind':'time','axis_unit':'s','value_unit':'V','order':'ordered','windows':[{'name':'macro','start':0,'stop':64}],
    'backend':'f3','source':'synthetic fixture','expected_step':1,'clock_provenance':'synthetic fixture','cutoff':64}
def cli(path,req):
    with tempfile.TemporaryDirectory() as d:
        f=Path(d)/'request.json';f.write_text(json.dumps(req))
        cp=subprocess.run([sys.executable,str(path),'--h8','--input',str(f)],capture_output=True,text=True,check=True)
        return json.loads(cp.stdout)
prior=cli(a.parent.resolve(),h8)
current=cli(candidate,h8)
ck(prior.pop("candidate") == old["VERSION"])
ck(current.pop("candidate") == new["VERSION"])
ck(prior==current)
req={**h8,'observability':{'schema':'tlog-h8-observability-v1','response_fluctuation':fixture}}
out=cli(candidate,req)
obs=out.pop('observability')
ck(out.pop("candidate")==new["VERSION"])
ck(out==current)
ck(obs['response_fluctuation']==run(fixture))
ck(obs['physical_qualification']=='NOT_ESTABLISHED')
# Multiflux applies the same explicit external contract at common cutoff.
axis=list(range(64));names=('a','y','c','z')
multi={'schema':'tlog-h8-multiflux-v1','axis':axis,'axis_kind':'time','axis_unit':'s','axis_provenance':'fixture-clock',
       'expected_step':1,'group':'fixture','order':'ordered','backend':'f3','cutoff':64,
       'roles':{'axis':'a','target':'y','controls':['c'],'fluxes':['z']},
       'windows':[{'name':'macro','start':0,'stop':64}],
       'members':[{'name':name,'values':[math.sin((.31+j*.09)*i)+.2*math.cos(.91*i) for i in axis],
                   'axis':axis.copy(),'axis_unit':'s','axis_provenance':'fixture-clock','source':'fixture','group':'fixture',
                   'value_unit':'V','available_at_exclusive':list(range(1,65))} for j,name in enumerate(names)]}
m1=cli(a.parent.resolve(),multi);m2=cli(candidate,multi)
def stable(z):
 if isinstance(z,dict): return {k:stable(v) for k,v in z.items() if k!='candidate'}
 if isinstance(z,list):return [stable(v) for v in z]
 return z
ck(stable(m1)==stable(m2))
m3=cli(candidate,{**multi,'observability':req['observability']})
ck(m3.pop('observability')['response_fluctuation']==run(fixture))
ck(m3==m2)
# Invalid packet and nonstandard JSON must fail closed (no partial stdout).
invalid=copy.deepcopy(req);invalid['observability']['response_fluctuation']['response']['r1']=[False,1]
with tempfile.TemporaryDirectory() as d:
    f=Path(d)/'bad.json'
    for raw in [json.dumps(invalid), '{"schema":"x","schema":"y"}', '{"schema":"x","value":NaN}']:
        f.write_text(raw)
        cp=subprocess.run([sys.executable,str(candidate),'--h8','--input',str(f)],capture_output=True,text=True)
        ck(cp.returncode!=0 and not cp.stdout.strip())
# Strictly unchanged scientific sections and theory bodies.
ck(old['V25_BATTERY_NAMES']==new['V25_BATTERY_NAMES'])
ck(old['V25_BATTERY_CLASSES']==new['V25_BATTERY_CLASSES'])
oldhash=old['_TLOG_SECTION_SHA256'];newhash=new['_TLOG_SECTION_SHA256']
ck(list(oldhash)==list(newhash))
for k in oldhash:
    if k not in ('01 THEORIE_ET_CONTRATS','03A H8_ANALYSE_PRINCIPALE','08 TESTS_LOGICIELS_ET_INTERFACE','10 INTERFACE_UNIFIEE','23 TABLE_UNIQUE_DES_INTERFACES','16 S57_QUALIFICATION_METROLOGIQUE'):
        ck(oldhash[k]==newhash[k])
out={'all_passed':True,'assertions':count,'spectral_fixture_count':n,'refusals':refusal,
     'parent_sha256':hashlib.sha256(a.parent.read_bytes()).hexdigest(),
     'candidate_sha256':hashlib.sha256(candidate.read_bytes()).hexdigest(),
     'unchanged_sections':sum(oldhash[k]==newhash[k] for k in oldhash),
     'comparison':'Exact rational independent arithmetic; synthetic only; same historical machine report without option.'}
a.output.write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
(HERE/'example_request.json').write_text(json.dumps(req,indent=2,sort_keys=True)+'\n')
