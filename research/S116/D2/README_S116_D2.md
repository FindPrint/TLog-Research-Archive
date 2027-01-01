# S116-D2 — Toutes les combinaisons des familles d'estimateurs

Addendum exploratoire au banc biologique S116-D (FRAP Snf1, 70 cellules, 47 DEV, 23 HELD, une seule occasion indépendante HELD). Les résultats D restent intacts. La même réserve a déjà été consultée ; il ne s'agit pas d'une confirmation indépendante. Il est scientifiquement important de tester les interactions des familles sans moyenner les ancres. Nous conservons donc toutes les combinaisons, sans choix de gagnant ni recalibration.

Les 15 sous-ensembles non vides des classes C2, C3, C5, C6 sont ajoutés au BASE à budget temporel identique, avec les mêmes transformations apprises en DEV, modèles et groupes. C1 et C4 restent les témoins physiques et descriptifs du BASE ; C7 et C8 demeurent des gardes de qualification, pas des mesures à moyenner avec les autres familles. L'erreur est la MAE, une baisse est favorable.

| Familles ajoutées au BASE | Nombre de champs demandés | Ridge | ExtraTrees |
|---|---:|---:|---:|
| BASE | 0 | 0.064112 | 0.072638 |
| C2 | 7 | 0.066283 | 0.072704 |
| C3 | 5 | 0.064641 | 0.071139 |
| C5 | 6 | 0.065953 | 0.070772 |
| C6 | 11 | 0.063890 | 0.069925 |
| C2+C3 | 12 | 0.068067 | 0.073539 |
| C2+C5 | 13 | 0.069452 | 0.072148 |
| C2+C6 | 18 | 0.069063 | 0.074965 |
| C3+C5 | 11 | 0.066194 | 0.071371 |
| C3+C6 | 16 | 0.064145 | 0.072693 |
| C5+C6 | 17 | 0.065706 | 0.071971 |
| C2+C3+C5 | 18 | 0.070029 | 0.072013 |
| C2+C3+C6 | 23 | 0.071027 | 0.073039 |
| C2+C5+C6 | 24 | 0.071134 | 0.075109 |
| C3+C5+C6 | 22 | 0.065210 | 0.070217 |
| C2+C3+C5+C6 | 29 | 0.072182 | 0.072506 |

**Résultat : 1/15 sous-ensembles présente simultanément une amélioration apparente sur les deux modèles. Il s'agit de C6 seule.** Aucun des 11 sous-ensembles contenant au moins deux familles n'améliore conjointement les deux modèles. Cela ne démontre nullement l'absence de synergies dans d'autres régimes physiques : ici le signal est une récupération nonstationnaire FRAP, un seul événement par cellule, une réserve limitée à une occasion expérimentale. Le seul résultat local favorable n'autorise aucune promotion, aucun poids optimisé, aucun regroupement nouveau.

Les 58 MAE des 29 ajouts individuels sont exactement reproduites à partir des mêmes données dérivées. Les 12 MAE du BASE, des quatre familles seules et de l'ensemble complet sont identiques à celles de S116-D. La première vérification a révélé un écart d'arrondi d'environ 2×10⁻¹⁷ dû à l'ordre alphabétique des clés JSON ; le script restaure l'ordre historique des caractéristiques avant le rejeu. Deux exécutions indépendantes finales sont identiques octet par octet.

Le protocole est fixé après S116-D, non avant consultation de ses résultats, et les 15 combinaisons sont exhaustives. Aucun changement des seuils, ni sélection de modèle selon HELD. Pas de validation CSD, ni de référence 4, ni modification du monolithe.

## Reproduction

Utiliser la reconstruction des données dérivées privées du programme source S116-D (option `--private-output derived.json`, à partir du CSV auteur et du monolithe vérifiés ; ne pas redistribuer les données brutes). Ensuite :

```sh
python combinations.py --derived derived.json --original-code ../D/run.py --original-result ../D/result.json --output replay.json
cmp result.json replay.json
```

Les chemins ci-dessus sont exemples selon l'organisation des fichiers. L'identifiant du script original et du résultat original sont fixés dans le JSON afin d'assurer la traçabilité.

## Quand les combinaisons semblent-elles utiles ?

À la demande d'un approfondissement, les erreurs conditionnelles ci-dessous ont été calculées **sans ajuster de modèle par condition**, après le tableau global. Les 90 scores conditionnels des sous-ensembles (15 × 2 modèles × 3 conditions), et 6 du BASE, figurent au JSON. Ils réutilisent la même occasion réservée.

| Condition HELD | 8/9/6 cellules | BASE Ridge / ET | C6 Ridge / ET | Combinaisons à gain apparent conjoint (ΔMAE Ridge / ET) |
|---|---:|---|---|---|
| glu005 | 8 | 0,08178 / 0,08876 | 0,08443 / 0,08828 | C3 (+0,00132 / +0,00126) |
| glu2 | 9 | 0,04768 / 0,04613 | 0,04278 / 0,04192 | C6 (+0,00491 / +0,00421) ; C3+C6 (+0,00390 / +0,00032) ; C5+C6 (+0,00041 / +0,00198) ; C3+C5+C6 (+0,00254 / +0,00234) |
| gly2 | 6 | 0,06520 / 0,09091 | 0,06817 / 0,08746 | C2 (+0,00024 / +0,00057) ; C3+C5 (+0,00034 / +0,00477) |

Delta positif = meilleure MAE. Les gains conditionnels sont faibles et leur signe dépend du milieu biologique et du modèle. Par exemple, C6 aide les deux prédicteurs pour glu2 mais détériore Ridge pour glu005 et gly2 ; son gain global provient surtout de glu2. L'ajout de C3 aux champs C6 diminue ici le gain apparent, bien que leur combinaison reste favorable sur glu2.

La disponibilité instrumentale dépend aussi des préfixes : GraphDimension est disponible sur 3/8, 4/9 et 2/6 trajectoires respectivement ; LocalPCA sur 2/8, 1/9 et 1/6 ; SpectralDimension sur 0/8, 1/9 et 0/6 ; les quatre champs non estimables sont toujours refusés. Un flux ou groupe d'estimateurs peut ainsi devenir informatif, redondant ou indisponible selon son support, sans qu'un tel changement soit une preuve causale. Les différences observées ne permettent pas d'identifier pourquoi tel groupe fonctionne dans une condition : elles suggèrent des mécanismes candidats à tester sur de nouveaux lots avec les mêmes combinaisons préfixées, mesure de réponse et nuls appropriés.

Il serait incorrect de programmer les combinaisons favorables ci-dessus dans le moteur comme règle de sélection par milieu. Les trois conditions partagent une seule occasion HELD, et les effectifs 8, 9, 6 ne fournissent pas trois réplications indépendantes.
