"""Independent arithmetic, freeze, paired-alias and replay checks."""
import argparse,hashlib,json,pathlib,math
P=pathlib.Path(__file__).resolve().parent
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    a=argparse.ArgumentParser();a.add_argument('--replay',action='store_true');args=a.parse_args()
    d=json.loads((P/'dev/results.json').read_text());h=json.loads((P/'held/results.json').read_text());t=json.loads((P/'dev/frozen.json').read_text())
    checks={}
    for l in (P/'PRE_HELD.sha256').read_text().splitlines():
        g,p=l.split(maxsplit=1);checks['frozen:'+p]=sha(P/p)==g
    for phase,r in [('dev',d),('held',h)]:
        checks[phase+':group_count']=r['groups']==240 and r['alias_pairs']==r['alias_expected']==240
        checks[phase+':redundant']=r['errors']['redundant']['total']==240 and r['errors']['redundant']['rate']==.5 and set(r['errors']['redundant']['by_D'].values())=={.5}
        checks[phase+':paired_gain']=abs(r['paired_gain']['absolute']-(.5-r['errors']['complement']['rate']))<1e-12
        checks[phase+':hidden_sign']=abs(r['hidden_sign_flip_error']+r['errors']['complement']['rate']-1)<1e-12
        checks[phase+':cadence']=r['cadence_witness']=={'budget_each':33,'duration_each':64,'even_alias':True,'mixed_alias':False}
        for arm,v in r['errors'].items():
            checks[phase+':errors:'+arm]=v['total']==round(v['rate']*480)
            for i,q in enumerate(r['risk'][arm]):
                k=q['kept'];c=480-v['total']
                b=max(0,k-c)/k if k else None
                checks[f'{phase}:risk:{arm}:{i}']=q['coverage']==k/480 and q['oracle_bound']==b and q['risk']>=b-1e-12
            checks[phase+':C7signal:'+arm]=r['C7_signal_exceedance'][arm]['n']==round(r['C7_signal_exceedance'][arm]['fraction']*480)
            for null,rr in r['nulls'].items():
                for kind,z in rr[arm].items():
                    k,n=z['count'],z['N'];p=k/n;zz=1.959963984540054
                    c=(p+zz*zz/(2*n))/(1+zz*zz/n);w=zz*math.sqrt((p*(1-p)+zz*zz/(4*n))/n)/(1+zz*zz/n)
                    checks[f'{phase}:null:{null}:{arm}:{kind}']=z['rate']==p and max(abs(z['CI95_Wilson'][0]-(c-w)),abs(z['CI95_Wilson'][1]-(c+w)))<1e-12
        for kind,q in r['C8'].items():
            checks[phase+':C8:'+kind]=q['N']==480 and max(q.values())==480 and q.get('refused',q.get('admitted'))==480
        for b,z in r['diagnostic29'].items():
            checks[phase+':diagnostic:'+b]=sum(z['status'].values())==1160 and z['equal_fields']['redundant']==290 and z['equal_fields']['complement']+z['different_fields']['complement']==290
        checks[phase+':union_positive']=r['C7_signal_exceedance']['complement']['n']==0
    checks['union_threshold']=all(t['union'][a]==max(q[a] for q in t['per_null'].values()) for a in t['union'])
    if args.replay:
        for f in ['dev/frozen.json','dev/results.json','held/results.json']:
            checks['replay:'+f]=sha(P/f)==sha(P/('replay_'+f))
    assert all(checks.values()),{k:v for k,v in checks.items() if not v}
    return {'passed':sum(checks.values()),'total':len(checks),'checks':checks}
if __name__=='__main__':print(json.dumps(main(),indent=2,sort_keys=True))
