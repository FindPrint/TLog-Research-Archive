"""Resume S105-B after the narrow hidden-inversion table NameError; no new draws."""
import argparse,hashlib,pickle
from pathlib import Path
import s105b_r1 as r
H=Path(__file__).resolve().parent

def main():
    p=argparse.ArgumentParser();p.add_argument('--replay',action='store_true');q=p.parse_args()
    orig=(H/'s105b.py').read_text()
    needle='    hidden={}\n    for key,q in models.items():'
    fix='    hidden={}\n    y=np.tile([0,1],len(held))  # Prespecified labels of this exact nominal HELD sublot.\n    for key,q in models.items():'
    assert orig.count(needle)==1 and orig.replace(needle,fix)==(H/'s105b_r1.py').read_text()
    splits={}
    for s,n in r.P['split'].items():
        files=sorted((H/'worlds'/s).glob('*.json.gz'))
        assert len(files)==n and all(f.name==f'{i:03}.json.gz' for i,f in enumerate(files))
        splits[s]=[r.load(f) for f in files]
    dev,cal,held,novel=(splits[i] for i in ('DEV','CAL','HELD','NOVEL'))
    assert len({g['seed'] for g in dev+cal+held+novel})==sum(map(len,(dev,cal,held,novel)))
    scales=r.null_fit(dev);nulls=r.calibrate(cal,scales);fit=r.models_fit(dev)
    fit_blob=pickle.dumps(fit,protocol=4)
    seal=r.load(H/'model_preheld_seal.json')
    assert seal['script_sha256']==hashlib.sha256((H/'s105b.py').read_bytes()).hexdigest()
    assert seal['protocol_sha256']==hashlib.sha256((H/'protocol.json').read_bytes()).hexdigest()
    assert seal['core_sha256']==r.P['core_sha256']
    assert seal['model_pickle_sha256']==hashlib.sha256(fit_blob).hexdigest()
    assert seal['per_model']=={'|'.join(k):hashlib.sha256(pickle.dumps(v,protocol=4)).hexdigest() for k,v in fit.items()}
    assert r.load(H/'calibration.json')=={'scales':scales,'nulls':nulls}
    print('Original DEV/CAL fit, per-model SHA256 and calibration exact. Read existing HELD/NOVEL only.',flush=True)
    atlas_seals={name:hashlib.sha256((H/name).read_bytes()).hexdigest() for name in ('field_atlas.json.gz','oriented_pair_atlas.json.gz')}
    results=r.evaluate(dev,cal,held,novel,fit,scales,nulls)
    results['C8']['H8_fixtures']=r.h8_checks()
    assert all(hashlib.sha256((H/name).read_bytes()).hexdigest()==digest for name,digest in atlas_seals.items())
    output=H/('results_replay.json' if q.replay else 'results.json')
    r.dump(output,results)
    if q.replay:assert output.read_bytes()==(H/'results.json').read_bytes()
    r.dump(H/('replay_verification.json' if q.replay else 'resume_verification.json'),{'source_original_sha256':seal['script_sha256'],'source_r1_sha256':hashlib.sha256((H/'s105b_r1.py').read_bytes()).hexdigest(),'original_fit_sha256':seal['model_pickle_sha256'],'atlas_sha256_exact':atlas_seals,'results_sha256':hashlib.sha256(output.read_bytes()).hexdigest(),'held_count':len(held),'novel_count':len(novel),'new_worlds':0,'exact_model_calibration':True,'results_exact_replay':q.replay})
    print('RESULTS:',results['gates'],flush=True)
if __name__=='__main__':main()
