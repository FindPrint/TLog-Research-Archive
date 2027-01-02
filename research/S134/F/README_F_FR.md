# S134-F — Contrat de mesure : même nuage, estimands différents

Banc synthétique déterministe de métrologie, moteur V3.6.6 gelé. Aucune preuve physique ou nouvelle version dans F. Les 29 noms historiques restent intacts. Un changement de signe vis-à-vis de 4 n'est qu'un diagnostic de seuil, non un verdict de régime.

## 1. Vérification de la remarque externe sur le code

| Champ historique | Natif V3.6.6 | F3 V3.6.6 | Conclusion métrologique |
|---|---|---|---|
| CorrelationD2 | `correlation_d2` : plateau de d2_curve, m_max=10, cap=400; abstention si plateau absent | `s62_f3_d2_detail` : pente de corrélation à échelle finie, un seul nuage plafonné à 220, distance standardisée par colonne, Theiler en slots originaux | Objets différents, plateau ≠ pente. |
| PCAIntrinsic95 | nombre entier de composantes atteignant 95 % de variance brute | interpolant fractionnaire du franchissement 95 % sur axes standardisés, PR séparé | Seuil de variance descriptif ≠ dimension fractale. |
| LevinaBickel | médiane des inverses des moyennes locales log(r_k/r_j), métrique euclidienne brute/globalement normalisée en cas extrême | inverse de moyenne des sommes logarithmiques, colonne standardisée, Theiler, cap 420 | Même m, τ, voisinage et distances ne suffisent pas : agrégation différente. |
| TwoNN | brut, trim supérieur, rang i/(n+1) | standardisé, cap 420, rang (i+.5)/n et trim [0.1,0.9], Theiler | Différence d'estimation et d'échantillonnage. |
| SpectralBeta | periodogram SciPy, Hann, detrend linéaire, bande basse jusqu'à .45 de fréquence max et possible restriction bruit | Hann, centrage moyen, 5–85 % des fréquences positives admissibles (indices) | Pente spectrale, pas dimension d'immersion ni dimension de retour, conventions différentes. |

F3 `f3_compute_29_estimators` limite les m demandés à 6 et 8 selon les sous-nuages historiques, puis `f3_takens_embed` peut réduire τ et m si support insuffisant. `f3_compute_29_typed` exposait déjà le m demandé et m/τ/Theiler effectifs par sous-nuage, mais pas systématiquement le motif ni la correspondance par champ. Les anciennes étiquettes C2/C3 du support sont historiques et ne doivent pas être confondues avec les rôles C1–C10 candidats. Le cap est une contrainte d'instrument/logiciel, pas un résultat dimensionnel. Le contrat H8 multiflux déclare lui-même qu'il ne fait pas un ajustement conjoint : il compose les mesures séparées sur support partagé et les compare; une vraie géométrie multivariée serait une autre lecture opt-in.

## 2. Témoins sur géométrie directe

18 groupes construits avec dimension de rang 2, 4, 6, n=210/840 et 3 répétitions; six transformations (108 vues). Géométrie anisotrope, toutes les transformations conservent le rang. Les unités relatives non corrigées et la duplication d'un axe changent néanmoins la pondération euclidienne : elles ne sont pas des isométries. Un changement d'une unité globale est une isométrie après normalisation de l'échelle.

| Transformation | Champs natifs >.05 | Champs F3 >.05 | Signes autour de 4 natifs / F3 |
|---|---:|---:|---:|
| unité globale ×2 | 0/54 | 0/72 | 0 / 0 |
| échelle relative par coordonnée |49/54|0/72|10 / 0|
| rotation orthogonale |0/54|67/72|0 / 20|
| permutation de lignes|0/54|14/72|0 / 4|
| duplication exacte d'une coordonnée|27/54|26/72|1 / 3|

Les comptes portent sur les sept méthodes × groupes, pas sur des observations indépendantes. Les tolérances sont pré-déclarées à .05 pour les écarts et 1e−8 pour les tests d'invariance attendue; pas de p-value, pas de choix de seuil a posteriori. 108/108 rangs conservés, 342 assertions d'invariance et 216 vérifications de cap (D2 ≤220; LB ≤420). Les rotations changent la covariance diagonale dans le repère utilisé pour standardiser les colonnes; la standardisation n'est donc pas covariante à une rotation arbitraire. La métrique native brute est au contraire inchangée sous une rotation orthogonale, et n'est pas invariante à un changement relatif non compensé de chaque coordonnée. Il n'existe pas de normalisation « universellement meilleure » : déclarer la métrique et les unités répond à des questions différentes.

Permutation : W=0 (self-exclusion) pour géométrie non ordonnée; n=210 non plafonné, les champs F3 sont invariants comme prévu. À n=840, un stride fixe retient d'autres points après permutation. TwoNN F3 écart max .87151, LB max .12477 et D2 pente max .14960; le changement découle de la sélection du sous-nuage, pas d'un rang différent. Le nuage direct canonique sans ordre et le plongement temporel ordonné appellent des règles de sélection distinctes.

**Même métrique, mêmes points, même W :** à chaque vue, utiliser la sélection F3 et sa standardisation, puis fournir exactement ce nuage au LB natif. Oracle indépendant par distances cdist, rayons k et deux agrégations. 216/216 vérifications des deux valeurs. Différence moyenne .14695, max .42505; 95/108 écarts >.05. La médiane des inverses n'est généralement pas l'inverse de la moyenne des logs (non-commutation). Des paramètres alignés ne rendent pas ces objets interchangeables.

## 3. Ordre et fréquence

48 vues ordonnées/permutées sur six signaux AR(1) persistants, W=0,2,6,20 en slots d'origine, m=4, τ=2. Le nombre de paires admissibles est recalculé à partir des slots effectivement retenus, 48/48 exacts. La permutation détruit les relations temporelles; l'application de W>0 à ces lignes permutées n'est pas un Theiler physique. La diagonale seule doit être exclue pour des points non ordonnés. Les permutations ont été tirées séparément pour chaque W; ces résultats ne constituent pas un duel causal apparié de W.

SpectralBeta : 12 signaux synthétiques AR/RW, chacun avec/sans tendance linéaire ajoutée, 24 vues; 24/24 écarts absolus natif-F3 >.05, moyenne .36199. Comparaison informative de procédures, non preuve de biais d'un moteur. Un même libellé historique ne suffit pas à garantir même fenêtre, bande et prétraitement.

## 4. Décision

L'avis externe est justifié sur le besoin de support explicite et d'identités métrologiques. L'imposition d'un triplet unique à toutes les entrées serait incorrecte : la pente spectrale, la PCA de nuage, la PCA de Takens et un plateau scalaire ont des paramètres non commensurables. Il faut distinguer demandé/effectif/non applicable, unités et métrique, inclure gardes et cap sans supprimer la protection de coût ni masquer une estimation dépassant son support. Donner des identifiants d'estimand explicites sans supprimer les noms historiques. L'analyse conjointe multivariée doit être opt-in et sans agrégation inter-ancres. Aucun nouveau seuil physique ne découle de ce banc. 978 assertions et 4 fichiers scientifiques rejoués à l'octet près, erreurs de sérialisation R0/R1 documentées. Commande :
`OPENBLAS_NUM_THREADS=1 python metric_witness.py /chemin/TLog_V3_6_6_Universel_Candidate.py /chemin/resultats`.
