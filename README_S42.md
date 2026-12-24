# TLog V2.5.4 — S42 : qualification de l'information contradictoire

Campagne indépendante de recherche exploratoire, décembre 2026. Projet TagPrint / FindPrint. Les trois outils restent inchangés : le monolithe universel V2.5.4 (théorie, quatre classes et 29 champs, F1/F2), le Blackbox original et le candidat R2 (Voie 3), à côté des campagnes. Cette documentation n'est ni une validation universelle ni une découverte d'une nouvelle classe physique.

## 1. Ce que la campagne cherche à établir

Une contradiction peut être un signal utile dans une représentation; elle peut aussi provenir d'une différence de support, de deux sensibilités instrumentales ou d'un simple changement d'ordre des observations. S42 distingue les preuves mathématiques, les résultats descriptifs, les comparaisons sur réserve et les décisions opérationnelles. Les mauvaises performances, absences de signal, statuts non qualifiés et impossibilités de décision font partie des résultats conservés. Les ablations sont réalisées par ajout et retrait, distinctement de la suppression physique d'une mesure ou d'un capteur.

## 2. Résultats exacts et garde-fous

- Pour 4 ancres scalaires à support commun, 12 différences orientées ont rang 3; pour 29 champs, 812 différences ont rang 28. Les relations réciproques et les identités de cycle ont été vérifiées, respectivement 24 et 21 924 cycles. Toute la carte est utile descriptivement, mais ne doit pas gonfler le nombre de preuves indépendantes.
- Si D=f(X) est déterministe à partir des observations X, I(Y;D|X)=0. La parité de quatre bits donne exactement un bit conditionnellement à trois bits, mais aucun bit au-delà de l'ensemble des quatre. Une représentation peut donc révéler ce qu'une réduction naïve a perdu, sans créer de donnée physique.
- 24 appels natifs R2 : 12 non qualifiés, 3 insuffisants en p-résolution malgré `NO_EVIDENCE` natif (deux cibles/B=60, plancher ajusté 6,56%), 9 absences de preuve satisfaisant seulement le contrat de support/résolution. Aucune preuve positive sur ces appels. Le plancher Bonferroni pour m cibles et deux tests est `min(1,2m/(B+1))`. L'exigence minimale de B ne garantit ni puissance ni échangeabilité.
- 19 931 contrôles de fenêtre stable et six comparaisons F1/D2 exactes sur le banc primaire. Audit ciblé post-hoc : la variante float32 `[0.201,0.351,0.201,0.351]` diverge du natif; usage de l'adaptateur limité aux tableaux de pente float64 A2 avec parité vérifiée. Pas de changement du noyau. Rejeu intégral des JSON du banc d'identifiabilité bit à bit.

## 3. Atlas synthétique : trois voies, quatre classes et liens orientés

8 groupes DEV, 20 CAL nuls, 8 HELD, quatre générateurs (régime stable construit, racine unité, expansion locale, IID) et quatre mondes (inchangé, gain instrumental, gain physique, dynamique modifiée). 344 profils uniques (504 références y compris doublons par support), tous avec 29 champs, quatre diagnostics de bruit, F1/F2, F3 original/R2; 408 axes uniques par méthode. 8 064 masques de classes, 14 616 ajouts et autant de retraits unitaires sur références; plus de 1,08 million de cellules descriptives inter/intra-capteurs, dont 610 370 numériques. F2 B=3 et axes natifs maxsep descriptifs; aucune inférence confirmatoire à ce budget.

- F1 saturation pour toutes les références; F2 336 sans plateau, 54 indéterminées, 114 indéterminées porte C4. C4 : 0 PASS, 385 NON_APPLICABLE, 114 FAIL, 5 DEGRADED. Cela caractérise la règle et l'échantillon court, pas la validité intrinsèque des quatre classes.
- 170/309 contrastes retenus après contrôle des supports et alias DEV; au plus 11 CAL compatibles au lieu des 19 exigés. Aucune décision strictement qualifiée sur réserve : spécificité parmi décisions non estimable.
- Comparateur physique direct RF Brier 0,110727 et 4/32 erreurs, contre 0,173604 et 6/32 après enrichissement. En LR l'ajout des contradictions après signatures améliore 0,259631 à 0,237128, mais l'IC groupé de l'écart [−0,053263;+0,006720] contient zéro. Tous les 10 critères comparatifs primaires échouent.
- Ajout de C4 aux ancres C1, C2, C3 : zéro modification numérique des autres ancres sur 6 048 comparaisons valides (propriété de la formule native). Ajouts prédictifs de C4 aux trois classes isolées et à leur union dégradent Brier dans ce banc. C4 n'est donc ni remplacée ni promue automatiquement.
- 16 paires d'observations identiques de A avec vérités opposées dont 8 HELD; un canal complémentaire peut lever cet exemple d'ambiguïté. Les axes natifs sont descriptifs; 24 alertes F3 original / 408, 408 R2 non qualifiés.

Audit : 77 empreintes, 11 fichiers d'analyse reproduits exactement; deux profils F1/F2 sans accélération et 16 rejeux F3/axes exacts. Rapport intégral dans `S42/atlas/`.

## 4. Ising classique et quantique — géométrie, tirages et vérité globale

Équilibre exact (pas de biais de mélange MCMC) : réseau classique anisotrope ouvert 3×4 vers 3×5, TFIM quantique périodique L6 vers L8. 16 références physiques recalculées indépendamment, erreur max 3,89×10⁻¹⁵; résidus propres max 7,73×10⁻¹⁵. 88 panneaux de 64 tirs appariés, dont 24 HELD sur 8 systèmes latents, 40 CAL et 24 DEV. 368 profils natifs, F2 sur sous-panel de 20 (17 sans plateau, 3 indéterminés), 24 axes orientés; 35 ancres C4 numériques sur 368 (ne signifie pas qualification). Loupe en temps simulé sur 4 trajectoires (24 profils, 24 orientations, 4 F2 centrées B=3); quatre fenêtres constantes non estimables et toutes les 20 autres F1 saturation. F1/F2/F3 sur données identiques n'établissent aucun changement physique nouveau.

Le témoin de deux anneaux découplés démontre une non-identifiabilité locale dans ce graphe : la référence globale ⟨M²⟩ est 0,213356 ou 0,386178 en classique, et 0,449455 ou 0,305927 en quantique, tandis que les flux locaux observés (même loi et même tirage) sont identiques. Les trois outils ne peuvent séparer les mondes sans observation supplémentaire. Ne pas généraliser à tout système connecté.

Les permutations IID, sans changement de multiensemble conjoint, modifient T_log sur 44/48 paires HELD ; le tri artificiel le modifie sur 48/48. Le score simple change au plus de 1,11×10⁻¹⁶. Les rangs bas ne sont pas des preuves : multiplicité et résolution de CAL limitées. Seule la série chronologique de cinétique ou d'évolution unitaire constitue une chronologie de modèle; l'ordre arbitraire des tirs indépendants n'en est pas une.

| MAE sur vérité globale ⟨M²⟩, ordre A | Classique | Quantique |
|---|---:|---:|
| Simple physique | 0,082370 | 0,079724 |
| Simple + 29 champs/ancres | 0,073330 | 0,062588 |
| + contradictions | 0,067005 | 0,072939 |
| + rangs CAL | 0,058308 | 0,066913 |

Le rang enrichi classique encourageant ne se généralise pas : IC95% groupé ΔMAE par rapport aux champs bruts [−0,023093;+0,008700]. Toutes les portes préétablies échouent. C4 ajouté améliore quatre contextes d'ablations prédictives classiques, mais seulement C1 seul dans le quantique; il dégrade les trois autres. Une permutation IID quantique conduit à une MAE enrichie de 2,08756×10⁹ alors que la MAE du comparateur simple ne change pas : instabilité numérique, non information physique. Les résultats bruts y compris hors échelle sont conservés.

Les 11 776 ajouts et retraits de classes de chaque type et 10 672 ajouts, retraits et réinsertions de champs de chaque type ont été archivés. 80 empreintes vérifiées; six fichiers régénérés à l’octet, quatre profils, trois axes et quatre positions loupe rejoués hors temps de calcul. Les trois références de code sont inchangées. La preuve de défaut de Levina–Bickel sur distances égales est détaillée en annexe, sans retouche de la réserve.

## 5. Validation réelle — BIDMC ECG et PPG, référence respiratoire indépendante

Source : Pimentel et al., corpus BIDMC v1.0.0, [PhysioNet](https://physionet.org/content/bidmc/1.0.0/), [article primaire](https://doi.org/10.1109/TBME.2016.2613124), ODC-BY 1.0. Les deux canaux observés (ECG II, PPG) synchronisés à 125 Hz sont transformés par enveloppe amplitude crête-à-crête à 1 Hz; la fréquence respiratoire annotée à partir de l'impédance est exclue des entrées. 159 fichiers d'origine vérifiés et récupérables séparément chez le producteur. Doublons de personnes détectés et éliminés avant tout score; 12 DEV, 20 CAL, 11 HELD disjoints, 33 fenêtres réservées avec référence valide. Étude de méthode rétrospective, aucun usage clinique.

| MAE respirations/min | Ridge | ExtraTrees |
|---|---:|---:|
| Comparateur simple | 3,53802 | 3,38019 |
| + champs bruts | 3,68219 | 3,17698 |
| + contradictions calibrées | 3,66951 | 3,22271 |

Les six critères préétablis échouent, y compris vs. comparateur de différences brutes. Sur le sous-panel central F3, simple 3,45058/3,31887 contre 3,46109/3,97316 pour champs + contradictions calibrées + composants R2 : pas de gain. F3 composants uniquement, sans verdict/alerte causal complète; F2 24 profils B3 descriptifs. 178 batteries, 175 suites de bruit, 5 874 différences orientées (4 986 numériques, 888 indisponibles), 2 136 orientations internes. 28/33 contrastes qualifiés CAL, sans prétention de distribution nulle. 66 F1 saturation HELD; F2 22 sans plateau, 2 indéterminés, C4 24 non power-law. Ajout C4 dégrade les MAE Ridge dans tous les contextes testés, 29 ajouts/retraits individuels et 16 masques conservés. Repli pré-outcome : tous les 152 Ridge conservés, arbres pour primaires + F3 central (pas les arbres d'ablation secondaires). Aucun réglage après réserve.

172 modèles gelés, rejeu complet réentraînement/prédictions/agrégats exact; 9/9 profils exacts via frontière de sérialisation à un worker. Premier rejeu direct : écart de corrélation simple 2,22×10⁻¹⁶, natif exact, préservé. 76 empreintes vérifiées. Données physiologiques individuelles et résultats per-record non publiés; code, agrégats, provenance et protocole reproductibles sont séparés.

## 6. Calibration par estimateur et canal, sans changer le noyau

144 groupes FIT, 144 groupes CAL nuls disjoints, 480 HELD (192 nuls, 288 changements, six familles dont trois nouvelles). 3 072 batteries 29 champs au total, 102 coordonnées candidates (A, B et A−B), 96 qualifiées. Trois groupes de coordonnées, directions signées et masques de classes. Le diagnostic d'égalité de support rend impossible de comptabiliser les indisponibles comme vrais négatifs. Les quatre méthodes primaires et 15 masques ont une couverture nominale ici de 100%, mais le statut devra distinguer `INSUFFICIENT_EFFECTIVE_P_RESOLUTION` : un test au plafond impossible à faire significatif ne constitue pas une véritable décision.

| Score primaire | Fausses alertes /192 | Détections /288 |
|---|---:|---:|
| Maximum brut natif | 8 | 12 |
| Maximum de rangs natifs | 0 | 0 |
| Fusion des rangs | 0 | 0 |
| Comparateur simple rang | 24 | 231 |

Le rang maximum est saturé chez 43/144 témoins CAL: p_min effectif ≥44/145=30,34%, quelle que soit la force d'un cas au plafond. Fusion : 48/144 au plafond, p_min≥33,79%. Tous les 15 masques rang natif ont zéro détection. Le comparateur simple détecte beaucoup plus de ruptures mais échoue aux limites de fausses alertes par famille. L'absence totale d'alerte des variantes saturées est un échec de puissance, pas un bon détecteur. Aucun des critères d'adoption combinés n'est satisfait.

Annexe continue exploratoire, formulée après diagnostic CAL mais avant lecture HELD : distance continue à la médiane FIT, normalisée par Q90–Q10, recalibrée sur les mêmes CAL. Elle lève le plafond discret, mais natif 3/192 FP et 22/288 détections, fusion 6/192 FP et 115/288 détections, simple 31/192 FP et 244/288 détections. Le compromis n'est pas adopté et devra être testé sur une nouvelle réserve. Le maximum brut est dominé par TwoNN (trois orientations) dans 104/144 CAL, 120/192 nuls et 176/288 positifs HELD; cela montre l'échelle hétérogène de ces coordonnées, pas une supériorité de l'estimateur. Audit indépendant de 78 336 valeurs/contrastes, 102 coordonnées, 19 méthodes, 9 120 décisions et 1 023 bornes CP95; 35 empreintes, six groupes (24 batteries) rejoués sans accélération et trois fichiers analytiques identiques à l’octet. Les 768 shards ont été vérifiés identiques aux trois fichiers consolidés avant retrait des doublons.

## 7. Défaut numérique révélé par les données quantiques : Levina–Bickel

La fonction `levina_bickel_cloud` transforme les rapports de rayons égaux (exactement 1) en `1+1e-12`; son logarithme arrondi `1.000088900581841e-12` passe le filtre `>1e-12`. Les voisinages dégénérés sont donc inversés en une valeur artificielle proche de 10¹². Reproduction indépendante sur le monolithe original sans adaptateur : un des profils quantiques HELD, réordonné, contient 11 voisinages admissibles dont 6 dégénérés. Le résultat Levina–Bickel et C3 est exactement `999911107320.7699` pour les deux champs. L'extrapolation de chacun vers la prédiction du modèle linéaire contribue environ −12,525 milliards; sortie −25,05 milliards pour une vérité bornée 0,952168. La duplication algébrique aggrave l'extrapolation.

Garde post-hoc séparée, explicitement non adoptée : calculer les logarithmes réellement distincts, filtrer ceux inférieurs à `64*eps64*max(1,max(abs(log-ratio)))`, conserver le minimum natif de voisinages, exiger une majorité de non-dégénérés. Sur le témoin B, résultat `NON_ESTIMABLE_MAJORITY_DEGENERATE` au lieu de 10¹². Le contrôle continu gaussien 3D conserve exactement 3,087460646505564. Ces deux témoins n'établissent aucune validation générale du correctif; pas de réentraînement ni modification de réserve. Voir les fichiers `levina_tie_witness.py/json`, `levina_guard_witness.py/json`, `GARDE_LEVINA_POST_HOC.md` et le diagnostic d'extrapolation.

## 8. Décisions et prochaines étapes proposées

1. Priorité logicielle : développer une révision candidate V2.5.5 strictement de sûreté numérique (témoin S42, égalités, quantification, faible support, échelle instrumentale, bornes de représentation et provenance des agrégations). Exiger un audit de toutes les familles de voisins (Levina–Bickel, TwoNN, kNN, dimensions de nuage/temps), comparer parité sur données continues non dégénérées et statut non estimable sur les cas pathologiques. Geler la correction avant une nouvelle réserve indépendante; ne pas réentraîner S42. Préserver V2.5.4.
2. Séparer deux problèmes : qualité de chaque observable et information complémentaire des relations entre observables. Tester la calibration continue et les valeurs extrêmes sans les tronquer en silence. Dédupliquer uniquement les variables de prédiction quand une identité algébrique est démontrée; garder les valeurs brutes, tous les sens et les axes dans le registre.
3. Contrat de support et d'ordre : traiter les tirs IID avec statistiques d'ensemble, la chronologie avec détecteurs causaux, l'axe physique avec grille de contrôle; rester indéterminé si support insuffisant. Calibrer les faux positifs sur des groupes indépendants et des familles nouvelles, avec assez de nuls pour la puissance cible et des tests qui prennent en compte les dépendances.
4. Conserver C1–C4 et T_log comme hypothèses/observables distinctes. Ne pas introduire C5/C6 à partir d'un artefact numérique, d'une différence d'ordre ou d'un gain ponctuel. Ni réussite clinique ni phase nouvelle, ni règle universelle démontrées.

V2.5.4 `--verify` et `--selftest-fast` repassés : 11/11, aucune modification des trois sources (empreintes dans originaux.sha256). Les scripts d'expériences ne sont pas intégrés au monolithe universel. Rapports et preuves par branche, contrôles, historique et code reproductible dans l'archive cumulative S42; l'archive privée complète est distincte de la sélection publique. Tous les résultats négatifs sont conservés.
