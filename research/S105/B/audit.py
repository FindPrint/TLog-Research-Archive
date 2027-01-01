"""Post-run independent checks on the serialized evidence; no model selection or new tuning."""
import json,gzip,hashlib,math,os,collections,itertools as it
from pathlib import Path
import numpy as np
from scipy.stats import beta
import s105b as st
H=Path(__file__).parent
checks=0

def ck(x):
    global checks
    assert x
    checks+=1

def read(p):
    b=p.read_bytes()
    return json.loads(gzip.decompress(b) if p.suffix=='.gz' else b)

def eq(a,b):
    return abs(a-b)<=max(1e-13,1e-13*max(abs(a),abs(b)))

def independent_field(g,arm,role,w,field):
    name='target' if role=='target' else arm
    x=g['battery'][name][str(w)]['fields'][field]
    v=x['value']
    if x['status'].startswith('AVAILABLE') and isinstance(v,(int,float)) and math.isfinite(v):
        return v
    return None

def independent_slots(g,a):
    o={}
    for w in st.W:
        for k,v in g['raw'][a][str(w)]['temporal'].items():
            if k[:6]=='joint.' and v is not None:o['raw|'+str(w)+'|'+k]=v
        for f in st.NUM:
            a0=independent_field(g,a,'target',w,f);b0=independent_field(g,a,'secondary',w,f)
            if a0 is not None and b0 is not None and math.isfinite(b0-a0):o[f'paired_same_field|{w}|{f}']=b0-a0
    for w0,w1 in st.TRANS:
        for role,f in it.product(st.ROLES,st.NUM):
            a0=independent_field(g,a,role,w0,f);b0=independent_field(g,a,role,w1,f)
            if a0 is not None and b0 is not None and math.isfinite(b0-a0):o[f'delta|{role}|{w0}:{w1}|{f}']=b0-a0
    return o

def independent_score(g,a,sc,mode):
    z=[]
    for k,v in independent_slots(g,a).items():
        q=sc[g['mechanism']][k]
        if q['status']=='QUALIFIED' and (mode=='all' or k.startswith('raw|')):z.append(abs((v-q['median'])/q['iqr']))
    return max(z),len(z)

def main():
    for l in (H/'GEL.sha256').read_text().splitlines():
        sha,name=l.split(maxsplit=1)
        name=name.strip()
        p=st.CORE if name.endswith('TLog_V3_4_6_Universel_Candidate.py') else H/name
        ck(hashlib.sha256(p.read_bytes()).hexdigest()==sha)
    R=read(H/'results.json');C=read(H/'calibration.json')
    allw={s:[read(p) for p in sorted((H/'worlds'/s).glob('*.json.gz'))] for s in st.SPLIT}
    flat=sum(allw.values(),[]); held=allw['HELD']; novel=allw['NOVEL']
    ck(len({g['seed'] for g in flat})==len(flat))
    cts=collections.Counter();phase_ct=0;phase_sign_positive=0
    for g in flat:
        x=np.array(g['signals']['target']);yp=np.array(g['signals']['COMP_POS']);yn=np.array(g['signals']['COMP_NEG'])
        ck(np.array_equal(yp,-yn))
        ck(len(x)==len(yp)==len(yn)==144)
        for w in st.W:
            if g['mechanism']=='PHASE':
                cp=collections.Counter(zip(x[:w],yp[:w]));cn=collections.Counter(zip(x[:w],yn[:w]))
                ck(cp==cn);phase_ct+=1
                r=g['raw']['COMP_POS'][str(w)]['temporal']['joint.area']
                z=g['raw']['COMP_NEG'][str(w)]['temporal']['joint.area']
                ck(eq(r,-z));phase_sign_positive+=int(r>0)
            for role,rec in g['battery'].items():
                ck(set(rec[str(w)]['fields'])==set(st.FIELDS))
                for f,q in rec[str(w)]['fields'].items():
                    v=q['value'];status=q['status']
                    ck(q['h8']==st.REG[f]['h8_class'])
                    if status.startswith('AVAILABLE'):
                        ck(v is not None)
                        ck(isinstance(v,str) if f=='SpectralRegime' else isinstance(v,(float,int)) and math.isfinite(v))
                        if status=='AVAILABLE_ZERO':ck(v==0)
                        cts[f]+=1
                    else:ck(v is None)
    ck(dict(cts)==R['all_fields_available_counts'])
    # Independent conditional null scale reconstruction.
    for mech in ('PHASE','COUPLE'):
        dev=[g for g in allw['DEV'] if g['mechanism']==mech]
        inputs=[independent_slots(g,'NULL') for g in dev]
        for k,q in C['scales'][mech].items():
            values=sorted(v[k] for v in inputs if k in v)
            ck(len(values)==q['finite_n'])
            if len(values)<.8*len(inputs):ck(q['status']=='INSUFFICIENT_SUPPORT');continue
            # Independent NumPy method: linear interpolation over sorted supports.
            def quant(p):
                t=(len(values)-1)*p;i=math.floor(t);f=t-i
                return values[i] if f==0 else values[i]+f*(values[i+1]-values[i])
            med=quant(.5);iqr=quant(.75)-quant(.25);floor=max(32*math.ulp(max(1,max(map(abs,values)))),1e-12*max(1,max(map(abs,values))))
            if iqr<=floor:ck(q['status']=='UNRESOLVED_DISPERSION');continue
            ck(q['status']=='QUALIFIED');ck(eq(med,q['median']));ck(eq(iqr,q['iqr']))
        cal=[g for g in allw['CAL'] if g['mechanism']==mech]
        for mode in ('all','raw'):
            expected=[independent_score(g,'NULL',C['scales'],mode)[0] for g in cal]
            ck(expected==C['nulls'][mech][mode])
    # Recompute p-rank with ties retained and all reported counts.
    for mode,Q in R['C7'].items():
        f=t=qtot=0
        for g,row in zip(held,Q['records']):
            ck(g['world']==row['world'])
            for a,j in row['scores'].items():
                val,q=independent_score(g,a,C['scales'],mode);null=C['nulls'][g['mechanism']][mode]
                rank=1+sum(x>=val for x in null)
                ck(val==j['score']);ck(q==j['qualified_slots']);ck(j['p']==rank/(len(null)+1))
                qtot+=q
            f+=row['scores']['NULL']['p']<=.05
            t+=all(row['scores'][a]['p']<=.05 for a in ('COMP_POS','COMP_NEG'))
        ck(f==Q['false']);ck(t==Q['power_both_signs']);ck(qtot==Q['qualified_slots'])
        ck(Q['FPR_CP95'][1]==(1 if f==len(held) else beta.ppf(.95,f+1,len(held)-f)))
        ck(Q['TPR_CP95'][0]==(0 if t==0 else beta.ppf(.05,t,len(held)-t+1)))
    # Brier, accuracy, exact predictive aliases, hidden inverse labels.
    for groups,models in [(held,R['held_models']),(novel,R['novel_models'])]:
        for name,row in models.items():
            acq,v,model=name.split('|');pr=np.array(row['predictions']);y=np.tile([0,1],len(groups))
            ck(len(pr)==len(y));ck(np.all((pr>=0)&(pr<=1)))
            ck(eq(sum((pr-y)**2)/len(y),row['Brier']))
            ck(eq(sum((pr>=.5)==y)/len(y),row['accuracy']))
            for fam,m in row['by_mechanism'].items():
                mask=np.repeat([g['mechanism']==fam for g in groups],2)
                ck(eq(sum((pr[mask]-y[mask])**2)/sum(mask),m['Brier']))
                ck(eq(sum((pr[mask]>=.5)==y[mask])/sum(mask),m['accuracy']))
            for i,g in enumerate(groups):
                if acq=='RED' or acq=='RANDOM' and g['random_choice']=='RED' or v=='TRANS_SIMPLE' and g['mechanism']=='PHASE':
                    ck(pr[2*i]==pr[2*i+1])
            if groups is held and acq=='COMP':
                reverse=pr.reshape(-1,2)[:,::-1].ravel()
                ck(eq(float(np.mean((reverse-y)**2)),R['C8']['hidden_sensor_stress'][name]['Brier_if_both_signs_sensor_reversed']))
    # Pair relation count partition and reverse orientations.
    pairs=read(H/'oriented_pair_atlas.json.gz');fields=read(H/'field_atlas.json.gz')
    ck(len(pairs)==R['oriented_pair_rows']);ck(len(fields)==R['field_atlas_rows'])
    for k,v in pairs.items():
        fam,a,t,r,f,s,h=k.split('|')
        ck(st.REG[f]['h8_class']!=st.REG[h]['h8_class'])
        reverse='|'.join([fam,a,t,s,h,r,f])
        ck(pairs[reverse]==[v[0],v[2],v[1],v[3],v[4],v[5]])
        ck(sum(v[1:])==v[0]);ck(0<=v[0]<=32)
    for k,q in fields.items():
        ck(sum(q['categorical_transitions'].values())==32 if 'categorical_transitions' in q else sum(q.values())==32)
    # Direct sampled pair reconstruction, independent of atlas implementation.
    rng=np.random.default_rng(10503101)
    for k in rng.choice(sorted(pairs),128,replace=False):
        fam,a,t,r,f,s,h=k.split('|');w1,w2=map(int,t.split(':'));c=[0]*6
        for g in held:
            if g['mechanism']!=fam:continue
            x0,x1,y0,y1=(independent_field(g,a,role,w,field) for role,field in [(r,f),(s,h)] for w in (w1,w2))
            if any(x is None for x in (x0,x1,y0,y1)):continue
            x,y=x1-x0,y1-y0;c[0]+=1
            c[1]+=x>0>y;c[2]+=x<0<y;c[3]+=x>0 and y>0;c[4]+=x<0 and y<0;c[5]+=x==0 or y==0
        ck(c==pairs[k])
    for name,obj in R['C8']['H8_fixtures'].items():
        status=obj['window']['support']['status']
        ck(status==('DECLARED_NUMERICAL_SUPPORT' if name=='regular' else 'REFUSED'))
    # Fresh calculations of one world per split, never retraining/tuning from HELD.
    replay={}
    for split,groups in allw.items():
        i=len(groups)//2
        g=st.compute((split,i))
        ck(g==groups[i]);replay[split]=i
    print(json.dumps({'assertions':checks,'phase_window_aliases_across_splits':phase_ct,'positive_oriented_area':phase_sign_positive,'direct_pair_reconstruction_count':128,'full_world_replays_exact':replay,'scope':'independent arithmetic and serial evidence replay; not independent physical data'},indent=2,sort_keys=True))
if __name__=='__main__':main()
