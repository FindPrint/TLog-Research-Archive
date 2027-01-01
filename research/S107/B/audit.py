"""Independent arithmetic and grouped-split replay; does not import study.py."""
import argparse,collections,hashlib,json,math,zipfile
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def main(source,result,out):
    P=json.loads((HERE/'protocol.json').read_text());r=json.loads(Path(result).read_text());n=0
    def ck(cond):
        nonlocal n
        assert cond;n+=1
    with zipfile.ZipFile(source) as z:
        p=z.read('profile.txt');lines=[tuple(map(int,line.split())) for line in p.splitlines()]
        ck(len(lines)==2205);ck(all(len(x)==5 for x in lines));ck(sha(p)==r['source_hashes']['profile'])
        tab=collections.defaultdict(lambda:[[],[]])
        for i,(c,val,pump,acc,stable) in enumerate(lines):
            if stable==0 and val in (100,73):tab[(c,pump,acc)][val==73].append(i)
        keys=sorted([k for k,v in tab.items() if all(len(x)>=4 for x in v)],key=lambda k:hashlib.sha256(('S107-B:'+':'.join(map(str,k))).encode()).hexdigest())
        G=len(keys);split={};schedule=[];observed=set()
        for j,k in enumerate(keys):
            ph='TRAIN' if j<G//2 else ('CAL' if j<G//2+G//5 else 'HELD')
            picked=[]
            for y,indices in enumerate(tab[k]):
                for a in (1,3):
                    i=indices[(len(indices)-1)*a//4]
                    ck(i not in observed);observed.add(i)
                    ck(lines[i][1]==(73 if y else 100) and lines[i][4]==0)
                    ck((lines[i][0],lines[i][2],lines[i][3])==k)
                    picked.append((i,y))
            schedule.append((list(k),ph,picked));split.setdefault(ph,set()).add(k)
        ck(not(split['TRAIN']&split['CAL'] or split['TRAIN']&split['HELD'] or split['CAL']&split['HELD']))
        ck({x:len(v) for x,v in split.items()}==r['groups']);ck(r['rows']==len(observed));ck(sha(json.dumps(schedule,sort_keys=True).encode())==r['split_seal'])
        for name in ('PS1','PS2'):
            h=hashlib.sha256();count=0
            with z.open(name+'.txt') as f:
                for line in f:
                    count+=1;h.update(line);ck(len(line.split())==6000)
            ck(count==2205);ck(h.hexdigest()==r['source_hashes'][name])
    with Path(source).open('rb') as f:ck(hashlib.file_digest(f,'sha256').hexdigest()==r['source_hashes']['zip'])
    for part in ('held','cal'):
        G=len(split[part.upper()]);ck(len(r[part])==2*len(P['predictors']))
        for k,v in r[part].items():
            ck(v['n']==4*G);ck(v['groups']==G);ck(len(v['group_brier'])==G)
            ck(all(0<=x<=1 for x in v['group_brier']));ck(0<=v['brier']<=1 and 0<=v['accuracy']<=1)
            ck(abs(math.fsum(v['group_brier'])/G-v['brier'])<1e-14)
            ck(abs(v['accuracy']*4*G-round(v['accuracy']*4*G))<1e-12)
    for k,base,new in [('geometry','U_NONLINEAR','U_GEOMETRY'),('29','T_RAW','T_29'),('joint','J_SIMPLE','J_FULL')]:
        ps=[]
        for m in ('LR','ET'):
            x=r['held'][base+'|'+m]['group_brier'];y=r['held'][new+'|'+m]['group_brier'];d=np.array([a-b for a,b in zip(x,y)])
            rng=np.random.default_rng(107);inds=rng.integers(0,len(d),size=(10000,len(d)));boot=np.array([math.fsum(d[j] for j in ix)/len(d) for ix in inds]);boot.sort()
            ci=np.quantile(boot,[.005,.995]);got=r['contrasts'][k][m]
            ck(np.max(np.abs(ci-np.array(got['ci99_absolute'])))<1e-14)
            gain=math.fsum(d)/math.fsum(x) if math.fsum(x)>0 else None
            ck((gain is None and got['gain'] is None) or abs(gain-got['gain'])<1e-14)
            pass_=bool(gain is not None and gain>=.05 and ci[0]>0);ck(pass_==got['pass']);ps.append(pass_)
        ck(all(ps)==r['contrasts'][k]['pass'])
    N=r['rows']*3*2;ck(len(r['field_status_counts'])==29)
    acc=collections.Counter()
    for k,v in r['field_status_counts'].items():
        ck(sum(v.values())==N);acc.update(v)
    acc2=collections.Counter()
    for v in r['family_status_counts'].values():acc2.update(v)
    ck(acc==acc2);ck(sum(acc.values())==29*N)
    ck(set(r['family_status_counts'])=={'C2','C3','C5','C6'})
    for k,v in r['phase_stress'].items():
        ck(v['pairs']==8*r['groups']['HELD']);ck(0<=v['same_value']<=v['pairs']);ck(0<=v['same_status']<=v['pairs']);ck(0<=v['both_numeric']<=v['pairs'])
    ck(len(r['model_seals'])==len(P['predictors']))
    output={'assertions':n,'pass':True,'scope':'group protocol, source bytes and independent aggregate arithmetic; not independent rig','source_rows':2205,'held_groups':len(split['HELD']),'historical_entries':29*N}
    Path(out).write_text(json.dumps(output,sort_keys=True,separators=(',',':'))+'\n');print(output)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--source',default=str(HERE/'source.zip'));a.add_argument('--results',default=str(HERE/'results.json'));a.add_argument('--output',default=str(HERE/'audit.json'));x=a.parse_args();main(x.source,x.results,x.output)
