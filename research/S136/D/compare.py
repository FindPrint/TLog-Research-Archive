import json,pathlib,sys
j=json.loads(pathlib.Path(sys.argv[1]).read_text()); m=j['metrics'];out={};checks=0
for family in ('C2','C3','C5','C6','29','C2+C6'):
 rows=[]
 for h in (0,10,30):
  for model in ('Ridge','ExtraTrees','KNN'):
   base=m[f'{h}|PHYS_BASE|{model}'];plus=m[f'{h}|BASE+{family}|{model}']
   assert base['records']==plus['records'];checks+=1
   rows.append({'horizon_s':h,'model':model,'base_MAE':base['MAE'],'new_MAE':plus['MAE'],'relative_MAE_gain':(base['MAE']-plus['MAE'])/base['MAE'],'base_RMSE':base['RMSE'],'new_RMSE':plus['RMSE']})
 out[family]={'MAE_improved':sum(r['new_MAE']<r['base_MAE'] for r in rows),'MAE_and_RMSE_improved':sum(r['new_MAE']<r['base_MAE'] and r['new_RMSE']<r['base_RMSE'] for r in rows),'comparisons':rows}
# No selection of model for deployment; describe minimum only, held scores already consumed.
best={}
for h in (0,10,30):
 sub=[(k,v) for k,v in m.items() if k.startswith(f'{h}|')]
 best[str(h)]={'descriptive_min_MAE':min(sub,key=lambda kv:kv[1]['MAE'])[0],'best_MAE':min(v['MAE'] for k,v in sub),'base_min_MAE':min(v['MAE'] for k,v in sub if '|BASE+' not in k),'raw_ambient_MAE':m[f'{h}|RAW_AMBIENT|none']['MAE']}
pathlib.Path(sys.argv[2]).write_text(json.dumps({'assertions':checks,'contrasts':out,'descriptive_held_minima_not_model_selection':best},sort_keys=True,indent=2)+'\n')
