"""Independent S127 API audit using frozen root F catalogue; no source changes."""
import sys,hashlib,importlib.util,json,copy,random
from pathlib import Path
R=Path(__file__).resolve().parents[1];P=R.parent
M=P/'E/public/TLog_V3_6_4_Universel_Candidate.py';O=P.parent/'s125/E/public/TLog_V3_6_3_Universel_Candidate.py'
def load(file,name):
    spec=importlib.util.spec_from_file_location(name,file);m=importlib.util.module_from_spec(spec);sys.modules[name]=m;spec.loader.exec_module(m);return m
new=load(M,'S127_bridge_new');old=load(O,'S127_bridge_old')
checks=0; tot=0
rng=random.Random(12706104)

def coordinate(cid):return {'id':cid,'level':'micro','scale':'micro','role':'flux','field':None,'backend':'external','kind':'numeric','quantity_type':'fixture','unit':'u','support':'slots'}
def bound(bounds,obs=False):
    p={'status':'declared_bound','provenance':'synthetic root geometry','bounds':bounds}
    if obs:p.update(available_at_exclusive=64,resolution_declared=True,independence_declared=False)
    return p
def meta(basis):return {'basis':basis,'unit':'u','support':'slots','provenance':'synthetic root geometry'}
def req(row,i):
    boxes=row['catalogue'];h=[{'id':f'h{j}','labels':{'mechanism':c},'predictions':dict(x=bound(b[0]),y=bound(b[1]))} for j,(c,b) in enumerate(boxes)]
    obs=[]
    for _ in range(2):
        l,u=sorted(rng.choices(range(-2,9),k=2));obs.append([l,u])
    q={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':64,'questions':['mechanism'],'coordinates':[coordinate('x'),coordinate('y')],'observations':{'x':bound(obs[0],True),'y':bound(obs[1],True)},'views':[{'id':'xview','coordinates':['x'],'extends':[]},{'id':'xyview','coordinates':['x','y'],'extends':['xview']}],'catalog':{'id':'rootgeom','provenance':'synthetic catalogue','available_at_exclusive':0,'frozen_before_observation_declared':True,'hypotheses':h}}
    s={'schema':'tlog-finite-inverse-uncertainty-v1','available_at_exclusive':0,'provenance':'synthetic bounds','catalog_scope_complete_declared':False,'observation_metadata':{k:meta('instrument_interval') for k in 'xy'},'prediction_metadata':{f'h{j}':{k:meta('declared_model_box') for k in 'xy'} for j in range(len(h))}}
    if i%5==1:s['observation_metadata']['y']['basis']='unknown'
    if i%5==2:s['prediction_metadata']['h1']['x']['unit']='wrong'
    if i%5==3:del q['catalog']['hypotheses'][2]['predictions']['y']
    if i%5==4:s['prediction_metadata']['h3']['y']['basis']='unknown'
    return q,s,obs

def check(q,s,obs):
    global checks,tot
    a=new.finite_inverse_catalog({**q,'uncertainty_contract':s});b=old.finite_inverse_catalog(q)
    assert {k:v for k,v in a.items() if k!='uncertainty'}==b;checks+=1
    v=a['uncertainty'];assert not v['MC_certifies_uncertainty'] and not v['class_union_coverage_inferred'] and v['posterior_probability'] is None;checks+=3
    for view in q['views']:
        p,c,r,un,off,part=[],[],[],[],[],[]
        for h in q['catalog']['hypotheses']:
            hid=h['id'];relations=[]
            for k in view['coordinates']:
                pred=h['predictions'].get(k);o=s['observation_metadata'][k];m=s['prediction_metadata'][hid][k]
                if pred is None or o['basis']=='unknown' or m['basis']=='unknown' or m['unit']!='u':relations.append('U');continue
                ob=obs['xy'.index(k)];pb=pred['bounds'];relations.append('D' if min(ob[1],pb[1])<max(ob[0],pb[0]) else 'C' if pb[0]<=ob[0]<=ob[1]<=pb[1] else 'P')
            if 'D' in relations:off.append(hid)
            else:
                p.append(hid)
                if 'U' in relations:un.append(hid)
                elif all(x=='C' for x in relations):c.append(hid);r.append(hid)
                else:part.append(hid)
        got=v['views'][view['id']]
        for k,x in [('possible_ids',p),('contained_declared_box_ids',c),('robust_contained_ids',r),('unresolved_possible_ids',un),('outside_ids',off),('partial_intersection_ids',part)]:assert got[k]==x,(view['id'],k,got[k],x);checks+=1
        assert not got['physical_unique_mechanism_certified'];checks+=1
        tot+=1
    return a
rows=json.loads((R/'geometry.json').read_text())['rows']
for i,row in enumerate(rows[:256]):q,s,obs=req(row,i);check(q,s,obs)
print(json.dumps({'candidate_sha256':hashlib.sha256(M.read_bytes()).hexdigest(),'parent_sha256':hashlib.sha256(O.read_bytes()).hexdigest(),'cases':256,'views':tot,'assertions':checks,'scope':'independent exact interval oracle, old-output parity, synthetic geometry, no physical inference'},sort_keys=True))
