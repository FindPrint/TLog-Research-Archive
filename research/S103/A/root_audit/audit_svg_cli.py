from pathlib import Path
import argparse,ast,hashlib,json,math,os,subprocess,sys,tempfile,xml.etree.ElementTree as ET
from collections import Counter

def sha(b):return hashlib.sha256(b).hexdigest()
def stable(obj):return (json.dumps(obj,ensure_ascii=False,indent=2,sort_keys=True,allow_nan=False)+'\n').encode()
def main(old,new,output,root):
    old=Path(old).resolve();new=Path(new).resolve();root=Path(root).resolve()
    root.mkdir(exist_ok=False,parents=True)
    oldbytes=old.read_bytes();newbytes=new.read_bytes()
    n=96;axis=list(range(n))
    x=[0.01*i+math.cos(i*.29)+.14*math.sin(i*1.37)+.07*math.cos(i*.931) for i in axis]
    evil='x </text><script>alert(1)</script> & " > <svg onload="a"'
    req={'schema':'tlog-h8-v1','values':x,'axis':axis,'axis_kind':'time','axis_unit':'s','value_unit':'V','source':evil,'order':'ordered','expected_step':1,'clock_provenance':evil,'backend':'f3','cutoff':n,'windows':[{'name':name,'start':start,'stop':n} for name,start in [('micro',40),('meso',20),('macro',0)]],
         'detrend':{'method':'causal_prefix_affine','min_support':8},
         'direct_measures':[{'window':'macro','rubric':'C1','quantity':evil,'value':.2,'unit':'m','provenance':evil},{'window':'macro','rubric':'C4','quantity':'response','value':0,'unit':'s','provenance':evil}],
         'nulls':[{'model':'permutation','hypothesis':evil,'B':1,'seed':103},{'model':'iaaft','hypothesis':evil,'B':1,'seed':104,'max_spectral_relative_error':.1,'max_iter':10},{'model':'external','hypothesis':evil,'series':[{'values':[math.sin(i*.29) for i in axis],'axis':axis,'provenance':evil}],'provenance':evil,'exchangeability_declared':False}]}
    inp=root/'input.json';inp.write_bytes(stable(req));s0=sha(inp.read_bytes())
    counts=Counter()
    env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1','MKL_NUM_THREADS':'1','PYTHONHASHSEED':'0','PYTHONDONTWRITEBYTECODE':'1'}
    def call(*args,ok=True,route='--h8',source= new):
        r=subprocess.run([sys.executable,str(source),route,'--input',str(inp),*map(str,args)],cwd=root,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=180)
        assert (r.returncode==0)==ok,(r.returncode,r.stderr.decode(errors='replace')[-1000:])
        counts['cli_checks']+=1
        return r
    a=call().stdout
    figs=root/'svg';report=root/'report.json';b=call('--output',report,'--figures-dir',figs,route='--analyze')
    assert b.stdout==b'' and a==report.read_bytes();counts['byte_parity']+=1
    data=json.loads(a)
    parent=call(source=old).stdout
    p=json.loads(parent)
    assert p['candidate']!=data['candidate'];p['candidate']=data['candidate']
    assert p==data;counts['parent_numeric_parity']+=1
    mf=json.loads((figs/'MANIFEST.json').read_text())
    assert mf['physical_certified'] is False and mf['report_sha256']==sha(stable(data))
    assert sha(stable(json.loads(a.replace(b'\n',b'\r\n'))))==mf['report_sha256']
    counts['canonical_hash_checks']+=2
    names=[i['name'] for i in mf['files']]
    assert sorted(names+['MANIFEST.json'])==sorted(p.name for p in figs.iterdir())
    alltext=[]
    for row in mf['files']:
        f=figs/row['name'];raw=f.read_bytes()
        assert row['sha256']==sha(raw) and row['bytes']==len(raw)
        xml=ET.fromstring(raw)
        assert xml.tag=='{http://www.w3.org/2000/svg}svg'
        for e in xml.iter():
            tag=e.tag.split('}')[-1]
            assert tag in {'svg','title','desc','g','rect','text'},tag
            assert not any(k.lower().startswith('on') or 'href' in k.lower() or k=='style' for k in e.attrib)
            assert not any('url(' in v.lower() or 'javascript:' in v.lower() for v in e.attrib.values())
            counts['xml_nodes']+=1
        alltext.append(' '.join(xml.itertext()))
        counts['svg_pages']+=1
    alltext='\n'.join(alltext)
    assert 'alert(1)' in alltext  # literal escaped text, not executable markup
    for f in data['registry']['fields']:
        assert f in alltext
        counts['fields_present']+=1
    for f in ['permutation','iaaft','external','raw','trend','residual','C1','C4','C7','C8']:
        assert f in alltext, f
        counts['named_support_present']+=1
    sentinel=root/'sentinel';sentinel.write_text('keep exactly')
    alias=root/'hard';os.link(inp,alias)
    link=root/'sym';link.symlink_to(root,target_is_directory=True)
    for args in [('--figures-dir',inp),('--figures-dir',new),('--figures-dir',sentinel),('--figures-dir',figs),('--figures-dir',alias),('--figures-dir',link/'new'),('--figures-dir',root/'new','--output',root/'new'),('--figures-dir',root/'new','--output',root/'new'/'output.json'),('--figures-dir',root/'new','--output',sentinel)]:
        call(*args,ok=False);counts['refusal_checks']+=1
    assert not (root/'new').exists() and sha(inp.read_bytes())==s0 and new.read_bytes()==newbytes and old.read_bytes()==oldbytes and sentinel.read_text()=='keep exactly'
    counts['immutability_checks']+=5
    def defs(t):return {n.name:ast.dump(n,include_attributes=False) for n in t.body if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef))}
    ot=ast.parse(oldbytes);nt=ast.parse(newbytes)
    od,nd=defs(ot),defs(nt)
    changed=sorted(k for k in od.keys()&nd.keys() if od[k]!=nd[k])
    assert not (od.keys()-nd.keys()) and 'h8_analyze' not in changed
    for name in ('THEORY_ORIGINAL','THEORY_V24','V25_BATTERY_NAMES'):
        def value(t):
            return [ast.dump(n,include_attributes=False) for n in t.body if isinstance(n,ast.Assign) and any(isinstance(v,ast.Name) and v.id==name for v in n.targets)]
        assert value(ot)==value(nt) and value(ot)
    result={'candidate_sha256':sha(newbytes),'counts':dict(counts),'old_defs':len(od),'new_defs':len(nd),'changed':changed,'added':sorted(nd.keys()-od.keys()),'physical_certified':False,'report_digest_scope':mf.get('report_digest_scope',mf.get('report_sha256_scope'))}
    Path(output).write_bytes(stable(result))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('old');p.add_argument('new');p.add_argument('output');p.add_argument('run_dir');a=p.parse_args();main(a.old,a.new,a.output,a.run_dir)
