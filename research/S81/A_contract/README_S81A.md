# S81-A — qualification conditionnelle agnostique et réfutation prospective

## Verdict

**Deux portes sur quatre réussissent, uniquement des contrôles de qualification conçus dans le banc. Aucune adoption scientifique.** Le mécanisme de qualification n'améliore pas le risque de prédiction à couverture égale, et le nul relatif à l'échelle macro est mal calibré. La référence 4 ne se déduit pas du banc.

Le moteur V3.2.6 candidate est gelé (empreinte `0165f55e785885c918767c5fb1de9d397d46f2832e40a0f13d13eb947437b636`); aucune modification de théorie ni de monolithe. Le protocole et le code sont vérifiés avant DEV. Le fit et les coupures nulles ont été sauvegardés avant HELD dans le coffre privé (confirmation de lecture exacte par le coordinateur). Les résultats, le fit et la trace sont rejoués à l'identique dans le même environnement.

## Portée et résultats

128 groupes HELD actifs, 64 nuls, familles de courbure indépendantes du DEV; 8 copies appariées de chaque groupe à trois fenêtres, 24 positions par vue, soit 48 observations scalaires de réponse/référence et trois mesures du standard par scénario. Chaque vue fournit trois horizons (neuf orientations). Les vérités de la cible proviennent du futur de la fonction latente, sans bruit de mesure supplémentaire; elles ne sont pas données au modèle. Le mot "indépendamment" du protocole signifie une valeur future indépendante du calcul des caractéristiques, non un second dispositif expérimental réel.

La comparaison utilise les mêmes six colonnes numériques et les mêmes logits pour les deux sélections. C8 refuse seulement sur métadonnées et calibration indépendante. Le comparateur conserve, rétrospectivement, les logits les plus éloignés de zéro au même nombre de décisions, ce qui **ne constitue pas un seuil opérationnel prospectif**. Le caractère prospectif porte sur le fit, les critères et les groupes réservés. Le plan pré-gelé mentionne 64 CAL actifs mais ils ne sont pas exploités; seuls les 32 CAL nuls déterminent les trois seuils C7.

Vue primaire macro→horizon 0,50, fixée avant HELD :

| Critère | Résultat | Porte |
|---|---:|---|
| Propre admis | 128/128 | oui, structure |
| Corruptions déclarées/calibrables admises | 0/768 | oui, structure |
| Risque qualifié C8 | 89/256 = 34,77 % | non |
| Risque confiance, même couverture | 35/256 = 13,67 % | comparateur |
| Gain de risque (confiance − qualifié) | −21,09 points, IC95 % [−25,40;−16,68] | non |
| C7, faux positifs macro | 10/64 = 15,63 %, borne Wilson 26,43 % | non |

C8 couvre 25 % des décisions, avec 128 propres et 128 biais cachés. Les propres produisent 21 erreurs, les biais cachés 68. Les huit conditions n'ont pas d'étiquette révélée au modèle; les corruptions détectables sont intentionnellement construites pour violer le contrat, donc leur refus vérifie les règles, pas une capacité de découverte de défauts inconnus. Les mêmes décisions confidentes rétrospectives ne constituent pas non plus une solution au contrôle C7. Les trois fenêtres donnent respectivement 3/64, 0/64 et 10/64 fausses alertes, sans sélection postérieure de la meilleure fenêtre. Sur les neuf orientations, le risque C8 est toujours supérieur au comparateur à couverture égale, avec dégradation de 16,8 à 23,8 points.

## Distinctions mathématiques

- Une déclaration de spatial D ne signifie pas que la dimension fractale d a été estimée; m reste une dimension de représentation. Ici d est explicitement absent, et aucun d=4 n'est forcé. La cible est une croissance relative à une référence indépendante.
- Dans le banc, la référence est un profil de puissance généré puis observé avec son propre bruit, pas une loi physique validatée. La procédure n'est pas une recherche de seuil dimensionnel.
- Exactement, avec g=ln(n), (d-r)g+(r-4)g=(d-4)g. Ajouter g à une régression linéaire et changer r ne modifie pas l'espace des prédicteurs. Le témoin numérique donne un résidu maximal de 1,78e−15. Avec des contraintes/penalties, les paramétrisations peuvent produire différentes prédictions; cela ne prouve toujours pas une référence physique.
- Si q observé = gain×q physique, deux mécanismes (q physique, gain) et (q physique×exp(at), gain×exp(−at)) sont observationnellement identiques alors que leurs pentes physiques diffèrent de a. Un certificat déclaratif et une calibration inchangée avant l'apparition du défaut ne permettent pas de lever cette symétrie. Un instrument supplémentaire, couvrant le même support, est nécessaire pour lever ce cas.

## Contrat documentaire séparé

`contract_schema.json` et `contract_validator.py` sont un prototype distinct de la banque gelée, vérifié sur 13 cas de construction (y compris coordonnées invalides, effectif inexpliqué, entiers énormes). Ils couvrent axe/unité, support positif ordonné, effectifs nominaux/retenus/effectifs, distinctions D/d/m, référence externe ou empirique DEV scellée, interaction déclarée, nul C7 nommé, et motifs C8. Le contrat n'est pas une preuve de provenance : il vérifie la cohérence et ne vérifie pas la source physique ni la causalité. Il accepte plusieurs types d'axes, mais seulement les unités enregistrées et les réponses positives de même unité; extension nécessaire à d'autres types. Aucun statut ne certifie une physique. Ne pas intégrer au monolithe comme détecteur à ce stade.

## Rejeu

Préparer `A/` avec les fichiers de ce dossier et `root/TLog_V3_2_6_Universel_Candidate.py` en dossier frère. Python avec NumPy 2.3.5 et scikit-learn 1.8.0 (versions effectivement utilisées). Le script refuse tout moteur d'empreinte différente.

```sh
sha256sum -c PRE_DEV.sha256
sha256sum -c CONTRACT.sha256
python test_contract.py
python s81a.py fit --fit fit_replay.json
cmp fit.json fit_replay.json
python s81a.py held --fit fit_replay.json --out results_replay.json
cmp results.json results_replay.json
python export_trace.py trace_replay.jsonl.gz
cmp trace.jsonl.gz trace_replay.jsonl.gz
```

Trace : 4 608 enregistrements groupés par vue, dont 3 logits par enregistrement, raisons de refus et vérité future; les groupes appariés ne sont jamais comptés comme indépendants dans l'IC bootstrap. Recalcul indépendant des risques par vue depuis les lignes exportées. Rejouabilité dans le même environnement seulement; aucune promesse de portabilité bit à bit.
