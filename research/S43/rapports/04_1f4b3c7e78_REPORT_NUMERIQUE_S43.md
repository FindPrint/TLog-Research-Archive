# S43 — audit des 29 champs et qualification des estimateurs de géométrie locale
**Statut : audit numérique et confrontation des hypothèses, pas validation de la loi TLog.** Référence V2.5.4 originale, candidat V2.5.5 à part. Le protocole gelé concerne des simulations; les tests de très grande/petite amplitude et de réseau presque régulier sont explicitement post-hoc. Les sorties des campagnes restent hors monolithe.

## 1. Défaut démontré, puis correction ciblée

Dans l'ancien code Levina–Bickel, une égalité entre rayon local r et rayon r_k donne log(max(r_k/r,1+1e-12)) plutôt que log(1)=0. La réciproque est 999911107320,7699. Ce n'est pas une grande dimension réelle ni une anomalie physique : il s'agit d'une valeur créée par la protection numérique.

Le témoin S42 est exactement reproduit (historic_witness.json): 57 embeddings, 11 voisinages de distances non nulles, 6 dont tous les rayons sont égaux; la valeur native est 999911107320,7699. C3_hl est une copie directe de Levina–Bickel. La garde de qualification conserve les rapports réels et exige une majorité stricte de moyennes logarithmiques positivement distinguables de zéro. Elle rend ce cas NON_ESTIMABLE au lieu d'une estimation.

### Banc indépendant de nuages

4 200 profils, 3 150 réservés. Cubes d=1–10, n=128/512/1024, tore, cercle et réseaux réguliers, 20 graines par condition (5 développement,15 réserve), 6 variantes appariées. Les nuages réguliers ne sont pas des échantillons IID d'une densité continue, ils constituent des stress-tests du contrat. Sur les 450 cubes continus réservés, toutes les valeurs LB sont bit-identiques avant/après. Erreur relative médiane inchangée 10,48%; TwoNN 10,90%. Ce biais n'est pas effacé par la garde.

Quantification des cubes à 0,25 : natif LB 345/450 valeurs, dont 15 >100 (toutes égales à la valeur artificielle), candidat 330/450 et zéro >100. Les 15 valeurs pathologiques seules sont retirées parmi les résultats disponibles. Sur les 450 nuages dont les points sont quadruplés, LB et TwoNN restent non estimables, avant comme après. Ne pas déduire de ces chiffres que le candidat valide tous les estimateurs : des amas réguliers hors hypothèse de densité locale donnent LB≈25,97 en dimension ambiante 10 avec ou sans garde.

TwoNN : l'alternative de majorité proposée ici retire 89 des 290 valeurs quantifiées natives, mais le natif n'a aucune excursion >100 sur ce banc. On rejette son adoption sans critères supplémentaires. La méthode doit rapporter les témoins de couverture et ex aequo; elle n'a pas de plancher artificiel identique à LB. Les données discrètes ou quasi régulières ne sont pas nécessairement un objet adéquat pour cet estimateur.

Le correctif candidat indépendant a été rechargé par son vrai point d'entrée levina_bickel_cloud_detail et comparé à la garde expérimentale sur 630 cas (tous d×n, trois graines réservées, six variantes et cinq géométries supplémentaires). **630/630 valeurs exactement identiques**. Statuts 495 AVAILABLE_POINT, 132 NON_ESTIMABLE_FEW_ELIGIBLE, 1 NON_ESTIMABLE_FEW_POSITIVE, 2 NON_ESTIMABLE_MAJORITY_DEGENERATE, zéro divergence. SHA-256 du candidat testé : 2d1905a307f545946b3f081a0c06bd8adde44c6a6b6245594a03d083953e260b.

## 2. Falsification de l'interprétation universelle du seuil 4

1 280 plongements (5 familles × 8 graines réservées × 8 m × 4 tau) indépendants du banc précédent. Les séries observées restent les mêmes pour une famille/graine.

- Blanc, AR(0,9), marche aléatoire et Hénon : pour chacune des huit trajectoires de chaque famille, le signe de d−4 change quand on modifie seulement m et tau, sur LB comme sur TwoNN. L’information de signe ne peut donc pas être interprétée comme un régime physique indépendant de l’instrument sur ce banc.
- Hénon, LB de 1,272 à 10,128; TwoNN 0,979 à 10,521. Blanc LB 2,021–11,318 et AR 2,010–8,316.
- Sinusoïde de période 31 exactement répétée, avec 512 observations, 0/256 estimations définies : le contrat n'accepte pas les répétitions exactes/numériquement indistinguables aux distances positives. Ce refus n'implique pas que le sinus n'ait pas de dimension géométrique.
- Les gardes LB et TwoNN ne suppriment aucune de ces inversions du signe, confirmant qu'une sécurité numérique ne résout pas l'identifiabilité.

## 3. Les 29 champs ne mesurent pas une grandeur commune

La table field_semantics.csv identifie ce que mesure chaque champ, ses hypothèses et son statut. La C4 n'est pas une quatrième dimension, mais un ensemble de témoins de qualité, ordre temporel, mémoire, spectre et dynamique. La catégorie SpectralRegime n'est pas numérique. SpectralDimensionBruteInfo est exactement (5−SpectralBeta)/2. SpectralDimension est identique à cette transformation si le test de modèle de puissance passe. Hurst = 2−DFA_Dim quand DFA alpha disponible; fallback R/S seulement quand DFA indisponible. MFDFA DeltaAlpha et Fmax sont deux statistiques d'un même ajustement, non deux preuves indépendantes. La valeur propre C3 primaire et la valeur Levina–Bickel sont exactement la même source. 

Une covariance ou un graphe de contradictions entre ces champs ne suffit pas à identifier une interaction physique. Un désaccord entre dimensions rugosité, rang PCA et dimension d'espace de phase exige des modèles nuls propres, une qualification d'échelle, et une comparaison entre grandeurs commensurables ou préalablement calibrées. Les travaux de Levina–Bickel et Facco et al. (REFERENCES.md) documentent l'hypothèse de densité locale de leurs estimateurs. Les implémentations TLog sont variantes empiriques, pas démonstrations des classes.

## 4. Invariance d'unités : autres défauts, isolés du correctif LB

Le témoin post-hoc unit_witness.py, même bruit blanc 256 points, montre que le simple changement gain 1→1e−13 donne statut OK alors qu'il change Sevcik 1,632915→1 et BoxCounting 1,014159→1. Hurst R/S cesse d'être disponible, MFDFA DeltaAlpha et Fmax deviennent indisponibles dès 1e−9. À l'opposé simple gain 1e150 altère largeur MFDFA de .05392585 à .01170596. La normalisation préalable de la forme ou le traitement explicite de seuils en unités justifiées doit faire l'objet d'un futur banc; ces changements ne sont pas confondus avec une dynamique nouvelle. 

Autre anomalie : l'entrée de 256 valeurs alternant −1e308,+1e308, toutes finies, a une étendue non représentable en float64. V2.5.4 la déclare OK (span null) puis la batterie échoue dans la normalisation spectrale. Le candidat V2.5.5 final refuse explicitement non_estimable_numeric_range (préparation, batterie 29 None, voie1 et voie2 exactement le même statut, aucune exception). Ce second garde a été reproduit sans lancer d'hypothèse statistique sur ce cas pathologique (extreme_candidate.py).

## 5. TwoNN : témoin post-hoc de validité du modèle

Une grille 1D de 128 points, légèrement perturbée par le même bruit standard multiplié par différentes amplitudes, exhibe l'instabilité des rapports r2/r1 proches de 1. Sur la grille exacte, TwoNN s'abstient. À jitter 1e−7, l'estimation devient 4 671 560,126 (LB 1,380496). À jitter 1e−5, elle est 46 715,58; à 1e−3, 467,13. Le garde de majorité des voisinages n'altère aucune de ces valeurs. Il s'agit d'une violation du modèle local continu aléatoire : une grille quasi régulière ne vérifie pas le comportement Pareto attendu du rapport. Une borne a priori de dimension ou un filtre post-hoc choisi pour supprimer ces valeurs ne serait pas une validation scientifique. La suite doit tester la qualité de la distribution des rapports sous nul continu approprié, la résolution et la sensibilité de la méthode au voisinage, avec une abstention calibrée sur des cas indépendants.

### Traçabilité de la quantification temporelle

Dans le protocole, «16 niveaux» désigne une quantification moyenne en niveaux de forme standardisée. L'implémentation exacte est arrondi au pas 0,25 de z (champ q16), ce qui ne garantit pas exactement 16 niveaux pour toute série. Les valeurs réellement utilisées sont régies par audit.py; aucune correction des résultats ni changement après lecture. La qualification binaire, distincte, est le seuil médian.

## 6. Batterie temporelle complète et contrôle des 29 champs

1440 profils calculés dont 960 réservés. 0 exceptions remontées jusqu'à l'appel batterie (les champs absents restent distincts, les exceptions internes capturées par la batterie native ne sont pas instrumentées individuellement). Disponibilité par champ dans la table ci-dessous, sur 96 séries réservées de base pour chaque longueur. Disponibilité signifie présence d’une valeur ou catégorie, pas validité physique ou qualification de la porte C4. Le rejeu de l'adaptateur float64 sur 208 profils natifs montre 0 divergences. Les conditions expérimentales ne sont pas des unités indépendantes; les profils transformés sont appariés.

| Classe | Champ | n=128 | n=256 | n=512 | Gain 1e−9 : variation / disponibilité différente | Quantif. binaire : variation / disponibilité différente |
|---|---|---:|---:|---:|---:|---:|
| C1 | Higuchi | 96/96 | 96/96 | 96/96 | 0/48 | 44/48 |
| C1 | Katz | 96/96 | 96/96 | 96/96 | 0/48 | 48/48 |
| C1 | Petrosian | 96/96 | 96/96 | 96/96 | 0/48 | 46/48 |
| C1 | Sevcik | 96/96 | 96/96 | 96/96 | 0/48 | 48/48 |
| C1 | BoxCounting | 96/96 | 96/96 | 96/96 | 0/48 | 44/48 |
| C1 | DFA_Dim | 96/96 | 96/96 | 96/96 | 0/48 | 48/48 |
| C1 | PermutationEntropy | 96/96 | 96/96 | 96/96 | 0/48 | 44/48 |
| C2 | CorrelationD2 | 35/96 | 41/96 | 42/96 | 1/48 | 37/48 |
| C2 | InformationD1 | 96/96 | 96/96 | 96/96 | 0/48 | 44/48 |
| C2 | TwoNN | 80/96 | 80/96 | 80/96 | 0/48 | 40/48 |
| C2 | VisibilityGraph | 96/96 | 96/96 | 96/96 | 1/48 | 48/48 |
| C2 | FisherInfo | 96/96 | 96/96 | 96/96 | 0/48 | 48/48 |
| C3 | LevinaBickel | 80/96 | 80/96 | 80/96 | 0/48 | 40/48 |
| C3 | PCAIntrinsic95 | 96/96 | 96/96 | 96/96 | 0/48 | 26/48 |
| C3 | LocalPCA | 88/96 | 88/96 | 88/96 | 0/48 | 29/48 |
| C3 | GraphDimension | 88/96 | 80/96 | 80/96 | 0/48 | 40/48 |
| C3 | MFA_Dim | 88/96 | 88/96 | 88/96 | 0/48 | 24/48 |
| C3 | LZ76_Witness | 96/96 | 96/96 | 96/96 | 0/48 | 0/48 |
| C4 | SpectralBeta | 96/96 | 96/96 | 96/96 | 0/48 | 48/48 |
| C4 | SpectralR2 | 96/96 | 96/96 | 96/96 | 0/48 | 48/48 |
| C4 | SpectralDimension | 29/96 | 23/96 | 26/96 | 0/48 | 12/48 |
| C4 | SpectralDimensionBruteInfo | 96/96 | 96/96 | 96/96 | 0/48 | 48/48 |
| C4 | SpectralRegime | 96/96 | 96/96 | 96/96 | 0/48 | 24/48 |
| C4 | Hurst | 96/96 | 96/96 | 96/96 | 0/48 | 48/48 |
| C4 | HurstRS_Raw | 96/96 | 96/96 | 96/96 | 0/48 | 48/48 |
| C4 | SampleEn | 96/96 | 96/96 | 96/96 | 0/48 | 44/48 |
| C4 | MaxLyapunov | 80/96 | 80/96 | 80/96 | 0/48 | 44/48 |
| C4 | MultifractalDeltaAlpha | 96/96 | 96/96 | 96/96 | 48/48 | 48/48 |
| C4 | SingularityFmax | 96/96 | 96/96 | 96/96 | 48/48 | 48/48 |

Une valeur varie si l'écart relatif à max(1,|base|) dépasse 1e−8, si la disponibilité change, ou si le code catégoriel change. Comparaisons de gain/signature descriptives, pas validation de taux d'erreur. Les témoins binaires ne doivent pas être invariants : l'information de forme change par quantification.

**Redondances algébriques observées sur réserve temporelle :** dimension spectrale brute, 768 paires valides, résidu maximal 0.0; qualifiée, 189 paires, résidu maximal 0.0; Hurst+DFA_Dim−2, 768 paires, résidu maximal 0.0.

LB : 639 valeurs natives, 637 valeurs gardées; 2 >100 natives et 0 >100 gardées dans la réserve temporelle.
Les deux valeurs artificielles restantes provenaient de Hénon binaire graine 44103 et logistique binaire graine 44102 : exactement 999911107320,7699 dans les deux cas; la garde les rend non estimables. Les 48 trous NaN, 48 trous Inf, 48 constantes et 48 cas non résolus sont intégralement refusés (29 champs absents dans chaque cas), sans compaction.
- gain_small : 98/1392 cellules changent (valeur, catégorie ou disponibilité).
- gain_large : 2/1392 cellules changent (valeur, catégorie ou disponibilité).
- offset : 8/1392 cellules changent (valeur, catégorie ou disponibilité).
- sign : 52/1392 cellules changent (valeur, catégorie ou disponibilité).
- reverse : 566/1392 cellules changent (valeur, catégorie ou disponibilité).
- q16 : 1029/1392 cellules changent (valeur, catégorie ou disponibilité).
- permutation : 1228/1392 cellules changent (valeur, catégorie ou disponibilité).
- decimate : 1163/1392 cellules changent (valeur, catégorie ou disponibilité).
- double_samples : 1207/1392 cellules changent (valeur, catégorie ou disponibilité).
- gap : 1287/1392 cellules changent (valeur, catégorie ou disponibilité).
- inf : 1287/1392 cellules changent (valeur, catégorie ou disponibilité).
- unresolved : 1287/1392 cellules changent (valeur, catégorie ou disponibilité).
- constant : 1287/1392 cellules changent (valeur, catégorie ou disponibilité).

Les comptes détaillés ne sont ni des tests multiples significatifs ni la preuve d'un effet physique. Pour les transformations qui changent réellement l'observation, aucune invariance n'est exigée; pour les changements d'unité gain/offset/signe, la sémantique propre au champ décide si l'invariance est attendue.

## 7. Verdict technique
La correction du plancher Levina–Bickel et le refus explicite des étendues non représentables sont des améliorations de sécurité précises. Aucune preuve de nouvelle classe fondamentale ou de seuil universel n'en découle. Les variations de choix instrumental et les anomalies restantes requièrent des contrats d'applicabilité propres à chaque famille, une calibration indépendante, et l'évaluation empirique de la décision sous changement d'instrument. Ne pas utiliser les contrôles de robustesse comme preuve de la théorie.

