# S133 — Marginalité conditionnelle et observation physique

**Statut** : résultats mathématiques sous hypothèses déclarées, bancs synthétiques et exploration physique réelle conditionnelle. S133 ne valide ni une référence 4 universelle, ni une nouvelle référence universelle, ni une capacité diagnostique ou causale générale. Monolithe V3.6.6 gelé, SHA-256 `6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca` ; aucun nouveau moteur. Les 29 estimateurs et la théorie originale sont intégralement conservés. C9–C10 restent des rôles candidats de qualification.

![Synthèse des résultats mathématiques et synthétiques](visuals/S133_synthesis.png)

## Question

S132 établissait une coïncidence conditionnelle du seuil de comptage dimensionnel d'une interaction et de celui d'un moment de retour. S133 cherche si une mesure finie peut départager la marginalité logarithmique, une petite puissance et une coupure, avec conditions expérimentales indépendantes.

Pour un retour idéal P(t) ∝ t^(−h), h=(D+β)/a (isotrope, densité radiale pondérée telle que définie en S132), le moment q a exposant de bande s=q+1−h. Le rapport des moments sur [2T,4T] et [T,2T] est 2^s. Une référence spatiale de retour est R=(q+1)a−β. Pour a=2 et β=0, q=.5 donne R=3 tandis que q=1 donne R=4 ; ce ne sont pas automatiquement des seuils physiques d'un couplage non linéaire. Le signe du moment est opposé à celui de (D−R)ln b sous cette convention; un signe estimé ne doit pas être assimilé à une saturation ou au chaos.

## A — Bornes de résolution et non-identifiabilité

[Théorème et témoins](A/README_S133_A_FR.md).

Une erreur indépendante bornée sur les deux positions entraîne une erreur de déplacement au plus double. Si l'erreur de déplacement est au plus δ hors d'une masse α, alors P_obs(r−δ)−α ≤ P_vrai(r) ≤ P_obs(r+δ)+α (borne inférieure zéro si r<δ). Sans qualification de δ et α, aucune garantie. L'analogue spectral en erreur logarithmique borne les retours ainsi que les moments dyadiques; des enveloppes de rapports tiennent compte de la masse commune. Dans 288 cas de spectres à intervalles et masses fixes, la construction serrée peut certifier le signe *fini* dans 283 cas contre 268 pour une borne simple, sous support déclaré. Largeur moyenne du rapport .85288 (directe) → .70950 (monotone) → .24290 (optimale), soit −71,52% relativement à la borne directe; 73/288 cellules ont un minimum intérieur (83 minima de noyau). 5 715 assertions d'audit, erreur max indépendant min 2.42e−13, trois rejeux exacts. 3 924 vérifications nominales de sandwich sans violation, mais perturbations instrumentales hors déclaration provoquent des violations; 252/252 tests spatiaux nominaux, 8/252 violations stress sans α déclaré, zéro une fois α vrai fourni (oracle, pas procédure de calibration). Une petite puissance ou une coupure très éloignée peut rester indiscernable du logarithme à toute échelle accessible. C7–C9 : la mesure d'incertitude doit être indépendante de l'hypothèse à départager.

## B — Trajectoires colloïdales 3D réelles, hors source S132

[Rapport B](B/README_B.md) · [étude Science 2000](https://doi.org/10.1126/science.287.5453.627).

Cinq acquisitions officielles réelles, 6 384 650 points XYZ (2 DEV, 3 HELD) et 25 824 identifiants sommés, non indépendants. Les durées sont déclarées par acquisition; segments avec temps entier et identification continue, paires à extrémités non chevauchantes, préfixe40% pour calibration et huit blocs suffixe60%. 0/12 profils HELD et 0/8 DEV satisfont toutes les conditions sur quatre grands lags; 64/72 cellules HELD ont des paires mais zéro n'est une petite boîte. Seulement un DEV et un HELD possèdent les quatre longs lags utilisables. À r=.1µm dans ce dernier cas, écart absolu moyen de probabilité de retour: empirique au même lag préfixe .013742, gaussien Brownien .498912, gaussien variance à puissance calibrée .172447. Pente MSD suffixe .154639, deux ratios de moments q=.5 : 2.7322 et 2.6958, non voisins de 1. Pas de qualification asymptotique, ni mesure indépendante de transport, ni appariement externe des régimes. Le biais de suivi à long retard et la sélection de trajectoires observables restent possibles. 825 contrôles d'auteur, rejeu exact, contre-audit racine 936 assertions /144 agrégats recalculés depuis sources originales. Aucune donnée brute ou ligne individuelle tierce distribuée.

**Interprétation** : dimension spatiale 3 ≠ garantie de transport brownien. Le résultat est compatible avec l'entrave au mouvement en suspension dense et la finitude de l'instrument, mais ne départage pas les deux et ne démontre aucune autre référence.

## C — Acquisition indépendante, métrologie et Monte-Carlo

[Rapport C](C/README_FR.md).

Catalogue synthétique fini à 30 états, puissance, marginalité, coupure et dérive instrumentale. La mesure de retour seule confond exactement p−g dans le modèle sans coupure. Les mesures multiscalaires/redondantes ne défont pas cet alias; un étalon indépendant peut le faire dans ce catalogue. Le protocole prévoit 960 mondes HELD et contrôles stress indépendants, budgets incluant lectures et planification, possibilité STOP pour les politiques adaptatives.

| Stratégie | Réponses conjointes HELD | Coût moyen déclaré |
|---|---:|---:|
| Répétition fixe |80/960|540|
| Étalon fixe|408/960|540|
| MC8|721/960|524.2|
| Greedy exact local|781/960|592.6|

Les deux premières politiques ont chacune 24 lectures : l'étalon apporte un gain de 34.17 pp; MC8 contre étalon fixe +32.60 pp (IC simultané [27.71;37.50]). 2/3 portes primaires franchies, zéro faux certificat HELD nominalement. La priorité de forme n'est pas confirmée. En stress, le gain caché provoque 51 faux joints sur 120 cas MC8 et 52 pour greedy. Le comparateur simple R2 puis G, choisi *après* réserve, 765/960 joints à coût360, ne constitue pas une confirmation. Le coût et le résultat sont conditionnels au catalogue déclaré, sans causalité physique. Les erreurs de cadence et de gain cachées font échouer les garanties de couverture. Le MC8 a 830/960 arrêts non positifs, 130 autres arrêts sans nouvelle acquisition après coût; greedy 958/960 arrêts non positifs. 1 112 739 assertions d'auteur, 328 855 contre-audit indépendant plus 194 de parité, 32/32 groupes HELD couverts sous contrat déclaré; aucun gain universel. Parité secondaire V3.6.5/V3.6.6 : 128 appels (64 requêtes), 633 assertions; sorties historiques exactement identiques après retrait des seules additions de portée, 27 conflits expliqués, 28 incompatibilités C9 signalées pour C10. Aucun certificat de décision nouveau. Pas de promotion d'une politique universelle.

## D — Les 29 estimateurs et les relations entre classes

[Rapport D](D/README_S133_D_FR.md).

Le générateur utilise deux banques de relaxation avec la même borne de taux lent du support continu (le minimum discret des nœuds diffère, 48/48 groupes) mais des exposants de retour idéaux distincts. La marginalité de la limite non massive n'est pas une divergence effective à taille et gap finis. Les interventions simulées modifient soit le mécanisme T, soit le capteur S; le flux passif T xor S crée des alias. Le flux PULSE cible le mécanisme, tandis que RED répète une lecture redondante. Interventions spécifiées et MC observationnel sont distincts. Les 29 historiques restent typés et préservés par ancre; familles et signes ne sont pas moyennés. 192 mondes (48 groupes), 1 728 demandes/864 batteries F3 uniques, 50 112 emplacements de champs demandés, 214 ajustements LR/ET incluant 29 ajouts individuels et 63 combinaisons C1–C6. C7 nul apparié, C8 support, C9/C10 rôles candidats.

| HELD Brier multiclasses (somme /3) | LR | ET |
|---|---:|---:|
| RAW BASE |.25247|.22754|
| RAW+RED BASE |.28274|.23053|
| RAW+PULSE BASE |.18933|.15173|
| RAW+PULSE CSD |.17478|.14657|
| RAW+PULSE PHYS |.16531|.14061|
| RAW+PULSE BASE+29 |.22349|.15141|
| RAW+PULSE BASE+29+signes |.21759|.15224|

Le gain d'acquisition complémentaire est confirmé conjointement (gains Brier .09341 et .07880) sur ce banc; le gain des 29, des signes et des comparateurs PHYS vs CSD ne franchit pas le seuil conjoint fixé. Le transfert avec nouveaux paramètres et conditions instrumentales est plus difficile : BASE+PULSE .31000/.26076 contre BASE+RED .24551/.22084. Le CSD (variance et lag1) n'est pas le mécanisme générateur ni l'exposant spatial, mais capte parfois une caractéristique de relaxation utile. Ne pas confondre la classification de la cible synthétique avec une preuve de mécanisme réel. Les signatures d'oppositions RAW/RED sont identiques sous changement du mécanisme ou du capteur (4 567/4 635 paires opposées sous chacun des deux contrastes). PULSE donne 3 924 paires sous action sur le mécanisme et zéro sous action sur le capteur passif, conformément au ciblage injecté. C7 dépasse 106/1848 HELD et 135/1845 TRANSFER au seuil maximal DEV (champs dépendants, pas p-valeur). Dans le catalogue exact V3.6.6 utilisant les jetons exacts du simulateur plutôt que les mesures bruitées, RAW laisse deux hypothèses et PULSE idéale une; 16/48 cas de transfert produisent un faux singleton si le capteur PULSE est secrètement inversé. Les expériences do(T) et do(S) caractérisent les interventions uniquement pour le générateur déclaré. 114 545 assertions d’audit et 1 200 contrôles de moments/MC; contre-audit racine 60 581 assertions, 16 batteries F3 représentatives et toutes probabilités enregistrées, 44 174 points disponibles, 1 728 catégories, 4 210 non estimables parmi 50 112 emplacements.

## E — Fenêtres spectrales : une source d'inversions déterministe

[Rapport E](E/README_E_FR.md).

![Fenêtres spectrales différentes, même modèle](E/spectral_window.png)

5 040 cas déterministes : 252 sans coupure (tous les rapports/ signes reproduits). La coupure supérieure biaise le rapport de moments vers le haut, la coupure inférieure vers le bas. Sur grille, 702 signes opposés, 475 marginalités masquées et 27 faux zéros à tolérance diagnostique ±.02 log₂. Le même modèle h=1.5, q=.5 à T=1 donne s_obs=0 bande complète, +.94149 si hautes fréquences masquées, −.12735 si basses fréquences masquées. Contre-audit full-grid : 49 666 assertions, 5 600 intégrales distinctes indépendantes, erreur relative max1.80e−10. Ces nombres sont des comptes de cas construits, non des probabilités de défaillance de dispositifs réels.

Piste physique multimodale NIST : [Kelley et al. DOI10.3389/fphy.2022.866024](https://doi.org/10.3389/fphy.2022.866024) séparent diffusion collective, propre et fluctuations membranaires via SANS, DLS et NSE. Le ZIP officiel a renvoyé HTTP503 ; seuls publication et métadonnées consultées. Les corrélateurs ne sont pas une densité de retour intégrée sur toutes les fréquences. Aucune validation réelle de E.

## Décision

La question de la référence n'est pas résolue universellement. On dispose d'une relation précise entre transport, observable et marginalité sous hypothèses, et de conditions mathématiques testables de mesure. Ce qui est le plus solide aujourd'hui : ajouter une acquisition réellement indépendante plutôt que moyennage ou complexification automatique. Faire la différence entre le système, l'observable, et la résolution est nécessaire avant d'affecter un des régimes. Une mesure physique décisive doit qualifier indépendamment le transport, la localisation, l'intervalle de petite boîte, les coupures et les répétitions à conditions comparables, à des échelles suffisamment séparées. Cette campagne ne justifie aucune nouvelle formule dans le monolithe.

### Extension théorique proposée : références simultanées (question de l'auteur)

Plutôt que remplacer 4 par une référence ajustable unique, conserver un vecteur de tensions conditionnelles T_j = (D_j−R_j)ln(b_j) avec la convention déclarée de chaque axe et rapport d'échelles, observable, mécanisme, incertitude, support et qualification propre; possibilité de références multiples simultanées. Exemple modèle isotrope D=3, a=2, β=0, rapport de longueurs b=2 : q=.5 → R=3, T=0 ; q=1 → R=4, T=−ln2 ; q=2 → R=6, T=−3ln2. Les exposants des moments temporels sont respectivement 0,.5,1.5 (temps et longueur ne sont pas interchangeables sans loi de transport). Aucun de ces résultats n'est contradictoire, car les q interrogent des observables différentes. Une référence RG associée à un opérateur ne doit pas être assimilée à une référence de retour sans les hypothèses de correspondance S132. Cette proposition ne constitue pas une nouvelle formule implémentée ni une validation universelle. Comparer des références pré-déclarées, non les optimiser après résultat; garder les conflits et les incertitudes, sans moyenne inter-ancres.
