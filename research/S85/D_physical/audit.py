"""Independent arithmetic and integrity checks, with optional exact replay."""
import hashlib,json,pathlib,statistics,zipfile,itertools,argparse
P=pathlib.Path(__file__).resolve().parent
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    a=argparse.ArgumentParser();a.add_argument('--replay',action='store_true');args=a.parse_args()
    checks={}
    for l in (P/'PRE_HELD.sha256').read_text().splitlines():
        h,p=l.split(maxsplit=1);checks['frozen:'+p]=sha(P/p)==h
    d=json.loads((P/'dev/results.json').read_text());s=json.loads((P/'dev/split.json').read_text());r=json.loads((P/'held/results.json').read_text())
    checks['split_disjoint']=len(set(s['dev']))==14 and len(set(s['held']))==8 and len(set(s['dev'])&set(s['held']))==0
    checks['all_rows']=d['rows']==196 and r['rows']==112
    checks['power_boundary']=d['p_selected']==5.0 and d['power_cv']['5.0']==min(d['power_cv'].values())
    checks['model_count']=len(json.loads((P/'dev/models.json').read_text()))==4
    checks['scope']=r['physical_D']=='NON_ESTIMABLE' and r['TLog_regimes']=='NOT_QUALIFIED'
    for q,n in [(d,406),(r,232)]:
        checks['refusal_'+str(n)]=all(v['fields']==n and v['status']=={'REFUSED_PREFLIGHT':n} for v in q['qualification'].values())
    for k,by_range in r['paired_group_mae'].items():
        for t,vs in by_range.items():
            checks[f'mae:{k}:{t}']=len(vs)==8 and abs(statistics.mean(vs)-r['mae'][k][t])<1e-11
    for k,v in r['duels'].items():
        ds=[x-y for x,y in zip(r['paired_group_mae']['linear']['full'],r['paired_group_mae'][k]['full'])]
        gain=statistics.mean(ds);p=sum(abs(statistics.mean(a*b for a,b in zip(f,ds)))>=abs(gain)-1e-12 for f in itertools.product([-1,1],repeat=8))/256
        rel=gain/r['mae']['linear']['full']
        checks['duel:'+k]=abs(gain-v['absolute_gain'])<1e-11 and abs(rel-v['relative_gain'])<1e-11 and p==v['sign_flip_p'] and min(1,3*p)==v['adjusted_p'] and sum(x>0 for x in ds)==v['groups_improved'] and (rel>=.05 and v['CI95'][0]>0 and p*3<=.05)==v['pass']
    if args.replay:
        for f in ['dev/models.json','dev/results.json','dev/split.json','held/results.json']:
            checks['replay:'+f]=sha(P/f)==sha(P/('replay_'+f))
    assert all(checks.values()),{k:v for k,v in checks.items() if not v}
    return {'passed':sum(checks.values()),'total':len(checks),'checks':checks}
if __name__=='__main__':print(json.dumps(main(),sort_keys=True,indent=2))
