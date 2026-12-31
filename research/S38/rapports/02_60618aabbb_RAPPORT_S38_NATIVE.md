# F25-S38 : atlas natif synthétique des réponses et invariances

## Périmètre, gel et méthode
Moteur V2.5.4 inchangé, SHA-256 `631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67`. Quatre familles (deux développement, deux réserve), huit trajectoires indépendamment initialisées (4/4), mêmes bruits fixés et systèmes latents appariés. 21 mondes ; variations ± et demi-pas de paramètre physique de damping/couplage et gain, ± offset et perturbation bruit signée sur le même tirage, quantification et déclaration de résolution séparées, cadence moins dense (pas 2 à n128), durée plus longue (n192 pas1) et filtre causal sur trois valeurs, deux factoriels, témoin d'équivalence. Signaux pré/autour/post seuil uniquement pour nominal, gain+ et physique+ ; tous les autres sont analysés post. La cadence modifie en même temps la durée physique couverte à n constant ; la durée modifie le nombre de lectures à cadence fixe. Ces deux contrastes ne prétendent pas isoler tous les paramètres physiques. Le bruit signé ± ne représente pas une dérivée moyenne de puissance stochastique ; c'est un contraste à bruit apparié fixé. Pas de classificateur, apprentissage de normalisation uniquement sur développement, aucun ajustement de réserve.

Les dérivées centrales standardisées sont calculées sur lignes finies de chaque représentation, SVD avec seuil relatif 10⁻³ de la plus grande valeur singulière. Le résidu du vecteur physique hors du sous-espace des trois nuisances est une description locale, pas un test d'identification globale. Les lignes et échelles diffèrent entre représentations; ce ne sont pas des rangs formels de la transformation complète du signal. Une faible norme et une échelle très petite rendent rangs, angles et rapport de demi-pas instables.

## Volume, qualification, contradictions
272 batteries uniques / 432 références, 7 363/7 888 champs disponibles (dont SpectralRegime catégoriel). C1, C2, C3 272/272, C4 13/272 ; quatre diagnostics chacun calculé sur 272. F1 saturation 272/272, F2 B=3 sur 7 fenêtres uniques / 9 références, toutes sans plateau aux deux références. F1/F2 n'établissent donc pas le régime dynamique latent et ne détectent pas une transition certifiée ici. 384 axes uniques /432 références, tous évaluables, deux directions. 2 676 vérifications de l'antisymétrie des contrastes d'ancres, 48 identités élémentaires Tlog et 8 contrôles de borne de rang d'un contraste canonique. Les axes n'ont pas de signification causale.

29 ajouts isolés et 29 retraits recalculés pour chacune des 272 batteries, soit 7 888 recomputations d'ancres par type; 4 352 masques des 4 classes. Pour C4, les 13 valeurs disponibles sont exactement identiques après isolement de C4; le retrait de C4 ne modifie ni ne rend indisponibles C1–3 sur aucune batterie. Cela découle du calcul séparé des ancres, pas d'une preuve physique d'indépendance. Les contrastes C4 avec les trois autres existent uniquement si C4 est qualifiée. Aucune ligne C4 entièrement finie sur les 4 paires de dérivées centrales de réserve, donc aucun rang ou angle C4 ne peut être évalué ; il serait erroné de l'assimiler à zéro. Les fichiers préservent toutes les valeurs, les masques, transitions disponible/indisponible et les contrastes orientés (incluant les revers et les différences homologues entre flux).

## Atlas de la réserve : invariances des champs numériques
Le seuil d'invariance descriptif gelé est |Δ| ≤ 10⁻⁸+10⁻⁶|base|, en unités natives, seulement pour paires finies. 26 champs sur 28 sont finis sur chaque observation cible post nominale. Chaque ligne représente 4 groupes de réserve, non 104 unités indépendantes.

| Perturbation post | Paires finies | Inchangées | Perdues | Gagnées |
|---|---:|---:|---:|---:|
|cadence|104|9|0|0|
|declared_resolution|104|104|0|0|
|duration|104|10|0|0|
|equivalence|104|104|0|0|
|filter|104|4|0|0|
|gain_half_minus|104|104|0|0|
|gain_half_plus|104|104|0|0|
|gain_minus|104|104|0|0|
|gain_noise|104|5|0|0|
|gain_plus|104|104|0|0|
|noise_minus|104|10|0|0|
|noise_plus|104|7|0|0|
|offset_minus|104|104|0|0|
|offset_plus|104|104|0|0|
|physical_gain|104|13|0|1|
|physical_half_minus|104|11|0|0|
|physical_half_plus|104|16|0|0|
|physical_minus|104|13|0|0|
|physical_plus|104|13|0|1|
|quantization|104|14|0|0|

**Gain/offset uniformes sont invisibles dans la batterie normalisée post**, sur 104/104 paires finies, pour quatre amplitudes de gain et deux offsets. La déclaration de résolution seule ne change pas les champs finis dans ce banc, contrairement à la quantification réellement appliquée. Le témoin d'équivalence (amplitude physique commune multipliée par 1,5 et gain inverse 2/3 des deux capteurs, bruit de mesure inchangé) est construit avec deux tableaux exactement identiques; 8/8 paires observées égales et clés de profils égales. Aucun traitement déterministe des mêmes observations ne peut les départager. La catégorie SpectralRegime ne change jamais sous gain/offset uniformes; elle change 3/4 sous cadence, 4/4 sous filtre, 2/4 sous physique+, 1/4 sous chacun des bruits ±. Ce n'est pas un changement de régime latent dans les transformations instrumentales.

### Avant, pendant et après
| Perturbation | Pré (inchangées/finies) | Autour | Post |
|---|---:|---:|---:|
| Gain+ — 28 champs numériques |104/104|22/104|104/104|
| Physique+ — 28 champs numériques |104/104|10/104|13/104|
| Gain+ — ancres disponibles C1–3 |12/12|0/12|12/12|
| Physique+ — ancres disponibles C1–3 |12/12|0/12|0/12|

Les 16 fenêtres pré de gain+ et physique+ sont exactement identiques à la base (8 groupes ×2). Un gain qui change *dans* la fenêtre modifie 82/104 champs finis et toutes les ancres disponibles, alors qu'il devient invisible dans la fenêtre uniformément mise à l'échelle après le changement. C'est une information sur l'observation, pas une preuve de transformation dynamique. Les deux axes statistiques de chaque paire sont préservés : 14/48 composantes axiales autour inchangées pour gain+, 9/48 physique+; pour gain+ post, 48/48 inchangées.

## Atlas des 29 champs : médiane signée sur la cible en réserve
Les nombres ci-dessous sont des **différences signées brutes** (variante moins nominal), et entre parenthèses le nombre de paires finies sur quatre. Absence rendue NA, aucun zéro imputé, d'où des colonnes non comparables sans tenir compte de l'unité de l'estimateur. Gain et offset présentés à pas positif. Les alternatives négatives et demi-pas ainsi que les statuts individuels sont dans `results/invariance.json` et `results/responses.json`. Le dernier champ catégoriel est traité séparément.
| Estimateur | Gain+ | Offset+ | Phys.+ | Bruit+ | Quant. | Cadence | Durée | Filtre |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Higuchi | 0 (4) | 0 (4) | -0.0539 (4) | 0.0593 (4) | 0.000364 (4) | 0.094 (4) | 0.00757 (4) | -0.105 (4) |
| Katz | 0 (4) | 0 (4) | -0.0094 (4) | 0.0252 (4) | 0.000786 (4) | 0.0275 (4) | -0.00544 (4) | -0.024 (4) |
| Petrosian | 0 (4) | 0 (4) | -0.0035 (4) | 0.0109 (4) | -0.00524 (4) | 0.00202 (4) | -0.00361 (4) | -0.0169 (4) |
| Sevcik | 0 (4) | 0 (4) | -0.0138 (4) | 0.0286 (4) | -0.000932 (4) | 0.0485 (4) | 0.0304 (4) | -0.0637 (4) |
| BoxCounting | 0 (4) | 0 (4) | -0.00892 (4) | -0.00123 (4) | -0.0455 (4) | 0.00779 (4) | 0.0323 (4) | 0.00459 (4) |
| DFA_Dim | 0 (4) | 0 (4) | 0.871 (4) | 0.0764 (4) | 0.00451 (4) | 0.322 (4) | 0.109 (4) | 0.778 (4) |
| PermutationEntropy | 0 (4) | 0 (4) | -0.0183 (4) | 0.0307 (4) | -0.021 (4) | 0.00802 (4) | -0.00488 (4) | -0.141 (4) |
| CorrelationD2 | NA (0) | NA (0) | NA (0) | NA (0) | NA (0) | NA (0) | NA (0) | NA (0) |
| InformationD1 | 0 (4) | 0 (4) | 0.0148 (4) | -0.00133 (4) | 0.0589 (4) | 0.0119 (4) | 0.104 (4) | 0.0748 (4) |
| TwoNN | 4.44e-16 (4) | 0 (4) | -0.438 (4) | -0.615 (4) | -0.0309 (4) | 0.214 (4) | 0.216 (4) | -0.598 (4) |
| VisibilityGraph | 0 (4) | 0 (4) | 0.0556 (4) | -0.224 (4) | 0.0388 (4) | 0.089 (4) | -0.127 (4) | -0.0949 (4) |
| FisherInfo | 0 (4) | 0 (4) | 0.125 (4) | 0.0647 (4) | 2.45 (4) | 0.143 (4) | -0.0401 (4) | 0.00382 (4) |
| LevinaBickel | 2.22e-15 (4) | 4.44e-16 (4) | -0.899 (4) | 0.667 (4) | 0.147 (4) | 0.762 (4) | 0.557 (4) | -1.84 (4) |
| PCAIntrinsic95 | 0 (4) | 0 (4) | 0 (4) | 0 (4) | 0 (4) | 0 (4) | 0 (4) | -1.5 (4) |
| LocalPCA | 0 (4) | 0 (4) | 0 (4) | 0 (4) | 0 (4) | 0 (4) | 0 (4) | -1 (4) |
| GraphDimension | 0 (4) | 0 (4) | -0.0654 (4) | -0.0929 (4) | -0.0537 (4) | 0.0132 (4) | 0.218 (4) | 0.262 (4) |
| MFA_Dim | 0 (4) | 0 (4) | 0 (4) | 1 (4) | 0 (4) | 0 (4) | 0.5 (4) | 0 (4) |
| LZ76_Witness | 0 (4) | 0 (4) | 0 (4) | 0.191 (4) | 0.0273 (4) | 0.191 (4) | 0.0579 (4) | -0.0273 (4) |
| SpectralBeta | 1.11e-16 (4) | -5.55e-17 (4) | 0.182 (4) | -0.269 (4) | -0.0658 (4) | -1.11 (4) | -0.119 (4) | 0.438 (4) |
| SpectralR2 | -5.55e-17 (4) | 1.11e-16 (4) | 0.0669 (4) | -0.0342 (4) | 0.0146 (4) | -0.137 (4) | -0.0152 (4) | 0.133 (4) |
| SpectralDimension | NA (0) | NA (0) | NA (0) | NA (0) | NA (0) | NA (0) | NA (0) | NA (0) |
| SpectralDimensionBruteInfo | 0 (4) | 0 (4) | -0.0908 (4) | 0.134 (4) | 0.0329 (4) | 0.556 (4) | 0.0595 (4) | -0.219 (4) |
| Hurst | 0 (4) | 0 (4) | -0.871 (4) | -0.0764 (4) | -0.00451 (4) | -0.322 (4) | -0.109 (4) | -0.778 (4) |
| HurstRS_Raw | 0 (4) | -5.55e-17 (4) | 0.0269 (4) | 0.0142 (4) | -0.00151 (4) | -0.0564 (4) | -0.0415 (4) | 0.0318 (4) |
| SampleEn | 0 (4) | 0 (4) | -0.196 (4) | 0.34 (4) | 0.136 (4) | 0.563 (4) | 0.0662 (4) | -0.527 (4) |
| MaxLyapunov | 0 (4) | 8.67e-18 (4) | 0.00416 (4) | 0.000621 (4) | -0.000756 (4) | 0.0139 (4) | 0.00861 (4) | 0.0266 (4) |
| MultifractalDeltaAlpha | 7.77e-16 (4) | 4.44e-16 (4) | 0.0413 (4) | -0.192 (4) | -0.00147 (4) | 0.0803 (4) | -0.204 (4) | 0.355 (4) |
| SingularityFmax | 2.78e-16 (4) | -2.22e-16 (4) | -0.00775 (4) | 0.00397 (4) | -0.000435 (4) | -0.0267 (4) | 0.00113 (4) | -0.0224 (4) |
| SpectralRegime | 0/4 changés | 0/4 | 2/4 | 1/4 | 0/4 | 3/4 | 0/4 | 4/4 |

## Rang, transfert et non-linéarités
Tableau des rangs pratiques SVD sur les quatre groupes réservés (colonnes physique/gain/offset/bruit), normalisation figée sur développement. Cosinus = médiane de l'accord du vecteur physique réservé avec la moyenne de développement calculée sans réserve ; ce n'est ni une AUC, ni une preuve de direction causale. Demi-pas = différence relative médiane estimée entre deux dérivées physiques à pas h et h/2. Une valeur proche de 1 révèle la non-convergence locale de la représentation testée.

| Représentation (deux flux) | Rangs | Lignes finies par groupe | Résidu physique médian | Accord physique transfert | Écart demi-pas |
|---|---|---|---:|---:|---:|
|simple_joint|4,4,4,4|18,18,18,18|0.91583|0.88797|0.20773|
|raw_joint|1,1,2,1|52,52,52,52|1|2.8725e-05|1|
|anchor_joint|2,2,2,2|6,6,6,6|0.95876|0.55423|0.89377|
|C123_joint|2,2,2,2|6,6,6,6|0.95876|0.55423|0.89377|
|C4_joint|None,None,None,None|0,0,0,0|NA|NA|NA|
|C1C4_joint|2,2,2,2|2,2,2,2|0.91932|-0.1868|0.76839|
|C2C4_joint|2,2,2,2|2,2,2,2|0.75809|0.77343|0.99102|
|C3C4_joint|2,2,2,2|2,2,2,2|0.41698|0.96357|0.42938|
|contrast_joint|2,2,2,2|6,6,6,6|0.91703|0.88246|0.83752|
|tlog_joint|2,2,2,2|6,6,6,6|0.95744|0.55909|0.89341|
|combined_joint|1,1,2,1|70,70,70,70|1|3.2554e-05|1|
|axis_joint|2,2,2,2|12,12,12,12|0.98358|0.2455|1.096|

La représentation simple conserve les quatre colonnes de réponse séparables aux échelles du banc (rang 4 sur les 4 groupes), les signatures normalisées ne conservent pas l'information de gain/offset uniformes. Le résidu physique proche de 1 dans raw ne veut donc pas dire une capacité de distinguer les quatre paramètres ; il est calculé même quand deux nuisances ont une réponse quasiment nulle. Le cosinus physique des contrastes est positif et élevé dans ce banc (+0,980), alors que celui du vecteur raw est négatif (−0,751), MAIS il ne suffit pas à prouver que les contrastes capturent un nouveau mécanisme : les directions sont instables au demi-pas, la réserve est limitée à 4 groupes et chaque contraste est une transformation déterministe. Tlog à n fixe : 288 identités sur les dérivées, écart numérique maximum 1,45×10⁻¹⁴. Il n'ajoute pas une nouvelle coordonnée dimensionnelle indépendante. Les contrastes et la combinaison des ancres ne doivent pas artificiellement augmenter une dimension en répétant la même information.

**Diagnostic secondaire** (déclaré après le résultat principal, non adoptif) : annuler les différences ± sous tolérance d'invariance et appliquer trois planchers fixes sur l'échelle calculée en développement; normalisation de chaque colonne non nulle et contrôle des lignes dominantes. Aucune sélection du meilleur plancher.

| Plancher relatif | Raw joint rang | Raw joint rang colonnes normalisées | Anchor joint rang |
|---|---|---|---|
| 10⁻⁶ |1,1,2,1|2,2,2,2|2,2,2,2|
| 10⁻² |2,2,2,2|2,2,2,2|2,2,2,2|
| 10⁻¹ |2,2,2,2|2,2,2,2|2,2,2,2|

Les deux directions de gain/offset sont zéro après tolérance ; l'effet apparent de rang 1 vs 2 dans raw résulte de la pondération/discrétisation. Au plancher initial, PCAIntrinsic95/MFA_Dim représente plus de 99,9999998 % de la norme quadratique de la colonne bruit dans chacun des quatre groupes held, car dispersion de développement nulle ou très faible pour ces champs discrets et saut fini en réserve. Il faut séparer absence de sensibilité, disponibilité et échelle, plutôt que d'interpréter la taille brute standardisée comme importance physique. Le test de rang n'est pas une calibration universelle, aucun nouveau seuil n'est adopté.

Interaction factorielle physique+gain : résidu de raw cible par rapport à la somme des deux réponses, RMS standardisée médiane ~6,7×10⁻¹⁵ ; la mise à l'échelle laisse les signatures physiques post pratiquement inchangées sur ces groupes. Interaction gain+bruit : médiane RMS standardisée ~12 257, très influencée par fields quantifiés/discrets et le plancher ; le gain est appliqué avant le bruit, donc le rapport signal/bruit change. Cette valeur ne représente pas une intensité physique dans une unité absolue. Les réponses brutes, les rangs et les lignes dominantes sont conservés. Les absences de convergence du gain normalisé près du zéro numérique ne sont pas des effets physiques interprétables.

## Conclusion et portée
Ce banc illustre une différence fondamentale : invariance à une symétrie globale de représentation (gain/offset uniforme), sensibilité à une modification de l'instrument sur une partie de la fenêtre et réaction à une véritable perturbation de dynamique. La même batterie peut réagir fortement aux deux derniers. La présence d'une rupture de signature est donc informative descriptivement, mais ne renseigne pas automatiquement son origine. Les quatre classes restent celles de votre théorie; aucune C5, nouvelle ancre, nouvelle règle ou nouvelle pondération n'est adoptée.

## Reproduction
Depuis la racine contenant le monolithe gelé et ce sous-dossier :
```sh
cd S38/native
for f in GEL*.sha256; do sha256sum -c "$f"; done
sha256sum -c MANIFEST_SHA256
python run.py --out /tmp/s38_recompute --workers 3
python atlas.py --out /tmp/s38_recompute
python sensitivity.py --out /tmp/s38_recompute
python audit.py --out /tmp/s38_recompute
```
Rejeu réalisé dans l'environnement courant : données .npz et groupes .json exacts, 8 fichiers atlas exacts, secondaire exact. 4 batteries directement recalculées (F1 sans cache), 2 axes directs, 2 F2 directs tous exacts; pas une seconde exécution complète des 272 batteries. Sources et journaux des corrections strictement d'implémentation/sérialisation conservés séparément ; aucune règle primaire n'a été retouchée. Les manifestes initiaux ont été recopiés avec les noms de fichiers `*_initial` pour garder les empreintes historiques vérifiables, texte original sauvegardé. Les caches temporaires ne sont pas nécessaires au rejeu et ne sont pas livrés. Aucun changement d'octet du monolithe.
