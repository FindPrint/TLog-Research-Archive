#!/usr/bin/env python3
"""Live recalculation timings; no scientific RNG changes. Raw times non-deterministic."""
from pathlib import Path
import json,time,platform,os,collections
import numpy as np
from bench import Lab,Clock,run_policy,heldworlds,POL
from generators import GENERATORS
H=Path(__file__).resolve().parent
def ns():return time.perf_counter_ns(),time.process_time_ns()
def elapsed(t):w,c=ns();return {'wall_ns':w-t[0],'cpu_ns':c-t[1]}
def main():
    rng=np.random.default_rng(11909999)
    raw=[];setup=[];checks=0
    for rep in range(3):
        gn=['G1','G2'];rng.shuffle(gn)
        for name in gn:
            st=ns();g=GENERATORS[name]();t_gen=elapsed(st)
            st=ns();lab=Lab(g);t_lab=elapsed(st)
            setup.append({'repeat':rep,'generator':name,'generator_setup':t_gen,'oracle_and_rank_setup_not_in_policy_timing':t_lab})
            rec=json.loads((H/(name+'_DEV.json')).read_text());world=heldworlds(g)[:8]
            mp=np.random.default_rng(g.seed+43);orders=[mp.permutation(g.N) for _ in world]
            tasks=[(i,B,m) for i in range(len(world)) for B in ('0.5','0.75') for m in POL];rng.shuffle(tasks)
            # explicit identical cold setup outside measurement; all live queries use freshly evaluated selected rows
            for seq,(i,B,m) in enumerate(tasks):
                _,idx,t,y=world[i];conf=rec['choices'][B]['selected'];b=rec['budgets'][B]
                expected=run_policy(lab,m,y,b,orders[i],conf,False)
                clock=Clock(True);start=ns();actual=run_policy(lab,m,y,b,orders[i],conf,True,clock)
                card={v:clock.call('projection',lab.card,a).tolist() for v,a in actual['safe'].items()};tot=elapsed(start)
                assert actual['spent']==expected['spent'];checks+=1
                assert np.array_equal(actual['complete'],expected['complete']);checks+=1
                assert all(np.array_equal(actual['safe'][v],expected['safe'][v]) for v in g.views);checks+=1
                if 'naive' in actual:assert all(np.array_equal(actual['naive'][v],expected['naive'][v]) for v in g.views);checks+=1
                raw.append({'repeat':rep,'sequence':seq,'generator':name,'world':i,'budget':B,'method':m,'spent_units':actual['spent'],'fast_calls':actual['fast_calls'],'robust_calls':actual['robust_calls'],'total':tot,'stages_wall_ns':dict(clock.wall),'stages_cpu_ns':dict(clock.cpu),'all_count':int(actual['safe']['all'].sum())})
    ss=[]
    for name in ('G1','G2'):
        for B in ('0.5','0.75'):
            for m in POL:
                zz=[x for x in raw if (x['generator'],x['budget'],x['method'])==(name,B,m)]
                vals=[x['total']['wall_ns']/1e6 for x in zz];cpu=[x['total']['cpu_ns']/1e6 for x in zz]
                ss.append({'generator':name,'budget':B,'method':m,'runs':len(zz),'wall_ms_median':float(np.median(vals)),'wall_ms_min':min(vals),'wall_ms_max':max(vals),'cpu_ms_median':float(np.median(cpu)),'evaluation_wall_ms_median':float(np.median([x['stages_wall_ns'].get('evaluate',0)/1e6 for x in zz])),'planning_wall_ms_median':float(np.median([x['stages_wall_ns'].get('planning',0)/1e6 for x in zz])),'filter_projection_wall_ms_median':float(np.median([(x['stages_wall_ns'].get('filter',0)+x['stages_wall_ns'].get('projection',0))/1e6 for x in zz])),'median_spent':float(np.median([x['spent_units'] for x in zz]))})
    info={'platform':platform.platform(),'python':platform.python_version(),'numpy':np.__version__,'threads':{k:os.environ.get(k) for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS')},'setup':setup,'runs':raw,'checks':checks,'summary':ss,'deterministic_replay_excludes_timing':True,'scope':'LIVE selected row calls, warmed shared parameters/oracle tables prepared outside time; timing not a speed guarantee'}
    (H/'timing_raw.json').write_text(json.dumps(info,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n')
    print(json.dumps({'checks':checks,'runs':len(raw),'summary':ss,'setup':setup},indent=2))
if __name__=='__main__':main()
