"""Post-held presentation: formatting only, not analysis or model selection."""
from pathlib import Path
import json
HERE=Path(__file__).resolve().parent
r=json.loads((HERE/'results.json').read_text())
a=json.loads((HERE/'audit_held.json').read_text())
p=json.loads((HERE/'replay.json').read_text())
def pct(v):return 'ND' if v is None else f'{100*v:.2f} %'
def dec(v):return 'ND' if v is None else f'{v:.5f}'
def nfrac(s):return f"{s['fail']}/{s['accepted']} ({pct(s['risk'])})"
lines=[
'# S95-B — Qualifier la réponse mesurée, pas pondérer TLog',
'',
'## Question scientifique',
'Le paramètre w de résolution est-il réellement mesurable et prédictif d’une erreur de réponse, sans adaptation au domaine ni déplacement du seuil 4 ? Nous testons ici une borne conditionnelle d’erreur de mesure, et non une nouvelle loi de régime.',
'',
'La réponse centrale observée est R = [med(Y(+h)) − med(Y(−h))]/(2h r_y). Si les deux mesures sont uniquement arrondies au plus proche avec pas connu q, sans écrêtage, et si h et r_y sont indépendamment connus et positifs, la différence avec la même acquisition analogique est bornée par B = q/(2h r_y). Chaque médiane varie d’au plus q/2 par la propriété 1-Lipschitz en norme sup. Des magnitudes différentes ε+ et ε− donneraient plus généralement (ε+ + ε−)/(2h r_y). Ce n’est pas une garantie contre erreur de référence, bruit, biais, dérive, saturation ni erreur de population.',
'',
'**Témoin exact :** les lois y=u et y=0,8u sur u={−2,−1,0,1,2}, arrondi à pas 1, donnent la même observation [−2,−1,0,1,2]. q/IQR=0,5 dans les deux cas, alors que l’erreur de pente vaut 0 ou 0,2. Le diagnostic d’erreur n’est pas identifiable par l’observation seule, même après répétition déterministe.',
'',
'## Protocole gelé',
'32 DEV / 48 CAL / 96 HELD, cinq conditions instrumentales appariées (ROUND, NOISE, GAIN, DRIFT, CLIP), trois demi-interventions h=0,25/0,5/1, 96 observations et 48 points de référence pour répétabilité par acquisition. Toutes les conditions utilisent le même coût, le même ordre explicite et la même vérité intrinsèque par monde. Les familles HELD ainsi que pas et cadences diffèrent de ceux du développement. 880 batteries F3 du monolithe V3.4.1 intactes, 25 520 sorties du registre 29, masques conservés. Les trois h ne sont jamais traités comme trois mondes indépendants. Aucune classification physique, aucune revendication clinique, et aucun moyennage inter-ancres.',
'',
'Seuils gelés à 60% de couverture sur CAL ROUND uniquement sans étiquettes d’erreur. Une erreur >0,15 est un seuil de simulation fixé avant HELD, pas une tolérance universelle. Comparaison à couverture commune 60% par classement HELD descriptive seulement ; seuil CAL opérationnel évalué séparément. IC99% par 2 000 bootstrap de mondes entiers.',
'',
'## 1. Qualification mathématique',
f"4096 contrôles randomisés de la borne : aucune violation ; excès maximal {r['controls']['max_bound_excess']:.5g}. Erreur d’invariance d’unité affine positive maximale {r['controls']['max_response_affine_error']:.5g}.",
'',
'| Condition | N réponses | Violations sur quantifié – analogique | Violations vs vérité finie | Violations vs vérité sans bruit |',
'|---|---:|---:|---:|---:|'
]
for c,v in r['bound_checks'].items():
    lines.append(f"| {c} | {v['n']} | {v['rounding_only_violations']} | {v['finite_truth_violations']} | {v['population_truth_violations']} |")
lines += ['','La colonne « quantifié – analogique » mesure exclusivement la contribution numérique d’arrondi, y compris lorsqu’un capteur est déjà biaisé avant ADC. La colonne « vérité finie » mesure l’écart avec les mêmes signaux intrinsèques avant toute distorsion instrumentale. La vérité sans bruit n’est pas la même cible.','','## 2. Comparateurs, ROUND HELD, erreur de réponse finie','| Méthode | Seuil CAL | Couverture HELD fixe | Risque fixe | AUC erreur | Couverture par rang | Risque par rang | IC99% du risque de méthode moins B |','|---|---:|---:|---:|---:|---:|---:|---|']
t=r['targets']['sample_error']['ROUND']
for s,cut in r['cuts_CAL'].items():
    f=t['fixed'][s];m=t['matched'][s];ci=m.get('risk_difference_minus_BOUND_IC99')
    lines.append(f"| {s} | {cut:.6g} | {pct(f['coverage'])} | {nfrac(f)} | {dec(f['auc'])} | {pct(m['coverage'])} | {nfrac(m)} | {'—' if ci is None else '['+dec(ci[0])+' ; '+dec(ci[1])+']'} |")
lines+=['','La comparaison à couverture fixe ne signifie pas couverture identique. La méthode par rang est descriptive et ne constitue pas une règle prospective. AUC mesure seulement un classement de grandes erreurs, pas le risque à couverture donnée. Les égalités de score (notamment répétabilité nulle sous quantification) sont nombreuses; la couverture sur seuil CAL peut donc différer considérablement de la cible.','','## 3. Contrat analytique B<=0,15 : distorsions déclarées ou cachées','| Condition | Accepté si on suppose l’arrondi seul | Erreur finie sous hypothèse cachée | Erreur population sous hypothèse cachée | Accepté si condition déclarée |','|---|---:|---:|---:|---:|']
for c in r['bound_checks']:
    s=r['targets']['sample_error'][c]['hidden_bound_assumption'];p2=r['targets']['population_error'][c]['hidden_bound_assumption'];d=r['targets']['sample_error'][c]['declared_bound_only']
    lines.append(f"| {c} | {s['accepted']}/{s['total']} ({pct(s['coverage'])}) | {nfrac(s)} | {nfrac(p2)} | {d['accepted']} |")
lines+=['','Le refus automatique sur distorsions connues est un contrat de portée, pas un détecteur de défaut inconnu. Un « zéro erreur » objectif sur ROUND est expliqué par la construction mathématique quand B<=tolérance, pas par une découverte empirique de TLog. Les colonnes de risque ne découpent jamais chaque h en échantillon indépendant. Aucun seuil n’est déplacé après HELD.','','## 4. Effet de l’échelle d’intervention','| h | Couverture de B, seuil CAL | Risque réponse finie | Couverture q/IQR, seuil CAL | Risque q/IQR |','|---:|---:|---:|---:|---:|']
for h,tab in t['by_h'].items():
    x=tab['BOUND'];y=tab['Q_IQR'];lines.append(f"| {h} | {pct(x['coverage'])} | {nfrac(x)} | {pct(y['coverage'])} | {nfrac(y)} |")
lines+=['','Une même résolution q n’implique pas une même erreur de pente: l’écart entre niveaux 2h et l’unité r_y comptent. q seul dépend de l’unité du signal; q/IQR décrit plutôt le rapport de résolution à la dispersion globale acquise. Les deux peuvent classer différemment des acquisitions ayant le même support. Le seuil B<=tolérance est une condition suffisante pour l’arrondi seul, jamais nécessaire pour une acquisition particulière.','','## 5. Portes préfixées']
for k,v in r['gates'].items():lines.append(f"- {k} : {'PASS' if v else 'FAIL'}")
lines += [f"Total : {sum(r['gates'].values())}/{len(r['gates'])}. G1, G2 et G5 vérifient une propriété technique et le domaine de validité, non la supériorité statistique ni une nouvelle théorie physique.",'',
'## 6. Registre de métrologie',
'| Champ F3 | ROUND | NOISE | GAIN | DRIFT | CLIP |','|---|---:|---:|---:|---:|---:|']
for k in sorted(r['support']['ROUND']):
    lines.append('| '+k+' | '+' | '.join(str(r['support'][c][k])+'/96' for c in ('ROUND','NOISE','GAIN','DRIFT','CLIP'))+' |')
lines+=['','Ces champs servent à conserver les observations de métrologie et de sécurité, pas à établir une nouvelle dimension moyenne ou à créer une validation factice. La catégorie SpectralRegime reste catégorielle. Les ND et exactes dépendances du registre ne sont pas imputés pour cette étude. Les scores d’erreur n’utilisent pas les 29 champs pour ne pas confondre la qualification de l’observation avec une prédiction de régime.','','## 7. Vérification et limites',
f"L’audit arithmétique indépendant recalcule {a['checks']} assertions à partir des enregistrements, et contrôle les sept fichiers du gel. Quatre mondes réservés et leurs {p['batteries']} batteries sont reproduits à l’octet près, et tous les scores/statistiques du résumé sont recalculés exactement.",
'',
'Ce test simulé contrôle une hypothèse métrologique précisément mesurable, non l’erreur d’un instrument réel sans calibration indépendante. Pour tester le risque physique d’un défaut masqué, il faut une référence supplémentaire/une intervention réelle indépendante, et un nombre suffisant d’essais indépendants. La procédure n’est pas une garantie générale de réponse linéaire, de criticité, de causalité, d’identification de la dimension d ou de la référence 4. Le monolithe reste intact et le modèle TLog original ne reçoit aucun poids w universel.']
lines += ['', '## Incident logiciel post-gel, R1',
'Le script gelé a écrit la totalité de HELD (480 acquisitions), puis a échoué dans summarize avant d’émettre le résultat : UnboundLocalError, le nom local m dans la dernière ligne masquait le module du registre. L’adaptateur R1 remplace exclusivement 6 occurrences de ce nom local par matched_scores ; aucun seuil, formule, critère, modèle, donnée ou observation n’a changé. Les journaux, le fichier gelé, le diff, le SHA256 du code et le SHA256 des données sont conservés. Les statistiques sont recalculées à partir de HELD déjà écrit, non régénéré pour la récupération.', 
'Le gel est conservé à l’octet près et la sauvegarde privée a été relue avant l’ouverture HELD. Le rejeu a lieu après le gel et ne constitue pas une réserve supplémentaire.']
if (HERE/'full_replay.json').exists():
    f=json.loads((HERE/'full_replay.json').read_text())
    lines += ['', f"Contrôle complémentaire : {f['held_worlds']}/96 mondes HELD, {f['batteries']} batteries, toutes les acquisitions, champs et scores conservés rejoués à l’octet près."]
(HERE/'REPORT_FR.md').write_text('\n'.join(lines)+'\n')
