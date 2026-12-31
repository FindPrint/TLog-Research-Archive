# S15-Q — Cartographie exploratoire des divergences entre mesures Ising quantiques

## Question, vérité physique, plan gelé
Deux références sont distinctes : point critique thermodynamique connu g=1 du modèle transverse d'Ising et seuil multivarié choisi par le scanner natif sur une courbe finie. Aucun des deux ne constitue une étiquette universelle de phase locale ou de chaos. Le Hamiltonien à bords ouverts H=−Σ ZZ−gΣ X (J=1) est diagonalisé pour L6,8 (DEV), L10,12 (HELD), grilles uniformes et, pour les tailles tenues à part, grilles déformées avec recalcul exact aux nouveaux g. Les six balayages ont chacun 129 champs; 774 lignes, 7 observables physiques. Résidus état fondamental ≤1,32×10⁻¹⁰. Le premier gap n'est pas sectorisé et ne localise pas à lui seul Tc. Ces données sont des simulations classiques exactes/creuses de systèmes quantiques, non des acquisitions.

protocol.json et scaler_amendment.txt figent la méthode avant les scores natifs : fenêtres Mx 24/40/64 et ZZ_nn 40, avant/centré/après g=1 puis séparément au seuil natif, avec bornes conservées. Les centres sont le point le plus proche de la référence et un déplacement demi-fenêtre; fenêtres translatées aux bords, donc « avant » et « après » ne signifient pas nécessairement strictement disjointes ni entièrement d'un côté de la référence. Le plan garde toutes les bornes physiques. Les fenêtres physiques chevauchent et ne sont pas des réplications indépendantes. Grille de champ ≠ temps. Ne pas inférer un dynamisme à partir d'une permutation d'un axe de contrôle.

## Pipeline natif et seuils
Le moteur vient du préfixe exact de ../frozen.py jusqu'au premier bloc d'archives V25_PAYLOADS, sans réécrire les fonctions natives. La couverture complète concerne la batterie native et quatre tests des fenêtres sélectionnées; les voies 1/2 approfondies sont volontairement un sous-banc. 135 fenêtres physiques uniques (45 DEV, 90 HELD) et 6 témoins, 141/141 checkpoints, 144/144 mappings (9 doublons de représentation, pas de répétitions de calcul). 28 champs numériques et un champ catégoriel séparé SpectralRegime. Champs numériques physiques disponibles 2648/3780 (880/1260 DEV ;1768/2520 HELD), diagnostics 440/540 (151/180 DEV;289/360 HELD), aucun imputation. Les 135 fenêtres fournissent C1–C3, C4 dimension spectrale native absente 135/135. Cette absence n'est ni une preuve de bruit ni zéro.

252/252 axes physiques orientés entre sept observables sur six scénarios, chacun scanner global maxsep natif, profils et maxima conservés. Plus six scanners multivariés externes globaux/local. Les seuils globaux natifs sur g sont .785156 (L6), .816406 (L8), .847656 (L10), .871094 (L12), .850245 et .874798 (L10/L12 warp). Ils ne valent pas g=1. Les résultats sont descriptifs; aucune calibration nulle multi-échelle ni p corrigé.

Voie1/voie2 natives strictes sur Mx n40 centré g=1 aux L6 & L12 : d_rapide 18.2073 et 18.2748, Tlog +52.409 et +52.658. Voie2 : aucun plateau dans les deux cas, C4 NON_APPLICABLE_NON_POWERLAW. Aucune interprétation « divergence physique »; le balayage est lisse et fini. Budget B_boot/B_iaaft/B_perm=3, stress désactivé, aucun IC confirmatoire fiable. Trois témoins de garde calculés strictement (constant, état stationnaire exact, roundoff), tous sans dimension; sinus/blanc/rampe batterie et diagnostics (pas voie2 stricte). Les autres voies2, stress complet non effectués.

## Profils contradictoires : natif versus exploratoire
Les ancres natives C1 plancher, C2 soutien HL, C3 LB, C4 dimension spectrale sont conservées exactement. **L'agrégat exploratoire différent n'est pas une ancre native.** Pour chaque champ numérique, médiane/IQR calibrés uniquement sur fenêtres DEV uniques par flux × taille nominale, min quatre valeurs et IQR positive. Scalers utilisables Mx24=7/28, Mx40=15/28, Mx64=18/28, ZZ40=15/28. Les médianes des champs standardisés disponibles par classe requièrent ≥2 champs. La classe C4 de profil (pas sa dimension) existe pour 34/45 DEV et 66/90 HELD. Le profil est un outil descriptif, non une dimension géométrique, les estimateurs corrélés ne sont pas des témoins indépendants. 12 orientations par fenêtre = différences signées algébriques entre profils, pas des scans d'axe sur trajectoire. Pour les ancres natives, 810 contrastes orientés valides sur 135 fenêtres (6/12 partout, C4 indisponible); pour profils exploratoires 1270.

Maximum absolu de contradiction entre profils, médiane DEV .9703, HELD 1.7667. Valeurs non comparables si supports de classes diffèrent; table des contrastes complète. Sur Mx HELD, médianes des quatre vues :
| alignement | position | n24 | n40 | n64 |
|---|---|---:|---:|---:|
| g=1 | avant | 1.262 | 8.191 | 3.587 |
| g=1 | centre | .967 | 1.052 | 1.947 |
| g=1 | après | 1.542 | 2.172 | 1.923 |
| seuil natif | avant | 2.341 | 4.475 | 3.298 |
| seuil natif | centre | 2.314 | 4.957 | 2.204 |
| seuil natif | après | .190 | 1.509 | 2.025 |

Le contraste élevé avant g=1 n40 ne persiste ni à n24 ni à n64 dans la même intensité. De plus, 48 paires uniform/warp appariées par taille, fenêtre nominale, référence et position : médiane |Δ profil| .6901, extrêmes signés −7.186/+7.493. Une variation n'égale pas une structure physique; les intervalles physiques changent à n fixe. Pas de détection universelle de transition.

Leave-one-field-out sur profils de classe au scaler gelé, **pas** sur l'ancre native non linéaire; si la classe devient indisponible on enregistre la perte. En HELD, 1196 retraits admissibles au départ, 180 perdent des paires de classe, 1148 ont au moins deux paires communes orientées. Médiane du changement du maximum sur support commun 0, extrême 5.085. En DEV, 597 retraits, 90 avec perte de support, 575 comparables, extrême 4.120. Des retraits sans effet sur une médiane ne prouvent pas l'inutilité physique du champ.

## Contrôles supplémentaires (protocole séparé)
controls_protocol.json gelé avant lecture des profils. 48/48 fenêtres; 40 comparaisons appariées brutes (8 intervalles physiques +32 vues de quenches, dont 16 comparaisons stationnaires); 776 champs numériques disponibles et 119 diagnostics. Même intervalle g [0.85,1.15] et [0.7,1.3] sur grilles: n39/34 et n77/69 respectivement. Δ absolu médian C1 .00555, C2 1.66787, C3 .00671; max C2 10.053. C4 toujours non calculable. Ce contrôle sépare intervalle fixe vs nombre fixe mais pas tous les effets de densité; on ne réutilise pas le scaler n40 hors domaine.

Quenches réelles simulées au même état initial g=1.8 sur master 257 points t0..24, L6/8, destination .8 ou1.8. Sous-échantillonnage exact des mêmes états pour vues (65,12),(129,12),(65,24),(129,24), pas d'interpolation. Erreur de norme ≤5.75e−13, dérive d'énergie ≤1.78e−11. 16/16 vues stationnaires gardées unresolved_resolution. Sur 8 paires nonstationnaires à durée fixe (changement n/cadence), variations absolues médianes C1 .1111, C2 .9653, C3 .2470. À n fixe (durée/cadence changent), C1 .3036, C2 .6869, C3 .8041. Il existe donc une dépendance d'observation sans nouveau système latent. n, durée et cadence sont algébriquement liés; aucune prétention de variation indépendante simultanée. Aucune mesure de DQPT ou d'intrication issue de ces profils.

## Audit/rejeu
audit.py vérifie 252 maxima/scans inverses, 112 cellules scaler DEV, invariance à mutation HOLD, 3384 inversions algébriques, complétude des fenêtres, contrôles physiques. Export JSON strict; deux corrections de sérialisation après calcul documentées dans technical_amendment.txt, les 4 fichiers principaux avant/après correction stdout ont les mêmes SHA. No code native edited.

Depuis ce dossier et ../frozen.py exact (frozen.sha256), Python/NumPy/SciPy, BLAS mono-thread, deux workers. Rejeu dans une copie de dossier si l'on veut préserver l'ordre d'arrivée original des JSONL:
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONWARNINGS=ignore
python simulate.py
python analyse.py
python profiles.py
python controls.py
python audit.py
python replay.py
python rolling.py
```
analyse.py et controls.py reprennent les checkpoints existants; les effacer dans copie dédiée pour exécution fraîche. replay.py recalcule toutes les fenêtres natives principales à partir des brutes physiques préservées et compare JSON canoniques par clé (pas ordre multiprocessing), et empreintes axes/mapping/plan. N'est pas une réplication externe des résultats. rolling.py complément post-principal explicitement exploratoire et protocole séparé. Le monolithe gelé n'est pas modifié. Aucune découverte de phase, aucun nouveau détecteur adopté.

Rejeu principal effectivement terminé : **141/141 fenêtres identiques en JSON canonique par ID**, SHA des trois fichiers axes/mapping/plan identiques, aucune divergence. Ne couvre pas une nouvelle simulation ou les contrôles supplémentaires. Les profils fournissent C1/C2 pour toutes les fenêtres physiques, C3 et C4 chacun 34/45 DEV, 66/90 HELD. Les contrastes standardisés ne sont pas des écarts de dimension physique.

Le contrôle de mutation held remplace tous les champs des fenêtres HELD par 1e99 dans une copie de test et confirme que les listes DEV recalculées restent identiques; vérification des 112 cellules scaler contre les quantiles DEV indépendamment. 
Provenance native: préfixe exact de 6004 lignes, SHA-256 5b009986c3bc7b93978a864e4827cca0a524bc86a4838c136a8dc1ace480388d, fichier gelé complet SHA-256 a1f8a85bb676e41f4b66eb5c3257a55301ac2cb4abef148e225fb250984aa9cf. Les champs g/temps sont des réglages externes, pas des cibles physiques dans les 252 orientations.

## Complément rolling réellement achevé
138/138 fenêtres Mx de 40 points et pas4 (6 scénarios ×23; 22 réutilisées du banc principal, 116 calculs neufs). 144 véritables orientations de scanner entre trajectoires de classe (72 ancres natives +72 profils). 36/72 natives calculables (C1–C3) et 36 indisponibles impliquant C4 spectral dimension; les 72/72 du profil exploratoire standardisé sont calculables, sans imputation. Scaler Mx40 du principal strictement réutilisé (pas de fit rolling). Chaque scanner global/local garde profil et flags; aucune direction n'est causalité. Quatre tests appliqués à 28 trajectoires numériques par scénario sur 23 points : 222/672 calculables, les autres indisponibles sans suppression de données. Contrôle rolling_audit.py achevé, résultat rolling_audit.json. Ce complément est post-observation du banc principal, donc strictement exploratoire; pas de validation indépendante ou de phase nouvelle. Le rejeu principal 141/141 ne couvre pas ce complément.
