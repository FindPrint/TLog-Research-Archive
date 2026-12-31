"""Build 69 chronological pages from already public S98 source index.
Copies only small public Markdown report members of re-hashed selected ZIPs.
No private data, no archive rewrite, no full bulk duplication."""
from pathlib import Path,PurePosixPath
import csv,hashlib,zipfile,io,json,urllib.request,urllib.parse,concurrent.futures,re,collections,posixpath
r=Path(__file__).resolve().parent;root=r.parent/'root';dest=r/'stage';dest.mkdir(exist_ok=True)
prev=root.parent.parent/'s98/root/S98_merged_codeload.zip'
old=json.loads((root/'expected.json').read_text())
byhash=collections.defaultdict(list)
for k,v in old['sha256'].items():byhash[v].append(k)
idx=json.loads((r.parent/'history_public/INDEX_HISTORIQUE_S01_S69.json').read_text())
checks=json.loads((r.parent/'history_public/HISTORICAL_ARCHIVE_CHECKS.json').read_text())['checks']
sha=lambda b:hashlib.sha256(b).hexdigest()
def put(p,s):
    f=dest/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(s if isinstance(s,bytes) else s.encode())
def rel(p,q):return posixpath.relpath(q,posixpath.dirname(p))
def label(x):return x.replace('|','\\|').replace('\n',' ')
pinned=idx['historical_raw_prefix']
with zipfile.ZipFile(prev) as z:
    p=z.namelist()[0];source=json.loads(z.read(p+'docs/s67/SOURCE_INDEX.json'))
sources={x['campaign'][:7]:x for x in source['stages'] if re.match(r'F25-S\d\d',x['campaign'])}
assert set(sources)=={f'F25-S{i:02}' for i in range(1,67)}
allrefs=[(x['campaign'],s) for x in sources.values() for s in x['report_sources'] if s.get('resolved')]
needed=set()
for camp,s in allrefs:
 if s['sha256'] not in byhash and s.get('member') and s['member'].lower().endswith('.md') and 0<s['bytes']<=100000:
  n=s['resolved_ref'].split('::')[0]
  if n in checks:needed.add(n)
def fetch(n):
 try:
  with urllib.request.urlopen(urllib.request.Request(pinned+urllib.parse.quote(n),headers={'User-Agent':'TLog-history-navigation'}),timeout=40) as f:b=f.read()
  assert len(b)==checks[n]['bytes'] and sha(b)==checks[n]['sha256']
  z=zipfile.ZipFile(io.BytesIO(b));assert z.testzip() is None
  return n,z,None
 except Exception as e:return n,None,type(e).__name__
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
 gets=list(pool.map(fetch,sorted(needed)))
archives={n:z for n,z,e in gets if z is not None};failures={n:e for n,z,e in gets if z is None}
# Use every exact existing in-tree copy where possible, otherwise copy only
# verified, originally public, small reports; conservative content screening.
def preferred(paths):
 return sorted(paths,key=lambda p:(not p.startswith('research/'),len(p),p))[0]
def safe_markdown(b):
 try:s=b.decode('utf-8')
 except UnicodeError:return False
 # Only already-public text reports. Omit possible credentials, emails, or
 # explicit per-person identifiers; leave original public archive link intact.
 if re.search(r'(?i)(ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|-----BEGIN (?:RSA |OPENSSH )?PRIVATE KEY-----|[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|\bsub-\d{3,}\b|\bpatient[_ -]?id\s*[:=]\s*[A-Za-z0-9_-]+)',s):return False
 if '\0' in s:return False
 return True
copies=[];refs_out=[];mapping={};new_doc_hash={}
for c in idx['campaigns']:
 camp=c['campaign'];n=int(camp[1:]);base=f'research/{camp}'
 path=base+'/README.md' if base+'/README.md' not in old['paths'] else base+'/ARCHIVES_HISTORIQUES.md'
 assert path not in old['paths']
 mapping[camp]=path
 # Guard: exact source refs are from public index only.
 if n<=66:
  src=sources[f'F25-{camp}']
  refs=src['report_sources']
 else:
  src=None;refs=[]
 report_rows=[]
 for j,s in enumerate(refs,1):
  if not s.get('resolved'):
   report_rows.append((s['declared_ref'],'non résolu dans inventaire historique',None,None));continue
  h=s['sha256'];target=None;status='source épinglée, non recopiée ici'
  if h in byhash:
   target=preferred(byhash[h]);status='copie suivie exacte (SHA256)'
  elif h in new_doc_hash:
   target=new_doc_hash[h];status='copie publique exacte (SHA256)'
  else:
   m=s.get('member');bundle=s['resolved_ref'].split('::')[0]
   if m and bundle in archives and m.lower().endswith('.md') and 0<s['bytes']<=100000:
    b=archives[bundle].read(m)
    assert sha(b)==h and len(b)==s['bytes']
    if safe_markdown(b):
     name=re.sub(r'[^A-Za-z0-9_.-]','_',PurePosixPath(m).name)
     path2=f'{base}/rapports/{j:02d}_{h[:10]}_{name}'
     assert path2 not in old['paths']
     put(path2,b);new_doc_hash[h]=path2;target=path2;status='copie publique exacte vérifiée'
     copies.append(dict(campaign=camp,path=path2,sha256=h,size=len(b),original_archive=bundle,member=m))
    else:status='source épinglée ; écran de contenu, pas de copie'
  display=s.get('member') or PurePosixPath(s['resolved_ref']).name
  url=rel(path,target) if target else s['url']
  report_rows.append((display,status,h,url))
  refs_out.append(dict(campaign=camp,ref=s['resolved_ref'],sha256=h,target=target,status=status,url=s['url']))
 # existing local public reports for S67/68/69 not nested in old source index.
 if n>=67:
  prefix={67:'docs/s67/',68:'docs/s68/',69:'research/S69/'}[n]
  for k in old['paths']:
   if k.startswith(prefix) and k.endswith('.md') and ('README' in k or 'REPORT' in k or 'RAPPORT' in k or 'SYNTHESIS' in k or 'MIGRATION' in k):
    report_rows.append((PurePosixPath(k).name,'rapport public suivi exact',old['sha256'][k],rel(path,k)))
 # Build page; don't alter original reports/assets/old docs.
 title=f'# {camp} — Rapports et archives scientifiques historiques'
 lines=[title,'','[Index chronologique](../../docs/histoire/PARCOURS_S01_S69.md) · [Historique](../../HISTORIQUE.md)']
 nav=[]
 if n>1:nav.append(f'[S{n-1:02d} ←](../../docs/histoire/PARCOURS_S01_S69.md#s{n-1:02d})')
 if n<69:nav.append(f'[→ S{n+1:02d}](../../docs/histoire/PARCOURS_S01_S69.md#s{n+1:02d})')
 else:nav.append('[→ S70 et suivantes](../../experiments/README.md)')
 lines+=[' · '.join(nav),'',
        f"Portée : {'sélection historique publique, distincte de l’original cumulatif complet' if n<=37 else 'preuves publiques, non preuve de complétude privée'}.",
        f"Audit de conservation du 31 décembre 2026 : {c['reopened_bundle_count']}/{c['indexed_bundle_count']} archives ou assets indexés relus; autres objets indexés vérifiés à l’arbre historique lorsque applicable. Aucun recalcul scientifique effectué.",
        f"[Inventaire public d’origine]({c['public_inventory']}) · [Exemple de téléchargement direct vérifié]({c['direct_verified_example']})."]
 if src:
  outcome=src['index_outcome']
  lines+=['',f"État indexé dans l'archive S67 : {outcome} (qualification historique; pas un nouveau verdict).",
          f"Reproductibilité indexée : {src['index_replay_status']}."]
 lines+=['','## Rapports et provenance','',
         'Liens vers un document lisible directement lorsqu’une copie publique exacte existe. Pour un document conservé dans une archive, le lien ouvre le ZIP épinglé et la colonne indique son membre. Les notes cumulatives peuvent être partagées entre campagnes.','',
         '|Rapport / chemin membre|Qualification|SHA-256|','|---|---|---|']
 for display,st,h,url in report_rows:
  link=f'[{label(display)}]({url})' if url else label(display)
  lines.append(f'|{link}|{label(st)}|{h or "non résolu"}|')
 if not report_rows:lines.append(f"|[Voir l'inventaire original]({c['public_inventory']})|Source indexée|—|")
 lines+=['','## Archives et empreintes','',
         '|Fichier|Octets|SHA-256|Vérification de cette session|','|---|---:|---|---|']
 for a in c['assets']:
  url=a.get('url') or pinned+urllib.parse.quote(a['asset'])
  lines.append(f"|[{label(a['asset'])}]({url})|{a['bytes']}|{a['sha256']}|{'Octets vérifiés (CRC si ZIP)' if a['byte_crc_verified'] else 'Objet et taille présents, non redéchargé'}|")
 lines+=['','**Limite :** les éléments originaux privés et les données exclues de la publication historique ne sont ni réintroduits ni présumés disponibles. Ce dossier est une porte d’entrée, pas une nouvelle archive d’expérience. Le SHA permet de comparer les copies ; en cas de doute, utiliser l’archive épinglée.','']
 put(path,'\n'.join(lines))
for z in archives.values():z.close()
lines=['# Parcours chronologique des 69 premières campagnes','',
       'Chaque campagne dispose d’un dossier public distinct; les rapports déjà publics et revalidés sont consultables directement lorsqu’ils sont disponibles, sinon le membre et son archive épinglée sont indiqués. Aucun ZIP volumineux dupliqué dans main.','',
       '[Historique et audit de conservation](../../HISTORIQUE.md) · [Index de vérification exact](INDEX_HISTORIQUE_S01_S69.md)','']
for c in idx['campaigns']:
 camp=c['campaign'];p=mapping[camp]
 lines += [f'## {camp}',f"[Ouvrir le dossier {camp}](../../{p}) · {c['reopened_bundle_count']}/{c['indexed_bundle_count']} archives/assets réouverts · [ZIP témoin]({c['direct_verified_example']})",'']
put('docs/histoire/PARCOURS_S01_S69.md','\n'.join(lines))
report=dict(prior_head=idx['main_observed_commit'],historical_commit=idx['historical_commit'],pages=mapping,downloaded_archives=len(archives),byte_verified_acquired_bytes=sum(checks[n]['bytes'] for n in archives),failed_archive_reads=failures,exact_report_copies=copies,report_references=refs_out,scope='public report navigation; no private source, no data or bulk zip copied')
put('docs/histoire/NAVIGATION_AUDIT.json',json.dumps(report,indent=2,ensure_ascii=False))
print(json.dumps(dict(campaign_pages=len(mapping),existing_links=sum(x['status'].startswith('copie suivie') for x in refs_out),exact_new_copies=len(copies),copied_bytes=sum(x['size'] for x in copies),archives_downloaded=len(archives),archive_failures=failures,references=len(refs_out)),indent=2))
