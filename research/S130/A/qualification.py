"""Secondary entry-point guard; distinct from frozen primary analysis.
Rejects unknown/missing support rather than treating absence as zero. This is not core integration.
"""
import copy,json,math,sys
from pathlib import Path
from analyze import measurement
def scalar(x):
    return type(x) in (int,float) and math.isfinite(x)
def measure_ok(x):
    if not isinstance(x,dict) or not scalar(x.get('delta')) or x['delta']<0:return False
    a,b=x.get('x'),x.get('y')
    return isinstance(a,list) and isinstance(b,list) and len(a)==len(b) and len(a)>=2 and all(scalar(y) for y in a+b) and len(set(a))>=2
def guard(g,q):
    d=g.get('declared')
    if not isinstance(d,dict) or not scalar(d.get('kmin')):return {'status':'UNKNOWN_SUPPORT','prediction':None}
    if not 0<=d['kmin']<1:return {'status':'INVALID_SUPPORT','prediction':None}
    if d['kmin']>0:return {'status':'FINITE_CUTOFF_REFUSE','prediction':None}
    c=d.get('c_range')
    if not isinstance(c,list) or len(c)!=2 or not all(scalar(x) for x in c) or not 0<c[0]<=c[1]:return {'status':'UNKNOWN_TRANSPORT_BOUND','prediction':None}
    if type(d.get('beta_zero')) is not bool:return {'status':'UNKNOWN_FORCING','prediction':None}
    if d['beta_zero'] and g.get('W') is not None:return {'status':'CONFLICT_FORCING_DECLARATION','prediction':None}
    if not measure_ok(g.get('G')) or not measure_ok(g.get('K')):return {'status':'MISSING_GEOMETRY_OR_DISPERSION','prediction':None}
    if not d['beta_zero'] and not measure_ok(g.get('W')):return {'status':'FORCING_MEASUREMENT_REQUIRED','prediction':None}
    if not measure_ok(g.get('Q',{}).get(q)):return {'status':'MISSING_INDEPENDENT_RESPONSE','prediction':None}
    r=measurement(g,q)
    if r['response_slope'] is None:return {'status':'RESPONSE_INCOHERENT','prediction':None}
    a,b=r['prediction'],r['response_slope']
    if a is None:return r
    if max(a[0],b[0])>min(a[1],b[1]):return {'status':'INDEPENDENT_RESPONSE_CONFLICT','prediction':None}
    return r
def main():
    rows=json.loads(Path(sys.argv[1]).read_text())['groups']
    r=next(g for g in rows if g['split']=='HELD')
    tests=[]
    def case(name,edit,expect):
        x=copy.deepcopy(r);edit(x);a=guard(x,'1');assert a['status']==expect,(name,a)
        tests.append({'name':name,'status':a['status']})
    case('nominal',lambda x:None,'PASS_DECLARED_SUPPORT')
    case('unknown_support',lambda x:x['declared'].update(kmin=None),'UNKNOWN_SUPPORT')
    case('invalid_support',lambda x:x['declared'].update(kmin=-1),'INVALID_SUPPORT')
    case('known_finite_cutoff',lambda x:x['declared'].update(kmin=.1),'FINITE_CUTOFF_REFUSE')
    case('unknown_dispersion_bound',lambda x:x['declared'].update(c_range=None),'UNKNOWN_TRANSPORT_BOUND')
    case('unknown_excitation',lambda x:x['declared'].update(beta_zero=None),'UNKNOWN_FORCING')
    case('missing_W',lambda x:x['declared'].update(beta_zero=False),'FORCING_MEASUREMENT_REQUIRED')
    case('conflict_W',lambda x:x.update(W=x['G']),'CONFLICT_FORCING_DECLARATION')
    case('missing_geometry',lambda x:x.update(G=None),'MISSING_GEOMETRY_OR_DISPERSION')
    case('missing_dispersion',lambda x:x.update(K=None),'MISSING_GEOMETRY_OR_DISPERSION')
    case('missing_Q',lambda x:x['Q'].pop('1'),'MISSING_INDEPENDENT_RESPONSE')
    case('unknown_noise',lambda x:x['G'].update(delta=None),'MISSING_GEOMETRY_OR_DISPERSION')
    case('infinite_noise',lambda x:x['G'].update(delta=float('inf')),'MISSING_GEOMETRY_OR_DISPERSION')
    case('constant_geometry_scale',lambda x:x['G'].update(x=[0.]*8),'MISSING_GEOMETRY_OR_DISPERSION')
    case('impossible_Q_repetitions',lambda x:x['Q']['1']['y'].__setitem__(1,100.),'RESPONSE_INCOHERENT')
    case('response_gain_conflict',lambda x:x['Q']['1'].update(y=[v+.5*(t-math.log(128)) for v,t in zip(x['Q']['1']['y'],x['Q']['1']['x'])]),'INDEPENDENT_RESPONSE_CONFLICT')
    # Exact observational alias under unknown calibration: same measured G/K/Q at finite scales can be
    # generated from another D and response-dependent gain; guard cannot recover the true model.
    # Do not build a hidden-gain predictor from the alias; this is a nonidentifiability witness.
    Path(sys.argv[2]).write_text(json.dumps({'scope':'secondary guard, after primary freeze; no primary decisions changed','tests':tests,'passed':len(tests)},indent=2,sort_keys=True)+'\n')
if __name__=='__main__':main()
