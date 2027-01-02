# S133-E — La bande instrumentale peut inverser le signe de marginalité

**Résultat mathématique conditionnel et quadrature de modèles, non mesure physique.** Le spectre idéal homogène est posé a priori; le modèle ne démontre ni une transition de phase ni une référence universelle.

## 1. Formulation

Supposons un noyau positif de taux spectraux x=c|k|^a, avec densité proportionnelle à x^(h−1), h>0. Pour une géométrie isotrope sans poids, h=D/a. Pour une mesure pondérée, h peut être différent (voir S132-F). La constante de proportionnalité est fixe, et s'annule dans les rapports.

P_[l,u](t) = ∫_l^u exp(−xt)x^(h−1) dx.
B_q(T) = ∫_T^(2T) t^q P_[l,u](t) dt.
s_obs = log₂[B_q(2T)/B_q(T)].

Pour la bande complète [0,∞), P(t)=Γ(h)t^(−h), et s_*=q+1−h exactement. À q+1=h, B_q(T)=Γ(h) ln 2. Dans le seul cas de cette géométrie/dispersion, une référence spatiale de retour est donc R=a(q+1); TLog et l'exposant de retour ont des signes opposés pour un rapport d'échelle >1. Dans un système 3D à transport ordinaire a=2, q=1/2 est marginal; q=1 n'est pas marginal. Cette référence d'observable ne constitue pas le seuil RG d'une interaction en général.

## 2. Théorème de biais de bande

Le rapport de noyaux pour un taux x est

R_q(x) = [∫_(2T)^(4T) t^q e^(−xt) dt]/[∫_T^(2T) t^q e^(−xt) dt].

Il est décroissant en x : la dérivée de ln R_q(x) est la différence des espérances négatives du temps sous les deux densités positives normalisées; les supports temporels sont ordonnés. Le rapport des bandes spectrales est la moyenne pondérée de R_q(x) sous la mesure positive x^(h−1)∫_T^(2T)t^q e^(−xt)dt dx. Augmenter la borne inférieure retire les plus grands R_q; augmenter la borne supérieure ajoute les plus petits. Ces deux opérations diminuent le rapport. Réciproquement, couper les hautes fréquences (abaisser u) biaise le rapport vers le haut; masquer les basses fréquences (augmenter l) le biaise vers le bas.

Par substitution t=2v au numérateur, R_q(x) = 2^(q+1) E[e^(−xv)] avec v∈[T,2T] sous la densité de dénominateur. Ainsi, pour 0≤l<u<∞, on a :

q+1−2uT/ln 2 ≤ s_obs ≤ q+1−lT/ln 2.

Pour l>0, la borne supérieure baisse sans limite avec T : tout moment de retour à long terme est fini, même si le spectre idéal sans coupure serait divergent. Un instrument ignorant les basses fréquences n'est cependant pas une preuve que le système réel possède une telle coupure.

Sensibilité opposée des coupures : pour une bande uniquement haute-passée [l,∞), s_obs≤s_*; pour uniquement basse-passée [0,u], s_obs≥s_*. Avec deux coupures on peut obtenir les deux sens, et un signe nul apparent ne prouve aucune marginalité physique.

## 3. Calcul préétabli

5040 cas grille déterministe, 28320 assertions, quadrature adaptative indépendante sur 96 cas, erreur relative maximale 1.49e−12. Pour les 252 cas sans coupure, tous les signes/rapports exacts sont reproduits. Le seuil ±.02 sur log₂ du rapport est un écran arbitraire pré-déclaré de diagnostic, pas une incertitude expérimentale.

| Fenêtre | Cas | Signes opposés stricts | Marginalités masquées | Faux zéros | Concordants |
|---|---:|---:|---:|---:|---:|
| Sans coupure | 252 | 0 | 0 | 0 | 252 |
| Hautes fréquences retranchées | 1008 | 108 | 60 | 3 | 837 |
| Basses fréquences retranchées | 756 | 55 | 57 | 3 | 641 |
| Deux coupures | 3024 | 539 | 358 | 21 | 2106 |

702 oppositions strictes, 475 marginalités masquées, 27 faux zéros dans une grille de possibilités, pas des probabilités de défaillance dans une population réelle.

Exemple exact du modèle h=1.5, q=.5, T=1 : s_obs=0 sans coupure; +.94149 si [0,.5]; −.12735 si [.125,∞). À T=16, la première coupure est devenue négligeable (s_obs=.000278), mais l'absence de basses fréquences donne −3.23835. Aucune propriété intrinsèque du système idéal n'a changé.

## 4. Piste physique indépendante : DLS et NSE

Source primaire : Kelley et al. (2022), *Interactions, Diffusion, and Membrane Fluctuations in Concentrated Unilamellar Lipid Vesicle Solutions*, [DOI 10.3389/fphy.2022.866024](https://doi.org/10.3389/fphy.2022.866024). Le [catalogue NIST mds2-2567](https://catalog.data.gov/dataset/data-used-in-writing-interactions-diffusion-and-membrane-fluctuations-in-concentrated-unil) documente trois modalités : SANS statique corrigée, corrélations DLS et NSE normalisé corrigé de la résolution. [Licence NIST](https://www.nist.gov/open/license). NSE couvre approximativement 0.4–1.1 nm⁻¹ et 0.01–100 ns. Les auteurs distinguent le transport collectif (petits vecteurs d'onde) du transport propre et des fluctuations de membrane (NSE). Ils utilisent un modèle pour ces composantes, pas une mesure directe de densité de retour intégrée sur toutes les fréquences. L'acquisition de plusieurs modalités ne prouve pas une égalité des observables. Le ZIP officiel https://data.nist.gov/od/ds/mds2-2567/data%20files.zip a renvoyé HTTP 503 le 2 janvier 2027; aucun fichier brut ni score obtenu ici. Le second DOI NCNR correspond à une archive générique d'instruments sans correspondance de série qualifiée. Pas de substitution par des données inventées. Source prospective secondaire : Cheishvili et al. (2024), [DOI 10.1364/OE.521702](https://doi.org/10.1364/OE.521702), [données Zenodo](https://zenodo.org/records/8425185), deux systèmes optiques, modes collectifs et propres à distinguer. Aucune donnée réanalysée dans E.

**Décision : NO-GO pour une validation physique spectrale conjointe ici.** Il faudrait une qualification du noyau propre, des poids spectraux, de la couverture fréquentielle, du transport et des erreurs indépendantes, avec une mesure directe complémentaire du retour. Les corrélations de diffusion lumineuse ne sont pas simplement des probabilités de retour. Le résultat mathématique indique pourquoi ces conditions sont nécessaires.

## 5. Rejouer
`python spectral_window.py repertoire_sortie` (NumPy/SciPy); protocole pré-calcul, grille, JSON et empreintes fournis. Aucune modification du monolithe.
Figure : `python plot_spectral_window.py repertoire_sortie` (Matplotlib).
