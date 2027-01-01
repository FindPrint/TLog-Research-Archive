"""Independent 29-value/support replay and geometric support audit."""
import bridge as b
import json,gzip,collections,math,warnings
from concurrent.futures import ProcessPoolExecutor
H=b.H
I=json.loads((H/'profile_index.json').read_text());R=json.loads(gzip.decompress((H/'batteries.json.gz').read_bytes()));OUT=json.loads((H/'results.json').read_text())
def work(i):
 D,l,k,n,mode=i['key'];v=b.values(D,l,k,n,mode)
 h=b.sha(mode.encode()+v.astype('<f8').tobytes());assert h==i['hash']
 with warnings.catch_warnings():
  warnings.simplefilter('ignore')
  r=b.core.s57_qualified_battery(v,backend='f3',order='undeclared' if mode=='space' else 'ordered_time',dt=None if mode=='space' else .125,clock_provenance=None if mode=='space' else 'exact synthetic temporal mesh')
 vals={}
 for f,z in r['fields'].items():vals[f]={'v':z['value'],'status':z['status'],'class':b.REG[f]['h8_class'],'support':z.get('support_qualification'),'temporal':z['temporal_qualification']}
 assert vals==R[h]['29'];assert set(vals)==set(b.FIELDS)
 flags=[]
 for name in ('TwoNN','LevinaBickel'):
  f=r['fields'][name];m=f['known_support'].get('m') if isinstance(f['known_support'],dict) else None;v=f['value']
  if m is not None and isinstance(v,(float,int)) and v>m:flags.append({'field':name,'value':v,'embedding_ambient_m':m,'status':f['status']})
 return {'hash':h,'key':i['key'],'flags':flags}
def main():
 uniq={}
 for i in I:uniq.setdefault(i['hash'],i)
 assert len(uniq)==OUT['profile_cartography']['unique_batteries']==111 and len(I)==540
 with ProcessPoolExecutor(max_workers=5) as ex:results=list(ex.map(work,uniq.values()))
 counts=collections.Counter();expanded=collections.Counter();flagged={}
 for row in results:
  if row['flags']:flagged[row['hash']]=row['flags']
  for f in row['flags']:counts[f['field']]+=1
 for i in I:
  for f in flagged.get(i['hash'],[]):expanded[(i['key'][4],f['field'])]+=1
 # D-varying aliases are checked on all fields, not aggregate means.
 c=OUT['profile_cartography']['responses'];alias=[x for x in c if (x['mode'] in ('space','uniform') and x['axis']=='D') or (x['mode'] in ('point','uniform') and x['axis']=='kappa')]
 assert all(not any(k in ('up','down','changed_category') for k in a['counts']) for a in alias)
 o={'unique_replayed':len(results),'checks':len(results)*31+len(alias),'field_values_above_embedding_ambient_unique':dict(counts),'field_values_above_embedding_ambient_requests':[{'mode':a,'field':b,'count':v} for (a,b),v in sorted(expanded.items())],'examples':[{k:v for k,v in r.items() if k!='hash'} for r in results if r['flags']][:12],'alias_field_contrasts_exact_no_changes':len(alias),'decision':'AVAILABLE_DESCRIPTIVE_IS_NOT_PHYSICAL_DIMENSION; SUPPORT_DIAGNOSTIC_NOT_CLIPPED'}
 # explicitly nominated physically declared D=2 profile numerical witness, not cherry-picked as confirmation.
 i=next(x for x in I if x['key']==[2,.08,.5,512,'point']);row=next(x for x in results if x['hash']==i['hash']);o['nominated_witness']={'key':i['key'],'flags':row['flags']}
 b.dump('audit.json',o);print(json.dumps(o,indent=2))
if __name__=='__main__':main()
