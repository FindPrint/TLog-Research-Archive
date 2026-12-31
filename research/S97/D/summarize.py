import json
from pathlib import Path
p=Path(__file__).resolve().parent
r=json.loads((p/'results.json').read_text())
f=r['freeze']['fit'];h=r['held'];a=json.loads((p/'audit.json').read_text());prov=json.loads((p/'PROVENANCE_AGGREGATE.json').read_text())
out=["# S97-D — Pilote EEG externe : résultats et limites","",
"Comparaison d'acquisitions de même budget de valeurs (256) : temporelle O1 sur une seconde, complémentaire O1+F3 sur 0,5 seconde, transversale O1+F3 sans chronologie. Les 29 champs sont calculés séparément en F3 V3.4.2 figée. Le modèle adaptatif ne consulte que O1 dans la première demi-seconde pour choisir la suite temporelle ou le canal complémentaire.",
"",
"| Source et partition | Groupes qualifiés | Essais | Batteries |","|---|---:|---:|---:|"]
for s,v in f.items():
 for part in ('development','calibration'):
  q=v[part];out.append(f"| {s} {part} | {q['groups_qualified']}/{q['groups_planned']} | {q['trials']} | {q['batteries']} |")
out.append(f"| OpenNeuro HELD | {h['groups_qualified']}/{h['groups_planned']} | {h['trials']} | {h['batteries']} |")
for source,v in r['transfers'].items():
 out+=["",f"## Apprentissage {source} — HELD externe",f"Portes pilotes : **{v['gates_pass']}/{v['gates_total']}**.","","| Configuration | Brier | Erreurs | Couverture | Risque retenu |","|---|---:|---:|---:|---:|"]
 for k,x in v['scores'].items():
  rr='n/a' if x['risk'] is None else f"{x['risk']:.3f}"
  out.append(f"| {k} | {x['Brier']:.6f} | {x['error']}/{h['trials']} | {x['coverage']:.3f} | {rr} |")
 out+=["","| Contraste (ancien → nouveau) | Gain Brier | IC99 par sujets | Porte |","|---|---:|---:|---|"]
 for k,x in v['contrasts'].items():
  out.append(f"| {k} | {x['gain']:+.6f} | [{x['ci99'][0]:+.6f}; {x['ci99'][1]:+.6f}] | {'oui' if x['pass_gate'] else 'non'} |")
 out+=["",f"Politique préfixe, seuil DEV = {f[source]['adaptive_cut']:.6g}; choix CAL {f[source]['adaptive_choices']}."]
out+=["","## Interprétation","À titre descriptif, sur cette sélection équilibrée, une probabilité fixe de 0,5 obtient exactement un Brier de 0,25 : aucun des modèles ne descend sous ce comparateur trivial. Les gains entre configurations sont relatifs, pas une capacité utile démontrée. Le transfert UCI n'est pas un test d'équivalence cognitive : objet contre couleur, montage et référence différents. Les personnes HELD qualifiées sont indépendantes des DEV/CAL, mais trop peu nombreuses pour une conclusion confirmatoire; les intervalles bootstrap par groupes sont exploratoires et les vingt portes pilotes n'ont pas de correction de multiplicité. Aucun résultat ne démontre une loi universelle, la référence 4, une causalité ou une utilité clinique. Le coût égal est le nombre de valeurs consommées par le modèle, non le coût matériel. La calibration externe de l'abstention repose sur une seule personne qualifiée sur deux prévues : seuils non généralisables, politique strictement pilote. Les événements sont datés, mais leur cible est le statut du stimulus, pas la réponse individuelle. La classification post-stimulus n'est pas une prévision de l'événement.",
"","## Intégrité et accès","Les en-têtes et métadonnées du tag sont contrôlés; la taille intégrale des EEG est comparée aux clés annexées, mais leur empreinte intégrale n'est pas vérifiée. Provenance locale par extrait SHA256, et digest agrégé publié. Les résultats et replays sont à l'octet près sur les extraits locaux. Aucune donnée individuelle n'est exportée (ni signaux, identifiants, ni prédictions).",
f"Contrôles d'audit : {a['checks']}, rejeu exact : {a['exact_replay']}.",""]
(p/'REPORT_FR.md').write_text('\n'.join(out))
