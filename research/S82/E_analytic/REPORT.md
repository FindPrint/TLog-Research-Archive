# S82-E — Calibrer sans fabriquer de dimension

## Résultat

Les neuf témoins définis dans `PROTOCOL.md` passent, dont des identités rationnelles exactes. Ces témoins sont des résultats de calcul conditionnels, pas des données physiques. La formule originale de TagPrint reste inchangée.

Dans le modèle scalaire spécifié, pour un rapport d'échelle physique b=L/L0, une interaction déclarée, un couplage positif normalisé u et un régime où c, a et r sont communs :

\[
\frac{du}{d\ell}=c(r-D)u-au^2,\qquad \ell=\ln b,\qquad T_{obs}=-\ln[u(b)/u(1)].
\]

Alors \(y=\partial T_{obs}/\partial \ell=c(D-r)+au\), soit les coefficients \(\beta_0=-cr,\;\beta_D=c,\;\beta_u=a\). La référence est \(r=-\beta_0/\beta_D\) lorsque la pente non nulle est bien identifiée. L'inverse dynamique \(D_{dyn}=r+(y-au)/c\) est conditionnel à ce même modèle, ne remplace pas D spatial, ni d effectif estimé. Un fit intégré vaut mieux qu'une différentiation brute bruitée; les témoins locaux ne sont pas un algorithme de différentiation conseillé.

| Témoin | Résultat exact ou calculé | Conséquence |
|---|---:|---|
| Trois colonnes indépendantes | r=7/2, rang 3 | Identification dans le modèle |
| Une dimension fixée | rang 2 | Plus de points d'échelle ne suffit pas |
| u proportionnel à D | rang 2 | Variation de D seule insuffisante |
| Intercept libre | r=2,3,4,5,8, mêmes prédictions | Référence non identifiable |
| Deux géométries aux offsets inconnus | alias de translation exact | Accord des instruments insuffisant |
| Second couplage caché | r vrai=3,5, apparent=86/21≈4,0952 | Un très bon fit peut retrouver une mauvaise référence |
| Changement d'unité u et d'axe log | relation exacte | r invariant si paramètres transformés |
| À D=r | T canonique=0, T_obs≈0,3146 | La dynamique marginale subsiste |
| Quasi-colinéarité construite | r=4,2 après perturbation ε=10⁻⁸ | Le rang exact n'assure pas la robustesse |

Le dernier témoin dégrade ensemble le plan expérimental et la perturbation; ce n'est pas une affirmation de sensibilité de tout système à un bruit de cette amplitude. Il montre l'absence de borne universelle sans une condition de séparation des observables.

## Contrat pour un instrument scientifique agnostique

1. Identifier les unités, l'interaction, l'axe et Le support déclaré (C8). Si seul le signal brut existe, ne pas baptiser un estimateur « couplage physique ».
2. Vérifier la capacité à estimer indépendamment chaque d_j : le registre de 29 champs contient des estimands différents; C1–C6 et H4/H8 restent des hypothèses, non des moyennes de dimensions.
3. Vérifier l'identifiabilité structurelle du modèle, le conditionnement numérique d'un plan normalisé, la séparation réelle des étalons de D. Prévoir des intervalles par groupes tenant compte de l'incertitude du régresseur et du flot.
4. Prévoir les nuls (C7) contre modèles plus simples, offsets de familles, couplages multiples, fonctions de taille concurrentes et changements d'unités. Comparer sur données indépendantes et réserves de dimensions/échelles, pas seulement sur résidus d'ajustement.
5. En cas de défaut, afficher le résultat qui est estimable (par exemple uniquement D−r), et NON_IDENTIFIABLE pour D ou r. Ne pas remplacer par 4 ou déplacer la référence sans preuve.

La procédure peut être implémentée de manière générale, mais le modèle de flot et la correspondance entre D dynamique et d mesuré ne sont pas universels. Les figures à produire doivent conserver l'axe physique b distinct du nombre n des observations, de la fenêtre w et de la cadence, avec incertitudes et valeurs non disponibles.

## Rejeu

`python exact_witnesses.py` renvoie le JSON. L'environnement est Python standard, sans dépendance ni donnée externe. `sha256sum -c PRE_RUN.sha256` contrôle le gel; le manifeste extérieur contrôle l'ensemble. La tension originale, V3.2.5 et V3.2.7 sont intacts.
