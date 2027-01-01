# S111-A — Réplication prospective des désaccords d'intensité et d'orientation

## Question et plan gelé

S109-C a signalé après inspection des résultats une piste simple : la variation de la valeur absolue d'une corrélation transversale à l'échelle macro, entre le niveau initial et final, distinguait 59/64 décisions P/I et ordonnait correctement 32/32 paires. S111-A fixe cette formule et sa règle de décision avant toute nouvelle génération, sans retenir une échelle choisie a posteriori. L'objectif est de distinguer ce qui se reproduit dans un mécanisme apparenté mais différent, de ce qui s'étend réellement à d'autres mécanismes.

Les 96 mondes indépendants (24 DEV, 24 CAL et 48 HELD ; 6/6/12 par famille) sont appariés par construction. Ici, aucun processus AR(1) n'est repris. Les observations temporelles sont des filtrages MA(2) sur des innovations bivariées; quatre lois latentes constituent les quatre strates suivantes.

- A : mélange elliptique t5, intensité de corrélation croissante.
- B : variable commune binaire non gaussienne, intensité de corrélation croissante.
- C : corrélation décroissante, inversion du contexte par rapport à A/B.
- D : dépendance quadratique accrue, corrélation de Pearson nulle théoriquement.

Le bras N demeure dans son état seulement; P change de loi et de filtre; I admet par construction le même observable temporel que P sous un changement d'acquisition idéal. Cette égalité est un scénario d'alias observationnel (un oracle de réalisation, pas la démonstration qu'un appareil réel puisse inverser la loi N). Une acquisition transversale indépendante observe les innovations latentes, en I intactes, en P modifiées; ce n'est **pas la même observable** que le processus filtré. Les tirages sont indépendants entre mondes et entre le temps et les sondes, avec nombres aléatoires communs utilisés au sein d'un monde pour apparier les contre-factuels. Les sondes transversales ne reçoivent pas une chronologie fictive. Le signe de la dépendance est tiré indépendamment dans chaque monde, et sa force aussi. Aucune étiquette ni paramètre latent n'entre dans le modèle.

Le budget conventionnel est de 2n scalaires : TIME (n X + n Y temporels), versus MIX (n X temporels + n/2 paires transversales U,V). Ce n'est pas une attestation d'un coût instrumental égal sur le terrain. Échelles 96, 192; étapes 0, 96, 192, seuil à 192. La première fenêtre postérieure peut contenir du préfixe; la date du changement est déclarée et connue dans ce banc, aucun pronostic causal anticipé n'est établi.

## Métrologie, modèles et critères

Le monolithe V3.5.0 est gelé (SHA-256 `8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be`). Les 29 entrées historiques sont mesurées par voie F3 qualifiée sur X/Y, avec noms, classes, types, unités, valeurs non estimables et statuts. C2, C3, C5, C6 ont leurs entrées historiques; C1 utilise directement l'étendue finie (pas une preuve de confinement), C4 autocorrélation à lag 1 (pas un certificat de criticité), C7 calibration adversaire et C8 qualification de l'ordre et de la disponibilité. U/V reçoivent une qualification explicite de données non ordonnées: pas de calcul temporel artificiel des 29 entrées.

Le score unique préenregistré est q=|r(U,V)_{192:192}|−|r(U,V)_{0:192}|. Le seuil est la moyenne des médianes de q par bras P/I uniquement sur les 12 paires DEV A/B; la régression logistique univariée est un deuxième témoin. Le même seuil et les mêmes poids sont évalués sur toutes les familles HELD, y compris les stress C/D. Le seuil n'est pas une nouvelle ancre universelle. Le critère de réplication **local** exige une exactitude équilibrée et une fraction de rang apparié P>I >=80% dans chacune des deux strates A/B, plus des bornes inférieures unilatérales à 95% (>50%) du rang apparié calculé avec une loi binomiale de référence et de l'exactitude par bootstrap stratifié des mondes. Les strates fixes hétérogènes ne sont pas des tirages Bernoulli identiquement distribués : la borne binomiale poolée reste une référence nominale, non une garantie uniforme.

BASE fournit les statistiques directes simples, y compris Pearson et Spearman signés ET absolus, la corrélation quadratique dans chaque orientation et valeur absolue, ainsi que la dépendance des amplitudes centrées. PLUS ajoute les 29 champs et leurs statuts temporels; SIGN ajoute différences signées et produits cross-famille de deltas standardisés séparément (aucune moyenne de dimensions ni d'ancres). LR et ExtraTrees apprennent uniquement sur DEV, quatre familles confondues sans indicatrice de famille. Les échelles non résolues à 32 ULP ne sont jamais gonflées. Les six contrastes Brier utilisent des intervalles simultanés bootstrap à 99,1667% par monde, stratifiés; le critère de gain exige au moins 5% et une borne inférieure positive dans les deux types de modèle.

C7 utilise les maxima des scores négatifs N/I dans CAL après échelle robuste sur DEV. Les ensembles sont équilibrés par famille et les scores sont utilisés de façon descriptive; aucune garantie conformale exacte pour la population hétérogène ni FPR universel n'est revendiquée. Les premiers franchissements conditionnels restent des réponses observées après un événement, pas une causalité temporelle. L'atlas des signes conserve séparément les 29 entrées et les oppositions par famille, rôle, échelle, étape et bras; Hurst et DFA_Dim ont une dépendance algébrique, donc en particulier leur opposition ne constitue pas une information indépendante. Les comptes de croisements ne sont pas des essais statistiques indépendants.

## Résultats réservés : réplication locale réussie, généralisation réfutée

Le seuil fixé sur DEV vaut 0,285144 (médianes I −0,035373, P +0,605661).

| Famille | Décisions dures correctes | Paires P>I | Brier logistique |
|---|---:|---:|---:|
| A — t5, intensité croissante | 24/24 | 12/12 | 0,111868 |
| B — état binaire, intensité croissante | 24/24 | 12/12 | 0,113135 |
| C — intensité décroissante | 12/24 | 0/12 | 0,467797 |
| D — dépendance quadratique | 13/24 | 9/12 | 0,264366 |

Les critères locaux A/B préspécifiés sont satisfaits : 48/48 décisions et 24/24 rangs appariés (borne binomiale unilatérale nominale 0,882654; bootstrap stratifié de l'exactitude empirique 1,0, dégénéré car aucune erreur observée, ne certifie pas une population entière). Le score est exactement invariant à l'inversion du signe de V aux deux étapes (écart maximal 0). Il n'est pas invariant à l'inversion du **sens de variation de l'intensité**, comme C le démontre. Une corrélation linéaire nulle n'exclut pas une dépendance (D), ce qui empêche d'ériger q en règle universelle; le signe original et l'intensité doivent rester deux objets distincts. Le Brier du classificateur probabiliste univarié est pire que 0,25 sur C/D.

## Comparaison du pipeline à coût scalaire constant

| Vue / représentation | Brier LR | Brier ExtraTrees |
|---|---:|---:|
| TIME BASE | 0,250000 | 0,250000 |
| TIME PLUS | 0,250000 | 0,250000 |
| TIME SIGN | 0,250000 | 0,250000 |
| MIX BASE | 0,204205 | 0,151565 |
| MIX PLUS | 0,212346 | 0,192370 |
| MIX SIGN | 0,239773 | 0,219748 |

Sur des P/I indistinguables dans la vue TIME, l'erreur équilibrée minimale vaut exactement 0,25 : pour une paire à prédiction commune p, (p²+(1−p)²)/2=0,25+(p−0,5)². Les six modèles atteignent tous 0,25 exactement, et aucune transformation déterministe de cette vue ne peut lever le problème.

L'acquisition MIX-BASE passe les DEUX critères de gain prévus (LR +18,32% ; IC simultané de différence absolue [0,019809;0,072383], ET +39,37%; IC [0,088504;0,107621]). Cela confirme l'avantage d'une acquisition complémentaire **dans ce plan contrôlé**, après l'échec conjoint de S109-C sur des contrastes signés. Ce résultat ne prouve pas la supériorité des 29 champs: leur ajout détériore à nouveau les deux modèles (LR −3,99%, ET −26,92%), puis SIGN détériore davantage (LR −12,92%, ET −14,23%). Deux contrastes sur six passent, uniquement pour MIX-BASE vs TIME-BASE. Les 29 estimateurs sont calculés et conservés, pas promus en prédicteur universel.

## Calibration, signes, familles

3 456 demandes de batteries, 1 920 calculs uniques, soit 100 224 emplacements et 55 680 calculs uniques parmi les 29 entrées; les égalités temporelles et le partage des préfixes sont exacts. Les archives gardent les données synthétiques, les statuts et les valeurs manquantes. L'atlas signé en réserve contient 2 688 clés numériques champs/rôle/fenêtre/étape/bras/famille, 96 clés catégorielles et 47 185 oppositions de signes distinctes entre familles (pas des essais indépendants).

| Vue | Coordonnées robustes / candidates | Mondes avec fausse alerte N/I | Mondes avec P signalé |
|---|---:|---:|---:|
| TIME | 288/300 | 1/48 | 1/48 |
| MIX | 185/192 | 0/48 | 1/48 |

Dans TIME, le premier franchissement observé C6 (négatif, +192) est identique pour P et I. MIX ne donne qu'un franchissement direct négatif (+96) dans la seule famille C, pas une cascade d'estimateurs qualifiée. La rareté des fausses alertes ne suffit pas : l'acquisition complémentaire ne valide pas une porte opérationnelle de détection fondée sur le maximum C7. Aucun seuil de D, aucune référence physique 4 ni classe physique ne sont validés.

**Conclusion** : le progrès démontré est local mais réel : la piste S109 de la corrélation absolue est répliquée prospectivement sous croissance de dépendance linéaire, et les comparateurs simples à acquisition complémentaire battent conjointement les observations temporelles seules dans ce plan. Les échecs sur C/D prévus montrent qu'il faut déclarer le contexte et conserver plusieurs observables complémentaires. Les signatures des 29, leur non-convergence et les cascades ne démontrent pas de gain général ici. La décision sur l'outil est de garder V3.5.0 intact, sans ajouter une nouvelle formule ou une règle de régime issue de ce seul banc.


## Rejeu et audit

Le fichier `GEL.sha256` scelle le protocole et le générateur avant toute mesure. Le monolithe n'est pas inclus dans le ZIP; récupérer la candidate V3.5.0 depuis la [publication S110](https://github.com/FindPrint/TLog-Research-Archive/releases/tag/s110-conditional-observability-evidence) et renseigner son chemin dans TLOG_V350.

Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0. Le rejeu DEV 1/2 workers est bit-identique; l'analyse, l'audit et les quatre exports CSV ont été rejoués exactement. L'audit indépendant comprend 279 268 assertions, sans import du générateur ou du moteur, notamment sur les données stockées, les corrélations recalculées, les masques, l'alias, les scores et les comptes signés. Ce n'est pas une réplication par une autre implémentation des 29 estimateurs, ni un contrôle matériel indépendant. Les réserves HELD ne sont pas regénérées une seconde fois; elles sont auditées intégralement.

```sh
sha256sum -c SHA256SUMS.txt
sha256sum -c GEL.sha256
export TLOG_V350=/chemin/TLog_V3_5_0_Universel_Candidate.py
python study.py --split DEV --jobs 2
python study.py --split CAL --jobs 2
python study.py --split HELD --jobs 2
python study.py --analyze
python audit.py
python export_tables.py
sha256sum -c OUTPUT_REPLAY.sha256
python study.py --split DEV --jobs 1 --suffix _replay
cmp DEV.json.gz DEV_replay.json.gz
```

`prospective_held.csv` contient les 96 décisions réservées du score simple avec orientation, sans données humaines; `signed_counts.csv` et `opposition_counts.csv` gardent les observations signées; `comparison_models.csv` rend les modèles directement lisibles. Le JSON intégral est l'artéfact de référence. Tout est synthétique; aucun jeu humain, fichier individuel réel ou donnée de tiers.
