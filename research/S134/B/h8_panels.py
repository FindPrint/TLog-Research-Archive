"""Actual H8 multi-flux panel route with explicit right-aligned window semantics."""
import argparse,hashlib,importlib.util,json,math,sys
from pathlib import Path
import numpy as np
def main():
 p=argparse.ArgumentParser();p.add_argument('core',type=Path);p.add_argument('raw',type=Path);p.add_argument('measurements',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
 spec=importlib.util.spec_from_file_location('s134_panel_core',str(a.core));c=importlib.util.module_from_spec(spec);sys.modules[spec.name]=c;spec.loader.exec_module(c)
 z=np.load(a.raw,allow_pickle=False);rows=json.loads(a.measurements.read_text());cases=[];checks=0
 def ck(v):
  nonlocal checks
  assert v;checks+=1
 for g in (0,20):
  for i in np.where(z['group']==g)[0]:
   x=z['observed'][i];axis=list(range(128));group=f'fixture-group-{g}'
   for panel in (list(range(8)),[0,1,2,8,9]):
    names=['x'+str(k) for k in panel];members=[]
    for k,name in zip(panel,names):
     m={'name':name,'values':x[:,k].tolist(),'axis':axis,'axis_unit':'slot','axis_provenance':'declared synthetic acquisition clock','source':'synthetic observed role','group':group,'value_unit':'arbitrary','available_at_exclusive':list(range(1,129)),'acquisition_id':name}
     if float(z['quant'][i]):m['resolution']=float(z['quant'][i])
     members.append(m)
    req={'schema':'tlog-h8-multiflux-v1','axis':axis,'axis_kind':'time','axis_unit':'slot','axis_provenance':'declared synthetic acquisition clock','expected_step':1,'group':group,'order':'ordered','backend':'f3','cutoff':128,
         'roles':{'axis':'x0','target':'x1','controls':['x2'],'fluxes':names[3:]},
         'windows':[{'name':'micro','start':80,'stop':128},{'name':'meso','start':48,'stop':128},{'name':'macro','start':0,'stop':128}],
         'profile_pairs':[{'from_role':'x0','from_field':'Higuchi','to_role':'x1','to_field':'TwoNN'},{'from_role':'x1','from_field':'TwoNN','to_role':'x0','to_field':'Higuchi'}],
         'members':members}
    out=c.h8_multiflux_analyze(req)
    ck(out['status']=='AVAILABLE_JOINT_DESCRIPTIVE_ONLY');ck(len(out['role_reports'])==len(names));ck(len(out["signed_profiles"])==3*len(names)*29)
    macro=0
    for name in names:
     w=out['role_reports'][name]['analysis']['windows'];ck(len(w)==3)
     ck(all(len(v['representations']['raw']['fields'])==29 for v in w))
     bb=w[-1]['representations']['raw']['fields'];ref=rows[i]['views'][name]['128']['fields']
     for f in ref:
      field=bb[f];ck(field['status']==ref[f]['status']);v=field['value'];expected=ref[f]['value']
      ck(v==expected or (isinstance(v,(int,float)) and isinstance(expected,(int,float)) and math.isclose(v,expected,rel_tol=1e-14,abs_tol=1e-14)));macro+=1
    cases.append({'group':int(g),'record':int(i),'roles':names,'status':out['status'],'profiles':len(out['signed_profiles']),'macro_values_compared':macro,'scope':'panel only, right-aligned H8 windows; primary prefix macro identical'})
 # Explicit mismatch: does not infer joint alignment from equal values.
 import copy
 bad=copy.deepcopy(req);bad['members'][-1]['axis'][-1]+=1
 res=c.h8_multiflux_analyze(bad);ck(res['status']=='REFUSED_JOINT_SUPPORT' and not res['role_reports'])
 future=copy.deepcopy(req);future['members'][-1]['available_at_exclusive'][-1]=129;future['members'][-1]['values'][-1]='UNAVAILABLE_FUTURE'
 res=c.h8_multiflux_analyze(future);ck(res['status']=='REFUSED_JOINT_SUPPORT' and not res['role_reports'] and 'UNAVAILABLE_FUTURE' not in json.dumps(res))
 # Explicit ten-role refusal: H8 contract max8. Do not try bypass.
 req['roles']['fluxes']=['x'+str(j) for j in range(3,10)]
 try:c.h8_multiflux_analyze(req)
 except ValueError:ck(True)
 else:ck(False)
 a.output.write_text(json.dumps({'all_passed':True,'assertions':checks,'cases':cases,'scope':'actual H8 panel entry point, not a single 10-role report'},sort_keys=True,indent=2)+'\n')
if __name__=='__main__':main()
