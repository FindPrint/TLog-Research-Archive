"""Independent DEV provenance/compact visual fixture audit, not scientific validation."""
import argparse,json,hashlib,sys
from pathlib import Path
import numpy as np
from common_audit import sha,load,close,audit_zip
from audit_C import val,residual
import xml.etree.ElementTree as ET
from PIL import Image
def main(b):
 f=b/'F';inp=f/'inputs';manifest=load(inp/'sources.json')
 for k,v in manifest.items():assert 'held' not in k.lower() and sha((b/k).read_bytes())==v
 A=load(b/'A/dev/groups.json');a=load(inp/'A_boundary.json');assert len(a)==len(A)==40
 count=0
 for actual,expected in zip(a,A):
  assert actual['seed']==expected['seed'];rows=[v for v in expected['views'] if v['n'] in [419,420,421,422,768]]
  assert len(rows)==len(actual['views'])==5
  for r,v in zip(actual['views'],rows):
   checks={'n':v['n'],'hist':v['original']['hist_actual'],'rev':v['orders']['reverse']['hist_actual'],'perm':v['orders']['permute']['hist_actual'],'canon':v['original']['canon_std_pool'],'canon_rev':v['orders']['reverse']['canon_std_pool'],'canon_perm':v['orders']['permute']['canon_std_pool']}
   assert r==checks;count+=7
 B=load(b/'B/dev/groups.json')[0];p=load(b/'B/protocol.json');z=load(inp/'B_scale.json')
 assert set(z)=={'order','source','units','interpretation','quantity','L','local','reference','log_Q_over_R'}
 close(z['L'],np.exp(p['support_t_log_L_over_L0']));close(z['local'],B['support_dq']);close(z['reference'],B['support_dr']);close(z['log_Q_over_R'],np.array(B['support_log_q'])-B['support_log_r'])
 assert 'DEV' in z['source'] and z['interpretation']=='DESCRIPTIVE_ONLY'
 g=load(b/'C/DEV.json')[0];fit=load(b/'C/fit.json');keys=fit['keys'];ds=[];rs=[]
 for w,v in zip([64,128,256],g['cases'][0]['views']):
  a,b0=[np.array([[val(k,v[ch][k],True) for k in keys]]) for ch in ('a','b')]
  d,r=residual(a,b0,np.array([g['ctx']]),fit['meta'][str(w)]['cond']);ds.append(d[0]);rs.append(r[0])
 for nm,M in [('signed',ds),('conditional',rs)]:
  q=load(inp/f'C_{nm}.json');assert q['columns']==keys and q['rows']==['w=64 slots','w=128 slots','w=256 slots']
  expected=np.asarray(M);close(expected,np.asarray(q['values'],float));assert np.array_equal(np.where(np.isfinite(expected),'AVAILABLE','UNAVAILABLE'),q['status'])
  assert q['C8_status']['provided']==g['c8'] and q['C7_status']['provided'] is None
  assert q['interpretation']=='DESCRIPTIVE_ONLY' and 'DEV' in q['source'];count+=expected.size*2
 D=load(b/'D/dev/groups.json');p=load(b/'D/PROTOCOL_D.json');z=load(inp/'D_flow.json');first=[next(g for g in D if (g['family'],g['D'])==(fam,d)) for fam in p['split']['DEV']['families'] for d in p['dimensions']]
 assert len(z)==len(first)==10
 for r,g in zip(z,first):
  assert all(r[k]==g[k] for k in ('D','family','group_id','initial_log_assay'))
  assert set(r)=={'D','family','group_id','initial_log_assay','scales'}
  for s0,s in zip(r['scales'],g['scales']):
   assert s0=={k:s[k] for k in ('b','assay_log_g','measured_tension')}|{'fluctuation':{k:s['fluctuation'][k] for k in ('mean','se','sample_n')}};count+=6
 ss=load(f/'gallery/summary.json')
 assert ss['A']=={'budgets':[419,420,421,422,768],'groups':40}
 for k,nm in [('C_signed','signed'),('C_conditional','conditional')]:
  q=load(inp/f'C_{nm}.json');n=sum(t=='AVAILABLE' for row in q['status'] for t in row)
  assert ss[k]['total_cells']==87 and ss[k]['available_cells']==n
 q=load(inp/'B_scale.json');t=np.log(q['L']);diff=np.array(q['local'])-q['reference'];close(ss['B_scale']['delta'],diff);close(ss['B_scale']['integral'],np.r_[0,np.cumsum(np.diff(t)*(diff[:-1]+diff[1:])*.5)])
 q=load(f/'gallery/fixture_ordered_input.json');t=np.array(q['t']);x=np.array(q['values'],float);ad=np.isfinite(x);ext=ss['fixture_ordered'];assert ext['adjacent_pairs']==np.count_nonzero(ad[:-1]&ad[1:]) and ext['n_finite']==int(ad.sum()) and ext['n_raw']==len(x)
 i=0
 for w in q['windows']:
  for e in range(w-1,len(x),q['step']):
   h=ext['windows'][i];i+=1;assert h['start']==t[e-w+1] and h['end']==t[e] and h['n']==w
   v=x[e+1-w:e+1];ts=t[e+1-w:e+1];dt=np.diff(ts);complete=np.isfinite(v).all()
   if not complete:assert h['peak'] is None and h['status']=='MISSING'
   elif np.allclose(dt,dt[0],rtol=1e-9,atol=0):
    z=(v-v.mean())*np.hanning(w);mag=np.abs(np.fft.rfft(z));mag[0]=0
    if mag.max()>0:close(h['peak'],np.argmax(mag)/(w*dt[0]));assert h['status']=='DESCRIPTIVE'
    else:assert h['peak'] is None
   else:assert h['peak'] is None
 assert i==len(ext['windows'])
 q=load(f/'gallery/fixture_unordered_input.json');v=np.asarray(q['values'],dtype='<f8');rows=np.array(sorted(map(tuple,v)),dtype='<f8');cap=min(len(rows),q['max_points']);rng=np.random.Generator(np.random.PCG64(q['seed']));ix=np.sort(rng.choice(len(rows),cap,replace=False)) if cap<len(rows) else np.arange(cap);chosen=rows[ix]
 eu=ss['fixture_unordered'];assert eu['retained_hash']==sha(chosen.tobytes()) and eu['retained_n']==cap and eu['nominal_n']==len(rows) and eu['duplicate_retained']==cap-len(np.unique(chosen,axis=0)) and eu['n_eff'] is None
 count+=i*5+18
 png=sorted((f/'gallery').glob('*.png'));svg=sorted((f/'gallery').glob('*.svg'))
 assert len(png)==len(svg)==8 and [p.stem for p in png]==[p.stem for p in svg]
 for p in png:
  with Image.open(p) as im:im.verify()
 for p in svg:
  root=ET.parse(p).getroot();assert root.tag.endswith('svg');assert not any(x.tag.endswith('script') for x in root.iter())
 return dict(provenance_files=len(manifest),sample_assertions=count+19,images_checked=16,archive=audit_zip(f/'S80_F_Multiscale_Visual_Prototype_Public.zip'),scope='DEV-only A/B/C/D compact rows, exact provenance and no target labels in specified extract; F visualization is deterministic representation, no causal/new physical inference.')
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--campaign-root',type=Path,required=True);print(json.dumps(main(p.parse_args().campaign_root),indent=2))
