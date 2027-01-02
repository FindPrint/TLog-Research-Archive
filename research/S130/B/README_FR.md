# S130-B — Atlas des réponses et oppositions signées
## Résultat principal
Le même ralentissement réel d'un oscillateur AR(2) peut faire monter une mesure et en faire baisser une autre. La direction dépend de l'estimand et de la cadence, non d'une classification universelle. La complémentarité instrumentale reste prometteuse, mais aucun gain général des 29 estimateurs ou des signes n'est établi. La V3.6.4 est intacte, référence 4 non démontrée.

## Protocole et métrologie
28 groupes indépendants, 10 DEV, 8 CAL, 10 HELD (5 connus et 5 nouveaux), chaque groupe comprenant PRE et trois états POST de rayon r0−.08, r0, r0+.08. Les trois POST partagent les innovations et nuisances; PRE est un tirage distinct. Il ne s'agit pas de groupes indépendants supplémentaires. Sous le modèle AR(2), la variance stationnaire est imposée à 1 indépendamment de la vitesse de récupération. Les 112 covariances vérifiées par résolution indépendante de Lyapunov linéaire sont conformes; le temps de retour de l'enveloppe τ=−1/ln(r) est ordonné DOWN<SAME<UP dans les 28 groupes. Les médianes HELD τ sont 2,957 / 4,341 / 7,613 pas. L'oscillation et la récupération ne sont pas la même grandeur.
RAW = x+u+e1, RED = x+u+e2 et marker=u+e3. COR=RAW−marker=x+e1−e3. Les 112 états satisfont la borne instrumentale théorique ±2δ, indépendamment de la corrélation des erreurs (à l'arrondi près). Ce n'est pas un intervalle de confiance statistique sur les estimateurs. Deux acquisitions RAW+RED et RAW+marker ont le même nombre de scalaires, pas nécessairement le même coût réel. La correction est externe et déclarée, aucune calibration/détrendage automatique.
868 batteries F3 (672 nominales +196 stress), 25 172 champs, 700 contrastes appariés de 29 champs chacun. Chaque estimateur reste individuel, type/unité, statut et support conservés, aucune moyenne inter-ancres. Les champs ont des familles historiques traduites C2/C3/C5/C6, C4 est la mesure de récupération indépendante du modèle, C7 correspond au témoin nul et C8 au support; C9/C10 sont métrologie/acquisition déclarées, pas des régimes physiques certifiés. C1, confinement physique, n'est pas déduit de la stationnarité. 

## Pourquoi les signes peuvent être opposés
Pour x(t)=2r cos(ω)x(t−1)−r²x(t−2)+ε(t), de variance stationnaire unitaire :
ρ1=2r cos(ω)/(1+r²) et ρ2=2r cos(ω)ρ1−r².
La dérivée de ρ1 par rapport à r vaut 2 cos(ω)(1−r²)/(1+r²)², positive ici (0<r<1, cosω>0). Pour ρ2, la dérivée dépend de ω et peut changer de signe. En espacement doublé, le lag1 de la série décimée correspond au lag2 de l'original. Une cadence différente peut donc changer le sens d'une mesure même lorsque le mécanisme de récupération est identique. Ce résultat mathématique exact est conditionnel au modèle, pas universel.
Le diagnostic additionnel post-résultat compare directement UP et DOWN (mêmes innovations et nuisance POST, dix groupes HELD). Le vrai ρ1 augmente 10/10, le vrai ρ2 augmente 5/10 et diminue 5/10 selon fréquence. Les estimations empiriques de ces deux autocorrélations ont les mêmes orientations aux deux échelles; le rayon AR2 estimé croît 10/10. La cohérence directionnelle des comparateurs ciblés est ici plus facile à expliquer que celle de mesures hétérogènes.

| Estimateur | UP−DOWN COR n128, 10 groupes |
|---|---:|
| PermutationEntropy | 10 diminutions |
| Katz | 10 diminutions |
| LevinaBickel | 10 diminutions |
| InformationD1 | 10 diminutions |
| SpectralBeta | 10 augmentations |
| MaxLyapunov numérique | 10 augmentations |
| Higuchi | 8 diminutions, 2 augmentations |
| TwoNN | 5 diminutions, 5 augmentations |
| Hurst / DFA_Dim | 5/5, directions algébriquement opposées |

Ce n'est pas une preuve que ces estimateurs mesurent tous le ralentissement ni que l'exposant de Lyapunov physique augmente : la dynamique linéaire amortie est stable, la pente descriptive F3 n'est pas un certificat causal. MaxLyapunov est non-estimable pour les 10 contrastes n64. À n64, PermutationEntropy baisse 10/10, SpectralBeta monte 10/10, LB baisse seulement 7/10. L'estimation de géométrie locale dépend de la fenêtre et du signal.
Les contrastes PRE→POST sont beaucoup moins cohérents parce que le tirage PRE est indépendant : UP vs PRE n128, LB baisse 7/10, SpectralBeta monte 5/10, PermutationEntropy baisse 7/10, MaxLyapunov monte 8/10. **Les oppositions existent aussi dans les 10/10 états SAME**, aux deux échelles. Nombre de couples UP/DOWN de champs (sensible au nombre de champs et à leurs dépendances) n128 COR : UP 1498, DOWN 1463, SAME 1535. L'opposition seule n'est donc pas un marqueur suffisant. Le diagnostic direct UP−DOWN est exploratoire, ne consomme pas une nouvelle réserve et ne crée pas de porte supplémentaire. 
Dépendances : Hurst=2−DFA et SpectralDimensionBruteInfo=(5−Beta)/2 sur 812/812 batteries qualifiées; SpectralDimension=Brute lorsque disponible 458/458. Une opposition algébrique n'est jamais deux mesures indépendantes.

## C8 / C9 — invariances, refus et incertitude
Sur les 10 groupes HELD (290 champs par stress, catégorie/no-value séparées) :
- Gain×3 et offset+7 : chacun 275/277 deltas numériques comparables dans 32 ULP, 2 baisses au-delà, 10 catégories identiques, 3 indisponibles.
- Polarité−1 : 267/277 quasi-égaux, 10 changements numériques (6 baisses, 4 hausses), 10 catégories identiques, 3 indisponibles. Une quasi-égalité au seuil numérique n'est pas une incertitude statistique.
- Cadence×2 (et durée doublée à n fixe) : 184 hausses, 82 baisses, 5 quasi-égaux, 6 catégories modifiées, 4 identiques, 9 indisponibles. La géométrie observée dépend du protocole, pas seulement du système.
- Permutation de la même marge : 181 hausses, 77 baisses, 12 quasi-égaux, 7 catégories modifiées, 3 identiques, 10 indisponibles. Les sorties sont descriptives sur des lignes non ordonnées, pas une dynamique qualifiée.
- Séries constantes et trou NaN : 28/28 refus de préqualification chacun, 812+812 champs refusés; ils sont explicitement conservés. Aucun remplacement silencieux de zéro, compaction du trou ou prédiction certifiée.
- TwoNN dépasse m=6 dans 94 batteries; LB aucun. Les valeurs sont préservées avec leur qualification de support; un dépassement n'est pas une preuve de dimension physique.
Les seuils C7 sont max de huit écarts absolus CAL SAME, par champ et par échelle; seuls champs disponibles dans huit paires. 22/27 champs calibrables n128 (81,5%) conservent l'écart SAME dans ≥4/5 HELD connu ; n64 20/26 (76,9%). G7 partiellement réussie. Une garantie marginale nécessiterait échangeabilité des groupes et même estimand/support, non garantie sur HELD nouveau; pas de p-valeur individuelle ni de couverture simultanée des 29. 

## Prédiction de la direction après observation (pas prédiction anticipée)
Les modèles classent le changement PRE→POST sur fenêtres observées, ils ne prédisent pas une transition future. Entraînement DEV uniquement, sélection des 15 familles sur CAL, 108 ajustements, 29 ablations individuelles et profils signés. 30 lignes HELD mais 10 groupes indépendants, bootstrap groupé 4000. Brier multiclasses /3, IC95 exploratoires, pas correction de multiplicité générale. Pas de moyenne inter-ancres.

| Modèle / acquisition | LR | ExtraTrees |
|---|---:|---:|
| BASE RAW (AR2 et statistiques simples) | .20125 | .16524 |
| BASE RAW+29 | .19615 | .16337 |
| BASE RAW+RED | .21352 | .15322 |
| BASE RAW+COR | .16288 | .12633 |
| RAW+RED +29 séparés | .20303 | .15282 |
| RAW+COR +29 séparés | .17493 | .13827 |
| RAW+COR +29 et signes | .18527 | .14444 |
| RAW deux échelles sans signes | .21918 | .14830 |
| RAW deux échelles avec signes | .18954 | .14855 |

G4 échoue : gain ALL29 LR .00510 IC [−.03573,.04804], ET .00188 [−.01653,.01910]. La famille C2 seule sélectionnée sur CAL par ET gagne .00950 [.00081,.01736], LR C6 sélectionnée dégrade −.02661 [−.05480,−.00746]. Il n'y a pas de famille universellement optimale. La famille choisie sur les réserves n'est pas utilisée.
G5 échoue globalement mais acquisition complémentaire favorable aux deux BASE : COR vs RED LR gain .05064 [.00433,.09557], ET .02689 [.01485,.04045]; avec 29, LR .02810 [−.04181,.10349], ET .01455 [−.00035,.02832], non confirmé. Les signes ajoutés à COR réduisent les performances des deux modèles (IC indéterminés). Le comparateur mécaniste simple de réponse impulsionnelle (acquisition distincte, AR2 déclaré) classe 26/30 directions HELD, sous la porte 90%. Quatre erreurs dans contexte nouveau (g24 trois erreurs, g26 une). Même un modèle adapté peut être mis en défaut par précision et fenêtre d'observation.
Conclusion : la complémentarité d'acquisition est plus solide que l'ajout systématique des 29, et les oppositions peuvent être valables si l'estimand et le support sont définis. Les 29 ne sont pas rejetés; leur utilité locale doit être démontrée indépendamment. 

## Reproduction
Source gelée V3.6.4 SHA d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d. Aucun fichier humain/tiers. 
```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 python run.py --core TLog_V3_6_4_Universel_Candidate.py --out replay
OPENBLAS_NUM_THREADS=1 python audit.py --evidence replay --out audit_replay.json
python diagnostic.py --evidence replay --out diagnostic_replay.json
```
Les cinq sorties principales sont rejouées à l'octet près. L'audit indépendant reconstruit 868 empreintes de signaux, 112 covariances et 112 empreintes de réponse impulsionnelle, verifie les 700 contrastes, seuils, scores/bootstraps sans refit, pour 129 192 assertions. Audit et diagnostic exacts au rejeu. Aucun changement moteur.
