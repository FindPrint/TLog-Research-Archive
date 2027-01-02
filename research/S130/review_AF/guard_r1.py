"""S130-A secondary wrapper R1, explicit protocol admission only; no change of frozen source."""
import json,math,sys,copy
from pathlib import Path
import numpy as np
A=Path(__file__).resolve().parents[2]/'A/public'
sys.path.insert(0,str(A))
from qualification import guard as original_guard

def refuse(code):return {'status':code,'prediction':None}
def scalar(x):return type(x) in (int,float) and math.isfinite(x)
def packet(p,grid):
    if not isinstance(p,dict):return 'MISSING_PACKET'
    if not scalar(p.get('delta')) or p['delta']!=.025:return 'METROLOGY_BOUND_MISMATCH'
    u,v=p.get('x'),p.get('y')
    if not isinstance(u,list) or not isinstance(v,list) or len(u)!=8 or len(v)!=8 or not all(scalar(x) for x in u+v):return 'INVALID_PACKET'
    if u!=grid:return 'UNSUPPORTED_DECLARED_SCALE_GRID'
    return None
def guard_r1(g,q):
    if type(g) is not dict or type(q) is not str or q not in ('0','1','2'):return refuse('INVALID_REQUEST')
    d=g.get('declared')
    if type(d) is not dict:return refuse('UNKNOWN_SUPPORT')
    if not scalar(d.get('bounds_log')) or d['bounds_log']!=.025:return refuse('METROLOGY_DECLARATION_MISMATCH')
    # Original finite cutoff guard is retained; first ensure the support and transport metadata structurally valid.
    if not scalar(d.get('kmin')):return refuse('UNKNOWN_SUPPORT')
    if not 0<=d['kmin']<1:return refuse('INVALID_SUPPORT')
    if d['kmin']>0:return refuse('FINITE_CUTOFF_REFUSE')
    c=d.get('c_range')
    if not isinstance(c,list) or len(c)!=2 or not all(scalar(x) for x in c) or not .8<=c[0]<=c[1]<=1.2:return refuse('TRANSPORT_BOUND_OUTSIDE_PROTOCOL')
    if type(d.get('beta_zero')) is not bool:return refuse('UNKNOWN_FORCING')
    if d['beta_zero'] and g.get('W') is not None:return refuse('CONFLICT_FORCING_DECLARATION')
    kgrid=np.repeat(np.log([.125,.25,.5,1.]),2).tolist()
    tgrid=np.repeat(np.log([128.,256.,512.,1024.]),2).tolist()
    for a in ['G','K']+([] if d['beta_zero'] else ['W']):
        reason=packet(g.get(a),kgrid)
        if reason:return refuse(a+'_'+reason)
    Q=g.get('Q')
    if type(Q) is not dict:return refuse('INVALID_RESPONSE_CONTAINER')
    reason=packet(Q.get(q),tgrid)
    if reason:return refuse('Q_'+reason)
    # The exact admitted grid enforces T>=128, replicates and transport tail bound.
    # Independence, physical units, actual noise validity and hidden bias remain declarations.
    return original_guard(g,q)

def main():
    e=json.loads((A/'evidence.json').read_text());rows=e['groups'];n=0;changes=[]
    for g in rows:
        for q in g['Q']:
            old=original_guard(g,q);new=guard_r1(g,q);n+=1
            if old!=new:changes.append([g['id'],q,old['status'],new['status']])
    assert not changes,changes[:10]
    g=next(x for x in rows if x['split']=='HELD');tests=[]
    def case(name,edit,expect):
        h=copy.deepcopy(g);edit(h);r=guard_r1(h,'1');assert r['status']==expect,(name,r)
        if expect!='PASS_DECLARED_SUPPORT':assert r['prediction'] is None
        tests.append({'name':name,'status':r['status']})
    case('nominal',lambda x:None,'PASS_DECLARED_SUPPORT')
    case('Q_list',lambda x:x.update(Q=[]),'INVALID_RESPONSE_CONTAINER')
    case('Q_grid_below_T128',lambda x:x['Q']['1'].update(x=[z-10 for z in x['Q']['1']['x']]),'Q_UNSUPPORTED_DECLARED_SCALE_GRID')
    case('G_delta_mismatch',lambda x:x['G'].update(delta=.4),'G_METROLOGY_BOUND_MISMATCH')
    case('K_grid_wrong',lambda x:x['K'].update(x=[z+99 for z in x['K']['x']]),'K_UNSUPPORTED_DECLARED_SCALE_GRID')
    case('declared_delta_wrong',lambda x:x['declared'].update(bounds_log=.5),'METROLOGY_DECLARATION_MISMATCH')
    case('nonfinite_packet',lambda x:x['G']['y'].__setitem__(0,float('nan')),'G_INVALID_PACKET')
    case('c_outside_protocol',lambda x:x['declared'].update(c_range=[.1,1.2]),'TRANSPORT_BOUND_OUTSIDE_PROTOCOL')
    case('cannot_measure_forcing',lambda x:x['declared'].update(beta_zero=False),'W_MISSING_PACKET')
    case('known_cutoff',lambda x:x['declared'].update(kmin=.09),'FINITE_CUTOFF_REFUSE')
    case('missing_response',lambda x:x['Q'].pop('1'),'Q_MISSING_PACKET')
    case('bad_sample_count',lambda x:x['G']['y'].pop(),'G_INVALID_PACKET')
    case('bool_operand',lambda x:x['G']['y'].__setitem__(0,True),'G_INVALID_PACKET')
    case('missing_declared_bounds',lambda x:x['declared'].pop('bounds_log'),'METROLOGY_DECLARATION_MISMATCH')
    case('response_two_points_only',lambda x:x['Q']['1'].update(x=x['Q']['1']['x'][:2],y=x['Q']['1']['y'][:2]),'Q_INVALID_PACKET')
    result={'scope':'SECONDARY_PROTOCOL_SPECIFIC_WRAPPER_NOT_MONOLITH_NOT_PHYSICAL','primary_evidence_decisions_compared':n,'changed_old_results':len(changes),'tests':tests,'passed':len(tests)}
    Path(sys.argv[1]).write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
