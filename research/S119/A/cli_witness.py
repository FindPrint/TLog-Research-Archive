#!/usr/bin/env python3
"""Small real-entrypoint witnesses; no monolith modification."""
import os,sys,hashlib,json,subprocess
from pathlib import Path
import numpy as np
from generators import GENERATORS
H=Path(__file__).resolve().parent
V=Path(os.environ.get('TLOG_V360',str(H.parents[1]/'s117/E/TLog_V3_6_0_Universel_Candidate.py')))
SHA='4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a'
def main():
    assert hashlib.sha256(V.read_bytes()).hexdigest()==SHA;checks=1;out={}
    for name,Gen in GENERATORS.items():
        g=Gen();t0,t1=g.alias();states=(t0,t1,g.params[0],g.params[-1]);indices=np.array([g.params.index(t) for t in states])
        robust=g.model(indices)[0];lo,hi=g.model(indices,g.Ks[-1]);coords0=[(level,int(j)) for level in ('micro','meso','macro') for j in g.views[level][:2]]
        obs=robust[0];out[name]={}
        coords=[]
        for mode in ('coarse','robust'):
            for level,j in coords0:
                coords.append({'id':mode+str(j),'backend':'external','field':None,'kind':'numeric','level':level,'quantity_type':'synthetic signed response','role':'probe','scale':'declared index '+str(j),'support':'same qualified logical observation reused, not independent','unit':'synthetic unit'})
        obsmap={c['id']:{'status':'declared_bound','provenance':'same synthetic observation logical duplication','bounds':[float(obs[int(c['id'].replace('coarse','').replace('robust',''))]-.03),float(obs[int(c['id'].replace('coarse','').replace('robust',''))]+.03)],'available_at_exclusive':128,'resolution_declared':True,'independence_declared':False} for c in coords}
        views=[{'id':lev,'extends':[] if i==0 else [('micro','meso','macro')[i-1]],'coordinates':[c['id'] for c in coords if c['level']==lev]} for i,lev in enumerate(('micro','meso','macro'))]
        for mode in ('full','partial'):
            hyp=[];want=[];complete=[]
            for i,t in enumerate(states):
                if mode=='full':packs={'coarse':(robust[i],robust[i]),'robust':(robust[i],robust[i])}
                elif i in (0,1):packs={'coarse':(lo[i],hi[i])}
                elif i==2:packs={'coarse':(robust[i],robust[i]),'robust':(robust[i],robust[i])}
                else:packs={}
                predictions={}
                fits=True
                for typ,(l,u) in packs.items():
                    for _,j in coords0:
                        predictions[typ+str(j)]={'status':'declared_bound','provenance':'declared model '+typ,'bounds':[float(l[j]),float(u[j])]}
                        fits &= (l[j]<=obs[j]+.03 and u[j]>=obs[j]-.03)
                if fits:
                    want.append('h'+str(i))
                    if len(packs)==2:complete.append('h'+str(i))
                hyp.append({'id':'h'+str(i),'labels':{'mechanism':t[0],'amplitude':str(t[g.names.index('A')]),'gain':str(t[g.names.index('gain')])},'predictions':predictions})
            req={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'catalog':{'id':name+'-fixture','provenance':'fixed catalogue states, logical coarse/robust packets','available_at_exclusive':4,'frozen_before_observation_declared':True,'hypotheses':hyp},'questions':['mechanism','amplitude','gain'],'coordinates':coords,'views':views,'observations':obsmap,'mc':{'draws':1,'seed':119}}
            ip=H/f'cli_{name}_{mode}_input.json';op=H/f'cli_{name}_{mode}_result.json';ip.write_text(json.dumps(req,sort_keys=True,indent=2)+'\n')
            p=subprocess.run([sys.executable,str(V),'--inverse-catalog','--input',str(ip),'--output',str(op)],capture_output=True,text=True);assert p.returncode==0,(p.stderr,p.stdout);checks+=1
            a=json.loads(op.read_text());z=a['views']['macro']
            assert z['not_excluded_ids']==want;checks+=1
            assert z['fully_tested_compatible_ids']==complete;checks+=1
            assert set(z['unresolved_not_excluded_ids'])==set(want)-set(complete);checks+=1
            assert a['physical_qualification']==a['causal_inference']=='NOT_ESTABLISHED';checks+=1
            if mode=='partial':assert z['status']=='ABSTAIN_INCOMPLETE_SUPPORT';checks+=1
            out[name][mode]={'retained':want,'complete':complete,'status':z['status'],'mc_missed':a['mc_diagnostic']['views']['macro']['missed_exact_not_excluded_ids']}
        assert set(out[name]['full']['retained'])<=set(out[name]['partial']['retained']);checks+=1
    assert hashlib.sha256(V.read_bytes()).hexdigest()==SHA;checks+=1
    report={'monolith_sha256':SHA,'checks':checks,'status':'CLI_REAL_ENTRY_POINT_TESTED_ONLY','views':out,'notes':'same observations logical coarse and robust packets; no independence or new scheduling layer'}
    (H/'cli_audit.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
