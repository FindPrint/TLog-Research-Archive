# S135-A — Changer de coordonnées n'est pas changer de système

**Résultat nouveau :** une métrique indépendante transportée avec les coordonnées conserve exactement les distances et le spectre géométrique physique. Un blanchiment empirique peut également être invariant, mais effacer une transformation physique réelle. V3.6.7 illustre une différence importante : les primitives natives respectent les distances corrigées sur le banc, tandis que la standardisation par colonne du moteur F3 peut casser cette équivalence.

L'ensemble des références R1…R10 et deux références conditionnelles restent séparés selon leurs estimands. La référence originale 4 et le monolithe V3.6.7 restent intactes.

## 1. Théorème de métrique et équivariance spectrale

Soit x∈R^D et une métrique quadratique définie positive G, qualifiée indépendamment des nuages à comparer. Un changement affine inversible y=A x+b doit transporter la métrique par

**G_y=A^{-T}G A^{-1}**.

La translation s'élimine des différences. Pour toute paire, (y₂−y₁)ᵀ G_y(y₂−y₁)=(x₂−x₁)ᵀG(x₂−x₁). Ainsi les distances et leurs relations de voisinage (hors ambiguïté des égalités de distance) sont inchangées. Toute dimension définie par cette géométrie métrique reste la même sous un changement de coordonnées accompagné de sa métrique, pas nécessairement sous transformation physique du système à métrique fixe. Les estimations numériques ne suivent cette équivalence que si elles utilisent effectivement la métrique déclarée sans nouvelle transformation incompatible.

Pour des vecteurs centrés, la covariance C devient C_y=A C Aᵀ. Alors C_y G_y=A C G A^{-1}, similarité exacte; mêmes valeurs propres, multiplicité et rang. Le produit C G peut sembler non symétrique en coordonnées brutes, mais il est similaire à G^{1/2}C G^{1/2}, symétrique semi-définie positive. Ne pas comparer le spectre brut des deux covariances si les unités diffèrent. Si L Lᵀ=G est un facteur de Cholesky, les lignes xᵀL représentent les coordonnées métriques. Différents facteurs après changement de coordonnées ne diffèrent que par une rotation de cette représentation, sous arithmétique exacte.

Un changement d'échelle uniforme n'est pas une modification de dimension, mais un étirement anisotrope à métrique physique inchangée peut modifier les distances. À échantillonnage fini les estimateurs intrinsèques peuvent réagir sans que la dimension de soutien affine change. Ces variations ne sont pas nécessairement des changements de mécanisme ou d, et doivent être qualifiées. Un A non inversible nécessite un autre contrat de projection, aucune équivariance générale.

## 2. Blanchiment empirique : preuve et piège

Soit Z la matrice centrée dont les lignes sont les observations, de rang r, avec SVD compacte Z=U_rΣ_r V_rᵀ. C=ZᵀZ/n. Alors

Z C^+ Zᵀ=n U_r U_rᵀ ,

où C^+ est la pseudoinverse de Moore-Penrose. Sur les différences du nuage observé, la distance de Mahalanobis d²_{ij}=n (e_i−e_j)ᵀU_rU_rᵀ(e_i−e_j). Sous Z→Z Aᵀ, A inversible, l'espace colonne de Z reste le même. Le projecteur reste donc identique et la géométrie blanchie également, même en rang déficient **sur les points observés**. En revanche la pseudoinverse elle-même n'est pas en général transformée par congruence simple en rang déficient; hors du sous-espace observé l'extrapolation de cette distance est injustifiée. Le blanchiment réduit ici le nuage à r coordonnées, échelle arbitraire de normalisation.

Il y a par conséquent un contre-exemple d'identification : si le système s'étire réellement X→XAᵀ avec G=I inchangé, la géométrie physique change, mais recalculer C^+ sur chaque nouveau nuage peut faire disparaître intégralement ce changement. Ne pas baptiser cette invariance preuve de stabilité physique. Une métrique empirique établie sur **une acquisition indépendante**, gelée et correctement transportée lors d'un changement de coordonnées, permet de conserver une partie de la comparaison entre systèmes. Elle ne devient pas pour autant une métrique physique universelle; celle-ci exige une qualification des unités, axes, support et capteur.

## 3. Banc V3.6.7 sur nuages synthétiques

81 groupes indépendants D=1–10, trois répétitions par couple D et rang d∈{1,ceil(D/2),D} (dédoublonné), n=128; orientation et formes anisotropes tirées indépendamment, G=I déclaré. 243 transformations (rotation, dilatation diagonale, mélange rotation–étirement–rotation, cond≤100), translations modérées. Une calibration indépendante de rang plein est gelée par groupe. Les estimands sont des nuages sans ordre temporel, donc quatre primitives **effectives V3.6.7** TwoNN et Levina–Bickel natifs et F3 (Theiler=0, aucun sous-échantillonnage sur n128). 4 884 appels, incluant les six stress numériques. Les 29 champs complets du moteur temporel ne sont pas prétendus estimés sur un nuage non ordonné; aucune nouvelle implémentation de métrique n'est intégrée.

Distance transportée indépendante : erreur relative max 3.79×10⁻¹³, spectre métrique max 7.58×10⁻¹³. Distance blanche empirique max 1.08×10⁻¹³, distance de calibration gelée transportée max 3.30×10⁻¹³. Dans la transformation physique avec G inchangé, écart relatif de distances jusqu'à 8.98 (et 10.37 avec métrique calibration gelée), mais alias des distances blanches à 1.06×10⁻¹³ près. Il s'agit d'une élimination de différences physiques simulées, pas d'une preuve de supériorité de la normalisation.

Basculements du profil des signes par rapport à R1…R10, comparés à la bonne vue de base, avec marge numérique ±10⁻⁸ à proximité des seuils, groupes ayant au moins un changement sur la grille (sur 81 par transformation) :

| Backend/estimateur | Vue | ROT | SCALE | MIX |
|---|---|---:|---:|---:|
| natif TwoNN | brute | 0 | 26 | 37 |
| natif LB | brute | 0 | 28 | 35 |
| natif TwoNN | corrigée G | 0 | 0 | 0 |
| natif LB | corrigée G | 0 | 0 | 0 |
| F3 TwoNN | brute | 15 | 0 | 39 |
| F3 LB | brute | 4 | 0 | 34 |
| F3 TwoNN | corrigée G | 15 | 0 | 16 |
| F3 LB | corrigée G | 4 | 0 | 10 |
| Deux natifs, deux F3 | blanchie | 0 | 0 | 0 |

Les 81 paires sont disponibles dans chaque comparaison citée, aucun remplacement de refus. Aucune moyenne inter-estimateur. Les valeurs natives transportées changent de moins de ~9×10⁻¹³ en MIX; la valeur F3 TwoNN corrigée peut changer de 1.657 (LB .715). Le code V3.6.7 F3 construit des distances après standardisation **par colonne**, ce qui change la métrique si la représentation métrique est tournée; la vue diagonalement dilatée reste invariante par cette normalisation, mais une rotation du même nuage peut ne pas l'être. Les coordonnées blanches ont variance commune sur les axes gardés, ce qui explique pourquoi une rotation de leur base conserve les distances F3 dans ce banc. Le résultat ne recommande pas de blanchir automatiquement ni de corriger le moteur par un changement de métrique silencieux. Le moteur déclare sa métrique; la qualification de comparabilité reste séparée.

Stress sur trois nuages pleins D2/4/8 : translation de 10¹² donne erreurs relatives de distance transportée de ~8.1×10⁻⁶ à1.1×10⁻⁵; A de cond10⁸ donne erreurs de .00126 à .0143 malgré une factorisation encore finie. Ces transformations sont volontairement à la limite de la précision; leur résultat numérique n'est pas un résultat physique. Une borne de résolution et une procédure de refus indépendante sont nécessaires si elle est dépassée. Une matrice SPD mathématique n'est pas nécessairement représentable avec une factorisation sûre dans ces conditions.

## 4. Rang et résolution : on ne peut pas certifier l'absence depuis une petite singularité

Pour matrice centrée observée Y=X+E (espace métrique qualifié), si ||E||₂≤δ_op, l'inégalité spectrale de perturbation |σ_j(Y)−σ_j(X)|≤δ_op donne la borne inférieure

rang(X) ≥ # {j : σ_j(Y)>δ_op}.

Cette inégalité se démontre par la caractérisation min-max des valeurs singulières et ||Ev||≤δ_op||v||. Si chaque position a erreur métrique ≤ε, la norme de Frobenius donne ||E_noncentré||₂≤√n ε; centrer est une projection contractante. On peut ainsi convertir cette erreur indépendante en borne δ_op, conservatrice. Mais toute singularité observée sous δ_op ne fournit **aucune borne supérieure de rang exact** en l'absence d'une hypothèse supplémentaire de support (rang ≤ min(D,n−1), seule trivialement connue pour données centrées). Pour le voir, ajouter des composantes de SVD non nulles arbitrairement petites dans les directions orthogonales manquantes, en conservant le centrage. Leur norme peut être aussi petite que voulue; le rang augmente mais les observations peuvent rester identiques sous l'erreur admissible. Cette construction vaut pour tout D>r lorsque n−1≥D. La pseudoinverse du nuage observé ne peut pas décider quelles de ces directions appartiennent au système latent.

180 matrices synthétiques D2…10, n32, valeurs singulières faibles/fortes. 90 nominal : aucune borne inf fausse, rang partiellement résolu dans 67/90. La borne supérieure structurelle d utilisée en nominal est déclarée par le simulateur indépendamment; le test ne la déduit pas de Y. 90 stress avec δ_op sous-déclarée de ×100 : 71 fausses bornes inf, donc incompatibilité au cap d déclaré. Une certification numérique exacte sous faux contrat n'est pas un certificat métrologique réel.

Neuf témoins construits à part, D=2…10 : même nuage observé de rang1 compatible avec vraie matrice de rang1 et vraie matrice de rang D, en perturbant dans le complément centré avec erreur de position <.00475 pour ε=.01. Le seul rang observé ne donne donc aucun plafond latent amélioré sous cette résolution. Ceci porte sur le rang affine **linéaire**, pas sur un estimateur fractal d̂. Le rang du plongement, nombre de colonnes m et dimension physique D sont des objets séparés; ne pas les transformer automatiquement les uns dans les autres.

## 5. Références simultanées et région partiellement identifiée

Dans 120 constructions rationnelles, d est le rang de soutien linéaire latent (entier), D la dimension ambiante physique (entière sous contrat); on conserve d∈[d_l,d_u], D∈[D_l,D_u], d≤D. Les deux bornes proviennent ici de déclarations synthétiques indépendantes; les références physiques utilisent D, pas d. Pour une véritable dimension fractionnaire d définie par un modèle différent, la même logique de région peut s'appliquer avec un intervalle qualifié de d et une relation d≤D si cela est prouvé pour cet estimand; le rang seul ne fournit pas ce contrat.

a>0 et β sont des mesures indépendantes d'un contrat de dispersion et d'excitation, avec bandes rationnelles et contraintes sur a+β, a−β. Lorsqu'il est physiquement justifié de partager le même a pour le quartique statique (p4) et le premier moment du retour (q1) :

- R_ret=2a−β ; contraste physique Δ_ret=D−2a+β ;
- R_RG=2a ; contraste physique Δ_RG=D−2a ;
- R_RG−R_ret=β, relation conjointe exacte, pas deux preuves indépendantes.

Si ce lien statique/dynamique n'est pas établi, les deux questions utilisent leurs propres a et supports. On ne présume pas D−R valide en remplaçant D par un rang d ou une dimension d'estimateur. Un exemple de dimension de graphe de courbe théorique limitée à [1,2] ne fournit pas une preuve de signe physique face à R4; une catégorie, une entropie et m de Takens ne sont pas des dimensions géométriques interchangeables.

L'ensemble admis est l'union des polygones rationnels en (a,β) pour les couples entiers d,D compatibles. Les bornes des 10 références diagnostiques d−r_j, des deux contrastes physiques et des références elles-mêmes sont les extrema des fonctions affines sur chaque polygone, puis sur l'union. Les signes sont certifiés seulement si tous les points admettent une orientation identique strictement non nulle. Ne pas faire de correction par un R libre afin d'obtenir ce signe. La formule originale R4 demeure un diagnostic; les références fractionnaires restent conditionnelles, elles ne la redéfinissent pas.

Résultats : 84/120 boîtes de d,D admettent des couples impossibles d>D si l'on ignore leur lien. 594 sommets de polygone produisent au moins une référence fractionnaire, 636/1800 projections resserrées par région commune, 42 nouveaux signes certifiés parmi les 1 440 questions, sans inventer de donnée (contraintes déclarées supplémentaires). Les limites des projections sont reproduites par optimisation linéaire indépendante; refuser si les contraintes de résolution, typage ou support ne sont pas validées. Les projections seules ne décrivent pas toutes les combinaisons de valeurs simultanément possibles.

## 6. Contrôles et reproduction

11 304 assertions indépendantes, notamment résolution inverse directe des coordonnées (erreur max3.42×10⁻¹⁵), similarité des matrices, projecteurs de ligne indépendants (erreur max3.43×10⁻¹³), pseudoinverse sur support, 32 appels réels ciblés V3.6.7 supplémentaires, vérifications des valeurs singulières et perturbations, neuf alias exacts de rang, optimisation LP et références communes rationnelles. G1, G2 et G3 (dans audit.json) passent sous les contrats; G4 stress descriptif non confirmatoire. Aucun certificat de dimension physique ou universelle depuis les estimateurs seuls.

V3.6.7 SHA256 37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75. Les trois sorties sont reproduites à l'octet près sous la même pile numérique. Le script primaire et le protocole ont été gelés avant génération; premier lancement sans résultat interrompu par chemin relatif core incorrect, relancé avec le bon chemin, aucune modification de données ou source.

    python run.py --core /chemin/TLog_V3_6_7_Universel_Candidate.py --output results_rejeu.json
    python summarize.py --results results_rejeu.json --output summary_rejeu.json
    python audit.py --core /chemin/TLog_V3_6_7_Universel_Candidate.py --results results_rejeu.json --output audit_rejeu.json

Les archives contiennent exclusivement une simulation contrôlée et des résultats synthétiques. Aucun changement de monolithe ni publication. Une éventuelle intégration logicielle doit conserver les déclarations métriques et comparer nuls/estimateurs sous le même contrat; ni standardisation ni blanchiment automatique.
