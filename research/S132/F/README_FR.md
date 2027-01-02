# S132-F — Quand la référence d'un moment de retour coïncide-t-elle avec celle d'un couplage ?

## Construction mathématique

Pour un opérateur positif séparable E(k)=Σ c_i |k_i|^{a_i}, avec c_i,a_i>0, et poids d'observation ∏|k_i|^{β_i}, β_i>−1, associons à la dilatation k_i→b^(−1/a_i)k_i les deux exposants :

* H=Σ 1/a_i (volume spectral non pondéré).
* H_w=Σ (1+β_i)/a_i=H+B, B=Σβ_i/a_i (retour pondéré).

Par séparation des intégrales et substitution z=t c_i |k_i|^{a_i}, le noyau de retour est exactement P_w(t)=C t^(−H_w), C=∏[(2/a_i)c_i^(−(1+β_i)/a_i) Γ((1+β_i)/a_i)] dans l'espace continu infini, sans coupure. Le moment M_q(T)=∫₁ᵀ t^q P_w(t)dt est proportionnel à (T^s−1)/s si s=q+1−H_w≠0 ; à ln T si s=0. Pour T→∞ il diverge en puissance si s>0, logarithmiquement si s=0, reste fini si s<0. Voici la frontière en H non pondéré : H_ret=q+1−B.

Pour l'action gaussienne quadratique, avec la même dilatation anisotrope, la dimension canonique du champ est (H−1)/2. Le terme local φ^p possède alors le degré de couplage y_p=H−p(H−1)/2=(p−2)/2·(H_RG−H), où H_RG=p/(p−2). Le changement d'échelle **canonique** du couplage donne T_RG=−y_p ln b. Le signe et la condition de marginalité sont établis par comptage dimensionnel, pas la dynamique RG complète du modèle interactif. Un terme marginal peut rester marginal, décroître logarithmiquement ou croître ; les corrections et la présence d'autres couplages doivent être qualifiées.

Les deux seuils coïncident si et seulement si :

**q = 2/(p−2)+B.**

C'est la règle de complémentarité cherchée : l'ordre de la mesure de retour doit être compatible avec l'interaction et la pondération, sous toutes les hypothèses déclarées. Pour β_i=0 et a_i=a, H=D/a et R_RG=pa/(p−2). Lorsque ℓ représente la longueur isotrope, b=(ℓ₂/ℓ₁)^a et T_RG=(p−2)/2(D−R_RG)ln(ℓ₂/ℓ₁). p=4,a=2 reproduit la forme de TLog originale. Pour p=6, a=2 la référence vaut 3 et le moment compatible est q=1/2 ; pour p=3, a=2 référence 6 et q=2 ; pour p=8, a=2 référence 8/3 et q=1/3. Pour p impair, l’interaction monomiale réelle seule n’est pas un potentiel globalement borné ; le comptage reste formel et l’identification à une théorie physique (par exemple cubique de percolation) exige son propre contrat. Pour p>4, les termes de plus bas ordre doivent être accordés pour la multicriticité. Un ordre de moment fractionnaire est ici une opération mathématique admissible, pas une mesure physique indépendante démontrée.

Pour m directions quartiques a_i=4 et D−m directions quadratiques a_i=2 : H=D/2−m/4, de sorte que p=4 correspond à D=4+m/2. D ne doit pas être assimilée à une dimension fractale mesurée sur un flux scalaire. La longueur d'une direction j varie comme b^(1/a_j) ; il n'existe pas en général un rapport de longueurs isotrope unique.

## Résultats déterministes et limites

6 000 comparaisons exactes d'un signe canonique avec le signe du moment de retour (orientation tension H−H_ref) : 4 420 coïncidences, 1 134 oppositions, 446 cas avec un seul signe nul. Parmi 1 000 profils/couplages, q de coïncidence est non négatif dans 827 cas et négatif dans 173 : la classe q≥0 ne peut pas atteindre la concordance dans ces 173 configurations. Le nombre de cas est un inventaire construit, pas une fréquence statistique. Si l'on introduit un gap positif dans E, tous les moments deviennent finis ; cela invalide l'extrapolation asymptotique sans gap. La marginalité canonique de référence n'est pas une preuve de transition physique à échelle finie.

15 444 assertions. Intégration indépendante de la chaleur sur 80 configurations, écart relatif maximal 2,0e−15 ; 180 contrôles du moment, écart maximal 4,9e−15. Un seul jeu de paramètres rationnels est utilisé conformément au protocole pré-gelé. Le code ne cherche pas à calibrer D ou R depuis la même réponse ; l'identifiabilité exige des informations séparées. Ce résultat complète S131 et la théorie originale ; il ne prouve aucune universalité physique.

Rejeu : python run.py > results.json ; aucun monolithe modifié, aucune donnée externe.
