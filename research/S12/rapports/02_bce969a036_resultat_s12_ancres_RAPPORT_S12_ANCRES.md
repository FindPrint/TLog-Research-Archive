# S12 — Audit transversal des ancres TLog, ablations et identifiabilité

Périmètre : résultats des sous-campagnes ancres synthétiques S1–S11 et confirmation P1, extraits du monolithe S11 gelé ff056bd6323151cfefcf79e510269952200ca5e3f3e7269ac9ca55b45fb1481e. Ce document ne résume pas les bancs Ising classique/quantique séparés. Aucune nouvelle expérience ni ajustement. Les cibles, unités indépendantes, coûts et conditions diffèrent : aucune moyenne inter-banc, aucun vote de p-values.

## 1. Vérifications et décisions

39 charges utiles contrôlées par taille et SHA-256 ; 1010 ratios recalculés ; 292 résultats sélecteurs recalculés depuis les choix, probabilités et labels archivés (S10, ajouts S10 et S11). 13 certificats historiques de rejeu conservés. Rejeu du présent audit distinct du recalcul des batteries. Les comptes d'acceptation sont des unités de mesure, pas nécessairement indépendantes. Aucune nouvelle batterie exécutée.

| Campagne | Contrastes principaux | Adoptés | Objet et conclusion |

|---|---:|---:|---|

| P1_confirmation | 2 | 0 | Fiabilité second ordre, 400 trajectoires réservées/1200 vues ; C4 direct ne réduit pas le risque, Tlog identique à d. |

| S1 | 2 | 0 | Ruptures faibles à centre connu : 1/180 simple, 2/180 avec classes et 3/120 faux positifs ; puissance très faible. |

| S10 | 2 | 0 | Choix d’un complément à budget identique ; effet plancher 0/24 ; ajouts et retraits descriptifs. |

| S11 | 2 | 0 | Choix prospectif plus difficile, crossfit développement ; base 5/30, C1234 5/30, C4 indirecte 9/30 ; désaccord simple 3/30. |

| S2 | 16 | 0 | Erreur instrumentale, 200 réservés : C1 4/100 vs base 8/100 ; C1+C3 3/100 ; IC simultanés insuffisants. |

| S3 | 2 | 0 | Transfert gelé sur 400 cas, C1 19/200 vs base 26/200 ; C1+C3 41/200, aggravation confirmée pour ce contraste. |

| S4 | 2 | 0 | Cadence/durée/n séparés sur 80 latents réservés ; 26/200 erreurs pour chaque variante, pas de valeur ajoutée du log. |

| S5 | 2 | 0 | Re-pairage exact des marges, 20 blocs réservés ; relation conventionnelle détecte 200/200 mais limite de faux positifs au niveau bloc non certifiée. |

| S6 | 1 | 0 | Transfert dur avec conducteur commun, 480 blocs ; seuil strict recalibré donne 0 TP pour simple et relationnel ; aucune nouvelle batterie native. |

| S7 | 2 | 0 | Conducteur mesuré supplémentaire, exact/bruité/absent ; résidualisation exacte gagne +10,65 pp TPR mais viole FPR bloc ; aucune nouvelle batterie native. |

| S8 | 2 | 0 | Association conditionnelle, 60 blocs réservés ; base 10/120, enrichissement complet 13/120, C4 indirecte 21/120. |

| S9 | 4 | 0 | 96 paires de mécanismes opposés, observations passives identiques ; orthogonale/active apportent information physique, classes sans gain confirmé. |

39 contrastes principaux définis dans leurs protocoles, aucun critère d’adoption entièrement satisfait. Ce total est un inventaire de décisions, pas une méta-analyse. Le contraste S3 C1+C3 est un résultat négatif spécifique ; une absence de supériorité ne démontre jamais l’équivalence ni l’inutilité universelle.

## 2. Registre exact, disponibilité et effets marginaux

Le registre expérimental V2.5 compte 7+5+6+11 emplacements (29 ; 28 numériques, un état spectral catégoriel). Il ne faut pas substituer la taxonomie d’une autre branche ni interpréter tous les champs comme des dimensions. Les valeurs invalides restent N/A, non zéro. Pour S6/S7 aucune nouvelle batterie ; S8/S9 les profils ne sont pas intégrés dans le fichier résultat principal, donc disponibilité non extraite ici, non zéro. Le CSV/JSON couvre les splits de S1–S5, S10–S11 à partir des lignes natives conservées.

Dans le tableau, disponible = nombre de profils numériques finis ou d’états catégoriels renseignés, tous lots de S10/S11. Δ erreurs (retrait = modèle sans champ moins modèle toutes classes; ajout = base+champ moins base) : égal 50% / complet. Négatif favorable. S10 post-hoc pour les ajouts, S11 secondaires ; absence de correction confirmatoire pour 29 tests.

| Classe | Champ | S10 dispo /384 | S11 dispo /480 | +S10 Δ | −S10 Δ | +S11 Δ | −S11 Δ |

|---|---|---:|---:|---:|---:|---:|---:|

| C1 | Higuchi | 384 | 480 | +0/+0 | +0/+0 | +3/+1 | +0/+0 |

| C1 | Katz | 384 | 480 | +0/+0 | +0/+0 | +1/+0 | +0/+0 |

| C1 | Petrosian | 384 | 480 | +0/+0 | +0/+0 | +2/+1 | +1/+1 |

| C1 | Sevcik | 384 | 480 | +0/+0 | +0/+0 | +2/+0 | +0/+0 |

| C1 | BoxCounting | 384 | 480 | +0/+1 | +0/+0 | +0/-1 | +0/+0 |

| C1 | DFA_Dim | 384 | 480 | +0/-1 | +0/+0 | +3/+1 | +0/-1 |

| C1 | PermutationEntropy | 384 | 480 | +0/+0 | +0/+0 | +0/+0 | +0/+1 |

| C2 | CorrelationD2 | 76 | 100 | +0/+0 | +0/+0 | +1/+2 | +1/+1 |

| C2 | InformationD1 | 384 | 480 | +0/+0 | +0/+0 | +2/+1 | +0/+0 |

| C2 | TwoNN | 384 | 480 | +0/+0 | +0/+0 | +0/+0 | +1/-1 |

| C2 | VisibilityGraph | 384 | 480 | +0/+0 | +0/+0 | +3/+1 | +0/-1 |

| C2 | FisherInfo | 384 | 480 | +0/+0 | +0/+0 | +0/+2 | +2/-2 |

| C3 | LevinaBickel | 384 | 480 | +0/-1 | +0/+0 | +0/+1 | +0/+0 |

| C3 | PCAIntrinsic95 | 384 | 480 | +0/-1 | +0/+0 | +1/+1 | +0/-1 |

| C3 | LocalPCA | 384 | 480 | +0/-1 | +0/+0 | -1/+1 | +0/-1 |

| C3 | GraphDimension | 384 | 480 | +0/+0 | +0/+0 | +2/+2 | +0/-1 |

| C3 | MFA_Dim | 320 | 429 | +0/+0 | +0/+0 | +2/+1 | +0/+0 |

| C3 | LZ76_Witness | 384 | 480 | +0/+0 | +0/+0 | -1/+0 | +0/+0 |

| C4 | SpectralBeta | 384 | 480 | +0/+1 | +0/+0 | +1/+1 | +0/+0 |

| C4 | SpectralR2 | 384 | 480 | +0/+1 | +0/+0 | +0/+0 | +0/+0 |

| C4 | SpectralDimension | 89 | 143 | +0/+2 | +0/+0 | +3/+0 | +0/+1 |

| C4 | SpectralDimensionBruteInfo | 384 | 480 | +0/+1 | +0/+0 | +1/+1 | +0/+0 |

| C4 | Hurst | 384 | 480 | +0/-1 | +0/+0 | +3/+1 | +0/-1 |

| C4 | HurstRS_Raw | 384 | 480 | +0/-1 | +0/+0 | +1/+0 | +1/-1 |

| C4 | SampleEn | 370 | 470 | +0/+0 | +0/+0 | +0/+0 | +1/+0 |

| C4 | MaxLyapunov | 320 | 429 | +0/+0 | +0/+0 | +1/+0 | +1/-1 |

| C4 | MultifractalDeltaAlpha | 384 | 480 | +0/+0 | +0/+0 | +0/+0 | +0/+1 |

| C4 | SingularityFmax | 384 | 480 | +0/+0 | +0/+0 | +0/-1 | +2/-2 |

| C4 | SpectralRegime | 384 | 480 | +0/+1 | +0/+0 | +3/+2 | +1/+0 |

S10 : aucun gain à 24 décisions, effet plancher. S11 : seuls LZ76_Witness et LocalPCA passent de 5 à 4 erreurs sur 30 en ajout individuel ; ni validation indépendante ni meilleur résultat que le désaccord simple (3/30). Aucun retrait individuel n’améliore les 5/30 du profil complet.

## 3. Redondances structurelles, non indépendance des 29 emplacements

Dans les profils train S10/S11, quatre paires ont |Spearman|≥0,95, toutes à 1 en valeur absolue. Les paires de capteurs dans un même cas ne sont pas des observations indépendantes : cette corrélation est descriptive, sans test de significativité. Le code confirme deux dérivations : DFA_Dim = 2−Hurst quand DFA disponible (Hurst a un fallback R/S distinct) ; SpectralDimensionBruteInfo=(5−SpectralBeta)/2, SpectralDimension égale à ce calcul lorsqu’un garde spectral autorise l’interprétation physique. La disponibilité différente est informative sur le domaine de validité, pas une nouvelle dimension.

**S10** : DFA_Dim / Hurst, ρ=-1.000, n=128; SpectralBeta / SpectralDimension, ρ=-1.000, n=34; SpectralBeta / SpectralDimensionBruteInfo, ρ=-1.000, n=128; SpectralDimension / SpectralDimensionBruteInfo, ρ=1.000, n=34.

**S11** : DFA_Dim / Hurst, ρ=-1.000, n=160; SpectralBeta / SpectralDimension, ρ=-1.000, n=55; SpectralBeta / SpectralDimensionBruteInfo, ρ=-1.000, n=160; SpectralDimension / SpectralDimensionBruteInfo, ρ=1.000, n=55.

Un modèle régularisé peut changer avec la duplication d’une colonne, son échelle ou le masque N/A : cela ne constitue pas de nouvelle information physique. Conserver les 29 champs pour traçabilité ; prochaine version expérimentale : groupes dérivés explicitement identifiés et comparateur sans duplication, sans suppression du registre natif.

## 4. Les 15 combinaisons de classes

Erreurs parmi décisions retenues à 50 % par banc ; S5 est différent, TP/200 et FP/200 au seuil gelé, donc signalé séparément. S9 conditions passives/orthogonales/actives ; la non-identifiabilité passive est exacte pour le générateur. Les autres cellules ne sont pas des comparaisons entre bancs. Les contrastes principaux et IC complets sont dans le JSON.

| Classes | S2 /100 | S3 /200 | S5 TP;FP | S8 /120 | S9 P/O/A /48 | S10 /24 | S11 /30 |

|---|---:|---:|---:|---:|---:|---:|---:|

| C1 | 4 | 19 | 0;0 | 10 | 24/0/0 | 0 | 8 |

| C1_C2 | 6 | 37 | 21;24 | 13 | 24/0/1 | 0 | 7 |

| C1_C2_C3 | 4 | 43 | 22;21 | 13 | 24/0/2 | 0 | 7 |

| C1_C2_C3_C4 | 10 | 47 | 1;2 | 13 | 24/1/3 | 0 | 5 |

| C1_C2_C4 | 10 | 44 | 10;13 | 13 | 24/1/1 | 0 | 5 |

| C1_C3 | 3 | 41 | 0;0 | 9 | 24/0/1 | 0 | 6 |

| C1_C3_C4 | 7 | 50 | 1;0 | 9 | 24/1/2 | 0 | 7 |

| C1_C4 | 9 | 30 | 1;1 | 12 | 24/1/1 | 0 | 5 |

| C2 | 6 | 29 | 21;22 | 14 | 24/0/0 | 0 | 7 |

| C2_C3 | 6 | 41 | 21;21 | 10 | 24/0/2 | 0 | 5 |

| C2_C3_C4 | 9 | 42 | 3;2 | 12 | 24/1/3 | 0 | 5 |

| C2_C4 | 13 | 40 | 14;10 | 15 | 24/1/1 | 0 | 5 |

| C3 | 6 | 43 | 0;0 | 7 | 24/0/1 | 0 | 7 |

| C3_C4 | 8 | 51 | 1;0 | 10 | 24/0/2 | 0 | 6 |

| C4 | 17 | 43 | 1;0 | 12 | 24/0/0 | 0 | 5 |

Références : S2 8/100 ; S3 26/200 ; S5 simple 0 TP/0 FP ; S8 10/120 ; S9 passive/orthogonale/active 24/0/1 ; S10 0/24 ; S11 5/30. C1 apparaît localement utile en S2/S3 mais ne satisfait pas la borne simultanée. C1+C3 ne transfère pas. C4 directe/indirecte n’a pas démontré de gain robuste conditionnel ; ne pas l’identifier à un attracteur étrange universel. C3 paraît localement prometteuse dans certains bancs, sans transfert garanti. S10 conserve 32 transitions et 24 permutations de classes ; aucune optimisation tirée de ces ordres.

## 5. Axes orientés contrôle→cible

Les 12 orientations des quatre capteurs ont été calculées dans S10/S11. Ce sont gains d’erreur de prévision chronologique un pas sur la moitié du préfixe, non des interventions ou preuves causales. S10 96 cas par axe, S11 120. 12 ajouts et retraits S11, S10 ajouts à la base et à toutes les classes, retraits depuis profil complet+axes. Tout est secondaire.

| Axe | Δ ajout S10 base égal/full | Δ ajout S10 C1234 | Δ retrait S10 | Δ ajout S11 base | Δ retrait S11 |

|---|---:|---:|---:|---:|---:|

| 0->1 | +0/-1 | +0/+0 | +0/+0 | +1/+2 | +1/+0 |

| 0->2 | +0/+0 | +0/+0 | +0/+0 | +2/+1 | +0/+0 |

| 0->3 | +0/-1 | +0/-1 | +0/+0 | +0/+0 | +1/+1 |

| 1->0 | +0/-1 | +0/+0 | +0/+1 | +2/+3 | +1/+0 |

| 1->2 | +0/-1 | +0/+0 | +0/+0 | +2/+0 | +1/+0 |

| 1->3 | +0/+0 | +0/+0 | +0/+0 | +2/+1 | +1/+1 |

| 2->0 | +0/+0 | +0/+0 | +0/+0 | +0/+0 | +0/+0 |

| 2->1 | +0/+1 | +0/+0 | +0/+0 | +2/+0 | +0/+0 |

| 2->3 | +0/-1 | +0/+0 | +0/+0 | +0/+0 | +2/+3 |

| 3->0 | +0/+0 | +0/+0 | +0/+0 | +1/+0 | +0/+1 |

| 3->1 | +0/+0 | +0/+0 | +0/+0 | +0/+0 | +1/+0 |

| 3->2 | +0/+1 | +0/+0 | +0/+0 | +1/+1 | -1/+0 |

S11 aucun ajout d’axe isolé n’améliore 5/30 ; le retrait 3→2 du profil complet+axes aboutit à 4/30, résultat descriptif. Les menus de capteurs S10 utilisent les mêmes quatre préfixes puis une seule extension : les 27 transitions de menus ne constituent pas de nouvelles acquisitions.

## 6. T_log et identifiabilité

Pour n>1, T=(d−4)ln(n) et d=4+T/ln(n). À n fixé, même classement, même signe du contraste d−4 ; pour un modèle affine standardisé, possibilité de même fonction (écarts numériques). À n variable, T est déterminé par (d,n) : pas d’information supplémentaire conditionnelle ; une interaction peut néanmoins améliorer une approximation pour un modèle contraint. Comparer à d+ln(n) puis interaction, et jamais présumer d’un gain. Le nombre de mesures ne vaut pas n_eff automatiquement.

S4 : 800 batteries, 160 latents ×5 vues ; à n=64,96,128, classement d/T identique ; inverse max 5,55×10⁻¹⁶. 26/200 erreurs pour chaque variante ; aucune adoption. Sur les mêmes latents, (n64−n128) médiane d = −0,1896 à cadence fixe, +0,0451 à durée fixe. Confusion si durée et cadence varient ensemble.

S8 score d/T max Δ 2.35e-11, S10 7.77e-16, S11 9.98e-14. Confirmation P1 : 5/600 pour d et T. Pas de gain confirmé ; ne pas en déduire l’équivalence universelle des modèles entraînés. S9 passif : mêmes octets pour deux vérités opposées ; une règle déterministe sur la même observation ne peut les distinguer. La mesure complémentaire modifie l’information, pas une simple transformation de l’observation.

## 7. Recommandation

1. Noyau et théorie intacts. Garder profils bruts, N/A, relations déterministes et conditions d’observation séparés. 2. Confirmer une stratégie à coût égal comparée à désaccord/min-corr et au meilleur capteur fixe, avec risques/couvertures seuil gelé, crossfit groupe/temps et vraie référence indépendante. 3. Tester l’intérêt incrémental après regroupement des dérivations, sur nouveau banc assez puissant, et non sélectionner les meilleurs champs post-hoc. 4. Ne pas créer de cinquième classe ni déclarer C4 attracteur étrange sur les résultats disponibles. 5. Le score second ordre reste une hypothèse ; aucun résultat de ce dossier ne constitue preuve de diagnostic causal, phase nouvelle, ni application clinique.

Reproduction : python extract.py (monolithe S11 exact adjacent), python synthese.py, python rapport.py. Les empreintes des charges utiles, métriques par lot et contrôles exacts figurent dans synthese.json ; matrice_29.csv pour audit informatique.
