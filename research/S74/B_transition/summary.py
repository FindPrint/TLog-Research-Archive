import json,pathlib,csv,collections,numpy as np
P=pathlib.Path(__file__).resolve().parent
S=json.loads((P/'scores.json').read_text());fit=json.loads((P/'DEV_FIT.json').read_text());G={s:[json.loads(p.read_text()) for p in sorted((P/s).glob('*.json'))] for s in ('DEV','HELD')}
def write(name,rows):
 with open(P/name,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def b(n,lab,name,seeds):
 q=[x['brier'] for x in S if x['n']==n and x['lab']==lab and x['name']==name and x['seed'] in seeds and x['status']=='AVAILABLE'];return float(np.mean(q)) if q else None
ori=[];fields=[];families=[]
for n in [64,128,256]:
 for lab in ['64','128','256']+(['slow'] if n==128 else []):
  y=np.array([g['lab'][lab] for g in G['HELD']]);p=np.mean([g['lab'][lab] for g in G['DEV']]);o={'n':n,'lab':lab,'held_positive':int(y.sum()),'held_total':len(y),'dev_prevalence':float(p),'constant_brier':float(np.mean((p-y)**2))}
  for mdl,seeds in [('L2',[-1]),('ET',[0,1,2])]:
   for name in ['simple','raw29','direct','direct29','H7_C3','H7_C4','H7_C3C4','H7_C1']:o[f'{mdl}_{name}']=b(n,lab,name,seeds)
  ori.append(o)
  for k,c in fit['field_contracts'].items():fields.append(dict(n=n,lab=lab,field=k,cls=c['class'],typed_family=c['typed_family'],unit=c['unit'],quantity=c['quantity_type'],L2_add=b(n,lab,'add_'+k,[-1]),L2_remove=b(n,lab,'remove_'+k,[-1])))
  for k in sorted(set(c['class'] for c in fit['field_contracts'].values())|set(c['typed_family'] for c in fit['field_contracts'].values())):
   families.append(dict(n=n,lab=lab,family=k,L2_add=b(n,lab,'add_'+k,[-1]),L2_remove=b(n,lab,'remove_'+k,[-1]),ET_add=b(n,lab,'add_'+k,[0,1,2]),ET_remove=b(n,lab,'remove_'+k,[0,1,2])))
write('ORIENTATIONS.csv',ori);write('INDIVIDUAL_29.csv',fields);write('FAMILIES.csv',families)
# same-field paired before/around/after only; medians never cross estimator types
phase=[]
for j in range(6):
 q=[g for g in G['HELD'] if g['j']==j]
 for k,c in fit['field_contracts'].items():
  row={'family':j,'field':k,'class':c['class'],'unit':c['unit'],'quantity':c['quantity_type'],'event_type':'real' if j<3 else 'pseudo'}
  for name in ['before','around','after']:
   v=[g['batteries'][name]['raw'][k] for g in q];z=[x for x in v if isinstance(x,(float,int))];row[f'{name}_available']=sum(x is not None for x in v);row[f'{name}_median']=float(np.median(z)) if z else None
  for name in ['around','after']:
   d=[g['batteries'][name]['raw'][k]-g['batteries']['before']['raw'][k] for g in q if isinstance(g['batteries'][name]['raw'][k],(int,float)) and isinstance(g['batteries']['before']['raw'][k],(int,float))]
   row[f'{name}_paired_n']=len(d);row[f'{name}_delta_median']=float(np.median(d)) if d else None
  phase.append(row)
write('BEFORE_AROUND_AFTER.csv',phase)
summary={}
for split,gs in G.items():
 summary[split]={'groups':len(gs),'labels':{k:dict(collections.Counter(str(x['lab'][k]) for x in gs)) for k in ['64','128','256','slow']},'warnings':sum(len(b['warn']) for g in gs for b in g['batteries'].values()),'status':dict(collections.Counter(b['status'] for g in gs for b in g['batteries'].values()))}
summary['prediction_count']=sum(len(x) for x in json.loads((P/'predictions.json').read_text()).values())
summary['family_phys']={}
for j in range(6):
 q=[x for x in G['HELD'] if x['j']==j];rat=[x['slow_ratio'] for x in q];acf=[x['batteries']['around']['simple'][7]-x['batteries']['before']['simple'][7] for x in q]
 summary['family_phys'][str(j)]={'tau_ratio_min':min(rat),'tau_ratio_max':max(rat),'acf_delta_median':float(np.median(acf)),'acf_increase_count':sum(x>0 for x in acf),'state_crossings':sum(x['actual_state_crossing'] is not None for x in q)}
 if j==1:
  a=[x['physical'][255][4]/x['physical'][0][4] for x in q];summary['family_phys'][str(j)]['DC_chi_ratio_range']=[min(a),max(a)]
(P/'SUMMARY.json').write_text(json.dumps(summary,indent=2,sort_keys=True));print(json.dumps(summary,indent=2))
