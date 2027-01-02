#!/usr/bin/env python3
"""External independent exact finite-set oracle, new analytic reserves and CLI."""
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import argparse,collections,copy,hashlib,importlib.util,itertools,json,math,random,subprocess,sys,tempfile
from fractions import Fraction
from pathlib import Path
import numpy as np
H=Path(__file__).resolve().parent
P=Path(os.environ.get('TLOG_V361',str(H/'TLog_V3_6_1_Universel_Candidate.py')))
C=collections.Counter()
def ck(cond,tag):
    if not bool(cond):raise AssertionError(tag)
    C[tag]+=1
def load(p):
    spec=importlib.util.spec_from_file_location("s120_candidate",p);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m);return m
M=load(P)
FLAGS=("finite_catalog_scope_complete_declared","observation_bounds_valid_declared","exact_rectangular_predictions_declared","outer_envelopes_valid_declared","joint_cartesian_feasibility_declared")
def dec(x):
    return Fraction(x)
def coord(cid,level,kind='numeric'):
    return {'id':cid,'level':level,'scale':level,'role':'probe','field':None,'backend':'external','quantity_type':'synthetic','unit':'arb','kind':kind,'support':'exact synthetic Cartesian point'}
def obs(lo,hi,at=128):
    return {'status':'declared_bound','provenance':'synthetic known bound','available_at_exclusive':at,'resolution_declared':True,'independence_declared':False,'bounds':[lo,hi]}
def p(lo,hi,fidelity='robust_exact',outer=None):
    a={'status':'declared_bound','provenance':'synthetic bound','fidelity':fidelity,'bounds':[lo,hi]}
    if outer is not None:a['outer_envelope']={'provenance':'independently stated analytic bound','bounds':list(outer)}
    return a
def uneval():
    return {'status':'not_established','provenance':'not evaluated','fidelity':'unexamined'}
def contract():
    return {'schema':'tlog-finite-inverse-certificate-v1','scope':'DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY','provenance':'synthetic finite fixture','scope_description':'model exact Cartesian point support',**{k:True for k in FLAGS}}
def req(hyps,observations,coords=None,views=None,questions=None):
    return {'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'certificate_contract':contract(),
            'questions':questions or ['mechanism','transport','acquisition','sign'],
            'coordinates':coords or [coord(str(i),'micro' if i<2 else 'meso' if i<4 else 'macro') for i in range(6)],
            'observations':observations,
            'views':views or [{'id':'micro','coordinates':['0','1'],'extends':[]},{'id':'meso','coordinates':['2','3'],'extends':[]},{'id':'macro','coordinates':['4','5'],'extends':[]},{'id':'micro_meso','coordinates':[],'extends':['micro','meso']},{'id':'all','coordinates':[],'extends':['micro_meso','macro']}],
            'catalog':{'id':'s120fixture','provenance':'explicit finite hypotheses','available_at_exclusive':4,'frozen_before_observation_declared':True,'hypotheses':hyps},
            'mc':{'draws':1,'seed':120}}
def classify(L,U,lo,up):
    if not U:return 'CONDITIONAL_CATALOG_REFUTED',None
    if len(lo)>=2:return 'CONDITIONAL_PROVEN_LABEL_AMBIGUITY',None
    if L and len(up)==1:return 'CONDITIONAL_UNIQUE_LABEL',next(iter(up))
    if not L:return 'NO_EXACT_COMPATIBILITY_WITNESS',None
    return 'CONDITIONAL_LABEL_UNDETERMINED',None
def ov(pred,ob):
    return not(dec(pred[1])<dec(ob[0]) or dec(ob[1])<dec(pred[0]))
def oracle(request,exact,result):
    hs={h['id']:h for h in request['catalog']['hypotheses']};views={v['id']:v for v in request['views']};out={}
    def cs(v):
        x=set(views[v]['coordinates'])
        for pa in views[v]['extends']:x|=cs(pa)
        return x
    for vid,z in result['views'].items():
        cc=cs(vid);L=set();U=set();E=set()
        for hid,h in hs.items():
            unknown=False;excluded=False;e=True
            for k in cc:
                o=request['observations'][k]['bounds'];v=exact[hid][k]
                if not ov([v,v],o):e=False
                pp=h['predictions'].get(k)
                if not pp or pp['status']=='not_established':unknown=True;continue
                if not ov(pp['bounds'],o):excluded=True
                elif pp['fidelity']=='fast_outer_envelope':unknown=True
            if e:E.add(hid)
            if not excluded:
                U.add(hid)
                if not unknown:L.add(hid)
        ck(L<=E<=U,'oracle inclusion')
        ck(z['fully_tested_compatible_ids']==sorted(L),'lower exact set')
        ck(z['not_excluded_ids']==sorted(U),'upper exact set')
        ck(z['unresolved_not_excluded_ids']==sorted(U-L),'unresolved set')
        ck(z['finite_set_certificate']['lower_count']==len(L) and z['finite_set_certificate']['upper_count']==len(U),'size')
        for q,item in z['questions'].items():
            cert=item['conditional_certificate'];low={hs[i]['labels'][q] for i in L};up={hs[i]['labels'][q] for i in U};et={hs[i]['labels'][q] for i in E};ck(low<=et<=up,'oracle projection')
            status,answer=classify(L,U,low,up)
            ck(cert['status']==status and cert['answer']==answer,'logical classification')
            ck(cert['lower_labels']==sorted(low) and cert['upper_labels']==sorted(up),'logical projections')
            ck(not cert['physical_certification'] and not cert['causal_certification'] and cert['posterior_probability'] is None,'no physical inference')
            if answer is not None:ck(et=={answer},'conditional unique verified against E')
            if status=='CONDITIONAL_PROVEN_LABEL_AMBIGUITY':ck(len(et)>=2,'ambiguity true')
            if status=='CONDITIONAL_CATALOG_REFUTED':ck(not E,'refutation true')
        mc=result['mc_diagnostic'];sample=set(mc['sampled_catalog_ids']);mv=mc['views'][vid];ck(mv['sample_lower_robust_witness_ids']==sorted(L&sample) and mv['missed_lower_robust_witness_ids']==sorted(L-sample),'MC witness audit')
        ck(mv['sample_not_excluded_ids']==sorted(U&sample) and not mv['certificate_uses_mc'],'MC upper audit')
        out[vid]=(L,E,U)
    return out
def generate(family,i):
    # Fixed grid 2 mechanisms x 3 rates x 2 acquisition signs x 4 amplitude/gain.
    params=list(itertools.product(('m1','m2'),(.25,.5,.75),(-1,1),(.8,1.2),(.8,1.2)))
    xy=(.2,.4,.8,1.2,2.,3.) if family=='oscillation' else (-1.2,-.6,-.2,.2,.6,1.2)
    rows=[];outer={}
    for j,t in enumerate(params):
        model,rate,sign,a,g=t;ident=f'h{j:03}'
        ex=[];ou=[]
        for x in xy:
            if family=='oscillation':
                main=a*g*math.exp(-rate*x)*math.cos(x if model=='m1' else 2*x)
                radius=.12*a*g*math.exp(-2*rate*x)
                val=main+sign*radius*math.cos(3*x)
            else:
                main=a*g*(math.exp(-abs(x+.4)/rate)+(.3 if model=='m1' else -.3)*math.exp(-abs(x-.4)/rate))
                radius=.14*a*g*math.exp(-abs(x-.9)/rate)
                val=main+sign*radius
            ex.append(float(val));ou.append([float(main-radius-1e-12),float(main+radius+1e-12)])
        rows.append((ident,t,ex,ou));outer[ident]={str(k):v for k,v in enumerate(ex)}
    seed=(12001001 if family=='oscillation' else 12002001)+i
    rng=np.random.default_rng(seed);idx=int(rng.integers(len(rows)));observed=np.asarray(rows[idx][2])+rng.uniform(-.005,.005,6)
    observations={str(j):obs(float(v-.01),float(v+.01)) for j,v in enumerate(observed)}
    choices=rng.random((len(rows),6));hyp=[];full=[];refined=[]
    for j,(ident,t,ex,ou) in enumerate(rows):
        model,rate,sgn,a,g=t
        labels={'mechanism':model,'transport':str(rate),'acquisition':f'gain{g}','sign':str(sgn)}
        pr={};pf={};pr2={}
        for k,(v,b) in enumerate(zip(ex,ou)):
            kk=str(k);pf[kk]=p(v,v,outer=b);z=choices[j,k]
            if z<.4:pr[kk]=p(v,v,outer=b);pr2[kk]=pr[kk]
            elif z<.8:pr[kk]=p(*b,'fast_outer_envelope');pr2[kk]=pf[kk] if k%2==0 else pr[kk]
            else:
                if k%2==0:pr[kk]=uneval()
                if k%3==0:pr2[kk]=pf[kk]
                elif kk in pr:pr2[kk]=pr[kk]
        hyp.append({'id':ident,'labels':labels,'predictions':pr})
        refined.append({'id':ident,'labels':labels,'predictions':pr2})
        full.append({'id':ident,'labels':labels,'predictions':pf})
    return req(hyp,observations),req(refined,observations),req(full,observations),outer,rows[idx][0]
def run_cli(stdin_req,do_h8=False):
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);candidate=d/P.name;candidate.write_bytes(P.read_bytes());input_=d/'request.json';input_.write_text(json.dumps(stdin_req,allow_nan=False,sort_keys=True,indent=2))
        def run(f,ok=True):
            z=subprocess.run([sys.executable,str(candidate),*map(str,f)],capture_output=True,timeout=180)
            ck((z.returncode==0)==ok,'CLI return code: '+z.stderr.decode(errors='replace') if (z.returncode==0)!=ok else 'CLI return code')
            if not ok:ck(z.stdout==b'','CLI no JSON on refusal')
            return z
        a=run(['--inverse-catalog','--input',input_]);b=run(['--inverse-catalog','--input',input_])
        ck(a.stdout==b.stdout,'CLI byte replay');ck(json.loads(a.stdout)==M.finite_inverse_catalog(stdin_req),'CLI API exact')
        output=d/'result.json';run(['--inverse-catalog','--input',input_,'--output',output]);ck(output.read_bytes()==a.stdout,'CLI output exact')
        run(['--inverse-catalog','--input',input_,'--output',output],False);ck(output.read_bytes()==a.stdout,'CLI existing output preserved')
        no=d/'bad.json';no.write_text('{"schema":"A","schema":"B"}');run(['--inverse-catalog','--input',no],False)
        no.write_text('{"x":NaN}');run(['--inverse-catalog','--input',no],False)
        no.write_text('{"x":1e400}');run(['--inverse-catalog','--input',no],False)
        if do_h8:
            rng=np.random.default_rng(12077);n=128
            base={'schema':'tlog-h8-v1','values':rng.normal(size=n).tolist(),'axis':list(range(n)),'axis_kind':'time','axis_unit':'s','value_unit':'arb','order':'ordered','expected_step':1,'clock_provenance':'synthetic fixture','windows':[{'name':'micro','start':64,'stop':128},{'name':'macro','start':0,'stop':128}],'source':'synthetic','backend':'f3','cutoff':128}
            raw=d/'h8.json';raw.write_text(json.dumps(base))
            baseline=json.loads(run(['--h8','--input',raw]).stdout)
            base['observability']={'schema':'tlog-h8-observability-v1','inverse_catalog':stdin_req};raw.write_text(json.dumps(base))
            fig=d/'figures';r=json.loads(run(['--h8','--input',raw,'--figures-dir',fig]).stdout)
            ck(r['observability']['inverse_catalog']==json.loads(a.stdout),'same certificate core H8 API')
            ck(r['observability']['external_support_link_to_h8_verified'] is False,'external declared only')
            r.pop('observability');ck(r==baseline,'historical H8 reports unchanged by cert')
            svg=[f for f in fig.iterdir() if 'catalogue-inverse' in f.name];ck(len(svg)==1,'SVG certificate available')
            from xml.etree import ElementTree
            for f in fig.glob('*.svg'):ElementTree.parse(f);ck(True,'SVG parse')
            ck('logique' in svg[0].read_text(),'SVG logic explicit');(H/'example_certificate.svg').write_bytes(svg[0].read_bytes())
            # Multirole and same cutoff.
            members=[{'name':q,'values':rng.normal(size=n).tolist(),'axis':list(range(n)),'axis_unit':'s','axis_provenance':'fixture','source':'synthetic','group':'g','value_unit':'arb','available_at_exclusive':list(range(1,n+1))} for q in ('ax','y','c','f')]
            joint={'schema':'tlog-h8-multiflux-v1','axis':list(range(n)),'axis_kind':'time','axis_unit':'s','axis_provenance':'fixture','group':'g','expected_step':1,'order':'ordered','backend':'f3','cutoff':128,'roles':{'axis':'ax','target':'y','controls':['c'],'fluxes':['f']},'windows':[{'name':'micro','start':64,'stop':128},{'name':'macro','start':0,'stop':128}],'members':members}
            j=d/'joint.json';j.write_text(json.dumps(joint));baselinej=json.loads(run(['--h8','--input',j]).stdout)
            joint['observability']=base['observability'];j.write_text(json.dumps(joint));with_=json.loads(run(['--h8','--input',j]).stdout)
            ck(with_['observability']['inverse_catalog']==json.loads(a.stdout),'same four-role inverse')
            with_.pop('observability');ck(with_==baselinej,'all four roles preserved')
            bad=copy.deepcopy(joint);bad['observability']['inverse_catalog']['cutoff_exclusive']=127;j.write_text(json.dumps(bad));run(['--h8','--input',j],False)
    return json.loads(a.stdout)
def fixture():
    hyps=[{'id':'a','labels':{'mechanism':'direct','transport':'one','acquisition':'a','sign':'+'},
           'predictions':{'x':p('0.1','0.1',outer=['0','1']),'y':p('0','1')}},
          {'id':'b','labels':{'mechanism':'alias','transport':'one','acquisition':'a','sign':'+'},
           'predictions':{'x':p('0','1','fast_outer_envelope'),'y':p(0,1,'fast_outer_envelope')}},
          {'id':'c','labels':{'mechanism':'other','transport':'two','acquisition':'b','sign':'-'},
           'predictions':{'x':p(.1,.1,'robust_exact')}}]
    return req(hyps,{'x':obs('0.1','0.1'),'y':obs(1,1)},[coord('x','micro'),coord('y','macro')],[{'id':'micro','coordinates':['x'],'extends':[]},{'id':'all','coordinates':['y'],'extends':['micro']}])
def bad_case(r,k):
    try:M.finite_inverse_catalog(r)
    except (ValueError,TypeError,KeyError,OverflowError):ck(True,k)
    else:raise AssertionError(k)
def structural():
    request=fixture();result=M.finite_inverse_catalog(request);allv=result['views']['all'];q=allv['questions']
    ck(allv['not_excluded_ids']==['a','b'] and allv['fully_tested_compatible_ids']==['a'],'closed exact equality and decimal binary distinction')
    ck(q['transport']['conditional_certificate']['answer']=='one' and q['mechanism']['conditional_certificate']['answer'] is None,'one question resolved another not')
    ck(result['certificate_contract']['declarations_independently_verified'] is False,'explicit not verified')
    ck(q['transport']['status']=='ABSTAIN_INCOMPLETE_SUPPORT','operational abstention separate')
    cc=copy.deepcopy(request);cc['catalog']['hypotheses'][0]['predictions']['x']=p(0,1,'fast_outer_envelope')
    ck(M.finite_inverse_catalog(cc)['views']['all']['questions']['transport']['conditional_certificate']['status']=='NO_EXACT_COMPATIBILITY_WITNESS','no witness no conclusion')
    cc=copy.deepcopy(request);cc['catalog']['hypotheses'][1]['predictions']={'x':p('0.1','0.1'),'y':p(1,1)}
    ck(M.finite_inverse_catalog(cc)['views']['all']['questions']['mechanism']['conditional_certificate']['status']=='CONDITIONAL_PROVEN_LABEL_AMBIGUITY','exact ambiguity')
    cc=copy.deepcopy(request);cc['observations']['x']=obs(8,8)
    ck(M.finite_inverse_catalog(cc)['views']['all']['questions']['mechanism']['conditional_certificate']['status']=='CONDITIONAL_CATALOG_REFUTED','U empty')
    for flag in FLAGS:
        cc=copy.deepcopy(request);cc['certificate_contract'][flag]=False;rr=M.finite_inverse_catalog(cc)
        ck(rr['views']['all']['questions']['transport']['conditional_certificate']['status']=='ABSTAIN_UNVALIDATED_DECLARATIONS','invalid guarantees block')
        if flag=='joint_cartesian_feasibility_declared':
            ck(rr['views']['all']['fully_tested_compatible_ids']==[] and 'c' in rr['views']['all']['excluded_ids'],'marginal disjoint safe but no joint witness')
        if flag=='observation_bounds_valid_declared':
            ck(rr['views']['all']['not_excluded_ids']==['a','b','c'],'invalid obs no prunes')
    cc=copy.deepcopy(request);cc['catalog']['frozen_before_observation_declared']=False
    ck(M.finite_inverse_catalog(cc)['views']['all']['questions']['transport']['conditional_certificate']['status']=='ABSTAIN_UNVALIDATED_DECLARATIONS','freeze blocked')
    cc=copy.deepcopy(request);cc['observations']['x']=obs(8,8,129)
    rr=M.finite_inverse_catalog(cc);ck(rr['views']['micro']['not_excluded_ids']==['a','b','c'] and rr['views']['all']['fully_tested_compatible_ids']==[],'unavailable no exclusion/witness')
    cc=copy.deepcopy(request);cc['observations']['x']['resolution_declared']=False
    ck(M.finite_inverse_catalog(cc)['views']['all']['fully_tested_compatible_ids']==[],'resolution missing no witness')
    for bad,k in [
        (lambda x:x['certificate_contract'].update(scope='PHYSICAL_CERTIFIED'), 'scope refused'),
        (lambda x:x['certificate_contract'].update(finite_catalog_scope_complete_declared=1),'boolean refused'),
        (lambda x:x['catalog']['hypotheses'][0]['predictions']['x'].update(outer_envelope={'provenance':'invalid','bounds':['0.10000000000000000001','1']}),'invalid exact outer inclusion'),
        (lambda x:x['catalog']['hypotheses'][0]['predictions']['x'].update(fidelity='unexamined'),'bound fidelity mismatch'),
        (lambda x:x['catalog']['hypotheses'][0]['predictions']['x'].pop('fidelity'),'missing fidelity'),
        (lambda x:x['catalog']['hypotheses'][0]['predictions']['x'].update(bounds=[float('nan'),1]),'NaN API'),
        (lambda x:x['catalog']['hypotheses'].append(copy.deepcopy(x['catalog']['hypotheses'][0])),'duplicate ID'),
        (lambda x:x.pop('certificate_contract'),'legacy refuses new keys'),
        (lambda x:x['catalog']['hypotheses'][0]['predictions']['x'].update(bounds=[1,0]),'inverted'),
    ]:
        cc=copy.deepcopy(request);bad(cc);bad_case(cc,k)
    cc=copy.deepcopy(request);cc['catalog']['hypotheses']=[{}]*8193;cc['questions']=[f'q{i}' for i in range(16)];cc['views']=cc['views'][:1]
    try:M.finite_inverse_catalog(cc)
    except ValueError as exc:ck('certificate projection output budget' in str(exc),'certificate specific projection cap')
    else:raise AssertionError('certificate specific projection cap')
    categorical=copy.deepcopy(request);categorical['coordinates'][0]['kind']='categorical';categorical['observations']['x'].pop('bounds');categorical['observations']['x']['categories']=['blue']
    for i,h in enumerate(categorical['catalog']['hypotheses']):
        z=h['predictions']['x'];z.pop('bounds');z.pop('outer_envelope',None);z['categories']=(['blue'] if i!=2 else ['red'])
        if i==0:z['outer_envelope']={'provenance':'declare superset','categories':['blue','red']}
    ck(M.finite_inverse_catalog(categorical)['views']['all']['not_excluded_ids']==['a','b'],'categorical envelope equality')
    categorical['catalog']['hypotheses'][0]['predictions']['x']['outer_envelope']['categories']=['red'];bad_case(categorical,'categorical invalid containment')
    # Qualified future probe counts only when entire certificate contract enabled.
    cc=copy.deepcopy(request);cc['coordinates'].append(coord('z','future'));cc['acquisition_candidates']=['z']
    cc['catalog']['hypotheses'][0]['predictions']['z']=p(0,0)
    cc['catalog']['hypotheses'][1]['predictions']['z']=p(2,3,'fast_outer_envelope')
    rr=M.finite_inverse_catalog(cc);ck(rr['acquisition_diagnostic']['views']['all']['candidates'][0]['disjoint_pairs']==1 and not rr['acquisition_diagnostic']['action_taken'],'qualified acquisition separated')
    cc['certificate_contract']['outer_envelopes_valid_declared']=False
    ck(M.finite_inverse_catalog(cc)['acquisition_diagnostic']['status']=='ABSTAIN_UNVALIDATED_DECLARATIONS','acquisition blocks invalid declarations')
    # Intentionally invalid physical catalogue: shared hidden instrument gain
    # substitutes the physical state. Logical conditional output must never
    # be marked as a verified physical answer, even on exact singleton.
    gaincase=req([
        {'id':'truth','labels':{'gain':'low'},'predictions':{'x':p(.64,.64)}},
        {'id':'alias','labels':{'gain':'high'},'predictions':{'x':p(1.44,1.44)}}],
        {'x':obs(1.44,1.44)},[coord('x','micro')],
        [{'id':'micro','coordinates':['x'],'extends':[]}],['gain'])
    g=M.finite_inverse_catalog(gaincase);gc=g['views']['micro']['questions']['gain']['conditional_certificate']
    ck(gc['answer']=='high' and not gc['physical_certification'] and g['certificate_contract']['declarations_independently_verified'] is False,
       'hidden gain outside declarations is not physical evidence')
    return request
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=H/'certificate_regression.json');args=ap.parse_args()
    summary={}
    for f in ('oscillation','convolution'):
        cnt=collections.Counter()
        for i in range(30):
            r0,r1,rf,exact,truth=generate(f,i);a=M.finite_inverse_catalog(r0);b=M.finite_inverse_catalog(r1);c=M.finite_inverse_catalog(rf)
            aa=oracle(r0,exact,a);bb=oracle(r1,exact,b);cc=oracle(rf,exact,c)
            for v in aa:
                L,E,U=aa[v];L2,E2,U2=bb[v];Lf,Ef,Uf=cc[v]
                ck(L<=L2<=Lf==Ef==Uf==E==E2<=U2<=U,'refinement monotonic bounded E')
                ck(truth in E,'nominal truth exact')
                for q,s in a['views'][v]['questions'].items():
                    x=s['conditional_certificate'];cnt[x['status']]+=1
                    if x['status']=='CONDITIONAL_UNIQUE_LABEL' and L!=U:cnt['unique_before_full_refinement']+=1
            perm=copy.deepcopy(r0);perm['questions'].reverse();perm['coordinates'].reverse();perm['views'].reverse();perm['catalog']['hypotheses'].reverse()
            ck(M.finite_inverse_catalog(perm)==a,'order deterministic')
            alt=copy.deepcopy(r0);alt['mc']['seed']=1200+i;alt['mc']['draws']=3
            ck(M.finite_inverse_catalog(alt)['views']==a['views'],'MC-independent logical result')
        summary[f]=dict(cnt)
    r=structural();out=run_cli(r,True);(H/'example_certificate_catalog.json').write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
    (H/'example_certificate_result.json').write_text(json.dumps(out,sort_keys=True,indent=2,allow_nan=False)+'\n')
    report={'candidate_sha256':hashlib.sha256(P.read_bytes()).hexdigest(),'assertions':sum(C.values()),'checks':dict(C),'new_worlds':60,'hypotheses_per_world':48,'world_summary':summary,'physical_qualification':False}
    args.output.write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
