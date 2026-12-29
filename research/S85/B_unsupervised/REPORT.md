# S85-B — Organisation non supervisée des estimateurs
## Conclusion scientifique
Une organisation **des réponses des instruments** peut émerger sans étiquettes. Une organisation stable et prédictive des régimes physiques ne s'en déduit pas automatiquement. Le gel antérieur à la réserve obtient **2/6 portes**; aucune modification du monolithe ne se justifie.

Le moteur universel V3.3.0 candidat, empreinte `84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3`, est gelé. 110 groupes DEV et 110 HELD, comprenant chacun 90 groupes principaux répartis en 9 familles (trois mécanismes générateurs : linéaire stochastique, non linéaire déterministe, non linéaire stochastique) et 20 témoins de géométrie/dynamique; 990 batteries F3 par partition, soit 1 980 batteries et 57 420 lectures typées des 29 champs. Les supports 64, 128 et 256 représentent trois budgets; brut, transfert monotone et décimation sont des vues du même groupe, non des sujets indépendants. Le transfert monotone HELD (asinh) est différent du DEV (tanh). Les modèles génératifs de classification HELD ne sont pas les familles DEV. Le fichier PREHELD a été vérifié à distance avant l'ouverture de la réserve : SHA-256 `1a56d7f5530fb34232da43479f93ed6e90c43065cba7c35f881f16e9a7abe3d8`.

## 1. Organisation sans étiquettes
La distance est 1−|rho de Spearman| sur les paires estimables. La catégorie SpectralRegime est séparée en singleton; les distances ne fabriquent pas une dimension moyenne. Le maximum de silhouette parmi 3..8 clusters numériques donne k=8 (0,317). Ce maximum est à la borne de la grille; ne pas y lire une preuve de huit classes. Avec le singleton catégoriel, il y a neuf groupes instrumentaux opérationnels.

| Groupe numérique | Champs associés |
|---|---|
| 0 | BoxCounting, FisherInfo, MultifractalDeltaAlpha |
| 1 | CorrelationD2, InformationD1, LevinaBickel, LocalPCA, MFA_Dim, PermutationEntropy, SampleEn, Sevcik, TwoNN |
| 2 | DFA_Dim, Hurst |
| 3 | GraphDimension |
| 4 | Higuchi, HurstRS_Raw, Katz, Petrosian, SpectralBeta, SpectralDimension, SpectralDimensionBruteInfo, SpectralR2 |
| 5 | LZ76_Witness, MaxLyapunov, PCAIntrinsic95 |
| 6 | SingularityFmax |
| 7 | VisibilityGraph |
| séparé | SpectralRegime (catégoriel) |

L'ARI (accord corrigé du hasard) des bootstraps DEV est médian 0,727. L'ARI d'une réorganisation descriptive indépendante sur HELD est 0,857, très supérieur au 95e percentile 0,064 des 99 partitions aléatoires respectant les tailles. La robustesse agrégée passe donc G1. Mais les vues deviennent très différentes :

| Vue | ARI DEV | ARI HELD |
|---|---:|---:|
| Brut | 0,472 | 0,353 |
| Capteur transformé | 0,512 | 0,486 |
| Décimation | 0,262 | 0,236 |

ARI du regroupement par seuls masques de disponibilité en DEV : −0,034. Le regroupement agrégé n'est donc pas réductible à ce simple témoin de disponibilité; cependant il ne dispose pas de la robustesse aux modalités d'observation requise. La corrélation absolue gomme les signes; une même association peut provenir d'une dépendance algébrique, d'un instrument commun, de la taille des fenêtres ou d'une dynamique. Les cartes `distance.png` visualisent DEV et HELD dans le même ordre de champs gelé; elles ne fournissent pas de donnée indépendante.

## 2. Évaluation extérieure du pouvoir de généralisation
Les étiquettes de génération n'entrent jamais dans le clustering. Pour les comparer, une logistique multinomiale fixe utilise des caractéristiques mises à l'échelle sur DEV seulement et des poids normalisant la contribution de chaque groupe; elle n'additionne pas des dimensions incomparables. En réserve 128→128, le Brier multiclasses (somme des trois erreurs quadratiques) est :

| Modèle | Brier ↓ |
|---|---:|
| 8 statistiques simples | **0,27370** |
| 29 champs + base simple, poids uniformes | 0,31328 |
| Cluster gelé + base simple | 0,31087 |
| H4 historique | 0,30579 |
| H8 projeté sur les 29 champs | 0,32069 |
| Groupes de source typée | 0,31299 |
| Chaque champ singleton | 0,31328 |
| Valeurs 29 seules | 0,41032 |
| Masques seuls | 0,66651 |

Les projections H8 omettent les observables réellement distincts nécessaires à C1 (confinement), C7 (nuls nommés) et C8 (observabilité) : ce n'est pas un test exhaustif de H8. H4 historique et H8 projeté ne sont pas des cibles d'apprentissage. Les partitions « all29 » et « each » ont des poids mathématiquement identiques sous cette normalisation, et c'est exactement reproduit. Les 40/99 placebos atteignent ou dépassent le cluster; le 5e percentile placebo est 0,29414.

Gain apparié Brier du cluster contre base simple : −0,03717; IC conservateur stratifié des groupes [−0,07119; −0,00285]. Contre 29 uniformes : +0,00241 [−0,00647; +0,01111]. Contre H4 : −0,00508 [−0,01394; +0,00387]. Contre H8 projeté : +0,00982 [−0,00752; +0,02923]. Ces intervalles décrivent les groupes évalués, pas une population générale de mécanismes.

### Les neuf orientations de transfert
| Train → réserve | Simple | Cluster | H4 | H8 projection |
|---|---:|---:|---:|---:|
| 64→64 | 0,28700 | 0,37354 | 0,38199 | 0,37560 |
| 64→128 | 0,26720 | 0,37320 | 0,38596 | 0,37398 |
| 64→256 | 0,27057 | 0,41304 | 0,44881 | 0,43474 |
| 128→64 | 0,28303 | 0,47209 | 0,45405 | 0,52356 |
| 128→128 | 0,27370 | 0,31087 | 0,30579 | 0,32069 |
| 128→256 | 0,30390 | 0,29467 | 0,30628 | 0,31696 |
| 256→64 | 0,30757 | 0,63990 | 0,64428 | 0,71419 |
| 256→128 | 0,27302 | 0,37428 | 0,36227 | 0,37649 |
| 256→256 | 0,27373 | 0,32191 | 0,30733 | 0,32202 |

Ces neuf orientations désignent le transfert entre résolutions, pas la direction causale du temps. Le seul gain local du cluster face au simple (128→256) ne prouve pas une supériorité multiscalaire; le 256→64 se dégrade particulièrement. Prédire quelle vue de l'instrument a été utilisée (Brier cluster 0,64941; valeurs seules 0,61815) est difficile dans ce banc, ce qui satisfait la porte descriptive G6 mais ne prouve pas une indépendance instrumentale.

## 3. Redondances et témoin de dynamique à support identique
Deux relations restent exactes sur 990/990 batteries de chaque partition : Hurst = 2−DFA_Dim; SpectralDimensionBruteInfo = (5−SpectralBeta)/2. Retrouver leur proximité dans un cluster n'est pas une découverte indépendante. Ces deux dépendances constituent au moins deux contraintes algébriques, sans que l'on puisse en déduire un rang statistique universel. Le témoin géométrique rend explicite qu'un même support théorique [0,1] ne suffit pas : pour les trajectoires HELD brutes n=256, la rotation irrationnelle donne Levina–Bickel entre 1,158 et 1,183, la transformation tripling entre 3,778 et 5,228; TwoNN varie 1,764–1,819 contre 1,390–5,335. MaxLyapunov : −0,00392 à +0,02330 contre +0,04118 à +0,10528. Les plages ne valident ni une référence universelle 4 ni une loi de confinement; le plongement des séries induit des supports reconstruits différents malgré une coordonnée d'état sur le même intervalle.

## 4. Portes gelées
- G1 : **PASS** (organisation agrégée reproductible selon ARI).
- G2 : **FAIL** (vues/cadence).
- G3 : **FAIL** (base simple et all29).
- G4 : **FAIL** (supériorité sur les familles concurrentes).
- G5 : **FAIL** (99 placebos).
- G6 : **PASS** (masques et comparaison instrument descriptive).

## 5. Limites et suite
L'expérience est synthétique, avec neuf familles par partition; dix groupes par famille ne font pas dix domaines. Les seuils de support et les 30 paires disponibles ne corrigent pas la dépendance des vues dans une corrélation descriptive. La rotation/tripling et doubling perturbé sont des mécanismes discrets, non un test d'un secteur physique; la cadence ne maintient pas une durée identique. Les neuf mesures d'orientation utilisent les mêmes groupes, aucune p-valeur globale ni inférence de causalité. La partition est apprise sur les 28 champs numériques sans régime, mais son utilité est évaluée par modèles supervisés sur labels DEV. La normalisation des poids est l'unique intervention de partition dans les prédicteurs; d'autres géométries de modèles peuvent donner des résultats différents. Les états « linéaire/non linéaire » ne sont pas assimilés à SAT/CRIT/DIV/CHAOS.

L'outil a donc intérêt à conserver **deux cartes** : la carte métrologique/de dépendance des estimateurs, et la carte des dynamiques qualifiées par des témoins indépendants. Aucun ordre linéaire imposé. Avant d'intégrer une partition comme mécanisme de décision, il faudra répliquer la stabilité entre instruments, familles et supports, comparer avec des baselines simples et établir l'apport indépendant de C7/C8. Aucun changement de nom ni déplacement de 4; pas de promotion scientifique.

**Lecture de la carte jaune HELD :** la dimension spectrale conditionnelle est estimable dans 63/990 batteries DEV, mais seulement 20/990 HELD. Le seuil gelé de 30 paires ne permet plus d'estimer sa distance; les cellules à 1 sont alors un code d'insuffisance de support, pas une démonstration d'indépendance physique. C'est une raison supplémentaire de préserver la qualification C8 et de ne pas interpréter les classes émergentes comme des états du système.

Il n'y a pas de cohorte CAL distincte dans B : silhouette et bootstrap sur DEV constituent la sélection/qualification interne; hyperparamètre et portes ont été spécifiés sans HELD. Le banc ne prétend pas calibrer une probabilité d'alerte universelle. Le terme « linéaire » désigne la dynamique générative conditionnelle, pas la linéarité de l'observation transformée.

Les familles ont des noms et des réalisations indépendants, mais certaines appartiennent à une famille mathématique apparentée (logistic 3,97 et Chebyshev/logistic 4, par exemple). L'épreuve de transfert n'est donc pas une extrapolation vers des univers physiques indépendants. Les placebos permutent les assignations de champs, gardant la dépendance de toutes les observations; aucun test de permutation de labels de régime n'a été préenregistré, et aucun p-value de cette nature n'est présenté.

## 6. Rejeu intégral et provenance
Une deuxième exécution en dossier neuf, mêmes versions logicielles et deux workers, a régénéré séparément DEV et HELD, les partitions, tous les scores, les portes et figures. Neuf fichiers sont identiques à l'octet (REPLAY.txt). Il s'agit d'un contrôle de reproductibilité informatique et non d'une réplication scientifique sur nouvelles réalisations. La sauvegarde distante pré-HELD a été vérifiée avant calcul; le manifeste public comprend le ZIP pré-gelé original intact.
