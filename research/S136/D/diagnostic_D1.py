"""Exploratory mechanism inspection after score, DEV only. No new fitted predictor."""
import pathlib,sys,json,zipfile,re,collections
import numpy as np,pandas as pd
zpath=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2]);a=[];checks=0
with zipfile.ZipFile(zpath) as z:
 for n in sorted(z.namelist()):
  if not n.endswith('.csv'):continue
  base=pathlib.Path(n).name; m=re.fullmatch(r'(850|940)nm_(10|15)mm_(\d+)mA_run([1-5])\.csv',base);assert m
  w,d,i,r=map(int,m.groups())
  if r>3 or base=='850nm_10mm_30mA_run1.csv':continue
  with z.open(n) as f: df=pd.read_csv(f,usecols=['Time_s','Iled_mA','Uled_V','T_amb','T_target_raw'])
  x=df[['Iled_mA','Uled_V','T_amb']].to_numpy(float)[:129];t=df.Time_s.to_numpy(float);y=df.T_target_raw.to_numpy(float)
  assert len(t)>=159 and np.array_equal(t[:159],np.arange(159));checks+=1
  p=x[:,0]*x[:,1];area={10:160.21,15:358.13}[d]
  row=[w,d,i, float(np.mean(p[1:])),float(np.mean(p[1:])/area),float(np.std(p[1:])/max(abs(np.mean(p[1:])),1e-12)),float(np.std(x[1:,2])),float(y[128]-x[128,2]),float(y[158]-x[128,2]),float(np.std(x[1:,0])),float(np.std(x[1:,1]))]
  a.append(row)
a=np.array(a);assert len(a)==83;checks+=1
m={}
for w in (850,940):
 for d in (10,15):
  b=a[(a[:,0]==w)&(a[:,1]==d)];assert len(b)>=20;checks+=1
  p=b[:,4];r=b[:,7];s=b[:,8]
  m[f'{w}nm_{d}mm']={'runs':len(b),'pearson_power_density_target_rise_t128':float(np.corrcoef(p,r)[0,1]),'pearson_power_density_target_rise_t158':float(np.corrcoef(p,s)[0,1]),'electrical_power_relative_std_median':float(np.median(b[:,5])),'ambient_std_C_median':float(np.median(b[:,6])),'current_std_mA_median':float(np.median(b[:,9])),'voltage_std_V_median':float(np.median(b[:,10]))}
out.write_text(json.dumps({'status':'post-score DEV-only descriptive diagnostic; no causal or thermal absorbed power attribution','assertions':checks,'aggregates':m},sort_keys=True,indent=2)+'\n')
