import json,pathlib,csv,collections,numpy as np
P=pathlib.Path(__file__).resolve().parent
S=json.loads((P/'scores.json').read_text());fit=json.loads((P/'DEV_FIT.json').read_text());G={s:[json.loads(p.read_text()) for p in sorted((P/s).glob('*.json'))] for s in ('DEV','HELD')}
def write(name,rows):
 with open(P/name,'w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def b(n,lab,plan,name,seeds):
 q=[x['brier'] for x in S if x['n']==n and x['lab']==lab and x['plan']==plan and x['name']==name and x['seed'] in seeds and x['status']=='AVAILABLE']
 return float(np.mean(q)) if q else None
ori=[];fields=[];families=[]
for n in [64,128,256]:
 for lab in ['16','64','256']+(['chaos','complexity'] if n==128 else []):
  y=np.array([g['lab'][lab] for g in G['HELD']]);p=np.mean([g['lab'][lab] for g in G['DEV']])
  o={'n':n,'future_or_aux':lab,'held_positive':int(y.sum()),'held_total':len(y),'dev_prevalence':float(p),'constant_brier':float(np.mean((p-y)**2))}
  for plan in ['red','comp']:
   for mdl,seeds in [('L2_logistic',[-1]),('ET',[0,1,2])]:
    for name in ['simple','raw29','null29']:o[f'{plan}_{mdl}_{name}']=b(n,lab,plan,name,seeds)
  ori.append(o)
  for plan in ['red','comp']:
   for k,c in fit['field_contracts'].items():
    fields.append(dict(n=n,lab=lab,plan=plan,field=k,cls=c['class'],typed_family=c['typed_family'],unit=c['unit'],quantity=c['quantity_type'],L2_add=b(n,lab,plan,'add_'+k,[-1]),L2_remove=b(n,lab,plan,'remove_'+k,[-1])))
   for k in sorted(set(c['class'] for c in fit['field_contracts'].values())|set(c['typed_family'] for c in fit['field_contracts'].values())|set(fit['H'])):
    families.append(dict(n=n,lab=lab,plan=plan,family=k,L2_add=b(n,lab,plan,'add_'+k,[-1]),L2_remove=b(n,lab,plan,'remove_'+k,[-1]),ET_add=b(n,lab,plan,'add_'+k,[0,1,2]),ET_remove=b(n,lab,plan,'remove_'+k,[0,1,2])))
write('ORIENTATIONS.csv',ori);write('INDIVIDUAL_29.csv',fields);write('FAMILIES.csv',families)
avail=[]
for n in [64,128,256]:
 for c in ['x1','x2','y2']:
  for k in fit['field_contracts']:
   a=[g['batteries'][f'{n}/{c}'] for g in G['HELD']];avail.append(dict(n=n,channel=c,field=k,total=len(a),raw_available=sum(v['raw'][k] is not None for v in a),numeric_qualified=sum(v['qual'][k] is not None for v in a)))
write('AVAILABILITY.csv',avail)
summary={}
for split,gs in G.items():
 summary[split]={'groups':len(gs),'labels':{k:dict(collections.Counter(str(x['lab'][k]) for x in gs)) for k in ['16','64','256','chaos','complexity']},'warnings':sum(len(b['warn']) for g in gs for b in list(g['batteries'].values())+list(g['nulls'].values())),'status':dict(collections.Counter(b['status'] for g in gs for b in list(g['batteries'].values())+list(g['nulls'].values())))}
summary['prediction_count']=sum(len(x) for x in json.loads((P/'predictions.json').read_text()).values())
summary['constant_mean_Brier']=float(np.mean([x['constant_brier'] for x in ori if x['future_or_aux'] in ['16','64','256']]))
(P/'SUMMARY.json').write_text(json.dumps(summary,indent=2,sort_keys=True));print(json.dumps(summary,indent=2))
for o in ori:
 if o['future_or_aux'] in ['16','64','256']:print(o['n'],o['future_or_aux'],round(o['red_ET_simple']-o['comp_ET_simple'],4),round(o['comp_ET_simple']-o['comp_ET_raw29'],4),round(o['red_L2_logistic_simple']-o['comp_L2_logistic_simple'],4),round(o['comp_L2_logistic_simple']-o['comp_L2_logistic_raw29'],4))
