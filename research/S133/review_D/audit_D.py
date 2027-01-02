"""Independent S133-D exported model/gate/MC/spectral review. Optional actual F3 spots."""
import argparse,collections,hashlib,importlib.util,itertools,json,math,sys
from pathlib import Path
import numpy as np
from scipy.integrate import quad
C=collections.Counter()
def ck(v,k):assert bool(v),k;C[k]+=1
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def close(x,y,t=1e-13):return math.isclose(float(x),float(y),rel_tol=t,abs_tol=t)
def load(p,n):s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);sys.modules[n]=m;s.loader.exec_module(m);return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--D',type=Path,required=True);ap.add_argument('--core',type=Path,required=True);ap.add_argument('--out',type=Path,required=True);a=ap.parse_args()
 p=a.D/'public';pr=a.D/'private';z=np.load(pr/'raw.npz',allow_pickle=False)
 rows=json.loads((pr/'measurements.json').read_text());mod=json.loads((pr/'models.json').read_text());agg=json.loads((p/'aggregate.json').read_text());mc=json.loads((p/'conditional_mc.json').read_text());ms=json.loads((p/'measurement_summary.json').read_text())
 ck(sha(a.core)==ms['core_sha256']==mc['core_sha256']=='6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca','core_SHA')
 ck(sha(pr/'raw.npz')==ms['raw_sha256'] and sha(pr/'measurements.json')==ms['measurement_sha256'],'source_SHA')
 ck(len(rows)==192 and len(set(z['group']))==48,'group_count')
 ck(z['observed'].shape==(192,3,128),'scalar_budget')
 ck(z['observed'][:,:2].shape[-2:]==z['observed'][:,(0,2),:].shape[-2:]==(2,128),'matched_scalar_budget')
 S=['DEV','CAL','HELD','TRANSFER'];split_ix={s:np.where(z['split']==s)[0] for s in S};groups={s:set(z['group'][split_ix[s]]) for s in S}
 ck(all(len(v)==12 for v in groups.values()) and len(set.union(*groups.values()))==48,'group_split')
 ck(set(z['q'][split_ix['DEV']]).isdisjoint(z['q'][split_ix['TRANSFER']]),'q_transfer')
 ck(set(z['a'][split_ix['DEV']]).isdisjoint(z['a'][split_ix['TRANSFER']]),'a_transfer')
 ck(set(z['L'][split_ix['DEV']]).isdisjoint(z['L'][split_ix['TRANSFER']]),'L_transfer')
 raw_alias=0;target_effect=0;sensor_effect=0;min_discrete_different=0;fs=collections.Counter();bs=collections.Counter();ixmap={};cache_count=0
 m_mom={(v['group'],v['T']):v for v in mc['moments']};max_mom_err=0;max_rate_err=0;max_integral_err=0
 for g in range(48):
  ii=np.where(z['group']==g)[0];ck(len(ii)==4,'group_worlds')
  ix={(int(z['T'][i]),int(z['S'][i])):int(i) for i in ii};ixmap[g]=ix
  ck(set(ix)==set(itertools.product((0,1),repeat=2)),'potential_outcome_grid')
  for k in ('q','L','dt','floor','resolution','context','split'):ck(len(set(z[k][ii]))==1,'matched_context')
  A0,A1,B0,B1=(ix[k] for k in ((0,0),(0,1),(1,0),(1,1)))
  ck(np.array_equal(z['observed'][A0,:2],z['observed'][B1,:2]) and np.array_equal(z['observed'][A1,:2],z['observed'][B0,:2]),'alias_raw_red')
  ck(z['label'][A0]!=z['label'][B1] and z['label'][A1]!=z['label'][B0],'opposed_truth_same_passive')
  raw_alias+=2
  ck(z['label'][A0]==z['label'][A1] and z['label'][B0]==z['label'][B1],'sensor_truth_invariant');sensor_effect+=2
  ck(z['label'][A0]<z['label'][B0] and z['label'][A1]<z['label'][B1],'target_truth_effect');target_effect+=2
  ck(np.array_equal(z['observed'][A0,2],z['observed'][A1,2]) and np.array_equal(z['observed'][B0,2],z['observed'][B1,2]),'pulse_invariant_sensor')
  if z['rates'][A0].min()!=z['rates'][B0].min():min_discrete_different+=1
  for T in (0,1):
   i=ix[T,0];d,b,aa,q=float(z['D'][i]),float(z['beta'][i]),float(z['a'][i]),float(z['q'][i]);L=int(z['L'][i]);floor=float(z['floor'][i]);r=(d+b)/aa
   ck(close(r,z['r'][i]),'r_exact');ck(int(np.sign(r-(q+1)))+1==z['label'][i],'relative_limiting_label')
   rates=np.array([floor+(L**(-(d+b))+(1-L**(-(d+b)))*(j+.5)/64)**(aa/(d+b))-L**(-aa) for j in range(64)])
   max_rate_err=max(max_rate_err,float(max(abs(rates-z['rates'][i]))));ck(np.allclose(rates,z['rates'][i],atol=2e-15,rtol=1e-14),'quantile_rates');ck(np.all(rates>0),'finite_positive_rates')
   value=math.gamma(q+1)*math.fsum(float(x)**(-q-1) for x in rates)/64
   reference=m_mom[g,T];max_mom_err=max(max_mom_err,abs(value-reference['finite_moment'])/value);ck(close(value,reference['finite_moment'],1e-12),'finite_gamma_moment')
   # Independent log-time quadrature over finite model response.
   integ=quad(lambda u: math.exp((q+1)*u)*math.fsum(math.exp(-math.exp(u)*v) for v in rates)/64,-40,math.log(160/floor),epsabs=1e-10,epsrel=1e-10,limit=120)[0]
   max_integral_err=max(max_integral_err,abs(integ-value)/value);ck(abs(integ-value)/value<1e-8,'independent_log_integral')
   ck(close((q+1)*aa-b,reference['reference_D']),'conditional_reference')
  cache=set()
  for i in ii:
   row=rows[i];ck(row['record']==i and row['group']==g and row['label']==int(z['label'][i]),'measurement_index')
   ck(z['O'][i]==(z['T'][i]^z['S'][i]),'passive_observation_bank')
   ck(z['pulse_target'][i]==(1-z['T'][i] if row['context']=='hidden_pulse_swap' else z['T'][i]),'targeting')
   if row['resolution']:ck(np.allclose(z['observed'][i]/row['resolution'],np.rint(z['observed'][i]/row['resolution']),atol=1e-11),'declared_quantization')
   for slot,role in enumerate(('RAW','RED','PULSE')):
    for n in (48,80,128):
     b=row['views'][role][str(n)];x=z['observed'][i,slot,:n]
     cache.add((x.tobytes(),row['resolution'],row['dt'],role=='PULSE',row['q']))
     ck(len(b['fields'])==29,'29_registry')
     bs[(row['split'],row['context'],role,str(n),b['status'])]+=1
     for f,v in b['fields'].items():
      fs[(row['split'],row['context'],role,str(n),f,v['status'])]+=1
      ck(v['value'] is None or isinstance(v['value'],str) or math.isfinite(v['value']),'field_finite')
  cache_count+=len(cache)
 ck(cache_count==ms['actual_f3_calls']==864,'actual_deduplicated_calls')
 ck({'|'.join(k):v for k,v in fs.items()}==ms['field_status'],'field_status_summary');ck({'|'.join(k):v for k,v in bs.items()}==ms['battery_status'],'battery_status_summary')
 ck(sum(fs.values())==ms['slots']==50112,'slot_count')
 # Actual F3 representative 16 independent requests, four splits and varying role/scale.
 core=load(a.core,'s133_D_ind_core');reg=core.h8_registry()['fields'];examples=0
 for g in (0,12,24,36,37,38,39,47):
  i=ixmap[g][0,0];r=rows[i]
  for vi,role,n in ((0,'RAW',48),(2,'PULSE',128)):
   b=core.s57_qualified_battery(z['observed'][i,vi,:n],backend='f3',order='ordered_time',dt=r['dt'],resolution=r['resolution'] or None,clock_provenance='synthetic declared point cadence; not physical sensor clock')
   ref=r['views'][role][str(n)];ck(b['status']==ref['status'],'F3_status')
   for f,v in b['fields'].items():
    o=ref['fields'][f];ck(v['status']==o['status'] and v['unit']==o['unit'] and reg[f]['h8_class']==o['class'],'F3_field_contract')
    ck(core.clean_json(v['value'])==o['value'],'F3_value_exact')
   examples+=1
 # All 214 probability vectors per split, no refit; independent Brier/confusion/aliased output.
 ck(len(mod['models'])==107 and mod['fits']==214,'model_count')
 y=z['label'];packs={'RAW':('RAW',),'RED':('RAW','RED'),'PULSE':('RAW','PULSE')};Q={k:np.array([all(any(b['status']!='REFUSED_PREFLIGHT' for b in row['views'][ro].values()) for ro in roles) for row in rows]) for k,roles in packs.items()}
 alias_prob=0
 for name,dd in mod['models'].items():
  pack=name.split('_')[0]
  for typ,mm in dd.items():
   for s in ('CAL','HELD','TRANSFER'):
    i=split_ix[s];q=Q[pack][i];pp=np.array(mm[s]['probabilities']);ck(pp.shape==(48,3) and np.all(pp>=0) and np.allclose(pp.sum(1),1),'probability_normalized')
    yt=y[i][q];p0=pp[q];loss=np.sum((p0-np.eye(3)[yt])**2,axis=1)/3;pred=p0.argmax(1)
    cm=[[int(sum((yt==a0)&(pred==a1))) for a1 in range(3)] for a0 in range(3)]
    q0=agg['all_modes'][name][typ][s]
    ck(close(loss.mean(),mm[s]['Brier']) and close(loss.mean(),q0['Brier']),'Brier');ck(q0['confusion']==mm[s]['confusion']==cm,'confusion');ck(close(np.mean(pred==yt),q0['accuracy']) and close(q.mean(),q0['coverage']) and q0['qualified']==q.sum(),'accuracy_coverage')
    if pack in ('RAW','RED'):
     idx={j:k for k,j in enumerate(i)}
     for g in groups[s]:
      ix=ixmap[g]
      for t0,t1 in (((0,0),(1,1)),((0,1),(1,0))):
       ck(np.array_equal(pp[idx[ix[t0]]],pp[idx[ix[t1]]]),'model_alias');alias_prob+=1
 ck(agg['chosen_CAL']==mod['chosen_CAL'],'chosen_match')
 for typ in ('LR','ET'):
  ck(mod['chosen_CAL'][typ]==min([k for k in mod['models'] if k.startswith(('PULSE_IND_','PULSE_FAM_'))],key=lambda k:(mod['models'][k][typ]['CAL']['Brier'],k)),'CAL_selection')
 held=split_ix['HELD'];gates={}
 for key,rec in mod['gates'].items():
  x1,x2=key.split('->');valid=Q[x1.split('_')[0]][held]&Q[x2.split('_')[0]][held];result={}
  for typ in ('LR','ET'):
   loss=[]
   for k in (x1,x2):
    pp=np.array(mod['models'][k][typ]['HELD']['probabilities']);loss.append(np.sum((pp-np.eye(3)[y[held]])**2,1)/3)
   d=loss[0]-loss[1];gg=sorted(set(z['group'][held][valid]));v=np.array([d[(z['group'][held]==g)&valid].mean() for g in gg]);bs=np.random.default_rng(1330208).integers(0,len(v),(4000,len(v)));ci=np.quantile(v[bs].mean(1),[.05/16,1-.05/16]);r=rec[typ]
   ck(close(v.mean(),r['gain']) and np.allclose(ci,r['bounds'],atol=1e-14,rtol=0),'gate_bootstrap');ck(r['common_qualified']==valid.sum() and r['paired_groups']==len(gg) and r['passes']==(ci[0]>0),'gate_condition')
   result[typ]=bool(ci[0]>0)
  ck(rec['joint']==all(result.values())==agg['gates'][key]['joint'],'joint_gate');gates[key]=result
 # Independent C7 descriptive max thresholds and counts, no physical calibration.
 names=list(rows[0]['views']['RAW']['48']['fields']);levels=(48,80,128);thresholds={};ncal=collections.Counter();counts=collections.Counter()
 def val(i,role,n,k):
  f=rows[i]['views'][role][str(n)]['fields'][k];return f['value'] if f['status'].startswith('AVAILABLE') else None
 def numeric(x):return type(x) in (int,float) and math.isfinite(x)
 for g in sorted(groups['DEV']):
  for O in (0,1):
   i=ixmap[g][0,O]
   for n,k in itertools.product(levels,names):
    b,c=val(i,'RAW',n,k),val(i,'RED',n,k)
    if numeric(b) and numeric(c):
     thresholds[n,k]=max(abs(c-b),thresholds.get((n,k),0));ncal[n,k]+=1
 for k,v in thresholds.items():ck(agg['null_DEV_thresholds']['|'.join(map(str,k))]=={'threshold':v,'n_available':ncal[k]},'C7_threshold')
 for s in S:
  for g in sorted(groups[s]):
   for O in (0,1):
    i=ixmap[g][0,O]
    for n,k in itertools.product(levels,names):
     b,c=val(i,'RAW',n,k),val(i,'RED',n,k)
     flag='EXCEED' if numeric(b) and numeric(c) and (n,k) in thresholds and abs(c-b)>thresholds[n,k] else 'WITHIN' if numeric(b) and numeric(c) and (n,k) in thresholds else 'UNQUALIFIED_OR_CATEGORY'
     counts[s,str(n),k,flag]+=1
 ck({'|'.join(k):v for k,v in counts.items()}==agg['null_counts'],'C7_counts')
 # Exact MC row draws and causal simulator effects, not measurements.
 rng=np.random.default_rng(1330211);mc_miss=collections.Counter();false=0
 for i,item in enumerate(mc['cases']):
  T,S0,O=int(z['T'][i]),int(z['S'][i]),int(z['O'][i]);pulse=int(z['pulse_target'][i]);ck(item['world']==f'T{T}S{S0}' and item['group']==int(z['group'][i]),'MC_case_order')
  names=[f'T{t}S{s}' for t,s in itertools.product((0,1),repeat=2)];exact=[f'T{t}S{s}' for t,s in itertools.product((0,1),repeat=2) if t^s==O];joint=[n for n in exact if int(n[1])==pulse]
  ck(item['raw_exact_ids']==exact and item['joint_exact_ids']==joint and len(exact)==2 and len(joint)==1,'exact_MC_sets')
  correct=f'T{T}S{S0}' in joint;ck(item['truth_in_joint']==correct,'MC_truth');false+=not correct
  for x in item['MC']:
   draws=x['draws'];sample=rng.integers(0,4,size=draws);nn=collections.Counter(names[j] for j in sample);rc=[nn[n] for n in exact];jc=[nn[n] for n in joint]
   ck(rc==x['raw_member_counts'] and jc==x['joint_member_counts'],'MC_draw_counts')
   ck(x['fraction_of_catalog_draws_raw']==sum(rc)/draws and x['fraction_of_catalog_draws_joint']==sum(jc)/draws,'MC_fraction')
   mc_miss[str(draws)+'_raw']+=any(v==0 for v in rc);mc_miss[str(draws)+'_joint']+=any(v==0 for v in jc)
 ck(false==16,'false_singletons')
 for s in ('DEV','CAL','HELD','TRANSFER'):
  d=np.array([int(z['label'][ixmap[g][1,1]]-z['label'][ixmap[g][0,0]]) for g in sorted(groups[s])],float);bs=rng.integers(len(d),size=(4000,len(d)));r=mc['interventions'][s];ci=np.quantile(d[bs].mean(1),[.025,.975])
  ck(close(d.mean(),r['target_toggle_mean_label_delta']) and np.allclose(ci,r['group_bootstrap_interval'],atol=1e-15),'simulator_intervention_bootstrap')
  ck(r['sensor_toggle_physical_label_delta']==0 and r['target_toggle_observed_bank_delta_at_S_normal']==1 and r['target_toggle_observed_bank_delta_at_S_swap']==-1 and r['sensor_toggle_observed_bank_delta_at_T_A']==1 and r['sensor_toggle_observed_bank_delta_at_T_B']==-1,'intervention_directions')
 out=dict(assertions=sum(C.values()),checks=dict(C),F3_spot_batteries=examples,physical_moments=96,max_rate_error=max_rate_err,max_moment_relerr=max_mom_err,max_independent_log_integral_relerr=max_integral_err,minimum_discrete_rate_differs_groups=min_discrete_different,raw_red_alias_pairs=raw_alias,model_alias_pairs=alias_prob,simulator_target_effect_pairs=target_effect,simulator_sensor_invariant_pairs=sensor_effect,gates=gates,MC_miss=dict(mc_miss),false_singletons=false,scope='Synthetic finite model only; no classifier refit; F3 representative exact calls, all stored field/status counts, probabilities and exact MC sample counts checked.')
 a.out.write_text(json.dumps(out,sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
