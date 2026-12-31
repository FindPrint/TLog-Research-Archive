# S33 — qualification de l’information contradictoire : banc de stress abstrait

## Portée et statut

**Succès conditionnel du contraste principal pré-gelé sur le banc combiné; pas adoption dans le monolithe V2.5.4.**

Ce banc teste les mécanismes statistiques révélés par S32 sans relire ou utiliser les réserves Rouen. Il ne constitue pas un rejeu natif des 29 estimateurs. Les caractéristiques cA–cE sont des contrastes simulés, pas des classes C1–C4 ou des ancres théoriques. Aucun résultat ni seuil n’a été ajusté après lecture des réserves.

21 scénarios × 3 répétitions indépendantes = 63 blocs, chacun 18 groupes développement, 10 calibration et 20 réserve, 32 lignes/groupe. 96 768 lignes de scénario (dont 40 320 réservées), mais scénarios appariés partageant graines latentes : ne pas compter tous ces cas comme indépendants. 60 groupes réservés et 1 920 lignes par scénario. 630 ajustements principaux (10 politiques) +84 ablations =714 ajustements enregistrés; 12 modèles séparés pour la parité d’ordre supérieur. Les 714 convergeurs et 63 contrôles de support/dédoublonnage sont conformes. L’effectif de groupe est connu par construction; pas d’hypothèse de taille effective déduite des 32 lignes.

## 1. Contre-exemples analytiques

Deux valeurs valides 1,248 et 1,254 sur 576 lignes, réparties sur deux groupes. Imputer à la médiane puis diviser par l’écart-type fait décroître l’échelle d’un facteur √(576/2) = 16,97, de 0,003 à 0,00017678. Une valeur future 0,2 obtient z = −5 945,35 après imputation contre −350,33 avec SD valide; le plancher de résolution 4×0,02 donne encore z=−13,14. **La seule réparation de l’échelle ne corrige pas l’insuffisance de preuve.** La qualification min 10 valeurs/5 groupes déclare le contraste non estimable et neutralise sa contribution, tout en conservant la valeur brute.

Deux variables z et −z n’apportent qu’une information linéaire, mais la pénalisation ridge L2 peut répartir le coefficient entre les deux et diminuer la pénalité à coefficient effectif identique. Sur six cas exacts, coefficient unique 0,9115 contre effectif 1,1811 en doublant l’inverse; probabilité au point z=2, 0,8609 devient 0,9139. Ce n’est pas une information nouvelle. Préserver les deux orientations pour la description, pas comme deuxième preuve. Le regroupement exact des clones produit 63/63 prédictions identiques entre les politiques canonique et alias.

## 2. Comparaison principale gelée

Contraste combiné : 1 920 cas/60 groupes indépendants, 960 décisions au classement 50%. Les IC sont bootstrap percentiles appariés par groupe stratifié par répétition (200), sur le score de Brier seulement. Les autres mesures sont descriptives; pas de garantie de risque populationnel. Les seuils d’abstention à 50% sont choisis sur les 320 cas calibration de chaque répétition puis gelés pour la réserve.

| Politique | Brier | Logloss | Erreurs/960 à 50% | Couverture gelée | Erreurs/acceptés |
|---|---:|---:|---:|---:|---:|
| historical | 0.153962 | 1.796671 | 114 | 52.08% | 122/1000 |
| valid_sd | 0.152303 | 1.648301 | 111 | 51.88% | 116/996 |
| mad | 0.151699 | 1.414777 | 110 | 51.98% | 115/998 |
| iqr | 0.153085 | 1.697237 | 112 | 51.93% | 117/997 |
| floor | 0.127990 | 0.469408 | 61 | 50.42% | 65/968 |
| robust_floor | 0.128010 | 0.469382 | 61 | 50.47% | 64/969 |
| group_robust | 0.120619 | 0.379109 | 50 | 50.05% | 51/961 |
| group_robust_noguard | 0.120619 | 0.379109 | 50 | 50.05% | 51/961 |
| group_robust_raw | 0.120619 | 0.379109 | 50 | 50.05% | 51/961 |
| simple | 0.167313 | 0.505916 | 118 | 51.93% | 124/997 |

Δ Brier (qualifié moins historique) -0.033343, IC95% [-0.043593, -0.022639]. Les trois critères gelés passent : Δ≤−0,01 et borne sup. négative; 50 contre114 erreurs à couverture identique; couverture 50.05%, risque 5.31% sur décisions acceptées. Référence non dégradée au-delà de 0,01 : Δ +0.000232, IC95% [-0.000503, +0.000991].

Le scénario combiné contient notamment un contraste fragile dont le support développement est limité à deux groupes et deux cas, résolution déclarée, gain, décalage, données manquantes selon MNAR et 5% extrêmes. L’amélioration est compatible avec une correction de la normalisation fragile; comparer floor et group_robust montre que le plancher seul récupère une partie du gain. Cela ne sépare pas causalement l’effet du contrôle min support, du dédoublonnage et de la pondération groupée. La garde OOD ne change pas les résultats combinés : le contraste cB est déjà non estimable. Le cas est construit, pas un ensemble de phénomènes naturels.

## 3. Tous les scénarios (aucun résultat supprimé)

| Scénario | Brier historique | Brier floor | Brier group_robust | Brier sans garde OOD | Δ Brier (IC95% groupé) | Couverture qualifiée | Risque observé |
|---|---:|---:|---:|---:|---:|---:|---:|
| MAR | 0.0913 | 0.0910 | 0.0908 | 0.0908 | -0.0004 [-0.0009, +0.0001] | 47.19% | 2.10% |
| MNAR | 0.1155 | 0.1152 | 0.1152 | 0.1152 | -0.0004 [-0.0008, +0.0001] | 51.46% | 4.96% |
| combined | 0.1540 | 0.1280 | 0.1206 | 0.1206 | -0.0333 [-0.0436, -0.0226] | 50.05% | 5.31% |
| gain5 | 0.1224 | 0.1186 | 0.1194 | 0.1152 | -0.0030 [-0.0105, +0.0045] | 42.81% | 5.23% |
| groups_1 | 0.0870 | 0.0858 | 0.0980 | 0.0980 | +0.0110 [+0.0062, +0.0165] | 50.26% | 2.28% |
| groups_16 | 0.0989 | 0.0958 | 0.0949 | 0.0949 | -0.0039 [-0.0064, -0.0017] | 51.30% | 2.64% |
| groups_2 | 0.0826 | 0.0805 | 0.0980 | 0.0980 | +0.0154 [+0.0083, +0.0222] | 50.26% | 2.28% |
| groups_4 | 0.0894 | 0.0848 | 0.1003 | 0.1003 | +0.0109 [+0.0034, +0.0187] | 48.12% | 2.60% |
| groups_8 | 0.0861 | 0.0794 | 0.0794 | 0.0792 | -0.0067 [-0.0113, -0.0022] | 48.70% | 1.39% |
| no_clone | 0.0791 | 0.0795 | 0.0794 | 0.0794 | +0.0003 [-0.0003, +0.0009] | 49.06% | 1.06% |
| outliers | 0.1260 | 0.1279 | 0.1256 | 0.1256 | -0.0004 [-0.0008, -0.0001] | 51.82% | 7.14% |
| precision_0.001 | 0.0791 | 0.0792 | 0.0794 | 0.0794 | +0.0002 [-0.0005, +0.0010] | 48.96% | 1.06% |
| precision_0.1 | 0.0791 | 0.0792 | 0.0794 | 0.0794 | +0.0003 [-0.0004, +0.0011] | 48.80% | 1.07% |
| reference | 0.0792 | 0.0792 | 0.0794 | 0.0794 | +0.0002 [-0.0005, +0.0010] | 49.06% | 1.06% |
| shift4 | 0.2561 | 0.2428 | 0.2313 | 0.2301 | -0.0249 [-0.0281, -0.0221] | 52.29% | 13.65% |
| support_10 | 0.0918 | 0.0939 | 0.0937 | 0.0937 | +0.0018 [-0.0019, +0.0064] | 50.36% | 2.07% |
| support_2 | 0.2458 | 0.1025 | 0.0983 | 0.0983 | -0.1475 [-0.1598, -0.1344] | 48.96% | 2.45% |
| support_32 | 0.0836 | 0.0782 | 0.0780 | 0.0780 | -0.0055 [-0.0083, -0.0024] | 48.96% | 1.81% |
| support_5 | 0.1073 | 0.0947 | 0.0988 | 0.0988 | -0.0085 [-0.0143, -0.0030] | 50.94% | 2.66% |
| thin | 0.3016 | 0.2887 | 0.1007 | 0.2730 | -0.2009 [-0.2179, -0.1836] | 15.10% | 3.45% |
| three_clones | 0.0792 | 0.0792 | 0.0794 | 0.0794 | +0.0002 [-0.0006, +0.0010] | 49.06% | 1.06% |

**Résultats négatifs importants.** Dans les strates de 32 cas concentrés dans 1, 2 ou 4 groupes, le contrôle de support rejette un contraste partiellement informatif et le Brier se dégrade par rapport à l’historique. Le seuil 5 groupes n’est donc pas optimum universel. Dans le banc thin, la garde OOD réduit Brier de 0,2730 (sans garde) à 0,1007, mais la couverture à seuil gelé tombe à 15,1%, sous le seuil minimal choisi pour le primaire. Dans gain5, le Brier sans garde est meilleur que celui avec garde; dans shift4, le modèle qualifié reste inférieur à la référence simple. Une règle qui protège contre extrapolation ne garantit pas un gain et peut éliminer de l’information utile. Aucun réglage ex post.

## 4. Ablations ajout/retrait/remplacement

Deux scénarios : référence et combiné. Base = simple + cA + cB pour remplacement. Panneau complet = six caractéristiques canoniques incluant simple. 14 ablations par répétition et scénario. Brier moyen des trois répétitions; compte erreurs au rang 50% (960 cas).

| Intervention | Brier référence | Erreurs ref. | Brier combiné | Erreurs combiné |
|---|---:|---:|---:|
| add_cA | 0.1127 | 35 | 0.1376 | 78 |
| add_cB | 0.1285 | 73 | 0.1673 | 118 |
| add_cC | 0.1672 | 121 | 0.1629 | 113 |
| add_cD | 0.1428 | 77 | 0.1517 | 95 |
| add_cE | 0.1678 | 120 | 0.1628 | 114 |
| drop_cA | 0.1108 | 36 | 0.1448 | 83 |
| drop_cB | 0.0988 | 18 | 0.1206 | 50 |
| drop_cC | 0.0787 | 10 | 0.1227 | 48 |
| drop_cD | 0.0911 | 19 | 0.1330 | 71 |
| drop_cE | 0.0789 | 10 | 0.1222 | 52 |
| replace_base | 0.0902 | 16 | 0.1376 | 78 |
| replace_cB_by_cC | 0.1134 | 36 | 0.1350 | 68 |
| replace_cB_by_cD | 0.0976 | 15 | 0.1245 | 50 |
| replace_cB_by_cE | 0.1129 | 37 | 0.1352 | 71 |

Dans le combiné, ajout cB seul = même Brier et mêmes erreurs que simple; retrait cB du panneau intégral = résultats inchangés. Le remplacement cB→cD améliore Brier de la base 0,1376 à 0,1245, tandis qu’en référence il se dégrade de 0,0902 à 0,0976 : le contexte compte. Les ablations ne sont pas des estimations causales physiques.

## 5. Test relationnel d’ordre supérieur, séparé

Sur les 16 configurations de quatre signes équiprobables et la cible = signe du produit, les 14 ensembles marginaux de tailles 1–3 sont exactement identiques conditionnellement à la cible. Le produit de quatre signes distingue les deux classes. À 10% ou 20% d’erreur indépendante par canal, probabilité théorique d’inversion de la parité = (1−(1−2e)^4)/2 = 29,52% ou 43,52%. Dans chaque scénario ci-dessous : 768 cas réservés, 12 groupes, vérité indépendante des observations bruitées; les 8 groupes calibration restent inutilisés puisque aucun seuil n’est appris. Le terme d’ordre4 est ajouté après la famille de degrés ≤3, équivalent à son ablation inverse. Aucun résultat nouveau de physique.

| Erreur canal | Degré max | Brier | Erreurs / 768 |
|---|---:|---:|---:|
| 0% | 1 | 0.253502 | 394 |
| 0% | 2 | 0.255187 | 308 |
| 0% | 3 | 0.255274 | 390 |
| 0% | 4 | 0.000028 | 0 |
| 10% | 1 | 0.249980 | 388 |
| 10% | 2 | 0.249354 | 392 |
| 10% | 3 | 0.250342 | 361 |
| 10% | 4 | 0.214299 | 238 |
| 20% | 1 | 0.248319 | 361 |
| 20% | 2 | 0.248858 | 346 |
| 20% | 3 | 0.249340 | 363 |
| 20% | 4 | 0.246442 | 340 |

Faux espoir à éviter : l’ordre2 peut produire 308 erreurs au lieu d’environ384 par hasard sur l’échantillon particulier sans bruit, mais les marginales exactes jusqu’à ordre3 sont les mêmes et son Brier dépasse 0,25. Le contraste d’ordre4 réduit l’erreur à zéro seulement dans le cas construit sans bruit, et sa marge diminue énormément quand chaque canal est corrompu. Il ne constitue pas une cinquième classe C5.

## 6. Reproductibilité et limitations

PROTOCOLE.md, stress.py et GEL.sha256 gelés avant exécution; les tableaux de synthèse sont des lectures post-calcul sans réajustement. results/raw_inputs.npz contient toutes les données d’entrée, y compris manquants, labels latents, groupes, partitions, résolution déclarée. results/predictions.npz contient les scores et gardes individuels des réserves; details.json les paramètres ajustés, coefficients, états de qualification, seuils et métriques. summary.json inclut tous les résultats; report.py génère ce rapport.

Le régime de groupe, les bandes OOD et les résolutions sont volontairement disponibles et corrects dans cette simulation; une vraie source peut fournir des métadonnées fausses, une dépendance entre groupes ou aucune résolution. Les clones exacts sont connus a priori; le regroupement ne s’étend pas automatiquement aux corrélations approximatives. Le score de confiance est un simple |p−0,5|, pas une probabilité calibrée de fiabilité hors distribution; les IC ne couvrent pas les 21 comparaisons multiples. Le banc donne une preuve conditionnelle de robustesse sur un stress abstrait, non une validation de T_log historique ni de sa théorie. En particulier, aucune valeur n’est supprimée du dossier brut, et les garde-fous ne sont pas intégrés au monolithe.

Commande de rejeu sur le même environnement : OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python stress.py replay puis sha256sum -c replay_verified.sha256 sur résultats d’origine et cmp results/<fichier> replay/<fichier>.

Le rejeu complet de stress.py reproduit les quatre fichiers de résultats à l’octet près (archives NPZ de données et prédictions, JSON détails et résumé) et le journal run.log. Audit indépendant des exports : 63 partitions par groupe, 72 contrôles de clone exact, 4 179 comptes valides/groupes à partir des entrées brutes, 714 reconstructions de probabilités (écart max 0), 714 gardes, 714 comptes d’erreurs au rang 50% et 714 scores de Brier concordants. Voir audit.py et audit.json.
