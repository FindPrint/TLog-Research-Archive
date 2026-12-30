"""Construct descriptive report and public archive after frozen results and replays."""
import json, collections, hashlib, zipfile, numpy as np
from pathlib import Path
P=Path(__file__).resolve().parent
def read(n):return json.loads((P/n).read_text())
def sha(n):return hashlib.sha256((P/n).read_bytes()).hexdigest()
r=read('RESULTS.json');h=read('HELD.json');native=read('NATIVE_DEV.json')+read('NATIVE_HELD.json');c8=read('C8_AUDIT.json');re=read('REPLAY.json')
atlas=read('ATLAS_DESCRIPTIVE.json')
m=r['metrics'];c=r['contrasts'];g=r['c7']
n=len(h);nworld=n//5
assert n==240 and nworld==48
for line in (P/'COMPANION_REPLAY.sha256').read_text().splitlines():
 expected,name=line.split(maxsplit=1); assert sha(name)==expected
assert (P/'companion_replay.log').read_text().count(': OK')==4
fmt=lambda x:f'{x:.5f}'
mdkey=lambda x:x.replace("|"," / ")
lines=['# S95-A — multiflux, signatures signées et identifiabilité','',
       '## Périmètre et gel','',
       'Monolithe V3.4.1 intact; SHA-256 38fe9c94a17772270d29a05120bf5115a256ea5e98e2983203de7940bb443ba2.',
       'Le gel DEV/CAL, code, seuil et modèles régénérables a été copié dans le dépôt privé avant ouverture de HELD. Aucun résultat physique réel ou causal n’est certifié. 24 DEV, 32 CAL, 48 HELD mondes, 5 états par monde, 4 canaux (U contrôle, Y cible, R redondant, C complémentaire), 5 fenêtres par canal dont trois disjointes et trois imbriquées (micro commun).',
       f'Au total 104 mondes, 520 états, 10 400 vues F3 rangées par rôle et fenêtre (cache exact de calculs dupliqués à l’intérieur d’un monde), 301 600 entrées d’estimateur. HELD : {n} états, 4 800 vues et 139 200 entrées. Le contrôle natif est limité à 24 batteries fixées avant HELD, 696 entrées.',
       'L’ensemble de 29 champs est conservé; C1/C4 n’ont pas d’entrées historiques dédiées et ne sont pas supposées identifiées. Les modèles C7 et C8 restent des qualifications transversales.',
       'La cible est la présence d’un délai dans la dynamique, par opposition à un délai de lecture instrumental ou au nul sans délai. Classification au cutoff 192, pas de prévision avant le changement. Les vues RED/COMP coûtent le même nombre de slots (576), l’axe n’ajoute pas un capteur.',
       '', '## Prédiction sur réserve','',
       '| Vue | Modèle | SIMPLE | SIMPLE + 29 | SIGNED | TRANSVERSE |',
       '|---|---|---:|---:|---:|---:|']
for view in ('RED','COMP'):
 for alg in ('LR','ET'):
  lines.append('| '+view+' | '+alg+' | '+' | '.join(fmt(m[f'{view}|{q}|{alg}']['brier']) for q in ('SIMPLE','SIMPLE_29','SIGNED','TRANSVERSE'))+' |')
lines += ['',f'Nombre de contrastes prédéclarés franchissant le seuil d’amélioration (Brier ≥0,01 et IC 99 % positif) : **{sum(x["passes"] for x in c)}/{len(c)}**. Tous les contrastes sont publiés ci-dessous. Pas de revendication confirmatoire globale en présence de plusieurs comparaisons.',
          '','| Comparateur → candidat | Gain | IC99% | Porte |','|---|---:|---:|---|']
for q in c:
 z=q['gain_ci99'];lines.append(f'| {mdkey(q["base"])} → {mdkey(q["new"])} | {fmt(z[0])} | [{fmt(z[1])}; {fmt(z[2])}] | {"oui" if q["passes"] else "non"} |')
lines += ['', 'Les huit comparaisons RED→COMP (quatre configurations, deux modèles) franchissent leur porte. La lecture transversale complémentaire a le plus faible Brier pour chaque modèle, sans chronologie explicite. Cela indique la valeur du multiensemble de tuples joints sur ces mécanismes, pas une reconstruction du temps. Les signatures signées n’améliorent aucune comparaison par rapport à SIMPLE + 29; leur intérêt descriptif demeure distinct d’un gain prédictif. Dans le cas LR, +29 améliore SIMPLE sur les deux vues, tandis que ExtraTrees ne confirme pas ce gain.']
lines += ['',f'Les {r["alias_pairs"]} paires PHYS/SENSOR appariées ont exactement la même observation RED (U/Y/R), ses 29 champs et toutes ses probabilités ({len(r["aliases"])} modèles; {sum(r["aliases"].values())} égalités exactes). Ce n’est pas un échec de réglage : la lecture redondante ne permet pas de distinguer ces deux mécanismes. C est une mesure de l’état interne distincte par construction; sa présence n’est pas une preuve universelle d’identifiabilité.',
          '', '## Chronologie et transversal', '',
          'Reversal et permutation conjointe préservent exactement les caractéristiques sans temps (même multiensemble de tuples, tri canonique). Le test des modèles SIMPLE figés utilise les données réellement réordonnées; aucun ancien champ 29 n’est réinjecté dans ces vues. Les changements de Brier ne prouvent pas une influence causale.',
          '', '| Modèle | Ordonné | Renversé | Permuté |', '|---|---:|---:|---:|']
for k,v in r['orientation'].items():
 lines.append(f'| {mdkey(k)} | {fmt(m[k]["brier"])} | {fmt(v["REVERSE"]["brier"])} | {fmt(v["PERMUTE"]["brier"])} |')
lines += ['', '### Chemins descriptifs','',
          'Les retards sont estimés sur le support complet par le maximum absolu de corrélation sur −30…+30; le signe de la corrélation est conservé. Les deux flèches d’un chemin ne constituent pas un test causal. Pour chaque état, le tableau compte les mondes où les deux chemins U→C et C→Y retiennent des retards >0; les valeurs complètes par lag et monde restent dans RESULTS.json.',
          '', '| État | deux retards positifs | mondes |', '|---|---:|---:|']
for s in ('NULL','PHYS_POS','PHYS_NEG','SENSOR_POS','SENSOR_NEG'):
 z=[x for x in r['paths'] if x['state']==s];pos=sum(x['paths']['U>C']['lag']>0 and x['paths']['C>Y']['lag']>0 for x in z)
 lines.append(f'| {s} | {pos} | {len(z)} |')
lines += ['', '## Contrôle global C7 et qualification C8', '',
          f'C7 : {g["eligible"]}/168 composantes éligibles sur DEV; max global (pas 168 tests isolés), seuil CAL {g["cutoff"]:.6f}, faux {g["false_alerts"]}/{g["null_count"]} (borne supérieure Wilson 95 % {g["false_wilson_upper"]:.4%}), couverture des NULL {g["null_estimable"]}/{g["null_count"]}; détections alternatives {g["detections"]}/{g["alternate_count"]} (estimables {g["alternate_estimable"]}/{g["alternate_count"]}). Porte : **{"réussie" if g["passes"] else "non réussie"}**. Le nul a lui aussi une amplitude changeante, sans propagation retardée. La calibration n’est pas transportable par hypothèse aux nouvelles familles HELD; la porte évalue ce transfert, pas un p-value universel.',
          f'C8 : {len(c8)} cas propres (deux vues de chaque état) disponibles dans s57 et {4*len(c8)} corruptions déclarées refusées (lacune, valeur manquante, horloge différente, timestamp dupliqué). Le min_common_valid=192 est une condition de support et non une puissance statistique. Les alias RED sont conservés malgré support propre.',
          '', '## Natif, F3 et métrologie', '',
          'Contrôle compagnon préfixé : 12 batteries DEV et 12 HELD sur mondes 0 et 1, PHYS_POS, U/Y/C, MICRO/MACRO. F3 et natif restent deux méthodes; cela n’autorise pas une convergence forcée ni une moyenne. Les médianes d’écart ci-dessous agrègent *uniquement* des écarts du même estimateur sur ces 24 témoins, jamais des ancres. Catégories non arithmétiques.',
          '', '| Champ | support F3/24 | support natif/24 | support commun numérique | médiane écart absolu |', '|---|---:|---:|---:|---:|']
fields=list(native[0]['native']['fields'])
for k in fields:
 a=[x['f3']['fields'][k]['value'] for x in native];b=[x['native']['fields'][k]['value'] for x in native]
 dif=[abs(x-y) for x,y in zip(a,b) if isinstance(x,(int,float)) and isinstance(y,(int,float))]
 lines.append(f'| {k} | {sum(x is not None for x in a)} | {sum(x is not None for x in b)} | {len(dif)} | {"—" if not dif else fmt(float(np.median(dif)))} |')
atlas_totals={}
for k,v in atlas['counts'].items():
    hz=k.split('|')[-1]; ct=np.asarray(v).sum(axis=(0,1)); atlas_totals[hz]=atlas_totals.get(hz,0)+ct
lines += ['', 'Concrètement, InformationD1 natif repose sur la grille d’occupation et l’entropie des cellules tandis que F3 utilise des probabilités de voisinage à rayon variable (avec Theiler). Les écarts observés ne sont donc pas des répliques d’un même calcul au sens flottant; ils doivent être qualifiés séparément sur des géométries de référence. Le nom commun ne suffit pas à les rendre interchangeables.', '', '## Atlas de signes exploratoire (hors gel, aucun test d’hypothèse)', '',
          f'{atlas["number_strata"]} strates (famille, état, source/destination parmi 4 rôles ordonnés, séquentiel/imbriqué) × {len(atlas["fields"])}² chemins de champ = {atlas["number_strata"]*len(atlas["fields"])**2:,} cases orientées. Le 29e champ SpectralRegime est catégoriel et conservé dans les batteries sans arithmétique. Chaque case compte les neuf combinaisons signe×signe, et les cas indisponibles, sur les mondes de la strate. Les variations sont calculées dans le même estimateur avant d’en retenir le signe. Aucun poids, moyenne entre estimateurs, sélection des meilleures cases, test causal ou prétendue découverte. L’horizon imbriqué est une comparaison d’échelle, pas une avance temporelle. Ce complément est explicitement descriptif et ne change aucune comparaison prédéclarée.',
          '', f'À titre de contrôle de comptage seulement, les cases séquentielles contiennent {int(atlas_totals["SEQUENTIAL"][2]+atlas_totals["SEQUENTIAL"][6])} occurrences de signes opposés et {int(atlas_totals["SEQUENTIAL"][0]+atlas_totals["SEQUENTIAL"][8])} de signes non nuls concordants; {int(atlas_totals["SEQUENTIAL"][9])} sans support commun. Ces occurrences sont répétées et corrélées (mêmes mondes, rôles, estimateurs); aucune fréquence physique ou analyse indépendante n’en est déduite.', '', '## Conclusion scientifique','',
          'La structure des chemins dépend de la dynamique, de ce que mesure réellement chaque capteur et du support d’observation. Les comparaisons contre le nul et la complémentarité contrôlée servent à distinguer la quantité d’information de sa représentation. Les signatures dérivées des mêmes données n’apportent pas une acquisition indépendante. Les résultats numériques ci-dessus ne valident ni les huit classes comme loi, ni le seuil 4, ni une chaîne universelle entre classes. Les résultats négatifs sont conservés intégralement. L’expérience ne prétend pas tirer des relations temporelles d’une observation transversale sans axe temporel.',
          '', '## Reproductibilité','',
          f'Rejeu : {re["held_worlds_recomputed"]} mondes réservés complets recalculés à l’identique; modèles et toutes probabilités CAL/HELD, scores et contrastes exacts. Les contrôles compagnons (NATIVE_DEV, NATIVE_HELD, C8 et atlas) ont également été rejoués et comparés octet par octet dans COMPANION_REPLAY.sha256. Les fichiers DEV/CAL/HELD bruts, statuts, code, protocole et manifestes sont fournis. Voir REPLAY_FR.md; aucune donnée individuelle, modèle pickle ou archive privée imbriquée. Les tests de support C8 ne démontrent pas le comportement sur d’autres appareils.']
(P/'REPORT_FR.md').write_text('\n'.join(lines)+'\n')
# Public package has synthetic data only, without private preheld ZIP or pickle.
files=['run.py','PROTOCOL_FR.md','DEV.json','CAL.json','CAL_PRED.json','C7_FROZEN.json','REGISTRY.json','PREHELD.json','NATIVE_PROTOCOL_FR.md','native_audit.py','NATIVE_DEV.json','NATIVE_HELD.json','C8_PROTOCOL_FR.md','c8_audit.py','C8_AUDIT.json','SUPPLEMENT_PREHELD.json','HELD.json','HELD_PRED.json','RESULTS.json','REPLAY.json','COMPANION_REPLAY.sha256','companion_replay.log','atlas_descriptive.py','ATLAS_DESCRIPTIVE.json','REPLAY_FR.md','ENVIRONMENT.json','REPORT_FR.md','build_report.py']
(P/'MANIFEST.sha256').write_text(''.join(f'{sha(n)}  {n}\n' for n in files))
out=P/'S95_A_Multiflux_Signed_Public.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for n in files+['MANIFEST.sha256']:z.write(P/n,n)
with zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 for n in files:assert hashlib.sha256(z.read(n)).hexdigest()==sha(n)
print(out.name,out.stat().st_size,sha(out.name),len(files),'hashes')
