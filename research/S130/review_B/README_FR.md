# S130-B — frontière de signe finie du deuxième retard

La seconde autocorrélation d'un AR2 oscillant stable de rayon $r$
et angle $\omega$ à variance unitaire, sous hypothèses de bruit blanc,
s'écrit

$$\rho_2(r)=\frac{4r^2\cos^2\omega}{1+r^2}-r^2.$$

Pour $0<r_-<r_+<1$, posons $t_\pm=r_\pm^2$. Par soustraction
algébrique,

$$
\rho_2(r_+)-\rho_2(r_-)=(t_+-t_-)
\left[\frac{4\cos^2\omega}{(1+t_+)(1+t_-)}-1\right].
$$

Dans le support du banc ($0<\omega<\pi/2$), l'inversion de
signe se produit exactement à
$\omega_* = \arccos\left(\sqrt{(1+t_+)(1+t_-)}/2\right)$.
Pour $\omega<\omega_*$ le lag-2 augmente; au-delà il diminue.
Le temps de récupération de l'enveloppe augmente pourtant dans
les deux cas. Le lag-1 augmente parce que
$\rho_1=2r\cos\omega/(1+r^2)$ est croissante dans ce support.
Une décimation paire peut donc faire passer du premier au
deuxième retard, en modifiant le sens du changement mesuré.

Ce résultat exact est conditionnel à l'oscillateur AR2, pas une
règle universelle pour les processus et estimateurs hétérogènes.
170 contrôles indépendants sur 28 groupes : 5/10 hausses et
5/10 baisses en HELD reproduites par la frontière exacte. Rejeu
JSON identique. On n'utilise pas la moyenne ou un seuil
dimensionnel pour expliquer cette opposition.
