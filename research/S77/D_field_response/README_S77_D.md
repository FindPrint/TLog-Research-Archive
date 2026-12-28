# S77-D — Réponse à une perturbation d'un champ gaussien : géométrie d'équilibre contre dynamique

## Objet et portée

Banc analytique et numérique indépendant. Il n'est ni une mesure
expérimentale réelle ni une simulation du modèle d'Ising complet.
On utilise deux modes de Fourier non nuls d'un champ gaussien
périodique quadratique, exactement découplés. La dimension spatiale
du réseau est D∈{2,4,6}, les longueurs L∈{4,8,16}, la masse c∈{.05,.5},
quatre groupes par strate (72 groupes indépendants). La partie
conservée de la dynamique n'intègre pas le mode zéro. Deux coordonnées
actives ne sont pas une mesure de la dimension spatiale D ni du nombre
de degrés de liberté du champ complet. Le modèle est stable gaussien
(non borné en support, stationnaire en distribution), sans chaos
déterministe. Il n'a pas une interaction quartique critique, donc
ne prétend pas tester directement une dimension critique supérieure
du modèle phi^4.

## Vérités exactes

Noter q1=4 sin²(pi/L), q2=D q1, les valeurs propres du laplacien positif
sur k1=(1,0,...), k2=(1,...,1), et K_j=c+q_j. À température unitaire
on a une variance stationnaire χ_j=1/K_j, la même dans les deux modèles
et une covariance diagonale. On compare M_j=1 (dynamique non conservée)
et M_j=q_j (dynamique conservée, sur les seuls modes non nuls).

Les équations sont dX_j=-λ_j X_j dt + sqrt(2 M_j) dW_j avec λ_j=M_j K_j>0.
Le taux physique de retour λ_j et le temps de relaxation 1/λ_j varient
alors que la susceptibilité statique χ_j reste identique. L'observation
de 256 points IID à l'équilibre au même ensemble de deux modes est
exactement identique (couplée) dans chaque paire de mécanismes. Un
classifieur utilisant uniquement ces données IID ne peut distinguer
les deux modèles équilibrés conditionnellement aux paramètres connus.
Cette identité n'est pas une propriété universelle des trajectoires
chronologiques, qui comportent une information dynamique supplémentaire.

Un déplacement initial δ=4/sqrt(K1) dans le premier mode, en unités
physiques de ce mode, produit le contraste déterministe δ exp(-λ1 t).
À L=4, q1=2, λ1 conservé est deux fois plus grand; à L=8 ou16, q1<1,
λ1 conservé est plus petit. L'ordre des réponses s'inverse donc avec
L, sans variation de la définition géométrique du champ ou de sa loi
d'équilibre à paramètres égaux. Taille, taux, susceptibilité et
confinement ne sont pas une seule dimension.

## Instrument, comparaison et qualification

Le capteur scalaire lit X1 + .5 X2 + ε, ε gaussien indépendant, écart
type .05/sqrt(K1). Les mécanismes, les acquisitions passives et les
acquisitions perturbées sont appariés par innovations aléatoires communes
dans la simulation, sans prétendre que des bruits physiques seraient
exactement annulés par répétition. Chaque prédicteur voit seulement une
série de 128 lectures, soit passive, soit perturbée, au même budget
de lecture et mêmes slots. L'impulsion constitue une intervention
supplémentaire dont le coût matériel n'est pas comptabilisé.
Chaque strate connaît c,D,L et les deux modèles possibles; le
classifieur de vraisemblance gaussienne est donc privilégié par un
contrat analytique, sans apprentissage. On utilise la covariance scalaire
exacte C(t,s)=χ1 exp(-λ1 |t-s|)+.25 χ2 exp(-λ2 |t-s|)+σ² δ_ts;
sous pulse, sa moyenne devient δ exp(-λ1 t). Le Brier est calculé
sur probabilité de modèle conservé à prior équilibré. Comparateur
simple : autocorrélation décentrée à un pas, décision dure au modèle
dont la corrélation théorique est la plus proche. Son Brier dur
est une erreur et ne mesure pas qualité probabiliste.

Les 11 vues géométriques utilisent la trajectoire passive dense avec
fenêtres n, durée de grille w=n dt (intervalle des timestamps
(n-1)dt), paramètres de plongement m et τ et unités, modifiés ×2/÷2
séparément dans le contrat lorsque possible. Les observations
se recouvrent; elles ne constituent jamais de nouveaux groupes.
Les appels historiques TwoNN et Levina–Bickel sur les vecteurs de
Takens dépendants ne sont pas des estimations d'exposants physiques;
aucune exclusion temporelle supplémentaire n'est introduite sous le
nom d'une méthode du monolithe. Comparer leur ordre entre mécanismes
plus rapides est une hypothèse de stress (non une spécification
des estimateurs). Les 36 batteries complètes de 29 champs
(rep=0 des 18 strates, deux mécanismes) gardent leurs métadonnées
et refus, sans moyenne inter-ancres.

Le contrat C7/C8 de ce banc est une qualification de mécanisme et
de support connue d'avance, non une preuve d'un nul indépendant
sur chaque champ. Le test de vraisemblance est comparatif entre
deux modèles spécifiés, pas un test universel de bruit ou causalité.
Aucune donnée empirique humaine ni source tierce. Six portes
figées avant réserve, aucune sélection de seuil après les résultats :
G1 identité statique est structurelle; G2 gain de Brier ≥.02 et borne
inférieure bootstrap appariée >0; G3–G4 accord de classement ≥.8;
G5–G6 stabilité du signe r4 sous toutes les variations de mesure ≥.95.
Les quatre dernières portes sont descriptives, avec refus
comptés défavorablement et paires non considérées indépendantes.

## Rejeu

Python/NumPy/SciPy et monolithe V3.2.5 épinglé séparément :

    curl -fL https://raw.githubusercontent.com/FindPrint/TLog-Research-Archive/cee14ec7401efb2139bb3e23cb3829dfe0e87161/TLog_V3_2_5_Universel_Candidate.py -o monolith.py
    sha256sum -c SOURCE.sha256
    sha256sum -c FROZEN.sha256
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_s77d.py --output replay --workers 2
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit_s77d.py replay
    cmp held/groups.json replay/groups.json
    cmp held/summary.json replay/summary.json

Les graines 998,999 sont des pilotes de structure distincts,
exclus de la réserve 0–71. Le code et le protocole pré-HELD sont
dans FROZEN.sha256 et leur sauvegarde de gel a été relue avant GO.

## Résultats réservés

La puissance des méthodes physiques est locale à ce modèle synthétique
connu. Une covariance théorique et les moyennes de pulse exactes
sont des connaissances privilégiées; elles ne sont pas calculées
aux seuls moyens des estimateurs.

| Acquisition / modèle | Brier |
|---|---:|
| Passive, vraisemblance gaussienne oracle | 0,02950774 |
| Perturbée, vraisemblance gaussienne oracle | 0,01978576 |
| Passive, décision dure lag1 | 0,24305556 |

Gain pulse contre passive: 0,00972198 (IC bootstrap apparié sur 72
groupes [0,00131967; 0,01982068]). Direction positive, mais **en
dessous de la marge préétablie de 0,02** : G2 échoue. Les 128 lectures
comparent les deux acquisitions affichées, pas le coût d'une impulsion
physique réelle. Le Brier de la décision dure lag est une métrique
différente d'un Brier calibré : aucune supériorité d'un détecteur
universel n'est déduite de cette comparaison privilégiée.

**Une seule porte sur six passe, G1, identité statique structurelle.**
Toutes les cinq portes empiriques échouent.

| Contrôle descriptif | TwoNN | Levina–Bickel |
|---|---:|---:|
| Rang dimension supérieure = mode1 plus rapide | 42/72 | 51/72 |
| Signes r4 stables sous 8 variations n,w,m,tau par vue | 24/144 | 33/144 |
| Changement du signe m8→m4, sans changer le système | 84/144 | 99/144 |
| Changement du signe n128→64, même durée de slots | 26/144 | 9/144 |
| Changement du signe w32→16, n128 identique | 41/144 | 19/144 |
| Différence maximale unité ×2/÷2 (288 comparaisons) | 0 | 0 |

Les 72 paires de chaque estimateur sont calculables dans la vue de
base. Aucune paire de refus ne sert de vote favorable. Tous les
144 mécanismes sont disponibles dans les huit contrôles ci-dessus.
Les deux variantes d'un même groupe ne constituent pas des observations
indépendantes. Les 1 728 ordres de score d−r étalonnés à n égal
par 4 facteurs positifs (1, log n, racine n, n) pour r=2,4,8,
et les deux estimateurs, sont identiques par construction : le log
ne résout pas l'ambiguïté du classement. Nulle conclusion sur
D=4 n'est tirée d'une comparaison d'un support scalaire de délai.

Le changement L produit une inversion réelle du rapport de vitesses :
à masse .05, λ1 conservé = 2 × λ1 non conservé à L=4 ; λ1 conservé
= 0,585786 × à L=8 ; λ1 conservé = 0,152241 × à L=16. À L=16,
χ1=4,944597 reste identique; le retour dure 4,944597 unités (non
conservé) contre 32,478764 (conservé). Il ne s'agit pas d'un changement
de dimension de l'espace des deux modes actifs ni de l'équilibre.
Le rapport de réponse impulsionnelle analytique et celui généré sous
innovations communes sont égaux à une erreur flottante maximale
2,13163e−14 sur 144 vues d'acquisition, 512 instants chacune.

Les 36 batteries natives planifiées ajoutent un témoin descriptif
S77-D : MaxLyapunov brut positif sur 34/36 séries
(16/18 non conservées et 18/18 conservées), alors que l'évolution
tangente exacte sous bruit partagé est contractante à tous les
horizons, pour les deux modes. Le processus est stochastique, pas
un attracteur déterministe chaotique. Les 36 valeurs restent
qualifiées comme locales descriptives; leur médiane est
0,023902 et 0,034367 par pas d'observation respectivement. La
signe de ce proxy reconstruit ne certifie donc ni l'exposant physique
ni le mécanisme. CorrelationD2 non estimable 36/36; SpectralDimension
disponible seulement 15/36. Aucun seuil n'est ajusté pour ces
sous-résultats descriptifs.

## Audit, conclusion et limites

L'auditeur indépendant n'importe ni le code de génération ni le
monolithe. Il recalcule les trajectoires, les tailles, les taux
de référence, les covariances, probabilités (résolution linéaire
directe indépendante de Cholesky), les gains et les six portes.
30 553 assertions réussies; différence maximale des probabilités
5,40679e−14 et des entrées/valeurs calculées 5,68434e−14.
Il vérifie l'entrée exacte des 36 batteries et les 29 champs
présents; il ne réimplémente pas chaque estimateur.
Ce contrôle est un audit de cohérence du banc, pas une nouvelle
réserve.

**S77-D ne recommande ni modification du monolithe ni adoption
d'une référence 4 universelle.** Le contrôle de dimension
directement connue, d'équilibre et de réponse dynamique montre
qu'on peut identifier le taux d'un mode par une excitation et sa
vraisemblance calibrée sans mesurer une "tension" dimensionnelle
unique. C1 (support stationnaire non borné), C4 (taux/temps de
retour et susceptibilité), C6 (contraction tangente vs faux
signe d'expansion) sont séparables. Les mesures directes
complémentaires restent la piste la plus physiquement interprétable,
mais la marge du test d'acquisition n'a pas été franchie.

Deux fichiers scientifiques (groupes et résumé) rejoués de deux
à trois workers exacts à l’octet; l’audit avant/après rejeu est
également exact. Environnement et empreintes dans les annexes.
