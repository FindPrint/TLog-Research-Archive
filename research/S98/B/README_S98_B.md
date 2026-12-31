# S98-B — Le flot local : conditions de validité, calibration et falsification

**Conclusion** : le flot scalaire de Bernoulli possède un théorème mathématique exact sous hypothèses. Le présent banc permet de retrouver la référence 4 quand elle est imposée par le générateur *et* quand les grandeurs observées respectent les hypothèses. Le même banc retrouve tout aussi fidèlement 3 ou 5 quand ce sont les références du générateur. Il révèle aussi qu'une dépendance statistiquement forte à D ne suffit pas à valider la forme du flot, le point critique, ni la dynamique physique.

## Contrat mathématique et limites

Soit ℓ = ln(b/b₀), b,b₀ > 0, avec s > 0, a > 0, u₀ > 0, D et R constants, et k=s(R−D). L'EDO autonome posée est u' = ku − au². La transformation v=1/u donne v' = a−kv. Pour ℓ≥0,

- k≠0 : u(ℓ) = [exp(−kℓ)/u₀ + a(1−exp(−kℓ))/k]⁻¹.
- k=0 : u(ℓ) = u₀/(1+au₀ℓ).

T=s(D−R)ℓ = −kℓ. Pour b>b₀, s>0 et a>0, la solution positive décroît asymptotiquement vers zéro en puissance b/b₀ si D>R; décroît logarithmiquement si D=R; converge vers k/a si D<R. Cette classification est une propriété du modèle posé, non une équivalence avec un chaos, une divergence de l'amplitude observée ou une classe physique arbitraire. L'équilibre nul reste une solution séparée; a=0 et s≤0 sortent des hypothèses annoncées. « Wilson–Fisher » désigne ici au mieux l'analogie d'une approximation à un couplage près de la dimension critique; le flot réel peut inclure d'autres termes ou couplages. Par ailleurs, les trois cas concernent un changement de branche asymptotique, non trois bassins coexistants pour un même k sur u>0.

À D fixé, seul k=s(R−D) est identifiable depuis le flot, même si a et u₀ sont connus. Pour tout s'>0, R'=D+k/s' produit exactement le même chemin. Ajouter la même constante c à D et R conserve également k. Une calibration numérique précise ne peut lever ce défaut structurel. Changer les unités de u par le facteur c>0 conserve k mais transforme a en a/c. Un décalage de l'instrument, au contraire, déforme généralement la famille de modèles.

Si D varie avec ℓ, v'=a−k(ℓ)v et la solution exacte générale est v(ℓ)=exp(−K(ℓ))[v(0)+a∫₀^ℓ exp(K(t))dt], K(ℓ)=∫₀^ℓ k(t)dt. L'intégrale conditionnelle T=−K préserve le signe local et les compensations, mais le flot dépend aussi du chemin à travers l'intégrale de exp(K(t)); une même valeur terminale de T ne suffit donc pas à déterminer u. Une dynamique en échelle n'est pas nécessairement une dynamique temporelle.

## Expérience préenregistrée locale

Le protocole `PROTOCOL.md` est écrit et haché avant la génération des données. Sept mécanismes, chacun avec 48 blocs d'entraînement par D=1,2,4,6,8,10 et deux réserves de 32 blocs chacune avec D=3,5,7,9 (horizon court et long), soit 784 blocs indépendants au sens du générateur. Les points à l'intérieur d'un bloc ne sont pas des réplications indépendantes. Les u₀ sont connus; le bruit lognormal σ=.015 s'applique seulement aux points suivants. L'évaluation longue dépasse l'horizon entraîné. Les étiquettes D sont observables et indépendamment déclarées dans ce modèle synthétique.

Onze modèles ajustés sur A exclusivement, avec log-résidus : Bernoulli R libre, R=2/3/4/5/8, exponentiel, flot cubique, k polynomial libre, k constant, et u constant. 840 rééchantillonnages de blocs stratifiés par D, 2 786 permutations entières des étiquettes D sur les réserves. IC percentile exploratoires conditionnels à la forme, sans démonstration de couverture pour un modèle mal spécifié. Comparateurs et seuils gelés dans le protocole.

| Mécanisme vrai | R ajusté [IC95] | RMSE log court | RMSE log long | Meilleur concurrent long (RMSE log) |
|---|---|---:|---:|---|
| Bernoulli R4 | 4,00011 [3,99459 ; 4,00657] | 0,01677 | 0,01502 | k polynomial (0,01502) |
| Bernoulli R3 | 3,00125 [2,99335 ; 3,00681] | 0,01453 | 0,01564 | R3 fixe (0,01571) |
| Bernoulli R5 | 4,99868 [4,99422 ; 5,00499] | 0,01451 | 0,01416 | R5 fixe (0,01422) |
| Cubique R4 | 4,41125 [4,35380 ; 4,46352] | 0,06434 | 0,14715 | cubique (0,01522) |
| k non affine | 6,45192 [6,35453 ; 6,88535] | 0,82541 | 1,72165 | k polynomial (0,01584) |
| D variable | 4,50597 [4,46803 ; 4,53188] | 0,19162 | 0,79670 | R5 fixe (0,63674) |
| Offset instrumental | 4,96383 [4,52863 ; 5,59246] | 0,29298 | 0,82613 | R8 fixe (0,64889) |

R4 nominal seul remplit les cinq critères (intervalle contenant 4, erreur courte/longue, comparateurs). R3 et R5 atteignent le même degré de précision et passent les quatre critères de qualité numérique/prédictive mais excluent 4. Les paramètres du mauvais modèle peuvent être très précisément estimés et néanmoins faux : le flot cubique a bien été construit avec R4, mais l'IC du modèle quadratique l'exclut nettement, en raison de la mauvaise forme de l'EDO. Tous les 840 ajustements bootstrap ont convergé. **Dans les 14 combinaisons mécanisme-réserve, le test de permutation donne p=0,005**, y compris lorsque le modèle quadratique est faux. Ce test peut détecter une dépendance prédictive à D (échangeabilité conditionnelle dans ce plan simulé), jamais certifier l'EDO ou la référence. Sur un corpus réel, la permutation doit préserver les grappes et les facteurs confondants, sinon elle est invalide.

## Suite scientifique

Le test physique doit mesurer D hors de la formule et u par une observable indépendante, à plusieurs échelles physiques b/b₀ avec unités explicites et blocs distincts. Une même série rééchantillonnée ne constitue pas un ensemble de systèmes indépendants. Un point de transition et le couplage ne peuvent être définis par T lui-même. Une validation réelle de cette forme de flot n'a **pas** été effectuée dans ce volet. L'usage de D=4 spatial dans Ising n'est pas interchangeable avec la dimension géométrique d'un nuage. Les modèles concurrents et l'incertitude de référence doivent rester explicites; le test de support et d'identifiabilité doit être antérieur à l'interprétation des coefficients. Aucune fusion dans le monolithe V3.4.2 n'est recommandée à ce stade; préserver l'original théorique.

## Reproduction

Python NumPy/SciPy (versions du calcul : NumPy 2.3.5, SciPy 1.17.0). Depuis ce dossier :
```sh
sha256sum -c MANIFEST.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python experiment.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit.py
sha256sum -c MANIFEST.sha256
```
L'audit numérique compare la solution fermée à solve_ivp (indépendant de la transformation algébrique) sur des trajectoires à k positif, nul, négatif et quasi marginal, et vérifie la structure des résultats et les témoins d'identifiabilité.
