"""Run actual final candidate CLI in isolated working directories (synthetic exposure only)."""
import json,hashlib
from audit_candidate import PARENT,CAND,mono,joint,call,frame,obs,clean,stripped
def main():
    result=[]
    for typ,backend in [(mono,'native'),(joint,'f3')]:
        q=typ(backend)
        base=call(PARENT,q)
        f=frame('signal' if typ is mono else 'target','target source',backend,acq='a' if typ is mono else 'target acq')
        r=call(CAND,{**q,'observability':obs([f])})
        assert stripped(r)==clean(base)
        o=r['observability']['reference_frame']
        assert o['physical_qualification']=='NOT_ESTABLISHED' and not o['coordinate_transform_performed']
        assert o['frames'][0]['neighbor_metric']['status']=='BACKEND_PATH_MATCHES_DECLARATION_ONLY'
        result.append(dict(schema=q['schema'],backend=backend,checks=3))
    print(json.dumps(dict(sha256=hashlib.sha256(CAND.read_bytes()).hexdigest(),checks=6,rows=result),sort_keys=True,indent=2))
if __name__=='__main__':main()
