# S80-D — Quatre, logarithme et référence physique conditionnelle

## Conclusion

Le test contrôlé confirme une interprétation **canonique et conditionnelle**, non une nouvelle loi universelle. Pour un champ scalaire gaussien en dimension spatiale D, le coefficient canonique de φ⁴ varie comme b^(4−D), où b=L₂/L₁ est un rapport de longueurs sans dimension. Le TLog original, appliqué à **D spatial**, est l'opposé du logarithme de cette variation. Il n'est pas une dimension fractale estimée. S80-D utilise ce coefficient **dans** la loi génératrice : retrouver 4 vérifie le comportement prédit d'un modèle spécifié, sans constituer une découverte indépendante de 4.

Lorsque le couplage court à D=4, le TLog canonique vaut zéro mais le couplage varie. La nouvelle loi génératrice φ⁶ donne un coefficient canonique 6−2D (seuil 3). Ce contre-exemple rappelle qu'aucun seuil commun n'est assuré hors d'un mécanisme spécifié. Le monolithe V3.2.5 et la théorie originale restent gelés.

## Protocole

- 160 groupes DEV, 320 nouveaux groupes HELD (80 par famille : quartique faible, quartique fini, nouvelle correction cubique de la beta, sextique faible). 5 dimensions prescrites D=2,3,4,5,6; 16 groupes indépendants par famille et D. Ratios d'échelle DEV 1,25/1,5/2/3 et HELD 1,125/2,5/4/8. Un groupe porte quatre mesures corrélées, pas quatre groupes indépendants.
- Couplage positif intégré numériquement DOP853 : d ln(g)/dt=λ−g−c g², t=ln b; λ=4−D (quartique) ou 6−2D (sextique). c=0 sauf famille de transfert cubique c∈[0,4;1,2]. Normalisation pédagogique a=1, pas un calcul physique à tous les ordres.
- Mesure synthétique log(g0) bruitée une fois (σ=.02), et mesure bruitée indépendante à chaque échelle. Cible log(g0 mesuré/g(b) mesuré). Les candidats partent exclusivement de g0 observé pour prédire la suite. En parallèle, échantillons indépendants d'une densité de Gibbs locale exp(−x²/2−g x^p/p), 8192 tirages acceptés par échelle (10 485 760 tirages HELD, non-groupes), réponse mesurée E[x²]. La réponse est prédite par quadrature à partir de g prédit, sans utiliser les mesures de fluctuation pour l'ajustement. Il s'agit d'un proxy 0D de réponse, **pas de simulation d'un champ physique ni de susceptibilité Ising**.
- Références fixes 2/4/8 et forme log/linéaire/sqrt à pente infinitésimale identique; coefficient canonique fixé, aucun terme libre redondant avec ln b. Référence libre estimée uniquement sur DEV faible r≈3,999313. Alternatives non linéaires comparées avec un seul paramètre a∈[0,4] par candidat, fit sur DEV fini (a_log,r4≈.987995; r2 et r8 atteignent respectivement les bornes 0 et 4). Candidat sextique réf3 vs réf4 avec multiplicité 2 identique. On conserve les 16 candidats, pas de sélection post-réserve.
- 20 480 prédictions HELD. Tests appariés sur pertes moyennes des groupes : bootstrap 10 000, permutation signée 19 999, Holm sur 11 comparaisons. Marges 0,02 tension et 0,001 réponse. G1–7 sont prédictifs dans le modèle ; G8 et G9 sont contrôles synthétiques ciblés ; G10 est une vérification algébrique et numérique, non un test d'efficacité.

## Résultats HELD

| Famille | Modèle | MAE tension | MAE fluctuation |
|---|---|---:|---:|
| weak | canonical_r2_log | 2.247266 | 0.016731 |
| weak | canonical_r4_log | 0.020976 | 0.012198 |
| weak | canonical_r8_log | 4.502448 | 0.220977 |
| weak | canonical_free_log | 0.020924 | 0.012196 |
| weak | canonical_r4_linear | 2.144386 | 0.089249 |
| weak | canonical_r4_sqrt | 0.739724 | 0.035206 |
| finite | canonical_r4_log | 0.279739 | 0.040037 |
| finite | nonlinear_r4_log | 0.022477 | 0.009481 |
| finite | nonlinear_r2_log | 1.972488 | 0.134547 |
| finite | nonlinear_r8_log | 1.739516 | 0.209528 |
| finite | nonlinear_r4_linear | 1.207772 | 0.028909 |
| finite | nonlinear_r4_sqrt | 0.441874 | 0.018261 |
| cubic | canonical_r4_log | 0.314600 | 0.045339 |
| cubic | nonlinear_r4_log | 0.069113 | 0.015081 |
| sextic | canonical_r4_log | 2.253674 | 0.011748 |
| sextic | sextic_ref3_log | 0.020710 | 0.011598 |
| sextic | sextic_ref4_log | 2.250781 | 0.034370 |
| finite D=4 | canonical_r4_log | 0.143676 | 0.021621 |
| finite D=4 | nonlinear_r4_log | 0.018910 | 0.009644 |


Toutes les onze comparaisons prédéfinies franchissent les marges et Holm (p=.00055) ; le quantile minimal possible du test Monte-Carlo est explicite, donc aucune p-valeur extrapolée. La référence fixe 4 est meilleure que 2/8 dans le système quartique par construction de l'opérateur, mais ne distingue pas 4 exact de la référence libre proche (celle-ci a une erreur légèrement inférieure). À D=4, les trois formes du TLog canonique donnent toutes zéro, ce qui ne distingue pas la forme logarithmique. Les modèles non linéaires améliorent la prédiction de la tension et la réponse locale en transfert, sans démontrer que ce comportement généralise à un champ réel.

| Groupe de porte | Comparateur → candidat | N | Gain MAE | IC95 % apparié | Holm | Réussite |
|---|---|---:|---:|---:|---:|---|
| G1 | canonical_r2_log → canonical_r4_log | 80 | 2.226290 | [2.220610; 2.231736] | 0.00055 | oui |
| G1 | canonical_r8_log → canonical_r4_log | 80 | 4.481472 | [4.476758; 4.485803] | 0.00055 | oui |
| G2 | canonical_r4_linear → canonical_r4_log | 80 | 2.123409 | [1.834957; 2.411794] | 0.00055 | oui |
| G2 | canonical_r4_sqrt → canonical_r4_log | 80 | 0.718748 | [0.618369; 0.817731] | 0.00055 | oui |
| G3 | canonical_r4_log → nonlinear_r4_log | 80 | 0.257262 | [0.198670; 0.319657] | 0.00055 | oui |
| G3 | nonlinear_r2_log → nonlinear_r4_log | 80 | 1.950011 | [1.887984; 2.010170] | 0.00055 | oui |
| G3 | nonlinear_r8_log → nonlinear_r4_log | 80 | 1.717039 | [1.488672; 1.944716] | 0.00055 | oui |
| G4 | canonical_r4_log → nonlinear_r4_log | 80 | 0.245487 | [0.193343; 0.302446] | 0.00055 | oui |
| G5 | canonical_r4_log → nonlinear_r4_log | 16 | 0.124766 | [0.094250; 0.154833] | 0.00055 | oui |
| G6 | sextic_ref4_log → sextic_ref3_log | 80 | 2.230071 | [2.225030; 2.234692] | 0.00055 | oui |
| G7 | canonical_r4_log → nonlinear_r4_log | 80 | 0.030556 | [0.022954; 0.038567] | 0.00055 | oui |


- G8 (C7, modèle nul particulier de couplage constant avec bruit gaussien calibré) : 8/200 fausses alertes sur 4 mesures, intervalle de Wilson 2,04–7,69 %. Cela ne valide ni tous les nuls ni les détecteurs existants.
- G9 (C8, uniquement un contrôle de mesure indépendante sur étalon connu avec erreur gaussienne connue) : 187/200 mesures propres acceptées, 0/200 alias d'un gain 1,35 acceptés. Ne certifie pas un diagnostic automatique de l'observabilité.
- G10 : 20 identités canoniques et 12 calculs marginaux, erreurs numériques maximales 8,88e−16 et 1,17e−14. À D=4, T_obs=ln(1+g0 ln b)>0 dans le modèle à c=0, malgré TLog=0. Il s'agit d'une vérification, pas d'un résultat de prédiction physique.
- Les 29 champs, la géométrie des ancres et les classes dynamiques n'ont pas été calculés ici : les tirages locaux sont indépendants et non ordonnés, et les estimateurs ne fournissent pas D spatial. On ne reconstruit pas d_eff a posteriori à partir du couplage pour faire coïncider le modèle.

## Fausse identification de la référence (supplément structurel pré-HELD, hors portes)

Posons q=Δ ln Q et s=Δ ln L. Avec T_r=q−r s, la matrice [T_r,s] est [q,s] multipliée à droite par une matrice triangulaire de déterminant 1. Tout modèle βT_r+γs est exactement βq+(γ−rβ)s. Le paramètre γ libre compense n'importe quelle référence et les prévisions restent égales pour de nouvelles observations. À échelle fixe s=s0, un intercept libre suffit à compenser. Dans un exemple rationnel de six observations arbitraires (sham_reference.py), SSE exact 712/65 pour r=2,4,8 avec s libre; SSE exact 4064/105 à s=2 avec intercept. Une régression Ridge λ=1 change pourtant arbitrairement le premier SSE (11,2292 / 13,5226 / 18,3543), parce que la pénalité n'est pas invariante au changement de coordonnées. Ce n'est pas une preuve de la référence 2. Cette ambiguïté est évitée dans les comparaisons primaires S80-D par coefficient et échelle fixés, pas par une métrique plus compliquée.

## Intégrité, audit et reproduction

Le protocole et le code initiaux R0 ont été conservés. Avant la réserve, R0a a réparé uniquement la quadrature quand g>4 (cas des modèles mal spécifiés), en conservant exactement toutes les entrées DEV et les valeurs ajustées. Aucun seuil ni paramètre nouveau. Voir PREHELD_AMENDMENT.md et le diff. Le préfit a été scellé et relu intégralement avant GO. Données réservées, paramètres et résultats reproductibles sans téléchargement ni monolithe, uniquement NumPy et SciPy. Les fichiers de SHA du gel R0a et de l'ajustement s'appliquent aux chemins actifs; R0 pré-DEV est documenté sous PRE_DEV_R0.sha256 avec noms archivés et les deux jeux DEV identiques.

Audit indépendant : **134,806 assertions** (pas des groupes expérimentaux), toutes réussies. L'audit reconstruit les tirages de fluctuation et vérifie leurs empreintes, les prédictions et statistiques, ainsi que la vérité ODE par solveur différent/solution fermée. Ecart max log vérité 4.24e-11, prédiction tension 1.78e-15. Ecart max de quadrature sur toutes les variantes 0.00106237; sur la comparaison primaire de fluctuation 1.55645e-05. Ces écarts restent documentés sans recalibrer les portes. Huit fichiers (2 DEV, 6 HELD) relus exactement à l'octet près.


Rejeu dans un dossier isolé :
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c MANIFEST.sha256
sha256sum -c FIT_FROZEN.sha256
python run_s80d.py dev --output dev_replay_new
python run_s80d.py held --output held_replay_new --fit dev/fit.json
python audit_s80d.py
python sham_reference.py
```

Comparer les JSON à dev/ et held/. Le script d'audit lit les sorties originales et écrit audit.json ; exécuter dans une copie pour préserver le manifeste.

## Portée scientifique

Cette campagne formalise une possibilité de lien avec les changements d'échelle physiques: une grandeur de tension canonique ne décrit pas le flot du couplage au-delà de l'approximation linéaire. Même référence, même dimension spatiale et signe identique ne suffisent pas à conclure sur le confinement, la criticité, la stabilité ou le chaos. L'expérimentation décisive ultérieure devrait mesurer indépendamment la réponse d'un système au changement d'échelle (par exemple une simulation de champ ou des observables physiques sur de nouveaux systèmes), au lieu de supposer que le couplage obéit à la beta utilisée ici. La dimension effective estimée ne doit pas être définie à partir de la réponse à prédire. Les sources et la dérivation sont dans SOURCE_D.md.
