# S130-F — Sondes appariées pour la métrologie de réponse

L'identité de résolution S129-E concernait la trace de la réponse
d'un système complètement spécifié. Comment mesurer un contraste
de traces avec un petit nombre d'acquisitions ? Ce volet teste
une acquisition idéale par impulsions distribuées, **pas un capteur réel**.

Pour deux matrices de réponse symétriques positives $M_1,M_2$,
et $z$ un vecteur de signes indépendants ±1, on observe
$x_i=z^\top M_i z/N$. Alors

$$E[x_i]=\operatorname{tr}(M_i)/N.$$

Pour une même sonde dans les deux contextes,
$y=x_2-x_1$ vérifie $E[y]=\Delta = \operatorname{tr}(M_2-M_1)/N$.
Si le spectre de $M_2-M_1$ appartient à l'intervalle certifié
$[l,u]$, le quotient de Rayleigh appartient à cet intervalle.
Avec $k$ sondes indépendantes, l'inégalité de Hoeffding donne

$$
P(|\bar y-\Delta|> (u-l)\sqrt{\ln(2/\alpha)/(2k)})\le\alpha.
$$

Cela fournit une incertitude statistique conditionnelle, pas un
certificat déterministe de dimension physique. Le signe de la
différence des traces est celui du logarithme de leur rapport
si les traces sont strictement positives. **L'égalité ne certifie
pas une référence dimensionnelle** : la dimension et la loi de
transport nécessitent d'autres acquisitions indépendantes.

L'appariement ne garantit pas une variance moindre dans tous les
cas. En effet, pour $x_A=z^\top A z/N$ et $x_B=z^\top Bz/N$
symétriques, l'indépendance des signes implique

$$
\operatorname{Cov}(x_A,x_B)=\frac{2}{N^2}
\sum_{i\ne j} A_{ij}B_{ij}.
$$

Pour des sondes séparées la covariance est nulle, et la variance
de la différence appariée se réduit de deux fois cette covariance.
Elle **augmente** si les entrées hors diagonale ont une covariance
négative. Une énumération rationnelle exacte sur 36 paires de matrices
SPD démontre les trois cas (covariance positive, négative ou nulle).
Les matrices et la borne de spectre étaient connues de la construction
synthétique, pas déduites des mêmes mesures.

## Banc synthétique
64 groupes, 4 mondes (faible +/−, fort +, trace nulle) par groupe.
Quatre budgets en sondes par contexte, 2k lectures au total.
Pas d'apprentissage. Tests avec correction Bonferroni sur 16
décisions corrélées par groupe (4 mondes × 4 budgets).
Résultats sur 256 mondes, distincts en groupe mais appariés à l'intérieur :

| Sondes par contexte | Appariement correct : signe certifié | Séparées : signe certifié | Appariement non respecté : faux signes | Biais caché : faux signes |
|---:|---:|---:|---:|---:|
| 8 | 64 | 0 | 61 | 0 |
| 32 | 64 | 0 | 52 | 192 |
| 128 | 64 | 0 | 47 | 192 |
| 512 | 192 | 0 | 43 | 192 |

Couverture simultanée 64/64 groupes pour les deux méthodes valides,
4/64 pour l'appariement déclaré mais non respecté, 0/64 avec biais caché.
Aucune erreur de signe pour les méthodes valides ; la méthode séparée
reste ambiguë sous la borne globale volontairement large. À 512 sondes
l'erreur moyenne du contraste est 0.000265 appariée contre 0.009431
séparée. Les bornes de différence spectrale sont **connues indépendamment**
dans cette construction ; en application, il faut les établir.
Les modèles appariés ne sont pas universellement plus précis (contre-
exemple exact ci-dessus). Les 192 faux signes sous biais caché de
0.045 incluent des certifications erronées pour la vérité nulle :
ils ne sont pas un taux empirique général.

Ce résultat indique pourquoi une acquisition à plusieurs contextes
peut devenir plus informative lorsqu'on maîtrise l'identité physique
des sondes et leur calibration. C8 observe le contrat, C9 vérifie
le biais/la borne et C10 choisit des sondes. Des sondes distribuées de
dimension N exigent des ressources matérielles différentes d'une
seule lecture locale ; l'égalité porte ici sur les appels de réponse,
pas sur le prix, énergie, nombre d'actionneurs ou temps réel.

17 672 assertions de génération et de contrat, 41 444 contrôles
indépendants (dont énumération exacte, décisions et statistiques).
8 192 décisions archivées, répétitions imbriquées corrélées,
pas 8 192 expérimentations physiques. Rejeu JSON et audit identiques.
Aucune donnée humaine ou tierce, aucun changement de V3.6.4.

Reproduction : `sha256sum -c GEL.sha256`; `python probe_audit.py replay.json`;
`python verify.py replay.json audit_replay.json`.
