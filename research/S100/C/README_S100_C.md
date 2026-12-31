# S100-C — 29 estimateurs, signatures et observables physiques séparées

Contrat : une nouvelle acquisition Ising ferromagnétique périodique au βc déclaré, D=2,3,4,5, quatre tailles nouvelles par D (2 DEV/1 CAL/1 HELD). Six chaînes distinctes C0–C5 par cellule, 1536 observations. Trois couples prédiction→cible (C0→C3, C1→C4, C2→C5) indépendants comme réalisations Monte Carlo, mais les couples d'une cellule partagent D,L,βc. Regrouper les erreurs *par cellule*, pas les dimensions. Les flux E, M, facteur de structure au k minimal sont mesurés aux préfixes 128,256,512. Les moments de la chaîne cible complète donnent séparément U (Binder), ξ_L/L, log g4 ; ces derniers sont mesurés indépendamment de la chaîne prédictrice, mais dérivés d'observables dépendantes. Qualification minimale ESS30 sur E, M², structure (par chaîne estimée dans A); statut par cible positif/finis, U négatif reste une mesure possible. Aucun HELD réutilisé de S99. Tout temps déclaré est un nombre de grappes Wolff (cadence différente selon D); ce n'est pas une horloge physique. Les 29 champs issus d'une trajectoire d'échantillonnage ne sont pas 29 dimensions spatiales ou 29 preuves indépendantes. Huit groupes d'entraînement DEV, quatre CAL, quatre HELD aux tailles plus grandes. Pas d'optimisation du modèle par CAL ni HELD.

Moteur V3.4.2 congelé, SHA-256 950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06. F3 qualifie les 29 champs pour les trois flux et les trois préfixes. 48 profils, 432 batteries, 12 528 valeurs/statuts. La cible est autre réalisation complète, jamais une fenêtre incluse dans les features. Les champs d'une famille H8 C2/C3/C5/C6, un champ individuel (29 variantes), H8 C1/C4 proxies (étendue/variation locale/variance/susceptibilité/autocorrélation d'algorithme), tous les 29 champs et les variations signées entrent séparément. La représentation PAIR_SIGN utilise seulement les produits des signes des variations macro−micro, pour toutes les 378 paires de 28 champs numériques dans chaque flux et pour 28 comparaisons de signe du même champ dans chaque paire de flux, avec indicateurs de non-disponibilité; pas de moyenne de dimensions hétérogènes. Un produit de signes encode une dépendance entre réponses observées, non une interaction causale ni une information nouvelle. C7/C8 transversales. Aucune reclassification de l'original.

## Comparateurs et qualification

Ridge α10 et ExtraTrees 64 arbres, 5 niveaux, feuilles min3, seed100019. Modèles figés sur DEV. META 4 colonnes (D,L,lnL,température relative constante ici), BASE109 (statistiques physiques simples brutes par flux/fenêtre, corrélations, χ, moments, U, ξ/L, log g4 du préfixe). BASE+29 649 colonnes, SIGN1153, PAIR_SIGN3589; les estimands et leurs statuts sont conservés dans les sorties. Les imputations servent uniquement au modèle prédictif et sont accompagnées de disponibilité pour les champs, pas de remplacement des mesures exportées. Le comparateur direct même budget utilise la définition physique à 512 observations de la chaîne source, sans entraîner de modèle, avec support commun exact si log g4/ξ ne sont pas disponibles. Calcul de MAE naturel (différentes unités) **séparé par cible** : aucun score omnibus. Les paires d'un même D/L ne sont pas des réplications physiques autonomes. Les portes sont uniquement des critères de gain descriptif avec couverture (≥9/12 couples, ≥3/4 cellules et gains par paire de 3 cellules). Toutes les tailles HELD hors domaine DEV conditionnel à D; il n'y a pas de confirmation opérationnelle ni de falsification universelle de la formule T_log.

Le CAL pré-HELD est gelé et ses prédictions sont vérifiées égales à celles du calcul qui incluait ensuite HELD. Les 29 duels individuels, les familles, les interactions et toutes les portes restent visibles; pas de choix des meilleurs résultats après ouverture.

## Résultats prédictifs, cibles non fusionnées

Couverture : **24/24 DEV, 12/12 CAL, 12/12 HELD** pour chacune des mesures. Quatre cellules HELD, non douze conditions physiques. Le tableau comporte les erreurs absolues moyennes sur cellules à coût comparable :

| Cible | Modèle | CAL BASE | CAL BASE+29 | HELD BASE | HELD BASE+29 | HELD SIGN | HELD PAIR_SIGN | HELD direct physique |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| U | Ridge |0,012796|0,014593|0,031316|0,043575|7,57×10⁸|7,45×10⁹|0,019584|
| U | ET |0,014463|0,017410|0,025817|0,030950|0,040507|0,045113|0,019584|
| ξ/L | Ridge |0,032175|0,044427|0,098611|0,037734|1,35×10¹⁰|6,66×10⁹|0,032503|
| ξ/L | ET |0,032266|0,051761|0,048455|0,062514|0,067864|0,070610|0,032503|
| ln g4 | Ridge |0,207757|0,171637|0,458986|0,175737|3,44×10¹⁰|1,93×10¹⁰|0,115214|
| ln g4 | ET |0,159010|0,202038|0,232141|0,260024|0,285951|0,310606|0,115214|

Les 29 réduisent fortement la MAE descriptive Ridge de ξ/L et ln(g4) face au seul modèle BASE (respectivement ≈61,7 % et 61,7 % de réduction relative d'erreur en HELD), mais ET ne reproduit aucun de ces deux gains, et le comparateur direct est meilleur que BASE+29 sur les trois cibles et deux modèles. Pour Binder, BASE+29 est inférieur. C2/C3/C5/C6 n'offrent aucune porte conjointe ; des gains isolés (ξ/L Ridge avec C5 .02762 et C3 .02857, inférieurs à .03250 direct) ne se reproduisent pas avec ET. Aucun champ individuel ne franchit la porte conjointe. **0/36 portes par cible, 0/108 au total.** Les 29 comparaisons individuelles par cible sont descriptives, sans p-valeur/multiplicité calibrée. Nombre de champs individuels où la MAE se réduit vs BASE, Ridge/ET : U 15/29 et 25/29 ; ξ/L 17/29 et 27/29 ; ln(g4) 16/29 et 0/29. Cela n'est ni un classement stable ni une preuve d'absence d'information, et ne doit conduire à aucune sélection automatique. Les résultats BASE_SIGN et PAIR_SIGN Ridge sont des défaillances numériques observées, non cachées, analysées séparément sans réajustement.

CAL et HELD utilisent les coefficients issus exclusivement de DEV. Le CAL isolé améliore ln(g4) dans Ridge seulement, tandis que les variantes signées, Binder/ξ+29 et ET se détériorent. L'amélioration Ridge du log-g4 par 29 champs reproduit la direction du gain S99, **mais** l'échec de réplication par ET persiste; ne pas agréger S99/S100 ni considérer D comme découvert. Comparateur direct physique testé sur les mêmes douze couples et même budget de 512 observations.

### Défaillance de précision identifiée, préservée

Le diagnostic **post hoc** n'a pas modifié une ligne des calculs préenregistrés. Il réexécute les mêmes six régressions Ridge SIGN/PAIR_SIGN, vérifie leurs prédictions identiques bit à bit, examine les colonnes de StandardScaler, et localise l'amplification. La différence S_kmin / MaxLyapunov / 512−256 n'a qu'une dispersion de 2,3245006894×10⁻¹⁷ en DEV (min −6,94×10⁻¹⁷, max 3,47×10⁻¹⁷), c'est-à-dire des résidus au voisinage de l'arrondi des calculs, tandis qu'en HELD elle atteint 0,0147130606. La standardisation donne max |z|=6,3295574117×10¹⁴. Sur log-g4, coefficient Ridge signé −0,0006521066, contribution absolue jusqu'à 4,127546135×10¹¹ ; cela explique une grande partie de l'échec. Des variations presque nulles au support d'apprentissage ne doivent pas devenir des axes de prédiction extrapolés par une division par un écart-type quasi nul. Ce résultat rend particulièrement urgente une qualification de la résolution des **dérivés** (C8), par exemple refuser une variation non résolue au support d'entraînement et signaler hors-support à l'évaluation. Ce serait une nouvelle version à valider sur une réserve indépendante, non une correction a posteriori sur HELD. Aucune valeur absurde n'a été remplacée, aucune porte modifiée. L'ensemble POSTHOC_NUMERICAL expose les colonnes et contributions sans prétendre que MaxLyapunov défectueux est une dimension spatiale (il est un estimateur algorithmique sur cette horloge).

## Identité de couplage, non-indépendance des critères

Par définition, pour U>0 et ξ/L>0, ln g4 = ln 3 + ln U − D ln(ξ/L). Deux termes signés peuvent se compenser. Contrôle secondaire préfixé avant HELD, non modification de modèle : pour les 12 couples source macro−cible, identité numérique à résidu maximal 9,16×10⁻¹⁶, termes opposés dans 11/12, contribution absolue de ξ/L plus grande dans 11/12. Sur les changements de taille CAL→HELD par chaîne cible appariée, résidu maximal 8,33×10⁻¹⁶, termes opposés 9/12, contribution ξ/L plus grande 10/12. Trois erreurs de prédiction ne représentent pas trois validations indépendantes. Les estimations ont été entraînées séparément, sans contrainte de cette identité. Le résidu algébrique absolu moyen des trois sorties compatibles positives est .11589 pour BASE Ridge, .21505 pour BASE+29 Ridge, .11298 et .11281 respectivement pour ET. Ce diagnostic de cohérence est descriptif, pas un nouveau score. Ne pas convertir ce désaccord en verdict physique ou "corriger" les prédictions avec leur cible.

## Atlas signé et qualification observationnelle

Les 9 396 entrées de l'atlas des tailles physiques adjacentes et les atlas des préfixes contiennent les valeurs individuelles, changements de type/statut et deltas par champ/flux, jamais une moyenne des dimensions. Sur la tranche CAL→HELD, **33 751 paires de champs numériques à changements non nuls**, dont 16 658 oppositions de signe (49,35 %). Même champ à travers flux distincts : 1 251 oppositions parmi 2 682 comparaisons. Parmi 2 753 changements de signe comparables à la variation de la cible indépendante, signes concordants avec U : 1325; ξ/L : 1307; log(g4) : 1484. Les paires sont algébriquement dépendantes; aucun seuil confirmatoire ni interprétation de cascade. Ce n'est pas un test de causalité, et les tailles L sont des systèmes distincts.

C7 : 76/76 substituts IAAFT répondent seulement au contrôle marginal et spectral numérique. Les nombres de champs dont l'observé est extérieur à la min/max des 19 substituts sont 1,6,12,11 sur 27 comparables pour D2,3,4,5 respectivement; il ne s'agit pas de rejets simultanés du modèle de physique. Les nulls ne reproduisent pas nécessairement la simulation Wolff, les échelles physiques, ni les dépendances conjointes; aucune annonce de significativité.

C8 acquisition (quatre cellules M macro : n512, mêmes durées algorithmiques entre décimé n256 et original, pas de conservation de bande) :
- les quatre gaps refusent tous les 29 champs;
- parmi 108 valeurs numériques comparables, la décimation en modifie 98, permutation de l'ordre 98, quantification 99 et inversion du signe 4. Aucun nouvel état physique, simplement une représentation modifiée;
- en macro n512, 26 valeurs numériques disponibles communes native/F3 par D, 23 noms avec même unité et label d'estimand, seulement 5 égalités numériques exactes dans chaque D. Ne pas confondre les moteurs ni leurs estimands.

## Extension distincte D4 L20

Le protocole d'extension, gelé avant lecture et sans modification du cas primaire, teste un seul système supplémentaire à D4 L20. La cellule agrégée S100-A refuse la qualification (deux chaînes source ESS_E<30, 28,51 et 24,90). Trois couples de cibles séparées sont individuellement estimables selon le statut par cible ; cela ne valide pas la cellule. Direct MAE U=.12627, ξ/L=.04478, log(g4)=.16398. BASE→29 Ridge U .04955→.09423, ξ/L .15514→.07174, log(g4) .60617→.60599 ; ET U .02913→.02486, ξ/L .00989→.04253, log(g4) .13721→.18025. Cette cellule unique ne certifie aucune extrapolation ou loi physique. Pas de seuil nouveau ni refit sur L20.

## Reproduction

17 988 assertions indépendantes passées, six sorties primaire HELD/analyse rejouées exactement avec 3→2 workers, trois fichiers extension avec 2→1 worker. Six contrôles supplémentaires d'identité CAL isolée vs CAL après ajout de HELD (prédictions et scores strictement identiques), identité mathématique et diagnostic numérique reproductibles. Toutes les données de résultats et de replay sont incluses. Exécuter depuis un dossier séparé de même arborescence, avec S100-A complet et V3.4.2 d'origine au chemin relatif : 

    sha256sum -c PRE_EXECUTION.sha256
    python run.py dev --workers 2
    python run.py cal --workers 2
    python cal_only.py
    python run.py held --workers 3
    python run.py replay --workers 2
    python extension.py --workers 2
    python extension.py --workers 1 --replay
    python audit.py
    python audit_cal_identity.py
    python posthoc_numerical.py
    python tables.py

Les manifestes FREEZE et HELD_ORIGINAL ont conservé l'empreinte exacte des données avant et après HELD. Rejouer dans une copie pour ne pas écraser la preuve originale. ALL_SCORES.csv et SIMPLE_COMMON_SUPPORT.csv permettent la lecture humaine exhaustive des scores, sans sélection a posteriori. L'archive de ce volet n'inclut pas de données humaines ; aucune modification du monolithe ou du texte théorique original.
