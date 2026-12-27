# S70-E — taille physique, rotation, amplification finie et confinement
## Statut
Recherche entièrement synthétique avec V3.2.5 R3 intacte (SHA-256 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc). Différente du banc des lois imposées S69-C et de la carte standard S70-A. Protocole et code gelés avant le calcul DEV, puis modèle/valeurs/paramètres DEV scellés avant réserve. Aucun réglage après réserve. Les graines exactes figurent dans SUMMARY.json, DEV_RAW.json et HELD_RAW.json. 48 groupes DEV, 48 HELD, IDs intrabanque uniques et disjoints (705000..707113, 715000..717113); ne pas regrouper avec les autres bancs pour inférer une population indépendante.

## 1. Mécanisme déterministe et trois vérités distinctes
Le modèle comporte k oscillateurs rotatifs plans, D=2k coordonnées latentes, croissance linéaire a et terme radial stabilisant b. La formule exacte de flot et le Jacobien du flot pendant deux unités du temps du modèle donnent l'amplification de perturbation. Un cisaillement physique invertible S déforme les coordonnées; l'opérateur tangent est S G S^-1. Les capteurs scalaires sont deux projections indépendantes de l'état, avec bruit de mesure et, dans deux répétitions sur quatre de chaque condition, un changement instrumental de gain sur A ou B. La dynamique réelle simulée reste sans bruit dynamique. Le changement de paramètre a à t0 est distingué du gain; les fenêtres contiennent des points après t0, donc l'analyse est rétrospective, pas une alerte précoce.

Trois vérités séparées :
- Onset : a=−.12 avant et +.12 après versus a constant −.12. Aucun seuil dimensionnel n'est imposé. C'est un changement physique **dans le modèle**, pas une étiquette de phase.
- Amplification finie : norme spectrale exacte du Jacobien du flot à horizon 2 >1. Ce n'est pas un exposant asymptotique ni une preuve de chaos. La norme euclidienne des coordonnées q est déclarée comme métrique physique du modèle. Si S représente seulement un changement de coordonnées et que la métrique est transportée avec celui-ci, il ne crée pas de nouvelle amplification intrinsèque; la norme non normale mesurée ici dépend de cette métrique.
- Confinement global du modèle après t0 : borné pour b>0 ou a≤0, divergence radiale dans le cas linéaire a>0. Il s'agit d'une propriété connue de l'équation et non d'une vérité lisible d'une observation finie.

| Vérité | DEV positifs /48 | HELD positifs /48 |
|---|---:|---:|
| Changement a |24|24|
| Amplification finie >1 |24|48|
| Borne globale |36|36|
| Amplification ET système borné |12|36|
| Amplification SANS onset |0|24|

DEV tailles k2/4/6, rotations normales S=I; HELD k3/5/7, cisaillements non normaux et fréquences différentes, nouvelles conditions initiales. Les 96 groupes ont tous un oracle Jacobien vérifié par différences centrales (écart maximal 2,523e−10). Sur DEV linéaire normal, la norme tangentielle vaut exactement exp(2a). Le cisaillement HELD donne une amplification transitoire, même sous croissance radiale négative. **Toute la réserve HELD est positive pour l'amplification** : sigma_max 1,340 à 6,864 (DEV .778 à 1.271). Cette réserve ne permet pas de déterminer la capacité de discrimination ou les fausses alertes du détecteur d'amplification. Aucun contrôle négatif ajouté après cette observation. Le Brier reste un résultat de transfert conditionnel aux cas positifs; ne pas l'interpréter comme une certification. Cela ne prouve pas non plus que toute dynamique non normale amplifie au même horizon.

## 2. Observation emboîtée et métrologie des champs
Chaque processus est produit sur une grille fine, puis observé en sept supports autour de t0:
(w,cadence,n)=(8,16,128),(8,8,64),(8,32,256),(4,16,64),(16,16,256),(4,32,128),(16,8,128).
Deux flux synchronisés, n réel de points par flux distinct de w durée, cadence et taille physique L=k; aucune copie ni interpolation. Tous les supports d'un groupe sont appariés. 1 344 batteries F3, soit 38 976 objets de champ, et 2 016 vérifications indépendantes des indices/labels/supports. Les 29 champs, unités, types, statuts, supports, avertissements et valeurs originales sont conservés. Les classes C1–C4 comme vecteurs, 28 types/métadonnées de quantités (dont une classe catégorielle), aucune moyenne de grandeurs hétérogènes. Les types singleton sont légitimes et empêchent d'inventer leur comparabilité.

Disponibilité HELD sur 672 batteries : SpectralDimension 87/672, MaxLyapunov 480/672, MFA_Dim 501/672, Hurst/DFA_Dim 613/672 chacun, GraphDimension 648/672. Tous 672 TwoNN/LB renvoient une valeur descriptive; ceci ne garantit pas une dimension physique correctement estimée. La matrice de présence est conservée, et la médiane de DEV n'est qu'une imputation pour le modèle, accompagnée d'un masque. Une dispersion quasi nulle est écartée du canal numérique (et la présence est distincte); aucun zéro physique imputé. Le champ catégoriel spectral est encodé séparément. Les valeurs de MaxLyapunov ne sont jamais substituées à l'oracle Jacobien.

## 3. Critères prospectivement gelés; 0/12
Les modèles ne voient ni k, D, a, b, omega, S, oracle ni étiquette future. Un modèle simple de mesures dynamiques des deux flux (comparaisons d'amplitude avant/après, ACF à retards physiques, fréquences, différences, corrélation) est comparé aux vecteurs de champs et de classes. Les comparateurs LR L2 et ExtraTrees profondeur3 avec les mêmes hyperparamètres sont figés; leur dimension d'entrée diffère dans les ablations, donc la complexité effective peut changer. Les tests des capteurs seuls ont moins de lectures, ne sont pas appelés comparaisons d'acquisition à coût égal. Les duels principaux emploient les mêmes deux flux, budget et support. Vue principale w8, cadence16. 136 représentations distinctement nommées (certaines équivalentes par construction, p.ex. classes complètes et 29), 816 ajustements, 39 168 probabilités HELD. Toutes les combinaisons de classes et les ajouts/retraits individuels et par type sont évalués sans choisir après réserve. Aucune nouvelle variable indépendante n'est créée par une ablation.

| Cible | Modèle | Base simple Brier | Base + C123 | Base + 29 | C4 ajout (gain Brier sur C123) |
|---|---|---:|---:|---:|---:|
| Onset | LR |.15478|.23737|.20392|+.03345|
| Onset | ET |.16416|.19332|.20048|−.00716|
| Confinement | LR |.30909|.37265|.35701|+.01563|
| Confinement | ET |.16232|.16371|.16890|−.00520|
| Amplification (positifs seuls) | LR |.31153|.24918|.29963|−.05046|
| Amplification (positifs seuls) | ET |.22688|.18466|.18902|−.00436|

0/12 sous-critères conjoints préfixés (gain ≥.01, IC bootstrap groupes >0, Holm du test des signes <.05). Le test de signe demande une hypothèse de symétrie des gains sous nul; 48 groupes, IC et multiplicité sont explicités. Pour onset, gain C4 LR +.03345 mais IC [−.02431,.09822], Holm .16118; aucune validation. Les 29 champs dégradent les comparateurs simples pour les deux cibles avec classes positives et négatives. Les 4 duels amplification restent calculés pour exhaustivité, mais la capacité de discrimination n'est pas estimable dans la réserve tout-positive. L'amélioration ET sur positifs, malgré son IC favorable [.01536,.06120], Holm .29732, ne démontre ni discrimination ni réduction des fausses alertes. Aucun passage de gate même selon calcul numérique.

Ablations descriptives : ajout individuel onset LR 9/29 améliorent localement; ET 0/29. Retrait individuel améliore LR 14/29, ET 22/29. Pour confinement, ajout 11/29 LR et 28/29 ET, mais retirer un champ améliore le modèle 29 dans 15/29 et 16/29 respectivement. Toutes comparaisons sont conservées dans HELD_PRED.json. Un gagnant local choisi après consultation n'est pas une validation; aucun sous-ensemble adopté. Pas de justification d'un critère de mélange des 29.

## 4. Relations orientées et contraintes algébriques
Pour chaque vue, toutes 28×28 paires numériques de flux A→B et B→A ont une régression OLS conditionnée à leur propre support en DEV: 10 976 relations, 9 828 estimables et 1 148 refusées (support/dispersion). Sur les estimables, 4 829 MSE-racines sont meilleures que le prédicteur cible moyen DEV. Pas de test de significativité individuel ou global sur cette famille descriptive, pas d'interprétation causale ou nouvelle information. Comparer les deux directions ne prouve pas la direction d'une interaction physique. Les deux capteurs observent partiellement les mêmes états et des variables explicites peuvent rester cachées. Ce sont des associations prédictives contemporaines, distinctes de la prévision d'événement. Les champs numériques z sont calibrés individuellement par flux et vue, et non traités comme des grandeurs physiquement commensurables. Catégorie spectrale non incluse dans les 28×28 relations numériques, présente dans le registre et l'apprentissage. Valeurs, effectifs et coefficients archivés.

## 5. Facteurs T, référence et physique
Sur la réserve, 8 064 cellules de facteurs des deux estimateurs × deux flux × sept vues × trois références × deux facteurs. Source tension_formula réelle. Aucun refus de TwoNN/LB dans ces cellules (qualification physique toujours non établie). Si d fixé, multiplier n par .5/2, substituer L=k>1 à n, ou multiplier un poids positif global, ne change le signe dans aucune cellule. L'exactitude de T(2n)−T(n)=(d−r)ln2 vérifiée à 2,49e−14. Les manipulations d/doublage de référence changent chacune 2 224 signes sur les cellules (pas de conclusions indépendantes par cellule); en effet multiplier d par q au signe équivaut à diviser r par q, q>0. La pondération positive du champ scalaire T n'est pas la fenêtre w; w_n de ln(n) conserve le signe lorsque ln(n)>0; aucun poids composite inter-estimands ni moyenne de dimension n'est adopté. Les facteurs numériques ne constituent pas des acquisitions nouvelles.

| Variation du support (48 groupes chacun) | LB flux A signes changés autour de 4 | LB flux B |
|---|---:|---:|
| cadence ×2, w identique |24|22|
| cadence ÷2, w identique |19|13|
| w ×2, cadence identique |11|14|
| w ÷2, cadence identique |20|21|
| w ×2 / cadence ÷2, n identique |18|12|
| w ÷2 / cadence ×2, n identique |26|24|

Pour TwoNN, ces mêmes variations changent presque jamais le signe autour de 4, alors que certaines valeurs changent de plus de 32 unités. Ainsi un signe stable peut aussi être peu discriminant. L'effet de modifier l'acquisition n'est pas équivalent à remplacer n par un facteur dans l'équation. D=2k est ici la dimension du modèle latent, pas une dimension fractale ni celle du plongement scalaire.

Référence physique r=4 : les 48 groupes HELD ont D=6/10/14>4, donc T(D,L)>0 sur 48/48, y compris 36 physiquement bornés et 24 sans changement de a. Le DEV inclut D=4 mais aucun D<4, limitation de grille; ce test ne couvre pas les deux côtés de r=4 sur la dimension physique. Référence r=8 : 16 groupes négatifs et 32 positifs, avec exactement 75% de bornés et 50% de changements a dans chaque sous-ensemble. Les divisions de taille reflètent la construction équilibrée des groupes; le véritable label de confinement dépend de b et a, pas de D. Les valeurs r=2/4/8 ne sont pas des seuils physiques validés. Les tailles k varient entre groupes, et ne sont pas une intervention appariée sur le même état sauf l'alias analytique ci-dessous.

## 6. Contre-exemples analytiques indépendant des modèles appris
Supplément gelé séparément avant ouverture HELD (ALIAS_PROTOCOL.md). Deux flots radiaux rotatifs, l'un non borné et l'autre borné, ont une dynamique identique tant que r≤2. Le second passe ensuite à un flot logistique régulier en valeur au seuil et tend vers 4. Les 256 observations bivariées sur [0,8) sont strictement identiques (écart maximal 0); le premier passage de r=2 ne se produit qu'à ln4/.12=11,55245. À t64, les rayons sont 1082,3099 contre 3,99999. C'est une impossibilité d'identification à observation finie pour ces deux mécanismes construits, pas une fréquence empirique de tels cas. Confinement global et amplitude finie ne sont pas synonymes.
Second contre-exemple: le même oscillateur observable, auquel on ajoute des modes totalement invisibles, conserve strictement les deux coordonnées observées pour k=2,4,8. La taille physique et D peuvent varier, T(D,L) aussi, alors que l'observation n'a gagné aucune information. Conditions d'invisibilité explicites, non assertion générale sur tous capteurs.

## Conclusion
La rotation, la croissance linéarisée, le confinement et l'amplification transitoire sont des notions différentes. Le résultat le plus important est le contre-exemple où des systèmes bornés avec a négatif peuvent amplifier à horizon fini dans des coordonnées non normales. Les 29 champs, la C4 et les relations orientées ne démontrent pas ici un avantage universel. La référence 4 ne devient pas une classification physique et les transformations du support d'observation ne sont pas des interventions physiques. Prochaine étude éventuelle : calibrer un banc HELD à amplification négative/positive réellement indépendante, selon un protocole distinct avant réserve, pas réparer celui-ci après observation. Aucune adoption du détecteur, aucun changement du monolithe.

## Rejeu et diffusion
Le monolithe exact est nécessaire séparément; aucune dépendance du ZIP dans l'outil. Données, projections, index, paramètres, 29 objets complets, prédictions, contrôles, résultats et graines synthétiques inclus. Le pickle généré localement par apprentissage DEV n'est pas redistribué dans l'archive publique (risque générique de désérialisation non fiable); DEV_SEAL.json en garde l'empreinte. Pour reproduire, refaire DEV à partir du code, vérifier son seal puis HELD. Ne pas charger de pickle en provenance inconnue.

Rejeu intégral à un worker (primaire deux workers, BLAS1), **12/12 fichiers scientifiques reproduits à l'octet près**, y compris l'empreinte du modèle proprement régénéré. Vérifié par SHA-256 et égalité directe dans REPLAY.json. Il s'agit du même générateur, des mêmes graines et méthodes, pas de 96 nouvelles réalisations.

Reproduction depuis ce dossier, avec SOURCE chemin du monolithe exact SHA indiqué:
```bash
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONHASHSEED=0
sha256sum -c FREEZE.sha256
sha256sum -c FREEZE_ALIAS.sha256
python run.py --source "$SOURCE" --out reproduced --stage DEV --workers 1
python run.py --source "$SOURCE" --out reproduced --stage HELD --workers 1
python summarize.py reproduced
python aliases.py aliases_replayed.json
cmp aliases.json aliases_replayed.json
for f in primary/*.json; do cmp "$f" "reproduced/${f#primary/}"; done
sha256sum reproduced/DEV_MODELS.pkl
```
