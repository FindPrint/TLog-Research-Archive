"""S132 publication: explicit, reviewed file allowlist; preserve old payloads."""
from pathlib import Path, PurePosixPath
import json, hashlib, zipfile, sys
ROOT=Path(__file__).resolve().parent
CAMPAIGN=ROOT.parent
PARENT_DIR=CAMPAIGN.parent/'s131/root/publication'
PARENT='9610ea8f612d8812ba4e2b7634ae9636df18acad'
FROZEN='research/S130/E/TLog_V3_6_5_Universel_Candidate.py'
FROZEN_SHA='a5dcc2ec8caac7b99e383d6e70b168e8bbde14208114178bf6bfe500ca612ce4'
TAG='s132-conditional-reference-atlas-evidence'
ARCHIVE='S132_Conditional_Reference_Atlas_Public.zip'
HASH=lambda x:hashlib.sha256(x).hexdigest()
def manifest(d):
    return ''.join(f'{HASH(b)}  {n}\n' for n,b in sorted(d.items()))
def pack(p,files):
    files=dict(files)
    assert 'SHA256SUMS.txt' not in files
    files['SHA256SUMS.txt']=manifest(files).encode()
    with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
        for n,b in sorted(files.items()):
            i=zipfile.ZipInfo(n,(2027,1,2,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
    with zipfile.ZipFile(p) as z:
        assert z.testzip() is None and len(z.namelist())==len(files)
        assert all(z.read(n)==b for n,b in files.items())
    return dict(bytes=p.stat().st_size,sha256=HASH(p.read_bytes()),members=len(files))
def main():
    sel=json.loads(Path(sys.argv[1]).read_text());out=Path(sys.argv[2])
    stage,deliver,private=[out/x for x in ('stage','deliver','private')]
    for p in (stage,deliver,private):p.mkdir(parents=True,exist_ok=False)
    base=json.loads((PARENT_DIR/'expected.json').read_text())
    with zipfile.ZipFile(PARENT_DIR/'merged.zip') as z:
        prefix=z.namelist()[0];assert PARENT in prefix
        old={n:z.read(prefix+n) for n in base}
    assert len(base)==5911 and all(HASH(b)==base[n] for n,b in old.items()) and base[FROZEN]==FROZEN_SHA
    def read(d):
        result={}
        for n,s in d.items():
            src=(CAMPAIGN/s).resolve();assert src.is_file() and src.is_relative_to(CAMPAIGN.resolve())
            assert not PurePosixPath(n).is_absolute() and '..' not in PurePosixPath(n).parts and n not in result
            result[n]=src.read_bytes()
        return result
    pub,ev,priv=[read(sel.get(k,{})) for k in ('public','evidence_only','private')]
    assert not set(pub)&set(ev)
    contents={**pub,**ev}
    archive=pack(deliver/ARCHIVE,contents)
    def put(n,b):
        p=stage/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b if isinstance(b,bytes) else b.encode())
    for n,b in pub.items():put('research/S132/'+n,b)
    url=f'https://github.com/FindPrint/TLog-Research-Archive/releases/download/{TAG}/{ARCHIVE}'
    put('research/S132/ASSETS.md',f'# S132 — archives publiques\n\n[ZIP scientifique]({url}) — {archive["bytes"]:,} octets, {archive["members"]} entrées, SHA-256 `{archive["sha256"]}`. {sel["version_note"]} {sel["data_note"]}\n')
    for n in ('README_S132.md','AUDIT_COORDINATION.json'):
        (deliver/n).write_bytes(pub[n])
    candidate=bool(sel.get('candidate'))
    if candidate:
        (deliver/'TLog_V3_6_6_Universel_Candidate.py').write_bytes(pub['E/TLog_V3_6_6_Universel_Candidate.py'])
        (deliver/'GUIDE_V366_FR.md').write_bytes(pub[sel['guide_path']])
    (deliver/'SHA256SUMS.txt').write_text(manifest({p.name:p.read_bytes() for p in deliver.iterdir()}))
    s,en=sel['summary_fr'],sel['summary_en'];ref='[Rapport S132](research/S132/README_S132.md) · [Archives](research/S132/ASSETS.md).'
    dtext=lambda n:old[n].decode()
    r=dtext('README.md');a='Dernière campagne calculée : S131 (identifiabilité des mécanismes).';assert a in r
    assert '## S131 —' in r
    if candidate:
        oldversion='candidate de recherche actuelle : V3.6.5 (S130, contrat de réponse/fluctuation déclaré, non promue physiquement).'
        assert oldversion in r
        r=r.replace(oldversion,'candidate de recherche actuelle : V3.6.6 (S132, portée métrologique déclarative, non promue physiquement).',1)
        oldsection='**V3.6.5 candidate logicielle actuelle (S130) :**'
        assert oldsection in r
        r=r.replace(oldsection,'**V3.6.6 candidate logicielle actuelle (S132) :** [Télécharger le .py autonome](https://github.com/FindPrint/TLog-Research-Archive/releases/download/'+TAG+'/TLog_V3_6_6_Universel_Candidate.py) · [Rapport S132](research/S132/README_S132.md).\n\n**V3.6.5 candidate historique (S130) :**',1)
    put('README.md',r.replace(a,'Dernière campagne calculée : S132 (atlas des références conditionnelles).',1).replace('## S131 —',f'## S132 — Atlas des références conditionnelles\n\n{s} {ref}\n\n## S131 —',1))
    r=dtext('README.en.md');assert '**S131 —' in r
    put('README.en.md',r.replace('**S131 —',f'**S132 — Conditional reference atlas.** {en} [Report (FR)](research/S132/README_S132.md) · [Evidence](research/S132/ASSETS.md).\n\n**S131 —',1))
    put('CHANGELOG.md',f'# S132 — 2 janvier 2027\n\n{s} {ref}\n\n'+dtext('CHANGELOG.md'))
    put('DATA_AVAILABILITY.md',f'# S132 — disponibilité\n\n{sel["data_note"]} {ref}\n\n'+dtext('DATA_AVAILABILITY.md'))
    put('experiments/README.md',f'# S132 — Atlas des références conditionnelles\n\n{s} [Rapport](../research/S132/README_S132.md) · [Archives](../research/S132/ASSETS.md).\n\n'+dtext('experiments/README.md'))
    c=dtext('CITATION.cff');a='S131 is the latest computed research (mechanism identifiability)';assert a in c
    if candidate:c=c.replace('V3.6.5 is the current unpromoted research candidate','V3.6.6 is the current unpromoted research candidate',1)
    put('CITATION.cff',c.replace(a,'S132 is the latest computed research (conditional reference atlas)',1))
    for n,src in sel.get('ci',{}).items():put(n,(CAMPAIGN/src).read_bytes())
    expected=base.copy();changes={}
    for f in stage.rglob('*'):
        if f.is_file():
            n=f.relative_to(stage).as_posix();changes[n]=HASH(f.read_bytes());expected[n]=changes[n]
    expected.pop('MANIFEST_PUBLICATION.sha256')
    m=''.join(f'{h}  {n}\n' for n,h in sorted(expected.items()))
    put('MANIFEST_PUBLICATION.sha256',m);expected['MANIFEST_PUBLICATION.sha256']=changes['MANIFEST_PUBLICATION.sha256']=HASH(m.encode())
    assert set(base)<=set(expected) and expected[FROZEN]==FROZEN_SHA
    assert all(n.startswith('research/S132/') or n in sel.get('ci',{}) for n in set(expected)-set(base))
    assert set(changes)&set(base)=={'README.md','README.en.md','CHANGELOG.md','DATA_AVAILABILITY.md','experiments/README.md','CITATION.cff','MANIFEST_PUBLICATION.sha256'} | (set(sel.get('ci',{}))&set(base))
    for name,d in [('expected',expected),('changes',changes)]:
        (out/(name+'.json')).write_text(json.dumps(d,sort_keys=True,indent=2)+'\n')
    priv.update({'public/'+n:b for n,b in contents.items()})
    priv.update({'release/'+p.name:p.read_bytes() for p in deliver.iterdir()})
    priv['BACKUP_SCOPE.md']=b'S132 evidence, synthetic outputs and third-party metadata/aggregate only. No restricted raw data, credentials or individual results. V3.6.5 preserved.'
    back=pack(private/'S132_Private_Full.zip',priv)
    info=dict(parent=PARENT,old=len(base),new=len(expected),changed=len(changes),added=len(set(expected)-set(base)),manifest=expected['MANIFEST_PUBLICATION.sha256'],public=archive,private=back)
    (out/'publication.json').write_text(json.dumps(info,indent=2)+'\n')
    plans=[]
    for n in sorted(changes):
        b=(stage/n).read_bytes();plans.append(dict(path=n,size=len(b),sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()))
    (out/'blob_plan.json').write_text(json.dumps(plans,indent=2)+'\n')
    print(json.dumps(info,indent=2))
if __name__=='__main__':main()
