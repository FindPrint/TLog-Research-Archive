# S133-D — Le retour ciblé peut lever une ambiguïté, mais le capteur et la boîte comptent
## Conclusion
Dans ce banc synthétique indépendant, l'acquisition complémentaire ciblée améliore les deux modèles à budget égal de scalaires (1/4 portes conjointes), mais ni les 29 champs ni les signatures n'apportent un avantage général confirmé. Une observation passive de deux banques de relaxation peut être **exactement identique** après un changement de mécanisme ou un changement de capteur. Les signes des 29 ne peuvent alors pas distinguer ces causes. L'intervention ciblée peut rendre la question identifiable dans un catalogue déclaré, mais une erreur de ciblage cachée recrée une fausse certitude. Aucune intégration au monolithe ni validation physique universelle.

## Modèle et références relatives
Le générateur possède deux banques de relaxation à 64 modes, réponse normalisée (P(t)=64^{-1}\sum_j\exp(-t\lambda_j)), avec poids radial continu (k^{D+\beta-1}) sur [1/L,1] et λ_j=λ_min+k_j^a−L^(−a), noeuds de quantile fixés. D est un exposant radial, a un ordre de transport, β un poids de la mesure du retour; ils ne sont pas des dimensions d'immersion estimées. q est l'ordre du moment déclaré, non un coefficient libre ajusté.
Dans la limite continue sans masse, L→∞ et λ_min→0, l'exposant de retour est r=(D+β)/a et le moment d'ordre q est proportionnel à ∫t^q P(t)dt. Il est marginal lorsque r=q+1, soit **D_c=(q+1)a−β**. L'étiquette de classe (puissance, marginal, fini) est fixée par le générateur pour cette limite, pas par F3. **Toutes** les vraies boîtes simulées ont des taux positifs et des moments finis; leur intégrale exacte vaut Γ(q+1) moyenne λ_j^(−q−1). Il ne faut pas confondre une limite théorique marginale et une divergence dans une boîte observée finie.

Les 96 états de banque vérifient cette intégrale contre quadrature indépendante. La borne inférieure du taux λ_min est commune aux deux banques d'un groupe. Par exemple groupe DEV0, λ_min=.06, q=.5 : A r=1.05 (puissance limite), B r=1.5 (marginal), moment fini 5.18887→2.99868. Le temps associé à la borne du support continu 1/.06 reste identique. Les premiers noeuds discrets ont cependant des taux .06919 et .09904 : la vitesse du mode le plus lent **réellement présent** varie en plus. Ces trois grandeurs (taux de retour de support, minimum discret, exposant de retour limite) sont distinctes. Un indicateur CSD ne doit pas être assimilé à r. Le signal gaussien stationnaire a par construction une covariance égale au mélange de retour normalisé (pondération du bruit modal choisie), non une preuve de l'identité sous bruit isotrope général.

## Banc des 29 et acquisition
V3.6.6 candidate gelée SHA 6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca, inchangé. 48 groupes indépendants (12 DEV, 12 CAL, 12 HELD, 12 TRANSFER), chacun comportant les quatre mondes T∈{A,B} (target physique) × S∈{normal,swap} (capteur), conditions initiales et innovations communes pour comparaison appariée. Le target change simultanément D,a,β; aucune attribution causale séparée à un seul de ces paramètres. Le capteur passif observe O=T xor S. RAW reçoit cette banque; RED la réobserve avec innovations indépendantes; PULSE reçoit une réponse ciblée (bruit de lecture indépendant). En transfert, q inédit (.25,.75,1.25,1.75), transport inédit, L=8/12, certains groupes cadence2 et d'autres capteur pulse inversé caché. Ces contextes ne sont pas factoriels; leur comparaison est descriptive et ne sépare pas l'effet de cadence, q et boîte. Les observations quantifiées HELD sont déclarées; aucun étalonnage automatique.

192 mondes, 1 728 batteries demandées, 864 appels F3 après déduplication exacte au sein de chaque groupe, 50 112 slots : 44 174 AVAILABLE_POINT, 1 728 AVAILABLE_CATEGORY, 4 210 NON_ESTIMABLE. Les trois flux ont des préfixes 48/80/128 au même pas déclaré. Les masques d'indisponibilité et les catégories restent séparés; aucune moyenne inter-ancres. Un signal PULSE est une **réponse non stationnaire** à une intervention déclarée, ses 29 descripteurs ne sont pas automatiquement des grandeurs physiques ou CSD. C1/C4 sont proxys directs, C2/C3/C5/C6 les quatre familles historiques, C7 nul apparié, C8 support, C9/C10 candidats métrologie/acquisition.

Comparaison au même nombre de scalaires : RAW seul 128; RAW+RED et RAW+PULSE chacun 256. Le coût réel d'une intervention n'est pas identifié par ce budget. Les prédicteurs voient q, L, cadence et résolution déclarés; aucun D,a,β,r, λ_min, T,S, label, état de capteur ou paramètres vrais. CSD=variance/lag1 (sur PULSE descripteurs seulement); PHYS=retours et bandes pondérées du moment q, ACF/multilag finies (pas extrapolation); BASE ajoute moments, quantiles, dérive, spectre, incréments et descripteurs directs. 214 ajustements LR/ET (15 configurations primaires ×2; 29 ajouts individuels ×2; 63 sous-ensembles non vides C1–C6 ×2). Signes entre échelles et flux, descriptifs; les deux flux n'ont pas forcément le même estimand. Choix CAL seulement, normalisation DEV et masques. Les 63 combinaisons comprennent C1 et C4 directs et les signatures des familles historiques, sans prétendre que les proxys directs certifient une classe physique.

### Résultats réservés
Brier multiclasses (somme/3), 48/48 mondes qualifiés sur HELD et TRANSFER. Chaque groupe de quatre mondes compte une unité indépendante, pas quatre; bootstrap 4 000 groupes, alpha=.05/8 sur quatre contrastes × deux modèles. Les modèles sont évalués sur mêmes mondes et entrées déclarées, sans sélection HELD.

| HELD | LR | ET |
|---|---:|---:|
| RAW BASE |.25247|.22754|
| RAW+RED BASE |.28274|.23053|
| RAW+PULSE CSD (descriptif) |.17478|.14657|
| RAW+PULSE PHYS |.16531|.14061|
| RAW+PULSE BASE |.18933|.15173|
| RAW+PULSE BASE+29 |.22349|.15141|
| RAW+PULSE +29+signes |.21759|.15224|

La porte acquisition RED_BASE→PULSE_BASE passe conjointement : gain LR .09341 IC [.020995,.170936], ET .07880 [.038307,.123321]. Le gain vient de **la mesure complémentaire ciblée**, non du nombre d'ancrages. Le PHYS au même budget fait même mieux en score moyen que le BASE sur PULSE, mais son contraste avec CSD ne franchit pas les portes (LR .00946 IC traversant zéro, ET .00596 idem). Ajouter les 29 à PULSE BASE : LR gain −.03417 IC[−.10082,.01070], ET +.00032[−.02240,.02373]. Ajouter les signes échoue conjointement aussi. Sélection CAL : LocalPCA seul ajouté à BASE+signatures (LR HELD .19197) ; C2+C3+C4+C6 (ET .14624 HELD). Tous les 29/63 résultats sont conservés; pas de règle générale déduite de cette sélection.

| TRANSFER | LR | ET |
|---|---:|---:|
| RAW+RED BASE | .24551 | .22084 |
| RAW+PULSE BASE | .31000 | .26076 |
| PULSE BASE+29 | .31607 | .25297 |
| PULSE +29+signes | .31347 | .25334 |

Le gain ne se transfère pas globalement : PULSE BASE nominal .14904/.13942, capteur pulse inversé .28082/.27206, cadence2 .50015/.37081 (quatre groupes de chaque contexte). Le changement de q et L est concomitant à ces stress; le biais de capteur seul n'est donc pas la seule explication de la dégradation. La robustesse de l'identification dépend des hypothèses de support, cadence et ciblage.

## C7, signes, opposition et mécanisme
Le nul RAW−RED utilise deux réalisations indépendantes du même capteur, même cadence et résolution. Une seule copie par banque observée, deux banques par groupe. Max des différences absolues des champs DEV par échelle, seuil fixé; les données ne démontrent pas une échangeabilité indépendante de tous les champs. Parmi comparaisons numériques qualifiées :
- DEV 0/1848 excède (par construction) ;
- CAL 81/1848 (4.38%) ;
- HELD 106/1848 (5.74%) ;
- TRANSFER 135/1845 (7.32%).
240 ou 243 comparaisons restent hors numérique (catégorielles/indisponibles). Ce sont des comptages de champs et vues dépendantes, pas p-valeurs de groupes ni garantie de 5% simultané.

Les signatures du changement du target à S normal et du changement du capteur à T=A sont **identiques** sur RAW et RED, par construction; dans HELD, les paires de champs opposées comptent 4 567 sur RAW et 4 635 sur RED dans chacun de ces deux contrastes. Il n'existe donc pas de règle de cascade instrumentale qui permettrait de départager les deux causes avec ces seuls flux. En revanche, PULSE ne change pas sous action du seul capteur passif (0 paire opposée), mais donne 3 924 paires opposées sous changement du target. Ces compteurs ne sont ni des essais indépendants ni des confirmations de causalité; la différence découle du ciblage déclaré. Les 29 champs peuvent être utiles pour localiser quelle réponse est modifiée, non pour remplacer cette intervention. Les dépendances algébriques Hurst/DFA et SpectralBeta/DimensionBruteInfo sont vérifiées; des signes opposés peuvent être redondants. L'atlas sépare les estimateurs, orientations, familles, échelles et contextes. C8/C9 doivent qualifier l'observation, C10 la mesure complémentaire; aucun automatisme physique.

## Monte-Carlo observationnel et causal séparés
Le monolithe V3.6.6 exécute le catalogue inverse fini des quatre hypothèses exactes (T,S) pour chacun des 192 mondes, avec **jetons exacts de banque du simulateur**, pas des observations bruitées. RAW identifie toujours deux candidats, joint RAW+PULSE idéal un seul. Rééchantillonnage uniforme synthétique avec remplacement (8/32/128 tirages) sur quatre rangées; exact non modifié. À 8 tirages, 47/192 cas manquent au moins une des deux hypothèses RAW, 23/192 manquent l'unique joint; à 32/128, aucun manque dans ces tirages. Une omission MC n'est jamais une exclusion exacte ni une probabilité physique.

Quand le capteur ciblé est cachément inversé (16 mondes TRANSFER), le catalogue déclaré produit toujours un singleton mais **le mauvais**. Ce contrôle exact démontre la limite du modèle d'observation, pas un échec d'optimisation. Les probabilités apprises RAW/RED sont à l'identique pour les paires observationnelles de labels différents; aucun estimateur déterministe de plus n'augmente l'information sous alias.

L'expérience causale est un calcul **séparé de potentiels simulés** : do(T) change l'index de classe limite (moyenne par groupe 4/3, ordinal et non grandeur physique) et inverse la banque observée dans des directions opposées selon S ; do(S) laisse la vraie classe inchangée et change seulement O. Pour chaque groupe, les quatre outcomes sont calculés sous le même bruit. Un bootstrap MC de 4 000 tirages de groupes évalue ces contrastes simulés; il ne déduit pas un effet causal des 29, d'une chronologie ou d'un posterior observationnel.

## Audit
114 545 contrôles d'audit indépendants sur groupes, valeurs/statuts, identités, alias, Brier, confusion, bootstrap groupé et choix CAL. 1 200 contrôles supplémentaires du retour fini, du catalogue exact et des interventions déclarées. Aucun changement du moteur, de la référence 4 ou de la théorie.
Les sept fichiers de preuve (trajectoires, 29 mesures détaillées, modèles/probabilités, résumé de mesure, catalogue/MC et moments, audit, atlas agrégé) ont été rejoués octet par octet. Exécuter `bash replay.sh /chemin/TLog_V3_6_6_Universel_Candidate.py /chemin/rejeu`. Les scripts et agrégats synthétiques sont publics ; trajectoires, mesures détaillées et sorties de modèles par monde sont dans la sauvegarde privée. Aucun jeu de données réel, individuel ou tiers.
