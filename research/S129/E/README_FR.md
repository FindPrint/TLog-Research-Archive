# S129-E — Pont mathématique entre réponse, fluctuations et géométrie

**Théorème conditionnel (dimension finie).** Soit un système OU linéaire stable
$dx=-Ax\,dt+B\,dW$, avec $A=K+\lambda I$ symétrique définie positive,
$K\succeq0$, et $Q=BB^\top$. La réponse impulsionnelle est
$H(t)=e^{-At}$. Posons $p(t)=\operatorname{tr}H(t)/N$. Alors
$$
R_0=\int_0^\infty p(t)dt=\operatorname{tr} A^{-1}/N,\qquad
R_1=\int_0^\infty t p(t)dt=\operatorname{tr} A^{-2}/N.
$$
En particulier $R_1=-\partial_\lambda R_0$, à $K$ fixé. La preuve
utilise la diagonalisation orthogonale et les intégrales exponentielles
$1/a$ et $1/a^2$ pour chaque valeur propre positive $a$.

Si $Q=2qI$ (bruit isotrope d'intensité connue et constante), l'équation
stationnaire de Lyapunov $AC+CA=Q$ a la solution unique $C=qA^{-1}$.
La variance moyenne $V=\operatorname{tr}C/N$ satisfait donc
$$
V/q=R_0,\qquad -\partial_\lambda V/q=R_1.
$$
La seconde égalité dépend de la constance de $q$ et de $K$. La
réponse au changement de contrôle et la fluctuation spontanée se rejoignent
**dans ce modèle spécifié**. La dérivation ne nécessite ni une dimension 4
ni $T_{\log}$.

## Falsification de l'extension naïve
- Même budget de bruit total, mais autre répartition spectrale : les
  45 spectres distincts, chacun vérifié à trois intensités (135 cas),
  donnent ici une variance entre 30,44% et 96,30% du cas isotrope,
  et une dérivée entre 22,43% et 92,68%. Diviser par une intensité globale
  ne permet pas de retrouver $R_1$.
- Deux systèmes $A$ et $2A$, avec respectivement $Q=2A$ et
  $Q'=4A$, ont exactement la même covariance stationnaire $C=I$;
  leurs moments de réponse sont néanmoins dans les rapports 1/2 et 1/4.
  Sur 60 configurations distinctes (180 lignes, facteur q répété),
  une photographie stationnaire gaussienne est donc exactement équivalente
  sous les deux mécanismes, tandis qu'une intervention impulsionnelle
  bien contrôlée peut les départager. Les séries temporelles complètes
  ne sont pas nécessairement équivalentes.
- Pour un bruit fixe non isotrope, la trace de l'équation de Lyapunov
  implique $V=\operatorname{tr}(A^{-1}Q)/(2N)$ et, si $Q$ est
  indépendant de $\lambda$,
  $-\partial_\lambda V=\operatorname{tr}(A^{-2}Q)/(2N)$;
  si le bruit varie avec le contrôle, s'ajoute le terme dérivé de Q.
  Il s'agit d'une identité de trace, et non d'une relation matricielle
  $C=A^{-1}Q/2$ pour un Q non commutant.

## Résultats
3150 assertions exactes rationnelles sur 135 configurations spectrales,
180 configurations de graphes (60 distinctes) et contre-exemples associés.
1305 assertions numériques indépendantes : quadratures sur 60 matrices,
équation de Lyapunov en virgule flottante et vérification des ratios.
Rejeux des deux fichiers JSON identiques. Comptages d'assertions, pas
d'essais physiques indépendants.

## Conséquence sur TLog / C1–C10
Une dimension effective ou spectrale, un temps de retour, une variance
spontanée et la taille d'observation ne sont pas interchangeables.
Cette identité établit un pont C4–C3 exclusivement sous un contrat de
réponse et bruit connus. C7 doit qualifier le nul, C8 distingue les
observations équivalentes, C9 calibre le bruit, et C10 définit la mesure
complémentaire. Le domaine d'applicabilité de la formule originale
reste à valider indépendamment. Pas de renumérotation ou de modification
du monolithe.

Reproduction : `sha256sum -c GEL.sha256`, `python response_bridge.py results_replay.json`,
`python verify_independent.py results_replay.json audit_replay.json`.
Aucune donnée externe ou individuelle. Python standard et NumPy/SciPy
pour le contre-audit.
