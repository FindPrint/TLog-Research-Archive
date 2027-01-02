"""Independent candidate regression: synthetic exact and sampled class combinations."""
import importlib.util,sys,copy,json,hashlib,subprocess,tempfile,os
from pathlib import Path
from collections import Counter
from fractions import Fraction
from class_fixture import build
R=Path(__file__).resolve().parents[2]
OLD=R/'s124/E/public/TLog_V3_6_2_Universel_Candidate.py'
NEW=R/'s125/E/public/TLog_V3_6_3_Universel_Candidate.py'
def imp(path,name):
    s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m;s.loader.exec_module(m);return m
def check_count(obj,rows,weights,n,d):
    x=len(rows);y=sum(weights[h] for h in rows)
    assert obj['exact_count']==x and obj['sample_count']==y
    assert obj['exact_denominator']==n and obj['sample_denominator']==d
    q=obj['absolute_sampling_discrepancy']
    assert Fraction(q['numerator'],q['denominator'])==abs(Fraction(x,n)-Fraction(y,d))
    return 5
def main():
    old,new=imp(OLD,'old'),imp(NEW,'new')
    checks=0;details=[]
    for sync in (False,True):
        q=build(sync)
        base=copy.deepcopy(q);base.pop('class_mc')
        b=old.finite_inverse_catalog(base)
        assert b==new.finite_inverse_catalog(base);checks+=1
        r=new.finite_inverse_catalog(q);c=r.pop('class_mc')
        assert r==b;checks+=1
        ids=sorted(h['id'] for h in q['catalog']['hypotheses'])
        n=len(ids);draws=q['class_mc']['draws'];seed=q['class_mc']['seed']
        # Distinct direct construction from the declared RNG specification.
        def sample(i):
            for a in range(128):
                data=b"TLOG-S125-CLASS-MC-V1"+b"\x00"+str(seed).encode()+b"\x00"+str(i).encode()+b"\x00"+str(a).encode()
                i256=int(hashlib.sha256(data).hexdigest(),16)
                if i256 < (1<<256)//n*n:return ids[i256%n]
            raise AssertionError("rejection cap")
        drawn=[sample(i) for i in range(draws)]
        assert c['sampled_catalog_ids']==drawn;checks+=draws
        w=Counter(drawn);assert c['used_to_prune'] is False and c['physical_qualification']=='NOT_ESTABLISHED';checks+=2
        assert c['posterior_probability'] is None and c['causal_inference']=='NOT_ESTABLISHED';checks+=2
        outcomes=[]
        for request in q['class_mc']['queries']:
            x=c['queries'][request['id']];classes=request['classes_by_hypothesis'];label={h['id']:h['labels']['mechanism'] for h in q['catalog']['hypotheses']}
            groups={(tuple(sorted(v)),label[k]):set() for k,v in classes.items()}
            for k,v in classes.items():groups[(tuple(sorted(v)),label[k])].add(k)
            assert x['exact_combination_count']==len(groups);checks+=1
            for k in x['by_class']:
                rows={h for h,v in classes.items() if k in v}
                for col in ['known_member_not_excluded','known_member_fully_tested','possible_member_with_unknown']:
                    checks+=check_count(x['by_class'][k][col],rows,w,n,draws)
                assert len(rows)==n/2;checks+=1
            for e in x['combinations']:
                h=groups[(tuple(e['classes']),e['question_label'])]
                checks+=check_count(e['not_excluded'],h,w,n,draws)
                checks+=check_count(e['fully_tested_compatible'],h,w,n,draws)
                assert e['sample_missed_entire_combination'] == (not any(w[k] for k in h));checks+=1
            all6=next((e['not_excluded'] for e in x['combinations'] if len(e['classes'])==6),None)
            assert all6['exact_count']==(n//2 if sync else 1);checks+=1
            outcomes.append(dict(query=request['id'],all6_exact=all6['exact_count'],denominator=n,all6_sample=all6['sample_count']))
        reverse=copy.deepcopy(q);reverse['catalog']['hypotheses'].reverse();reverse['class_mc']['queries'].reverse()
        assert new.finite_inverse_catalog(reverse)==new.finite_inverse_catalog(q);checks+=1
        low=copy.deepcopy(q);low['class_mc']['draws']=1;lr=new.finite_inverse_catalog(low)
        assert lr['class_mc']['queries']['micro']['missed_combinations'] == (1 if sync else 63);checks+=1
        assert lr['views']==b['views'];checks+=1
        unknown=copy.deepcopy(q);unknown['class_mc']['queries'][0]['classes_by_hypothesis']['H00']=None
        u=new.finite_inverse_catalog(unknown)['class_mc']['queries']['micro']
        assert u['unknown_class_membership']['exact_count']==1 and u['status']=='ABSTAIN_UNRESOLVED_SUPPORT_OR_MEMBERSHIP';checks+=2
        assert u['by_class']['C1']['possible_member_with_unknown']['exact_count']==n//2+1;checks+=1
        assert any(e['classes']==[] for e in c['queries']['micro']['combinations']) and not any(e['classes']==[] for e in u['combinations']);checks+=2
        # Missing observation retains untested rows; no false singleton.
        missing=copy.deepcopy(q);missing['observations'].pop('micro')
        mr=new.finite_inverse_catalog(missing)['class_mc']['queries']['micro']
        assert mr['fully_tested_compatible']['exact_count']==0 and mr['unresolved_support']['exact_count']==n;checks+=2
        future=copy.deepcopy(q);future['class_mc']['available_at_exclusive']=129;future['class_mc']['queries']='FUTURE_POISON'
        f=new.finite_inverse_catalog(future)['class_mc'];assert f['status']=='FUTURE_DECLARATION_UNAVAILABLE' and 'FUTURE_POISON' not in json.dumps(f);checks+=2
        incomplete=copy.deepcopy(q);incomplete['class_mc']['catalog_scope_complete_declared']=False
        f=new.finite_inverse_catalog(incomplete)['class_mc'];assert all(v['status']=='ABSTAIN_UNVALIDATED_OR_INCOMPLETE_DECLARATIONS' for v in f['queries'].values());checks+=3
        inter=copy.deepcopy(q);i=inter['class_mc']['queries'][0];i['mode']='intervention_conditional';i['intervention']=dict(model_id="SCM declared",action="do(C1=1)",estimand="C2",assumptions="toy",provenance="fixture")
        ir=new.finite_inverse_catalog(inter)['class_mc']['queries']['micro'];assert not ir['causal_effect_estimated'] and ir['intervention']['action']=='do(C1=1)';checks+=2
        for alter in ['C7','not_all_ids','wrong_role','negative_draws','bool_seed','missing_intervention']:
            z=copy.deepcopy(q);a=z['class_mc'];m=a['queries'][0]
            if alter=='C7':m['classes_by_hypothesis']['H00']=['C7']
            elif alter=='not_all_ids':m['classes_by_hypothesis'].pop('H00')
            elif alter=='wrong_role':m['role']='missing'
            elif alter=='negative_draws':a['draws']=-1
            elif alter=='bool_seed':a['seed']=True
            else:m['mode']='intervention_conditional'
            try:new.finite_inverse_catalog(z)
            except (ValueError,TypeError,KeyError):checks+=1
            else:raise AssertionError(alter)
        details.append(dict(synchronized=sync,rows=n,outcomes=outcomes))
    # Actual CLI at entry point, parse stdout, compare in-process exact results.
    with tempfile.TemporaryDirectory() as tmp:
        for sync in (False,True):
            q=build(sync);p=Path(tmp)/'fixture.json';p.write_text(json.dumps(q))
            cmd=[sys.executable,str(NEW),'--inverse-catalog','--input',str(p)]
            env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',PYTHONHASHSEED='0',PYTHONDONTWRITEBYTECODE='1')
            rr=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=120)
            assert rr.returncode==0,rr.stderr
            assert json.loads(rr.stdout)==new.finite_inverse_catalog(q);checks+=2
    return dict(checks=checks,candidate_sha256=hashlib.sha256(NEW.read_bytes()).hexdigest(),parent_sha256=hashlib.sha256(OLD.read_bytes()).hexdigest(),cases=details,scope="conditional class catalogue synthetic software audit")
if __name__=='__main__':print(json.dumps(main(),indent=2,sort_keys=True))
