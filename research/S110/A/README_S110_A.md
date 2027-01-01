# S110-A — Contrat C8 d’enveloppe exacte à échelles finies

## Objet et statut

Implémentation candidate du théorème d'identification partielle S109-A, **ni nouvel estimateur, ni modèle nul, ni validation physique**. Elle ne modifie pas TLog original, la référence 4, les 29 champs, les sorties historiques ni le classement des classes. Les quatre définitions canoniques sont dans `c8_envelope.py` pour leur incorporation unique dans le monolithe V3.5.0 par S110-D. Le fichier indépendant ici n'est qu'une pièce de preuve et d'audit ; l'outil final n'en dépend pas.

L'enveloppe répond à une question circonscrite : **quelles valeurs d'une tension relative sont mathématiquement possibles entre des observations, si des bornes externes sont valides ?** Elle ne sélectionne pas une trajectoire et n'invente jamais une borne.

## 1. Hypothèses et formule

Déclarer des nœuds exacts dans une coordonnée logarithmique `t = ln(b/b0)` et sur une observable relative `X(t) = ln(M(b)/M(b0)) − ln(R(b)/R(b0))`. Ces interprétations sont des déclarations de l'utilisateur, pas des propriétés vérifiées automatiquement. Elles ne signifient pas que `t` est égal à `ln(n)`, que les fenêtres temporelles sont des échelles physiques, ou que `X` dérive d'un estimateur de dimension. Ne pas convertir les nombres d'échantillons en échelles et ne pas consolider les 29 estimands en moyenne.

Avec les nœuds `(t_i,x_i)`, poser `Vmin = Σ |x_(i+1)−x_i|`, et supposer une borne externe de variation totale `V >= Vmin`. Pour un point intérieur `s ∈ (t_i,t_(i+1))`, notons A, B les deux valeurs d'extrémité et S = V−Vmin. L'intervalle exact d'identification marginale est :

```
I_V(s) = [min(A,B) − S/2, max(A,B) + S/2].
```

Preuve résumée : raffiner la partition par s et une valeur candidate z augmente exactement la variation minimale de `2 dist(z,[min(A,B),max(A,B)])`. Cette augmentation doit être au plus S. Tout point admissible est réalisé par un chemin polygonal joignant les nœuds et la nouvelle valeur. Si une borne indépendante L de Lipschitz est déclarée sur tout le domaine, on restreint cette zone en intersectant les deux cônes :

```
I(s) = I_V(s) ∩ [A−L(s−t_i), A+L(s−t_i)]
             ∩ [B−L(t_(i+1)−s), B+L(t_(i+1)−s)]
```

Après contrôle que les différences nodales sont compatibles avec L, les extrémités obtenues sont également atteignables par interpolation polygonale. À un nœud exact l'enveloppe se réduit à la valeur déclarée. Hors du domaine, aucun résultat. Le théorème complet est dans [S109-A](../../S109/A/README_S109_A.md).

Les requêtes multiples sont **marginales** : les extrêmes de toutes les enveloppes ne sont pas nécessairement réalisables ensemble. Une seule variation totale V est déclarée sur tout le domaine. Par exemple, pour trois nœuds nuls et V=2, chaque excursion à +1 entre deux nœuds est admissible séparément, mais leur coexistence exigerait V=4. Le rapport porte explicitement `joint_extrema_certified: false`.

Sans une borne valide, aucun certificat de variation : une interpolation polygonale peut s'écarter arbitrairement des mêmes nœuds. Avec des nœuds incertains (intervalles) le théorème demande un autre problème de faisabilité. **Cette version refuse les nœuds d'intervalle nommément**, ne les remplace pas par des valeurs moyennes et ne prétend pas implémenter l'extension linéaire S109-A pour mesures incertaines.

## 2. Contrat JSON strict

L'API canonique pure est `_h8_c8_envelope(request, *, cutoff)`. Voir le guide S110-D pour la route H8 opt-in intégrée.

Exemple reproductible autonome : `example_envelope_request.json`, avec `cutoff=64` ; résultat exact `example_envelope_result.json`.

| Champ | Contrat |
|---|---|
| schema | `tlog-h8-c8-envelope-v1` |
| available_at_exclusive | entier strict 1..cutoff, valable pour **l'ensemble du paquet externe** (coordonnées, valeurs et bornes). cutoff est l'entier exclusif fourni au moteur H8 (1..100 000) ; ce contrôle est une cohérence déclarative, pas une vérification instrumentale du moment d'acquisition |
| coordinate_definition, coordinate_provenance | chaînes non vides : définition et source de la coordonnée logarithmique indépendante de la longueur d'échantillon |
| value_definition, value_provenance | chaînes non vides : définition et provenance de l'observable relative et de ses valeurs ponctuelles déclarées exactes |
| variation_bound, variation_provenance | scalaire fini non négatif et provenance de la borne V sur la totalité du domaine |
| variation_independence_declared | booléen strict `true` ; déclaration que la borne vient d'une information externe, et non d'une estimation à partir des nœuds seuls |
| points | 2..128 objets exactement `{"t": ..., "x": ...}`. Coordonnées déjà logarithmiques et strictement croissantes, jamais triées ou réparées |
| queries | 1..128 objets exactement `{"t": ..., "threshold": ...}`, chacun dans le domaine nodal fermé. Ce sont des sondes mathématiques déclarées, non des acquisitions supplémentaires |
| lipschitz_bound, lipschitz_provenance, lipschitz_independence_declared | triplet entièrement optionnel ; si présent, L scalaire non négatif, provenance non vide et booléen strict `true` |

La vérification de disponibilité est effectuée avant la lecture des valeurs du paquet externe. Les clés sont strictes et les chaînes de provenance imprimables, non vides, limitées à 2 048 caractères. En cas d'erreur, le **paquet entier** est refusé, même si quelques sondes étaient valides. Les valeurs et les sources non qualifiées ne sont pas répétées dans la sortie. Des raisons stables (p. ex. `VARIATION_BOUND_BELOW_OBSERVED_MINIMUM`, `LIPSCHITZ_BOUND_INCOMPATIBLE_WITH_NODES`, `QUERY_OUTSIDE_CLOSED_NODAL_SUPPORT`, `EXACT_NODES_ONLY_INTERVAL_NODES_UNSUPPORTED`) permettent d'identifier le blocage sans inventer de valeur.

## 3. Représentation numérique exacte

Le contrat travaille avec `Fraction` de la bibliothèque standard. Les entiers JSON sont exacts. Un flottant JSON est la **valeur binaire64 décodée**, par exemple `0.1` est capturé comme 3602879701896397/36028797018963968, et **non** 1/10 ; l'écriture chaîne `"0.1"` déclare exactement 1/10. Préférer les chaînes décimales si le contrat doit retenir les décimales de l'instrument. La sémantique d'un flottant déjà arrondi n'est jamais récupérable. Deux coordonnées fusionnées par l'arrondi avant le calcul sont refusées (elles ne sont pas écartées pour retrouver une meilleure résolution).

Les chaînes doivent être des décimales ASCII sans espaces ni zéros de tête, avec exposant facultatif, sans fractions textuelles (`"1/3"` n'est pas une entrée valide) ; 512 caractères maximum, exposant absolu au plus 1 000, numérateur/dénominateur d'entrée chacun au plus 4 096 bits. Aucun booléen, NaN, infini, chaîne non numérique, objet de type étranger ne représente un scalaire. Le résultat utilise des couples `{"numerator":"…","denominator":"…"}` entiers réduits sous forme de chaînes, pas de projection en flottant qui pourrait rétrécir une borne. Cette représentation permet de signer correctement un intervalle microscopique ou des valeurs au-delà de binaire64. Les conversions d'affichage ne peuvent pas faire foi.

## 4. Sorties et lecture

Le schéma résultat est `tlog-h8-c8-envelope-result-v1`, le statut `QUALIFIED_CONDITIONAL_ONLY` ou `REFUSED`. Sont explicites le minimum de variation nodale, V et L déclarés, la tension nette, les nœuds et les sondes. Chaque sonde contient :

- `bounds`, l'intervalle exact de X ;
- `threshold_sign` : `STRICTLY_POSITIVE` si toute la zone se situe au-dessus du seuil, `STRICTLY_NEGATIVE` si toute la zone est au-dessous, `EXACT_ZERO` si la zone vaut exactement le seuil, `AMBIGUOUS` dans tous les autres cas, y compris un simple contact à une extrémité ;
- les tensions orientées `from_first` (X(s)−X(t0)) et `to_last` (X(t_fin)−X(s)), ainsi que les deux tensions locales entre nœuds voisins pour une sonde intérieure ;
- la référence 4 inchangée, aucune agrégation des classes, aucune qualification physique, aucun jugement de causalité ou prédiction.

Les labels positif/négatif sont des **signes de différence à un seuil déclaré**, pas des régimes. Un modèle nul C7 n'est ni estimé ni calibré pour ces déclarations externes. C8 porte le caractère déclaré de la qualification ; l'indépendance, l'horodatage, la vérité des bornes, l'exactitude physique des nœuds et l'incertitude instrumentale sont **non vérifiés par ce calcul**. Toute revendication physique requiert une validation indépendante préalable.

## 5. Banc figé et résultats

`protocol.json`, `c8_envelope.py`, `test_c8_envelope.py` scellés avant leur calcul. 48 groupes DEV et 384 HELD, quatre nœuds entiers à espacements irréguliers et trois sondes intérieures par groupe. Pour chaque sonde trois seuils fixes (−2,0,2), plus un nœud exact, soit dix évaluations par groupe. Un oracle indépendant de faisabilité construit chaque partition affinée et énumère toutes les valeurs entières possibles sur [−20,20], range contenant les extrêmes **par construction du banc**. Les hypothèses garantissent les extrémités entières sur cette grille ; ce test d'implémentation ne remplace pas la preuve sur les réels.

Réserve HELD, 3 840 comparaisons de seuil par contrat (les seuils partagent les mêmes sondes ; ce ne sont pas 3 840 observations indépendantes) :

| Statut | Variation seule | Variation et Lipschitz |
|---|---:|---:|
| STRICTLY_POSITIVE | 223 | 609 |
| STRICTLY_NEGATIVE | 218 | 602 |
| EXACT_ZERO | 390 | 401 |
| AMBIGUOUS | 3 009 | 2 228 |

Les résultats numériques DEV/HELD de R1 sont strictement identiques à R0 ; la zone Lipschitz est plus étroite dans 2 535/3 840 évaluations HELD, 534/3 840 sont des points exacts (seuils répétés, nœud exact inclus). La grille n'est ni une estimation de taux d'erreur sur des observations réelles, ni une estimation de puissance ou calibration empirique. Les tests vérifient également les translations d'échelle, les changements d'unité de coordonnée avec L transformé, les changements d'origine de X et du seuil, les inversions de X, les inversions de l'orientation logarithmique, les tensions de différence, les statuts d'égalité et d'ambiguïté.

**R1 : 1 372 993 assertions réussies, 56 refus nommés, 11 témoins numériques extrêmes.** Ces assertions incluent les invariances, les comparaisons rationnelles exhaustives du banc, les propriétés de JSON strict, et les refus sans fuite des valeurs futures. R0 (1 372 873 assertions, 50 refus) reste intégralement conservé ; R1 durcit six cas de types non JSON de l'API directe, sans intervention sur les résultats réservés. Voir `REVISION.md`. Deux exécutions R1 ont produit les mêmes octets : SHA-256 `31bf15d9fb0d59234fba7c9b86f68f10b9fe082abea155f9e55429803ed7ad63` pour `results.json`.

Rejeu (Python 3 ; bibliothèque standard uniquement) :
```sh
sha256sum -c GEL.sha256
python test_c8_envelope.py
sha256sum -c SHA256SUMS.txt
(cd R0 && sha256sum -c GEL.sha256)
```

Le contrat ne mesure pas une vraie grandeur ni ne démontre un nouveau régime physique. La validation du monolithe intégré par son CLI et les tests de non-régression appartiennent à S110-D et à l'audit indépendant d'intégration. Aucun code historique ou résultat scientifique n'est réécrit.
