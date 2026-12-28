# S82-A — Calibrateur dimensionnel et falsification hors modèle

**Statut : banc prospectif synthétique, 5/6 portes ; aucune intégration au monolithe ni validation physique universelle.** La référence 4 reste une hypothèse conditionnelle. Le banc démontre une calibration utile *lorsque le modèle et les étalons sont déclarés et compatibles*, et révèle une impossibilité importante de détecter certains mécanismes incompatibles à partir du flot seul.

## La question de TagPrint

On sépare le D physique déclaré par un étalon externe, le d géométrique issu des estimateurs, la référence dynamique d_c et le couplage mesuré u. Les axes d'espace et d'échelle b=L/L0 ne sont pas remplacés par le nombre de points du signal. Sous **l'hypothèse spécifique**

\[
\frac{du}{d\ell}=c(d_c-D)u-au^2,\quad \ell=\ln b, \qquad T_{obs}(b)=-\ln\frac{u(b)}{u(1)},
\]

il s'ensuit exactement

\[
D_{dyn}=d_c+\frac{\partial T_{obs}/\partial\ell-au}{c}.
\]

Il ne s'agit ni d'une nouvelle loi physique générale ni de remplacer TLog original. Pour ajuster le modèle, on utilise l'équation intégrée (pas de dérivée bruitée). Référence et D translatés simultanément donnent le même flot. À D connu mais fixe, c et d_c peuvent encore se compenser. Plusieurs étalons indépendants, un support multi-échelle qualifié et une interaction physiquement définie sont indispensables.

## Gel, estimation et audit

96 groupes DEV et 96 CAL, 528 groupes HELD dont 192 interpolants scalaires, 288 témoins hors modèle et 48 extrapolations. Six observations de couplage par groupe et deux observations d'ancre indépendantes. Ces 720 groupes sont les unités indépendantes (pas le nombre de points). Les trajets sont intégrés par DOP853 directement en log u, avec u0 et D imposés, puis soumis à un bruit log-normal. L'ajustement utilise une forme fermée indépendante. Les deux interactions F4 et F335 ont chacune une référence prescrite différente par construction. Pour inverser D, on cache sa vérité; on ajuste sur les quatre premières échelles et on vérifie les deux dernières. Les valeurs D déclarées restent nécessaires au score et à la validation. Le test additionnel de suffixe synthétique confirme D_hat inchangée quand les deux dernières mesures sont modifiées arbitrairement. La qualification prospective peut alors changer: elle n'est jamais disponible au temps des quatre premières mesures.

Le protocole et le script sont gelés par `PRE_DEV.sha256`. Les paramètres, enveloppes, 199 bootstraps de groupes stratifiés par D et résultats CAL par `PRE_HELD.sha256`, avant usage HELD. L'archive pré-réserve (SHA-256 `ec400810047fe61ac5b18e583ae7a8b1cc3c2fee8a21c0e2c589a486eafcc37f`, 70 244 octets) a fait l'objet d'une sauvegarde privée relue à l'octet près avant le GO. Le protocole n'a pas été modifié. Les géométries physiques ne sont pas inférées par les 29 estimateurs dans ce sous-banc : c'est une validation indépendante du calibrateur lui-même. Pas de différentiation numérique ni d'étiquetage d'après les sorties TLog.

### 1. Calibration des deux références

| Quantité | F4 (vérité 4) | F335 (vérité 3,35) |
|---|---:|---:|
| c ajusté (vérité .82/.77) | .824219 | .768893 |
| d_c ajusté | **4.003832** | **3.347081** |
| a ajusté (vérité .4/.32) | .412201 | .309803 |
| IC95 d_c (199/199 bootstraps valides) | [3.998379,4.009152] | [3.337962,3.353896] |
| Condition Jacobien | 7.154 | 13.449 |
| Rayon CAL D | .053579 | .048138 |
| Rayon CAL résidu futur maximal log | .058903 | .066769 |

Les deux références sont retrouvées sans injecter 4, ce qui teste l'algorithme, pas l'universalité de l'équation génératrice. Les intervalles bootstrap ne traitent pas explicitement une erreur d'ancre corrélée par vraisemblance; la couverture CAL est ensuite évaluée sur HELD.

### 2. Prédictions conditionnelles avec D déclaré, six échelles HELD nouvelles

MAE absolue des log-couplages, pondération égale par groupe. Plus petit = meilleur. Aucun ajustement sur HELD.

| Modèle | F4 | F335 |
|---|---:|---:|
| Libre | .017311 | **.016548** |
| Référence 2 | .495177 | .327545 |
| Référence 3 | .390231 | .113341 |
| Référence 4 | **.017146** | .139644 |
| Référence 5 | .257245 | .430416 |
| Référence 8 | .471467 | .555882 |
| Approximation canonique linéaire a=0 (libre) | .050749 | .029898 |

Le modèle libre surpasse le meilleur rival fixe incorrect sélectionné en DEV (r5/r3). **Mais la référence fixe correcte 4 fait légèrement mieux que la référence libre** dans F4, comme attendu lorsque la loi génératrice est connue et correctement spécifiée. Le gain contre l'incorrect est de .239935 et .096793 MAE log. IC95 appariés par groupe [ .210106 ; .270262 ] et [ .082492 ; .112036 ]; Holm p=.0001 pour les deux (permutations de signes Monte Carlo, résolution minimale .00005 avant correction). 

### 3. Dimension inversée avec quatre échelles seulement, validation sur les deux suivantes

| Quantité | F4 | F335 |
|---|---:|---:|
| Groupes d'interpolation | 96 | 96 |
| MAE D (tous groupes) | .019363 | .018124 |
| Couverture D CAL nominal 95% | 95/96 | 92/96 |
| Admissibles par support et résidu futur | 91/96 | 90/96 |
| MAE future log(u) du modèle inverse | .022174 | .024160 |
| MAE future log(u), pente locale seule | .055610 | .030165 |
| MAE future log(u), constant | .969829 | 1.190559 |
| Extrapolations hors support refusées | 24/24 | 24/24 |

Le modèle connaît le contrat d'interaction, mais pas la vérité cachée D du groupe. Les observations réservées servent au test et à la couverture, non au réglage. Les 48 extrapolations D sont exclues à partir de l'estimation (pas de la vérité externe), même lorsque leurs erreurs descriptives restent faibles. Ces résultats ne permettent pas d'affirmer cette couverture sur un autre domaine.

### 4. Point déterminant : les modèles incompatibles sont parfois presque indiscernables

On applique le calibrateur F4 aux 288 témoins hors contrat sans le renseigner sur l'étiquette. Un groupe compté « admis » ici signifie **faux accord statistique** : ce n'est jamais une admission physique, puisque l'interaction externe n'est pas déclarée compatible.

| Famille synthétique hors contrat | Cubique | Deux couplages | Nul constant |
|---|---:|---:|---:|
| Faux accords (sur 96) | 53 | 20 | **90** |
| Rejets | 43/96 | 76/96 | **6/96** |
| MAE D (tous groupes) | .087940 | .387195 | .751177 |
| Couverture nominale 95% | 41/96 | 0/96 | 7/96 |
| MAE future log(u), inverse | .059631 | .070641 | .021593 |
| MAE future log(u), constant | .897004 | 1.188199 | **.016203** |

La porte préfixée de rejet ≥80% échoue dans les trois familles (même deux couplages: 79,17%). En particulier le nul constant laisse passer 93,75% des groupes. Le modèle peut représenter un flot exactement constant à u=u0 si c(d_c−D)=a u0, indépendamment du mécanisme véritable. Observer une courbe constante même sans bruit ne permet donc pas, à lui seul, d'identifier D : il existe un état stationnaire du modèle scalaire qui imite une absence complète de couplage. Le résultat constitue un contre-exemple structurel **bien plus important qu'un faible score de calibration**. Pour un prochain banc, l'acquisition complémentaire et la comparaison à des nuls dédiés doivent être qualifiées prospectivement, pas réajustées après consultation de ces résultats. Le comparateur constant est meilleur sur ce témoin, mais ce constat ne valide pas une nouvelle porte de rejet.

## Portes préfixées et verdict

| Porte | Résultat |
|---|---|
| G1 Récupération des références/IC (2/2) | Oui |
| G2 D inverse/IC/admissibilité (2/2) | Oui |
| G3 Rival fixe incorrect, Holm (2/2) | Oui |
| G4 Rejets hors modèle (0/3) | **Non** |
| G5 Extrapolations refusées (2/2) | Oui |
| G6 Invariances, identifiabilité, contrôle solveurs (8/8) | Oui |

**5/6, aucun feu vert pour une fonction automatique universelle.** La bonne spécification du modèle et les étalons qui justifient sa calibration restent des conditions, non des résultats du calibrateur. Il faut étudier séparément les 29 mesures, C1–C8, C7 (falsification) et C8 (observabilité) sur des phénomènes indépendants, puis des données physiques réelles sous interaction et axes déclarés. Une dimension spatiale fixe n'est pas la géométrie d'un signal. Pas de moyenne inter-ancres ni de causalité déduite d'un score.

## Reproductibilité

Fichiers JSON publics : groupes synthétiques individuels DEV/CAL/HELD, fits et bootstraps, prédictions et décisions, scores et critères, audits. Rejouer dans une copie du dossier :

```sh
sha256sum -c MANIFEST.sha256
python run.py selftest
python run.py dev --out replay_dev_new
python run.py held --out replay_held_new --fit replay_dev_new/fit.json --permit REMOTE_PREHELD_EXACT_READBACK_GO
python audit.py
python plot.py
```

Le code impose les manifests de gel et l'égalité du fit. La réserve étant maintenant ouverte, le mot de passe de rejeu ne prétend pas assurer une sécurité cryptographique; la preuve du gel est la sauvegarde relue avant le GO. L'audit indépendant réintègre les 528 trajectoires en u par RK45 (au lieu de DOP853 en ln u), reproduit les 528 inversions par formulation alternative et recalcule agrégats, seuils, tests et décisions : **10 394 assertions**, max erreur log-flot 3,29e−10, max différence D inverse 7,40e−11. Les 6 JSON DEV/CAL/HELD sont également rejoués exactement à l'octet près. Environnement et figure documentés. Tous les résultats sont synthétiques et redistribuables.
