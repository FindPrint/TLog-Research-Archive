# S111-B — Choix prospectif de flux complémentaires sous changement de contexte

## Verdict

**Quatre critères predictifs synthétiques sur quatre et deux critères opérationnels propres sur deux réussissent, mais aucun argument d'adoption générale.** Le gain vient d’une acquisition complémentaire choisie à partir d'un contexte déclaré correctement et d'un pilote supervisé, pas d'une nouvelle information déduite des seules transformations de TLog. Une qualification indépendante du contexte est indispensable : l'inversion des codes de contexte ruine la décision et une insuffisance de capteurs cachée fait accepter presque toutes les observations qui ne contiennent pourtant aucun signal sur la cible.

Ce volet est indépendant de la campagne S111-A sur les 29 estimateurs. La candidate V3.5.0 reste strictement inchangée (SHA-256 `8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be`). Aucun test physique de la référence 4, aucune donnée réelle, aucune causalité et aucune nouvelle classe C1–C8 ne sont revendiqués. Ce protocole vise la métrologie et l'acquisition (C8) et met en évidence la nécessité de vrais modèles nuls conditionnels (C7).

## Protocole gelé avant création des réserves

- Deux mécanismes entièrement synthétiques (signal signé linéaire ; magnitude non linéaire à signes aléatoires), 48 groupes DEV, 48 CAL, 96 HELD par mécanisme. Total : **384 groupes distincts, 192 réservés** ; 96 points par groupe, soit 18 432 décisions HELD par politique et par vue. Les quatre vues utilisent strictement les *mêmes* observations : ce ne sont pas quatre réplications.
- Six blocs normaux de 12 points alternent leur flux complémentaire (F0 ou F1) ; deux blocs de 12 points sont sans signal discriminant. Le signal cible binaire présente une dépendance sérielle. F2 est une copie bruitée de F0, non une nouvelle source indépendante. Gains et décalages varient selon le groupe.
- Chaque politique reçoit exactement **deux emplacements scalaires réservés par décision** : un code de contexte, puis une mesure du flux choisi. Même coût réservé en cas d'abstention (et emplacement du contexte perdu s'il est inconnu). Le pilote partagé par toutes les stratégies mesure les trois flux et le contexte, quatre emplacements scalaires, avec les étiquettes disponibles. Les coûts physiques réels (temps, énergie, argent) ne sont pas estimés.
- Régression logistique de x et x², normalisation et ajustement DEV uniquement (même recette pour les deux mécanismes). Un modèle par flux et contexte, plus un modèle de secours sans contexte. CAL sélectionne le meilleur flux fixe et le meilleur par contexte en minimisant le Brier ; 19 seuils de confiance prédéfinis pour calibrer l'abstention, avec risque empirique CAL ≤ 15 %.
- Comparateurs : meilleur flux fixe CAL (parmi les trois) ; alternance prédéfinie F0/F1 ; choix adaptatif conditionnel ; référence non déployable utilisant le vrai contexte pour le *choix du flux uniquement*, mais pas pour le prédicteur. Même modèle générique, même pilote, même budget en réserve.
- Critères prospectifs : amélioration Brier absolue ≥ 0,015 et borne inférieure d'un IC bootstrap bilatéral 98,75 % > 0 pour chacun des quatre contrastes (deux mécanismes × deux comparateurs), rééchantillonnage 10 000 fois par groupe, pas par point. Couverture ≥ 60 % et borne haute bootstrap 95 % du risque sélectif ≤ 20 % pour chaque mécanisme propre. Les vues adversariales sont secondaires et conservées séparément.

Le choix des politiques et des seuils est écrit dans `learned_*.json` **avant** de générer les groupes HELD correspondants. Les graines disjointes et les critères sont déclarés dans `PROTOCOLE_S111_B.json` ; `GEL_PROTOCOLE.sha256` et `GEL_SCRIPT.sha256` scellent le protocole et son programme. Gel local, non enregistrement indépendant public avant expérience.

## Résultats prospectifs sur contexte valide

Brier plus faible = meilleur.

| Mécanisme | Fixe CAL | Alternance | Adaptatif | Amélioration contre fixe, IC98,75% | Amélioration contre alternance, IC98,75% |
|---|---:|---:|---:|---:|---:|
| Signé linéaire | 0,18379 | 0,18167 | **0,11499** | 0,06880 [0,06581 ; 0,07167] | 0,06667 [0,06386 ; 0,06949] |
| Magnitude non linéaire | 0,17188 | 0,17128 | **0,09312** | 0,07876 [0,07577 ; 0,08155] | 0,07816 [0,07516 ; 0,08092] |

Sur les six blocs informatifs de chaque groupe, le choix conditionnel CAL retrouve le flux complémentaire dans 100 % des cas réservés dans les deux mécanismes ; les stratégies fixe et alternance en retrouvent 50 %. C'est un résultat dans le mécanisme construit et non dans une situation physique inconnue. Les deux modèles adaptatifs sélectionnent F0 en contexte 0, F1 en contexte 1, F2 en contexte 2. Ce dernier choix est une différence de perte de calibration minuscule dans le nul, pas une preuve que F2 contient de l'information.

| Mécanisme | Couverture adaptative | Risque sélectif adaptatif | IC95% du risque | Couverture fixe CAL |
|---|---:|---:|---:|---:|
| Signé linéaire | 76,54 % | 10,39 % | [9,75 ; 11,03] % | 43,16 % |
| Magnitude non linéaire | 75,76 % | 5,84 % | [5,09 ; 6,63] % | 41,95 % |

Les critères sont satisfaits sous l’hypothèse de contexte correct. Les intervalles de bootstrap sont conditionnels à ces générateurs et aux politiques apprises et gelées ; ils ne certifient ni la variance de réentraînement ni un risque physique.

## Falsification : quand l'information sur le contexte change

| Vue | Brier linéaire adaptatif | Risque sélectif linéaire | Brier non linéaire adaptatif | Risque sélectif non linéaire |
|---|---:|---:|---:|---:|
| Contexte valide | 0,11499 | 10,39 % | 0,09312 | 5,84 % |
| Contexte 0/1 inversé | 0,36092 | **49,77 %** | 0,38688 | **50,91 %** |
| Nul caché (code du contexte normal précédent) | 0,15354 | 19,28 % | 0,13564 | 16,16 % |
| Contexte inconnu | 0,22405 | 33,92 % | 0,21135 | 32,38 % |

Sous inversion, le meilleur flux fixe CAL conserve un Brier de 0,30759 (linéaire) et 0,31797 (non linéaire), meilleurs que l'adaptatif. Ce n'est toutefois pas un mécanisme de secours fiable car les prédictions fixes sont également dégradées.

**Attention au risque dans le contexte nul seul**. Le nul déclaré conserve seulement 226/2304 (9,81 %) décisions en linéaire et 115/2304 (4,99 %) en non linéaire. Lorsque le nul est injustement étiqueté comme un contexte normal, la couverture passe à 2269/2304 (98,48 %) et 2275/2304 (98,74 %) ; le risque des décisions acceptées est 50,02 % et 49,32 %. Même dans le nul déclaré, les quelques décisions acceptées sont proches du hasard. Une moyenne globale de risque sélectif acceptable peut donc masquer une défaillance dans le sous-contexte où le système n'est plus observable.

Le contexte inconnu n’est pas une preuve de nul. Le modèle de secours utilisé ici n'est pas qualifié sur de nouvelles distributions : il obtient une couverture élevée (90,69 % et 94,38 %) mais un risque excessif. En opération, une acquisition de contrôle indépendante ou une abstention motivée restent préférables.

### Alias physique/instrumental

Pour chacun des 384 groupes, deux descriptions produisent exactement les mêmes 96 × 3 valeurs :

1. mécanisme P : le signal discriminant change de canal physique et le câblage reste fixe ;
2. mécanisme I : le canal physique discriminant reste le même et une permutation du câblage dépend du contexte.

Les décalages instrumentaux et la copie F2 sont identiques. **110 592 valeurs** coïncident à l'octet numérique près (`array_equal`), par construction. Aucun classifieur des observations ainsi construites ne peut distinguer ces deux explications. Un second témoin indépendant (par exemple contrôle de câblage, mesure séparée de la grandeur physique) est nécessaire. Le protocole ne démontre pas que tous les systèmes réels sont non identifiables ; il donne un contre-exemple à une conclusion d'identifiabilité sans conditions.

## Interprétation pour TLog

Le gain ici est compatible avec l'identité théorique du risque de Brier conditionnel, dans laquelle la réduction de risque optimale s'exprime par l'information supplémentaire d'une nouvelle observation. Si les capteurs ont un même coût, connaître un contexte valide peut permettre de sélectionner une mesure plus utile que la même mesure choisie à l'avance. Mais la loi jointe connue par l'oracle n'est pas acquise dans les observations réelles : le contexte peut mentir. Et C7/C8 ne sont ni des étiquettes universelles ni des preuves de causalité.

Les quatre contrastes positifs n'impliquent pas un gain propre aux 29 estimateurs, ni que cette recette supervisée serait optimale. Le comparateur oracle de choix montre que la promesse correspond à la construction. La corrélation entre flux et leur redondance ne fournit pas seule une preuve d'indépendance. Une étape ultérieure exige des mesures réelles indépendantes de la cible, de la qualité instrumentale et du contexte, ainsi qu'un coût d'acquisition dûment déclaré. Aucune intégration automatique au monolithe n'est recommandée sur ce seul résultat.

## Reproduction

Fichiers autonomes sans données privées :

- `PROTOCOLE_S111_B.json` et les deux gels ;
- `run_s111_b.py` : générateurs, prédicteurs DEV, choix CAL, tests HELD ;
- `results/learned_*.json`, `results/results.json`, `results/group_metrics.csv` (3072 lignes de groupes, toutes les stratégies et vues, sans données patient) ;
- `audit_results.py`, `AUDIT_RESULTS.json`, `REPLAY.json` ;
- `SHA256SUMS.txt` : intégrité du paquet.

Les versions de dépendances figurent dans `REPLAY.json`. Dans le dossier extrait :

```sh
sha256sum -c SHA256SUMS.txt
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_s111_b.py --out replay
for f in results/*; do cmp "$f" "replay/$(basename "$f")" || exit 1; done
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit_results.py
```

Les 4 sorties ont été reproduites à l'octet près dans le même environnement logiciel. Les contrôles directs couvrent 1 143 168 valeurs/comparaisons et identifiants de graines (alias, invariance au remplacement des flux non acquis et au suffixe, graines disjointes). L'audit arithmétique distinct a recompté les 3072 lignes et **18 982 assertions** ; il vérifie les agrégats, les intervalles de bootstrap et les portes à partir des résultats de groupe. Ce n’est pas une réplication indépendante sur un autre domaine ou un autre matériel.
