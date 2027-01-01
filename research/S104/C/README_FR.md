# S104-C — Un seuil dimensionnel dépend de l'observable : exemple de résolvantes de marches continues

## Statut

Témoin mathématique et simulation numérique contrôlée, **pas de données physiques réelles ni de validation universelle de TLog**. Le moteur V3.4.5 reste gelé et n'a subi aucune modification. Le référentiel historique 4 reste une hypothèse testable; il n'est pas recalibré en secret. Les quatre estimateurs de géométrie sont conservés séparément, sans moyenne inter-ancres. Ce volet cible l'identifiabilité dimension-flot et ne prétend pas constituer une validation des 29 instruments.

Le protocole et le script ont été scellés avant la première simulation réservée; les graines des trois partitions ne se recouvrent pas. Le fichier `gel.sha256` consigne leurs empreintes initiales. Les résultats détaillés sont synthétiques et publics.

## 1. Modèle stipulé et résultat exact conditionnel

Pour chaque dimension spatiale entière D de 1 à 10, on considère une marche continue sur le réseau entier, avec coordonnées indépendantes. Une coordonnée est la somme de sauts ±1 et éventuellement ±2; les comptes par direction suivent des lois de Poisson indépendantes, de taux déclarés. Dans le régime nominal symétrique, chaque direction et sa direction opposée ont le même taux. Au moins un taux de sauts ±1 est strictement positif par coordonnée. Il s'agit d'un système mathématique stipulé, pas d'une affirmation sur les données du monde réel.

Notons p_D(t) la probabilité de retour à l'origine au temps t. Par indépendance des coordonnées, p_D(t) est le produit des probabilités de retour de chaque coordonnée. Pour une coordonnée symétrique de taux total λ pour les sauts ±1 et μ pour les sauts ±2, inversion Fourier :

```
p_j(t) = (1/(2π)) ∫[-π,π] exp[t(λ(cos θ−1)+μ(cos 2θ−1))] dθ.
```

Comme λ>0, le maximum unique de l'exposant sur un cycle est en θ=0. Son développement est −(λ+4μ)θ²/2 + O(θ⁴); la méthode de Laplace donne p_j(t) ~ [2π(λ+4μ)t]^−1/2. D'où p_D(t) ~ C t^−D/2, avec C>0.

Pour q=0,1,2, définissons la réponse cumulée

```
M_q(T) = ∫[0,T] t^q p_D(t) dt.
b = sqrt(T),          U_q(b) = dM_q(b²)/d ln b = 2 b^[2(q+1)] p_D(b²).
```

Dans ces conditions seulement :

```
U_q(b) ~ 2C b^[R_q−D],          R_q = 2(q+1).

D < R_q : M_q(T) croît comme une puissance positive de T.
D = R_q : M_q(T) croît asymptotiquement comme C ln T.
D > R_q : M_q(T) converge vers une limite finie.
```

Le cas q=0 mesure la durée d'occupation moyenne de l'origine. Le cas q=1 possède une interprétation physique distincte : pour deux copies indépendantes de la marche symétrique, la probabilité de collision aux temps s,t vaut p_D(s+t) par convolution/semigroupe. L'intégrale sur s,t≥0, s+t≤T, égale M_1(T), puisque la mesure de chaque section de la région triangulaire vaut s+t. C'est une **occupation d'intersections attendue**, non une probabilité de non-intersection et non une preuve de transition de phase. Le cas q=2 est un moment pondéré différent (équivalent à deux fois une intégrale de convolutions temporelles sur un simplexe de trois temps), pas une probabilité de rencontre de trois marches.

Ainsi la référence 4 n'est pas arbitraire pour l'observable q=1 (deux temps de convolution), mais elle n'est pas universelle : les mêmes dynamiques et la même géométrie donnent 2 pour q=0 et 6 pour q=2. Changer de q change la question physique; ce n'est pas modifier la dynamique. Le signe conventionnel de TLog est l'opposé du taux de croissance asymptotique de U : pour un rapport d'échelle b2/b1, ln(U(b2)/U(b1)) tend vers (R_q−D)ln(b2/b1) dans le régime asymptotique (à rapport fixé). Ce résultat ne démontre aucune correspondance générale avec chaos, confinement ou criticité au sens thermodynamique. À D=R_q, la dérivée logarithmique U est asymptotiquement constante alors que la réponse cumulée M croît logarithmiquement; distinguer les deux observables importe.

Contexte bibliographique (sources d'auteur, pas de données importées) : Gregory F. Lawler, *Random Walk Problems Motivated by Statistical Physics*, notes, https://www.math.uchicago.edu/~lawler/russia.pdf ; Gregory F. Lawler et Vlada Limic, *Random Walk: A Modern Introduction*, chap. 10, https://www.math.uchicago.edu/~lawler/srwbook.pdf . L'argument de Laplace, le changement de variable et la réponse pondérée ci-dessus sont dérivés directement du modèle stipulé. Les seuils 2 et 4 classiques pour des questions différentes de marches aléatoires sont connus; **aucune revendication de nouveauté mathématique générale**.

## 2. Séparation de la géométrie, de la mesure et de l'échelle

- TRAIN: 30 groupes, D=1,3,5,7,9, six réalisations par dimension, sauts symétriques ±1 et nuages uniformes.
- HELD: 80 groupes indépendants, D=1 à 10, deux mécanismes nouveaux (anisotropie des taux ±1; mélange ±1/±2), quatre réalisations par dimension et famille. Nuages anisotropes et graphes continus lisses injectifs respectivement; ces nuages sont indépendants des observations de retour, ont dimension de support D par construction et ne sont PAS des trajectoires de marche.
- CHALLENGE: 20 groupes, nouvelle dérive sur la première coordonnée. Cette famille est déclarée hors hypothèses symétriques, pas mélange silencieux aux réserves nominales.
- Échelles physiques b=4,8,16,32, temps t=16,64,256,1024. Pour chaque coordonnée et temps, 32 768 tirages de positions terminales indépendantes par comptes Poisson. Ce sont des observations simulées à des temps différents, non les pas chronologiques d'une même trajectoire. Le produit des fréquences est un estimateur fondé sur l'indépendance stipulée; la fréquence brute du retour simultané en D dimensions n'a pas été mesurée par ces tirages factorisés.
- 2 800 cellules coordonnée/temps, soit 91 750 400 tirages de positions par coordonnée. Les pentes observées sont calculées à partir des comptes simulés, jamais par substitution d'une valeur d_est à D. Oracle Fourier séparé (grilles 16 384/32 768, Bessel i0e dans les cas symétriques ±1). Aucun simulateur réel ou acquisition externe revendiquée.
- Deux budgets géométriques 256 et 768 points, indépendants du budget des retours et de b. Levina–Bickel natif, TwoNN natif, leurs variantes F3 Theiler=0 sur nuages sans chronologie. F3 plafonne à 420 points, standardise les colonnes; sa métrique n'est pas supposée équivalente à la native.
- Comparaison des modèles de pente R−d avec R=2,3,4,5,6,8, ancres individuelles ou D connu, références ajustées sur TRAIN seul lorsque pente fixée −1, régression affine TRAIN seule, comparateur physique 2(q+1)−D et oracle Fourier diagnostique des tailles finies.
- Bootstrap par groupe HELD séparément dans chaque famille (2 000 rééchantillonnages); les trois valeurs de q sont issues des **mêmes observations** et ne constituent pas trois réplications indépendantes. Les comparaisons de portes préétablies sont conjointes (toutes doivent passer); les IC95 par contraste ne sont pas un intervalle simultané universel. Aucun test de multiplicité généralisé ni puissance sur des domaines externes n'est revendiqué.

## 3. Résultats réservés

Erreur absolue moyenne de la pente sous les 80 groupes HELD (plus faible = mieux). D connu:

| Observable | R=2 | R=4 | R=6 |
|---|---:|---:|---:|
| q=0 | 0,0605 | 2,0381 | 4,0381 |
| q=1 | 1,9619 | 0,0605 | 2,0381 |
| q=2 | 3,9619 | 1,9619 | 0,0605 |

La pente asymptotique calculée à D connu a une MAE 0,0528 en HELD anisotrope et 0,0682 en HELD sauts mixtes. L'oracle de tailles finies donne respectivement 0,0452 et 0,0640. Les petites différences ne sont pas des preuves de supériorité physique.

La pente mesurée, pour q=1, est proche de zéro aux huit groupes de D=4 (moyenne de valeur absolue 0,0349 et 0,0372 selon famille); idem autour de 2 pour q0 et 6 pour q2. Ces seuils sont connus a priori par le théorème conditionnel, et non découverts par un ajustement libre.

Les estimations géométriques indépendantes sont disponibles dans 1 040/1 040 cas. Pour q=1 et n=768, LB natif fixé R4 donne MAE 0,6847; la calibration de R avec pente −1 donne 0,5553; l'affine TRAIN seule 0,2061. Le comparateur physique D,q connu reste supérieur (0,0605); ni un estimateur ni sa calibration ne récupèrent la dimension physique parfaitement. La référence ajustée par LB natif avec pente fixée est 1,451 / 3,451 / 5,451 selon q. Les racines du modèle affine ajusté sont 2,007 / 3,639 / 5,272 : ce ne sont pas les références physiques; le biais de mesure change le résultat. En passant de n=256 à n=768, le signe de TwoNN F3 autour de 4 change sur 2/80 groupes et la différence de dimension moyenne absolue est 0,410. Le flux physique n'a pas changé.

CHALLENGE: sous dérive déclarée, la pente asymptotique nominale a MAE 1,2140 contre 0,0574 pour l'oracle Fourier qui intègre la dérive. Pour q=1, R2 a erreur 0,7860, donc bat R4 malgré la même géométrie : **préférer une référence dans un modèle invalide ne révèle aucun nouveau seuil physique**.

Autre contre-exemple exact : si un gain instrumental caché multiplie la mesure p_D(t) par t=b², U_0 devient identique à U_1 en l'absence d'une calibration indépendante. Cette égalité n'est pas une découverte prédictive; c'est une non-identifiabilité de l'exposant si le gain est inconnu. C8 doit demander la déclaration des unités et de la réponse mesurée, C7 doit tester la symétrie et le modèle de diffusion avant interprétation.

## 4. Portes figées

- G1: R4 pour q1 bat les cinq autres références dans les deux familles HELD, avec marge et IC préétablis. PASS.
- G2: R2/q0 et R6/q2 battent R4 dans les deux familles HELD. PASS.
- G3: calibration TRAIN de LB natif n=768 améliore R4 sous q0 et q2, sans être un nouveau seuil physique. PASS.
- G4: LB natif n=768 affine calibré doit battre ou égaler le comparateur physique pour tous q et les deux familles. **FAIL**, malgré couverture 100%.
- G5: identités de pentes et alias instrumentaux, séparation de n et retour, bornes de comptage, concordance indépendante Fourier/Bessel vérifiées. PASS pour les contrôles construits (aucune preuve externe).

**Décision**: conserver TLog original comme hypothèse; recommander une référence déclarée/calibrée par observable et contrat métrologique, pas un changement automatique du 4. Aucun changement logiciel de V3.4.5 justifié. Le modèle symétrique, l'indépendance et les taux sont stipulés; les données synthétiques ne prouvent pas l'applicabilité à d'autres systèmes. La forme logarithmique au seuil provient ici de l'intégration d'une loi de retour, pas d'une quelconque dimension estimée qui doit valoir 4.

## 5. Reproductibilité

Python, NumPy et SciPy; aucune donnée humaine ni téléchargement de données. Utiliser le fichier V3.4.5 publié et vérifier SHA-256 via `protocol.json`. Installation des dépendances scientifiques selon l'environnement du monolithe. Exécution :

```sh
sha256sum -c gel_local.sha256
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python run_s104c.py --monolith /chemin/TLog_V3_4_5_Universel_Candidate.py --output resultat_neuf.json
python audit_s104c.py resultat_neuf.json
cmp results.json resultat_neuf.json
```

Les noms de fichiers de sortie doivent être nouveaux; aucun fichier n'est écrasé. `gel.sha256` conserve les chemins de scellement originaux; `gel_local.sha256` conserve les mêmes empreintes sous des chemins autonomes relatifs au dossier extrait. Les résultats contiennent les fréquences, les taux, les dimensions estimées (valeurs et statuts), les paramètres TRAIN, les erreurs et les portes. `audit_s104c.py` recalcule les 3 365 contrôles indépendants par une autre formule des pentes, les ajustements par moments centraux, les dénominateurs et MAE. Les 10 400 assertions internes du simulateur incluent les vérifications analytiques du modèle; compter ces assertions ne représente pas la puissance scientifique. Les journaux de rejeu donnent le détail.

Rejeu intégral exécuté dans le même environnement avec deux fichiers de sorties distincts : résultats et journaux identiques à l'octet près. SHA-256 des deux résultats : `9b49b6db872dd99e352ac1b401ca1482c43fc67f17499e4a9cb7f9da04d80829`. Ce contrôle ne garantit pas l'identité binaire entre architectures ou versions de bibliothèques. Le graphique `S104_C_flux.png` (et SVG) visualise les résultats gelés; son script est également livré, sans nouvelle analyse confirmatoire.
