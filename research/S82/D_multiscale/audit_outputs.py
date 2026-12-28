"""Independent arithmetic readback of sealed result files; no refitting."""
import argparse,gzip,hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.stats import binomtest

def check_manifest(path,root):
    n=0
    for line in path.read_text().splitlines():
        digest,relative=line.split(maxsplit=1); relative=relative.lstrip('*')
        assert hashlib.sha256((root/relative).read_bytes()).hexdigest()==digest,relative;n+=1
    return n

def read_gz(path): return json.loads(gzip.decompress(path.read_bytes()))
def scalar(x): return float(np.mean(x))
def wilson(k,n):
    p=k/n;z=1.95996398454;den=1+z*z/n;term=z*np.sqrt(p*(1-p)/n+z*z/(4*n*n));mid=p+z*z/(2*n)
    return np.array([max(0,(mid-term)/den),min(1,(mid+term)/den)])

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--dev',default='dev');ap.add_argument('--held',default='held');ap.add_argument('--out',default='audit.json');a=ap.parse_args()
    root=Path(__file__).resolve().parent; dev=Path(a.dev);held=Path(a.held)
    fit=json.loads((dev/'fit.json').read_text()); summary=json.loads((held/'summary.json').read_text())
    p=read_gz(held/'predictions.json.gz'); f=read_gz(held/'features.json.gz')
    gg=json.loads((held/'groups.json').read_text()); ss=json.loads((held/'stress.json').read_text())
    ncheck=0
    def ck(cond,label):
        nonlocal ncheck;ncheck+=1
        if not cond: raise AssertionError(label)
    ck(check_manifest(root/'PRE_HELD.sha256',root)==6,'preheld')
    ck(hashlib.sha256((dev/'fit.json').read_bytes()).hexdigest()==summary['fit_sha256'],'fit')
    ck(hashlib.sha256((dev/'models.pkl').read_bytes()).hexdigest()==summary['models_sha256'],'models')
    ck(len(gg)==368 and len(set(g['id'] for g in gg))==368,'group count')
    ck(len(f)==len(gg)*12,'all views')
    ck(summary['counts']['feature_rows']==len(f),'feature count')
    ck(summary['counts']['predictions']==len(p),'prediction count')
    gm={g['id']:g for g in gg}; fi={}
    for r in f:
        key=(r['id'],r['W'],r['n'],r['shift']); ck(key not in fi,'unique feature key'); fi[key]=r
        ck(r['status']=='AVAILABLE_CONTRACT_ONLY','clean contract')
        ck(r['duration']==r['W']-.5,'physical support duration')
        ck(r['n'] in (32,64,128),'count')
        ck(r['sign_ref4']==np.sign(r['flow']['free']-4),'sign')
        ck(len(r['simple'])==8 and len(r['enhanced'])==18,'feature lengths')
        # Geometry descriptors retained separately; no anchor averaging.
        ck(r['enhanced'][12:14]==r['geo_raw'] and r['enhanced'][14:16]==r['geo_cal'],'separate geometry')
    # Verify complete prediction orientation and exact truth mapping.
    pi={}
    for row in p:
        key=(row['id'],row['W'],row['H'],row['method'],row['rep'])
        ck(key not in pi,'unique prediction key');pi[key]=row
        ck(row['true']==gm[row['id']]['future'][str(row['H'])],'future truth')
        ck(np.isfinite(row['pred']),'prediction finite')
    # check primary exact gains, CI direction and Holm.
    g3=summary['gates']['G3_predictive']; cells=g3['cells']; raw=np.array([x['p'] for x in cells]); order=np.argsort(raw,kind='stable'); q=np.zeros(len(raw));acc=0
    for j,i in enumerate(order): acc=max(acc,raw[i]*(len(raw)-j));q[i]=min(1,acc)
    for i,row in enumerate(cells):
        w,h,m=row['W'],row['H'],row['method']
        fam={}
        for famk in ['stable','step','oscillation','stairs','new_interaction','two_couplings','hidden_bias','rapid_alias']:
            z=[g['id'] for g in gg if g['kind']==famk]
            de=[]
            for gid in z:
                r1=pi[(gid,w,h,m,'simple')];r2=pi[(gid,w,h,m,'enhanced')]
                de.append(abs(r1['true']-r1['pred'])-abs(r2['true']-r2['pred']))
            fam[famk]=scalar(de)
            ck(abs(fam[famk]-row['family_gain'][famk])<1e-12,'family gains')
        ck(abs(scalar(list(fam.values())[:4])-row['gain'])<1e-12,'nominal gain')
        ck(abs(q[i]-row['p_holm'])<1e-12,'Holm')
        truth=bool(row['gain']>=.10 and row['CI95'][0]>0 and q[i]<.05 and min(fam.values())>=-.10)
        ck(truth==row['pass'],'primary gate')
    complete=[[w,h] for w in [64,128,256] for h in [64,128,256] if all(c['pass'] for c in cells if c['W']==w and c['H']==h)]
    ck(complete==g3['complete_duels'] and bool(complete)==g3['pass'],'complete duels')
    # Independently reconstruct selected reference comparison, C7 global maxima and stress.
    for gate,kind in [('G1_nominal_stable','stable'),('G2_new_interaction','new_interaction')]:
        item=summary['gates'][gate]; zz=[fi[(g['id'],128,64,False)] for g in gg if g['kind']==kind]
        err={k:np.array([abs(r['flow'][k]-r['sample_truth_D']) for r in zz]) for k in fit['flow']['params']}
        for k,v in err.items(): ck(abs(v.mean()-item['mae'][k])<1e-12,'current MAE')
        gain=scalar(err[fit['flow']['best_fixed']]-err['free'])
        ck(abs(gain-item['gain'])<1e-12,'G1,2 gain')
        ck(bool(gain>=.10 and item['CI95'][0]>0 and err['free'].mean()<=.25)==item['pass'],'G1,2 pass')
    k=math.ceil(.95*(len(fit['cal_max'])-1));threshold=sorted(fit['cal_max'])[k]
    ck(threshold==fit['c7_threshold'],'CAL higher quantile')
    global_max={g['id']:max(fi[(g['id'],w,n,s)]['C7'] for w in [64,128,256] for n,s in [(32,False),(64,False),(128,False),(64,True)]) for g in gg}
    ck(global_max==summary['C7_global_max'],'max over 12 views')
    c7=summary['gates']['G4_C7']
    for fam,v in c7['per_family'].items():
        z=[g['id'] for g in gg if g['kind']==fam]; count=sum(global_max[i]>threshold for i in z)
        ck(count==v['k'] and len(z)==v['n'],'C7 counts')
        ck(np.allclose(wilson(count,len(z)),v['CI95_Wilson'],atol=1e-14),'Wilson')
    nfp=sum(global_max[g['id']]>threshold for g in gg if g['kind'] in ['stable','step','oscillation','stairs'])
    ck(nfp==c7['nominal_FP'],'nominal FP')
    ck(np.allclose(wilson(nfp,160),c7['nominal_CI95']),'nominal CI')
    ck(bool(nfp<=8 and wilson(nfp,160)[1]<=.10 and c7['per_family']['two_couplings']['rate']>=.70)==c7['pass'],'C7 gate')
    c8=summary['gates']['G5_C8'];ck(len(ss)==72 and len({(s['id'],s['kind']) for s in ss})==72,'stress count')
    nr=sum(s['status']!='AVAILABLE_CONTRACT_ONLY' for s in ss);ck(nr==c8['refusal'],'C8 refusal')
    ck(bool(nr==72 and c8['clean_available']/c8['clean_n']>=.95)==c8['pass'],'C8 gate')
    equal_pred=0; equal_feat=0
    for i in range(24):
        gid_a=f'06-{i:04d}-future2';gid_b=f'06-{i:04d}-future6'; ck(gm[gid_a]['input_sha256']==gm[gid_b]['input_sha256'],'alias sha')
        yes=True
        for w in [64,128,256]:
            for n,s in [(32,False),(64,False),(128,False),(64,True)]:
                aa={k:v for k,v in fi[(gid_a,w,n,s)].items() if k!='id'}; bb={k:v for k,v in fi[(gid_b,w,n,s)].items() if k!='id'}
                yes=yes and aa==bb
            for h in [64,128,256]:
                for m in ['Ridge','ExtraTrees']:
                    for rep in ['simple','enhanced']:
                        r1=pi[(gid_a,w,h,m,rep)];r2=pi[(gid_b,w,h,m,rep)]
                        equal_pred+=int(r1['pred']==r2['pred'])
                        ck(r1['true']==2 and r2['true']==6,'alias different truths')
        equal_feat+=int(yes)
    ck(equal_feat==summary['gates']['G6_alias']['pairs_equal_features']==24,'alias equal inputs')
    ck(equal_pred==summary['gates']['G6_alias']['prediction_pairs_exact']==864,'alias equal pred')
    ck(sum(int(g['pass']) for g in summary['gates'].values())==summary['passed'],'total passing')
    result={'assertions':ncheck,'status':'PASS','scope':'independent readback of arithmetic, records, gates and alias; no new statistical groups'}
    Path(a.out).write_text(json.dumps(result,sort_keys=True)+'\n');print(result)
if __name__=='__main__':main()
