from pathlib import Path
from fractions import Fraction as F
import numpy as np
import importlib.util,sys,json,math,hashlib,ast,argparse
from collections import Counter

def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path)
    m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m
    spec.loader.exec_module(m)
    return m

def main(old,new,out):
    m=load('s102_v344',new)
    counts=Counter()
    rng=np.random.default_rng(2026123102)
    for k in [-800,-400,0,400,800]:
        for sign in [-1,1]:
            unit=math.ldexp(float(sign),k)
            step=abs(math.ulp(unit))
            for j in range(60):
                train=[unit+int(i)*step for i in rng.integers(0,31,8)]
                if not m.v25_resolution_contract(train)['unresolved']:continue
                pool=[unit+int(i)*step for i in rng.integers(-64,65,9)]
                if j%2==0:pool[0]=unit*1.005
                center=sum(map(F,train))/len(train)
                pp=[]
                for i,x in enumerate(pool):
                    test=pool[:i]+pool[i+1:]
                    info,held,z=m.s46_loupe_calibration(x,train,test,True)
                    exact=F(1+sum(abs(F(v)-center)>=abs(F(x)-center) for v in test),9)
                    assert info['p_raw']>=float(exact)-1e-15
                    assert info['p_raw']>=1/9 and info['p_raw']<=1
                    assert held is None and z is None and info['z'] is None
                    assert info['status']=='NULL_DISPERSION_BELOW_NUMERICAL_RESOLUTION'
                    assert info['rank_status']=='EMPIRICAL_RAW_DISTANCE_RANK_CONDITIONAL_NO_Z'
                    counts['rank_oracle_checks']+=1
                    pp.append(info['p_raw'])
                for j in range(1,10):
                    assert sum(v<=j/9 for v in pp)<=j
                    counts['exchangeable_rank_checks']+=1
            info,held,z=m.s46_loupe_calibration(unit,[unit]*4,[unit]*4,True)
            assert info['status']=='NULL_ZERO_DISPERSION' and info['p_raw'] is None and held is None and z is None
            counts['exact_constant_checks']+=1
    oldtree=ast.parse(Path(old).read_text());newtree=ast.parse(Path(new).read_text())
    def defs(t):return {n.name:ast.dump(n,include_attributes=False) for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef))}
    od,nd=defs(oldtree),defs(newtree)
    changed=sorted(k for k in od.keys()&nd.keys() if od[k]!=nd[k])
    assert set(od)==set(nd)
    for name in ('THEORY_ORIGINAL','THEORY_V24','V25_BATTERY_NAMES'):
        def value(t):
            nodes=[n for n in t.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id==name for x in n.targets)]
            return [ast.dump(n,include_attributes=False) for n in nodes]
        assert value(oldtree)==value(newtree) and value(oldtree)
    assert len(m.V25_BATTERY_NAMES)==29
    result={'counts':dict(counts),'candidate_sha256':hashlib.sha256(Path(new).read_bytes()).hexdigest(),'definitions':len(nd),'changed_functions':changed,'theory_registry_ast_unchanged':True,'physical_certified':False}
    Path(out).write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('old');p.add_argument('new');p.add_argument('out');a=p.parse_args();main(a.old,a.new,a.out)
