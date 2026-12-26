# F25-S59 — Fondements de la référence 4, dimensions fractales et information d'observation

**Statut : calculs terminés ; dossier scientifique S59.** Monolithe unique V3.2.1 gelé (SHA-256 db90cdfc0da8e4d132cb40b00271ddf22e85cd9f530232c7c840bae57f7355f3), deux textes théoriques inchangés, expériences séparées. La campagne pose à nouveau une question fondamentale : quel objet mathématique mesure réellement chaque estimateur, et dans quelles conditions la référence 4 acquiert-elle une signification indépendante du pipeline ?

## 1. Résultat théorique : un pont conditionnel, pas une loi générale

Pour $n>1$, le signe de $T_{\log}=(d-4)\ln n$ est exactement celui de $d-4$. À dimension physique connue, avec champ scalaire euclidien et terme cinétique $(\nabla\phi)^2$, la dimension canonique du couplage $g_p\phi^p$ vaut $y_p=D-p(D-2)/2$. Le zéro canonique est $D_c=2p/(p-2)$. Ainsi, pour $p=4$, $y_4=4-D$. Sous changement d'échelle de longueur $b=L/L_0$, au niveau arbre, $g_4(b)/g_4(1)=b^{4-D}$. L'opposé de son logarithme est précisément $T_{\log}(b,D)$. Pour $p=6$ et $p=3$, les références sont respectivement 3 et 6. Cette identité ne concerne pas automatiquement toute dimension intrinsèque, spectrale ou fractale mesurée sur tout flux.

À $D=4$ le facteur canonique ne varie pas. Le flot marginal construit $dg/d\ln b=-a g^2$ donne toutefois $g(b)=g_0/(1+a g_0\ln b)$, et $-\ln(g/g_0)=\ln(1+a g_0\ln b)$, non nul. Il est donc possible de distinguer une *contribution canonique* et une *contribution dynamique du flot*, sans déclarer une nouvelle formule de TLog ni modifier votre théorie originale. C'est un contre-exemple au remplacement du flot complet par TLog.

Le nombre de sites $N/N_0=b^D$ introduit un facteur $D$ dans le score. Le nombre de mesures, leur durée, leur cadence et la dimension d'un nuage de plongement ne sont pas des substituts automatiques à $b,D$. Un pont vers une géométrie fractale nécessiterait spécification du propagateur et de la mesure, pas une simple analogie.

## 2. S59-A : atlas géométrique

120 groupes, 1320 vues directes, 360 batteries et 10440 champs. Deux estimateurs directs réussissent la qualification géométrique sur les 72 monofractales réservées à 1536 points : TwoNN erreur absolue médiane 0,249 et Levina–Bickel 0,139; invariance par rotation 90/90 chacun. Toutefois, autour de 4, la classification numérique macro est 0,670 et 0,778, et le rappel près de 4 seulement 2/18 et 6/18. Les deux échouent aux critères fixés. Sur le même nuage de bruit IID, réduire seulement le plongement de 6 à 3 inverse le signe autour de 4 dans 172/180 comparaisons.

| Mesure | D0 | D1 | D2 |
|---|---:|---:|---:|
| Cantor produit biaisé A | 4,50000 | 3,91476 | 3,63703 |
| Cantor produit biaisé B | 4,10000 | 3,96942 | 3,86446 |
| Cantor produit biaisé C | 4,50000 | 4,23450 | 4,14315 |

Le premier et le deuxième exemples démontrent un point mathématique important : un même objet possède simultanément des dimensions de part et d'autre de 4. Ce n'est pas une rupture et cela ne constitue pas une nouvelle classe physique. Les pentes d'entropie estimées sur des grilles saturées peuvent même inverser l'ordre des dimensions, malgré les entropies point par point dans l'ordre attendu. Il faut distinguer objets mathématiques et estimations à support fini.

## 3. S59-B : dimension contre dynamique

Sur 60 groupes et 294 batteries, des paires construites ont mêmes dimensions géométriques mais exposants de Lyapunov/stabilités distincts. Exemple : rotations et doublements sur le tore; Cantor, réflexion versus décalage; stabilité transversale opposée cachée par une observation identique. Les 15 couples d'observations entièrement aliasées sont rigoureusement identiques. Aucun des deux critères prédictifs ne passe (ExtraTrees F3 Brier 0,09179 simple, 0,10705 avec 29 champs, 0,10729 avec T4). Un signe de TLog ne peut distinguer ces cas sans une mesure complémentaire. Les deux rejeux sont exacts.

## 4. S59-C : Ising classique 2D, 3D, 4D, 5D

61/61 groupes qualifiés par diagnostics de deux chaînes, 9/9 contrôles petits réseaux contre calcul exact, 244 batteries natives, 34 F3 et 4 F1/4 F2 exploratoires, 160 modèles et 5120 probabilités. Toutes les tailles ci-dessous ont été simulées à la référence critique. Les résultats sont des simulations de tailles finies (pas une preuve de nouveau régime thermodynamique).

| L en 4D | susceptibilité χ |
|---:|---:|
| 4 | 5,06881 |
| 6 | 12,4533 |
| 8 | 24,2977 |
| 10 | 40,5913 |
| 12 | 58,1646 |

Comparaison sur les tailles réservées 10 et 12, erreur absolue moyenne sur ln(χ), ajustement sur 4, 6 et 8 seulement :

| Loi de taille (amplitude apprise sur DEV) | erreur |
|---|---:|
| L² | 0,155636 |
| L²√ln(L/0,55) | 0,031485 |
| puissance libre | 0,026061 |
| L²√ln(L) | 0,021625 |

Le contraste préfixé logarithme L0=0,55 contre L² donne une réduction d'erreur de 79,77%, IC bootstrap groupé du gain absolu [0,10431; 0,12415]. Face à la puissance libre, IC [−0,03249; 0,02993], et le critère global échoue. Le résultat est compatible avec le logarithme physique connu, non une identification unique parmi les lois de taille, ni une découverte de cet effet déjà publié. Les tailles bien inférieures à celles de la littérature exigent prudence. Quand D=4 spatial, TLog est exactement zéro sur toutes les températures et tailles. Au contraire, les 112 dimensions effectives TwoNN/Levina–Bickel réservées dépassent 4 à chacun des deux budgets 128 et 256; zéro inversion est ici une invariance triviale, non une confirmation physique. Aucun des quatre critères prédictifs indépendants ne passe.

Source primaire [Li et al., 2024, Phys. Rev. E 110, 064139](https://doi.org/10.1103/PhysRevE.110.064139), et références R̂/ESS, température critique, conventions de réseau détaillées dans l'archive C.

## 5. S59-E : test d'identification du 4 et du logarithme

204/204 identités, 432 intégrations numériques indépendantes (écart maximal 2,204e−9), 360 groupes synthétiques, 46080 lignes DEV/HELD, 2826 modèles, 8/54 critères. La loi canonique quartique est exactement reproduite par TLog avec D et L/L0 connus : RMSE 1,18e−15. Les lois sextique et cubique récupèrent exactement leur référence 3 et 6. Quand D est mesuré avec erreur, le gain propre à 4 face à 3,5 n'est que de 3,98%, insuffisant. À D=4, les 384 réponses du flot marginal quartique sont toutes associées à TLog=0 malgré leur variation 0,0614–0,7606. Le flot est un modèle analytique, non une mesure de couplage renormalisé de l'Ising. Aucun critère d'adoption universelle.

De plus, $T_r=T_4+(4-r)\ln n$. Un modèle recevant déjà ln(n) et T4 ne peut distinguer la référence simplement en changeant la base : sept références donnent des prédictions OLS à 9,104e−15 près. Un meilleur score régularisé peut être une propriété de la représentation, non une justification physique du seuil.

## 6. S59-F : supplément ×2 et ÷2 explicitement demandé

396 lignes analytiques : modifier n seul à d et référence fixes ne change aucun signe qualifié ; modifier d ou r produit 150 inversions chacun, doubler simultanément d et r n'en produit aucune. À n>1, $T(2n,d)=T(n,d)+(d-r)\ln 2$, et $T(n/2,d)=T(n,d)-(d-r)\ln 2$ tant que (n/2>1). Les poids normalisés multiplés ensemble par le même facteur s'annulent, les poids individuels changent la représentation; un exposant positif de ln(n) ne change pas le signe. 4586 assertions natives, 12 cubes et 240 appels de spectre. En modifiant réellement le nombre de points par deux ou par moitié à partir du même support de 256 points, 5/72 comparaisons de dimension changent de signe autour de 4. Le système physique/nuage latent ne change pas. Rejeu bit-identique.

## 7. S59-D : qualification individuelle des 29 champs

160 groupes indépendants (64 DEV + 96 HELD), 3200 vues/batteries au total. Les critères de métrologie réussissent 5/5 en natif et 4/5 en F3 ; l'invariance affine F3 échoue. Sous changement affine, 74/2502 cellules comparables natives et 169/2588 F3 changent selon le seuil du protocole. Le registre des 29 champs précise cible, unité, support et refus : ce n'est pas une agrégation qui ferait magiquement converger tous les instruments.

| Estimation à vérité analytique | MAE native | MAE F3 |
|---|---:|---:|
| Hurst fGn | 0,0555 | 0,0485 |
| Hurst fBm | 0,0803 | 0,0724 |
| Dimension du graphe fBm (Higuchi, cible 2−H) | 0,0454 | 0,0541 |

La précision sous hypothèses est positive ; elle ne transforme pas H en preuve de stabilité physique. Les identités Hurst+DFA et transformations spectrales demeurent strictement redondantes sur les supports comparables. Les lacunes sont refusées. 101424 assertions indépendantes (16 groupes intégralement rejoués, 320 appels supplémentaires) vérifient le contrat, les masses, les entrées et les scores. Les résultats prédictifs passent **0/12** critères : C4, les contradictions et la qualification par nuls ne démontrent pas un gain supplémentaire confirmé. Exemple : Brier ExtraTrees F3 C123 0,09112, puis C123+C4 0,11991 (gain négatif −0,02879, IC=[−0,04534;−0,01258]). Logistic F3 donne 0,12281→0,11132 mais l'IC inclut zéro. Avec Logistic natif, normaliser les 29 champs via leurs nuls dégrade le Brier de 0,10766 à 0,11499. Les fichiers détaillés conservent l'ensemble des contrôles, non uniquement les moyennes favorables.

### Diagnostic secondaire : transformation affine et faux croisements de 4

Sur les 169 changements F3, 66 concernent des séries IID discrètes dont les cinq niveaux et toutes les relations de rang sont pourtant exactement conservés ; 66/324 cellules F3 changent, contre 0/312 natives. Sur cascade, l'affine change les relations de rang/ties près de la résolution flottante : ce cas n'est pas équivalent à une identité numérique. À signal identique, m=6→3 en F3 inverse d−4 dans 41/96 D2, 43/96 D1, 51/78 Levina–Bickel et 51/66 TwoNN. 1683/2589 champs homonymes disponibles diffèrent entre voies, 104 qualifications divergent. IAAFT sur cascade préserve les amplitudes, mais son résidu spectral relatif est médian 19% (max 30,45%) : ce nul n'est pas spectralement équivalent. Il faut étudier ces gardes sans les corriger silencieusement ni confondre le changement de représentation avec une rupture réelle.

## 8. Avis et suite proposée (non exécutée)

- Conserver exactement la théorie et V3.2.1 : nous avons un lien mathématique conditionnel, des validations de métrologie ciblées et une limite de l'interprétation universelle, pas un nouveau détecteur.
- Ne pas imposer une équivalence entre dimension spatiale D, dimension d'observation, dimensions Dq et dimension canonique. La contradiction entre D0, D1 et D2 peut déjà être parfaitement compatible avec un unique objet mathématique. Qualifier chaque mesure par cible, résolution, support et nul approprié ; ne pas traiter la disponibilité comme information physique.
- Priorité scientifique : tester une grandeur renormalisée mesurée indépendamment, plutôt que reparamétrer les mêmes estimateurs. Comparer le flot marginal au voisinage de la référence physiquement prévue, des tailles physiques plus éloignées et des classes d'universalité différentes (φ⁴, φ⁶/tricritique, φ³/percolation sous hypothèses spécifiques). Tester en parallèle n=L/L0, n=N/N0 et les budgets d'observation, séparément. Les simulations du flot du banc E sont des modèles jouets, pas une preuve empirique sur ces autres systèmes.
- Pour les fractales : distinguer D0, D1, D2, caractériser les plateaux de résolution et examiner la variation des dimensions à échelle finie, avec estimation asymptotique et mesure de l'incertitude. Tester les objets de dimension identique mais dynamiques différentes, et inversement. Une piste de nouvelle information doit résister aux témoins d'alias et à l'intervention indépendante.
- Pour le monolithe : un éventuel contrat de métrologie et de provenance peut être étudié séparément, avant adoption. Ne pas ajouter la dynamique marginale comme formule générale par simple analogie, ne pas renommer les classes fondamentales, ne pas remplacer les tests scientifiques par des autotests.

Les résultats négatifs, l'incertitude des estimations, les diagnostics et les scripts restent disponibles dans les archives séparées. Aucun changement de modèle, de théorie ou de monolithe n'est revendiqué.
