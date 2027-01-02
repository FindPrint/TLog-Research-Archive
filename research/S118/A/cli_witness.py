#!/usr/bin/env python3
"""Exercise frozen V3.6.0 route on a small paid/unpaid fixture."""
from pathlib import Path
import os, sys, json, hashlib, subprocess
import multifidelity as f
import numpy as np

H=Path(__file__).resolve().parent
root=H.parents[1]
core=Path(os.environ.get('TLOG_V360',str(root/'s117/E/TLog_V3_6_0_Universel_Candidate.py')))
expected_sha='4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a'
def main():
    assert hashlib.sha256(core.read_bytes()).hexdigest()==expected_sha
    states=[
      ('SINGLE',16,'LOCAL',4,2.,.02,.5,0.,0.),
      ('SINGLE',16,'LOCAL',10,.5,.32,2.,.06,.03),
      ('SINGLE',0,'LOCAL',4,2.,.02,.5,0.,0.),
      ('DUAL',64,'UNIFORM',3,1.,.08,2.,0.,.03),
    ]
    obs=f.predict(states[0])[0][:16];questions=['mechanism','dimension','transport','acquisition','orientation4']
    # Coarse and robust copies are the SAME observations, not independent new data.
    # The separate robust packet exposes whether the refinement was paid and done.
    coords=[]
    for mode in ('coarse','robust'):
        for k in range(16):
            lev='micro' if k%8<3 else ('meso' if k%8<6 else 'macro')
            coords.append({'backend':'external','field':None,'id':mode+str(k),'kind':'numeric','level':lev,'quantity_type':'log-ratio dimensionless declared synthetic','role':'probe','scale':'t='+str(f.T[k%8+1]),'support':'same observation reused as logical gate, not independent','unit':'log-ratio'})
    views=[{'id':'micro','extends':[],'coordinates':[c['id'] for c in coords if c['level']=='micro']},{'id':'meso','extends':['micro'],'coordinates':[c['id'] for c in coords if c['level']=='meso']},{'id':'macro','extends':['meso'],'coordinates':[c['id'] for c in coords if c['level']=='macro']}]
    obs_packets={c['id']:{'status':'declared_bound','provenance':'synthetic fixed fixture repeated bound','available_at_exclusive':128,'resolution_declared':True,'independence_declared':False,'bounds':[float(obs[k%16]-.03),float(obs[k%16]+.03)]} for k,c in enumerate(coords)}
    audit={}
    for passname in ('full','partial'):
        hyp=[];predmatrix={};complete={}
        for i,t in enumerate(states):
            r=f.predict(t)[0][:16];lo,hi=f.predict(t,1);coarse=(lo[:16],hi[:16])
            if passname=='full':packets={'coarse':(r,r),'robust':(r,r)};complete[i]=True
            elif i in (0,1):packets={'coarse':coarse};complete[i]=False
            elif i==2:packets={'coarse':(r,r),'robust':(r,r)};complete[i]=True
            else:packets={};complete[i]=False
            pp={mode+str(j):{'status':'declared_bound','provenance':'S118 synthetic declared '+mode,'bounds':[float(lo[j]),float(hi[j])]} for mode,(lo,hi) in packets.items() for j in range(16)}
            predmatrix[i]=packets
            hyp.append({'id':'h'+str(i),'labels':{q:str(v) for q,v in zip(questions,(t[0],t[3],t[4],t[2],int(np.sign(t[3]-4))))},'predictions':pp})
        req={'schema':'tlog-finite-inverse-v1','cutoff_exclusive':128,'coordinates':coords,'observations':obs_packets,'questions':questions,'views':views,'catalog':{'id':'s118-cli-fixture','provenance':'Fixed identities, conditionally available predictions; no independence claim','available_at_exclusive':4,'frozen_before_observation_declared':True,'hypotheses':hyp},'mc':{'draws':1,'seed':118}}
        inp=H/f'cli_{passname}_input.json';out=H/f'cli_{passname}_result.json';inp.write_text(json.dumps(req,sort_keys=True,indent=2)+'\n')
        p=subprocess.run([sys.executable,str(core),'--inverse-catalog','--input',str(inp),'--output',str(out)],capture_output=True,text=True)
        if p.returncode:raise AssertionError(p.stderr+p.stdout)
        ans=json.loads(out.read_text())
        vv=ans['views']['macro'];keep=[];fully=[]
        for i,packets in predmatrix.items():
            allowed=all(np.all((l<=obs+.03)&(u>=obs-.03)) for l,u in packets.values())
            if allowed:
                keep.append('h'+str(i))
                if complete[i]:fully.append('h'+str(i))
        assert vv['not_excluded_ids']==keep,(passname,vv['not_excluded_ids'],keep)
        assert vv['fully_tested_compatible_ids']==fully
        assert vv['unresolved_not_excluded_ids']==[i for i in keep if i not in fully]
        assert ans['physical_qualification']==ans['causal_inference']=='NOT_ESTABLISHED'
        if passname=='partial':assert vv['status']=='ABSTAIN_INCOMPLETE_SUPPORT'
        audit[passname]={'retained':keep,'complete':fully,'status':vv['status'],'mc_missed':ans['mc_diagnostic']['views']['macro']['missed_exact_not_excluded_ids']}
    assert set(audit['full']['retained'])<=set(audit['partial']['retained'])
    val={'checks':12,'status':'CLI_ACTUAL_ENTRYPOINT_COMPLETE','monolith_sha256':expected_sha,'notes':'Same observation deliberately supplied in coarse/robust coordinates as logical completeness gate. No double likelihood, no claims of independence, not integrated Fast scheduler.', 'views':audit}
    (H/'cli_audit.json').write_text(json.dumps(val,sort_keys=True,indent=2)+'\n')
    print(json.dumps(val,indent=2))
if __name__=='__main__':main()
