# Un cas conditionnel où la référence 4 est universelle dans l'estimand approprié

Soit p_t un noyau de transition autosemblable symétrique en D dimensions, p_t(x)=t^{-D/z}f(t^{-1/z}x), avec f(0)>0 et les produits de densités intégrables. D est ici une dimension spatiale déclarée, z l'exposant de transport déclaré et mesurable indépendamment. La dimension spectrale est définie par la loi du retour p_t(0) ∝ t^{-d_s/2} ; dans cette famille, d_s=2D/z.

Pour k marches indépendantes et m axes temporels (1≤m≤k), notons t_j(T,u)=T u_{a(j)}, où u∈[1,2]^m et a affecte chaque marche à l'un des axes. La densité de croisement comparable intégrée est

A_{k,m}(T) = ∫_{[T,2T]^m} ∫_{R^D} ∏_{j=1}^k p_{t_{a(j)}}(x) dx dt.

Avec x=T^{1/z}y et t=T u, la substitution donne exactement A_{k,m}(T)=T^{m-D(k−1)/z} A_{k,m}(1). Ainsi, pour b>0,

ln[A_{k,m}(bT)/A_{k,m}(T)] = m ln b − (k−1) d_s ln b /2
= −(k−1)/2 · (d_s−2m/(k−1)) ln b.

C'est une forme TLog de référence R=2m/(k−1) et de rapport d'échelle intrinsèque b, avec coefficient et signe démontrés pour cette observable. Pour k=2,m=2 (intersections à deux temps indépendants), R=4 **dans la dimension spectrale**, y compris lorsque z≠2. Pour k=2,m=1 (rencontres synchrones), R=2. La formule originale (d−4) ln b est alors exactement −2 fois le logarithme du ratio des intensités d'intersection comparable. La formule devient ceci dans un estimand bien défini ; rien n'autorise à remplacer d_s par n'importe lequel des 29 champs, ni b par la taille n d'un fichier.

La somme des coquilles dyadiques comparables est géométrique avec ratio 2^{m−D(k−1)/z}. À l'exposant nul, chaque octave contribue la même valeur et l'accumulation est logarithmique. Pour la diffusion gaussienne, z=2, d_s=D, ce qui retrouve D=4 dans le cas asynchrone pair. Pour le noyau fractionnaire autosemblable, D=2z est la condition spatiale équivalente, mais le seuil spectral reste 4. Aucun déplacement libre de la référence : la coordonnée spectral est définie indépendamment par le retour.

**Limite importante :** ce sont des intégrales de produits de densités à temps comparables, pas des comptes de collisions d'un processus continu à une résolution arbitraire. Les effets de taille finie, projection, cadence, mesure, dépendance entre marches, dynamique non autosemblable, noyau non qualifié et régions de temps très dissymétriques demandent des contrôles spécifiques. La densité de coïncidence n'est pas une probabilité qu'une collision physique se produise exactement dans le continu. La somme de coquilles comparables ne couvre pas toutes les combinaisons de temps; ne pas extrapoler automatiquement à l'intégrale complète. L'universalité sur tous les systèmes ou les 29 estimateurs historiques reste non démontrée.

## Vérification numérique indépendante (gaussienne)

Intégrale spatiale exacte de k noyaux gaussiens : produit des facteurs (4π t_j)^{-D/2} multiplié par (4π/Σ1/t_j)^{D/2}. Intégrales temporelles par deux quadratures Gauss-Legendre distinctes, sans ajustement de paramètres.

- 90 configurations (D=1…10, k=2…4, m=1…k), huit tailles par configuration; 2 070 assertions.
- Erreur relative maximale de la loi exacte : 8,33×10⁻¹⁵, divergence des deux quadratures 2,98×10⁻¹⁴.
- 6 cas marginaux : les seuils spectraux 1,2,3,4 apparaissent selon le nombre de marches et de temps.
- Rejeu a posteriori à l'octet près.
- R0 a échoué sur la garde numérique entre quadratures d'ordre 8 et 12; R1 passe avec 16/24. L'échec et l'addendum antérieur au second calcul sont conservés. Le seuil de résolution numérique et toutes les configurations restent inchangés.
