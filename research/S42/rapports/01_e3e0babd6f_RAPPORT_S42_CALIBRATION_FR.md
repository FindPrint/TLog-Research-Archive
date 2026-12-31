# S42-C — Qualification de la contradiction par calibration conjointe
## Verdict
**La calibration par rangs individuels rééquilibre les estimateurs, mais détruit ici la puissance du maximum conjoint par saturation de sa résolution effective.** Une variante continue exploratoire évite le plafond. Ni cette variante ni les méthodes primaires ne suffisent à établir un avantage du contraste natif sur les statistiques simples au seuil gelé et avec les garde-fous par famille. Aucun changement apporté au monolithe.
 
## Banc, intégrité et méthode
768 groupes synthétiques indépendants, deux capteurs appariés et deux fenêtres temporelles de 64 points, soit 3 072 batteries natives. 144 FIT et 144 CAL nuls (trois familles), 480 HELD (six familles dont trois nouvelles), 192 nuls et 288 changements positifs (96 niveau, 96 variance, 96 dynamique). Le seuil de séparation est connu à l'avance; il ne s'agit pas d'un test de localisation aveugle. Chaque graine correspond à un seul groupe. Les changements sont construits pour affecter les observations A/B; le modèle de B partiellement compensé n'est pas une mesure parfaite de l'origine instrumentale. Ne pas interpréter les classes de générateurs comme les quatre classes théoriques.
 
Les 29 champs sont conservés à l'état natif sur les quatre segments. Chaque champ fournit trois contrastes signés (A après-avant, B après-avant, A−B de ces deux variations). La transition de `SpectralRegime` est codée 0/1 descriptivement, jamais comme une dimension. Les cinq statistiques simples (niveau, dispersion, lag1, énergie des différences, IQR) sont également traitées sur les trois orientations. 96/102 coordonnées qualifiées sur FIT : 81/87 natives +15 simples. Les six non qualifiées sont CorrelationD2 (0 contraste disponible par orientation) et SpectralDimension (1, 1, 2 contrastes respectivement A, A−B, B), non imputées. La calibration porte sur des distributions mélangées et des disponibilités variables; elle n'offre pas une garantie de validité universelle conditionnelle à une famille nouvelle.
 
Le diagnostic natif s'appuie sur une accélération de recherche S41 limitée à ses appels float64; parité de 12 profils complets hors partitions. Ce n'est pas une preuve d'équivalence pour d'autres dtypes; l'audit racine S42 a identifié un contre-exemple générique en float32. Aucune modification de fichier de référence. Les avertissements Python ont été capturés pendant le calcul natif mais leurs comptes ne sont pas exposés dans les profils; cela reste une limite de traçabilité.
 
## Résultats primaires HELD
| Méthode | Couverture nominale | Fausses alertes/192 | Détections/288 | Niveau/96 | Variance/96 | Dynamique/96 |
|---|---:|---:|---:|---:|---:|---:|
| Maximum brut natif | 480/480 | 8 | 12 | 2 | 6 | 4 |
| Maximum rang natif | 480/480 | 0 | 0 | 0 | 0 | 0 |
| Maximum rang simple | 480/480 | 24 | 231 | 69 | 77 | 85 |
| Maximum rang fusion | 480/480 | 0 | 0 | 0 | 0 | 0 |
 
Pour une famille, 0/32 fausse alerte donne une borne unilatérale CP95 de 8,94%; 1/32 donne 13,98%, donc ne satisfait déjà plus l'exigence <=10%. Le maximum brut natif déclenche 2,2,1,1,1,1 faux positifs dans les six familles dans l'ordre white, AR1+, AR2, AR1−, Student, sine. La méthode simple en déclenche 3,2,2,9,6,2. La dégradation touche particulièrement des familles nouvelles à autocorrélation négative et queues lourdes. Aucune méthode ne satisfait les quatre critères gelés; 15 masques de classes addition/retrait confirment zéro détection par rang, sans conclusion sur la pertinence théorique des classes.
 
### Diagnostic 1 : l'hétérogénéité du maximum brut
TwoNN, dans ses trois orientations, domine à lui seul 104/144 maxima CAL, 120/192 nuls HELD et 176/288 positifs HELD, en comptant les éventuelles égalités de manière fractionnaire (ici ces totaux sont entiers). Cette domination ne prouve pas qu'il soit le plus informatif: elle reflète aussi l'amplitude des unités du score. Les rangs redistribuent les maxima entre C1, C2, C3, C4 : sur CAL le maximum brut attribue 0 ; 106 ; 24,67 ; 13,33 maxima (comptages fractionnaires), versus 38,08;43,58;13,00;49,33 pour les rangs.
 
### Diagnostic 2 : résolution effective, pas seulement nombre de substituts
Le score individuel est `-ln((1+#FIT_extremes>=case)/(nFIT+1))`. Comme nFIT<=144 il est borné par ln(145). Les maximums de nombreuses coordonnées atteignent souvent ce plafond: 43/144 cas CAL pour natif et 48/144 pour fusion. Ainsi même une future valeur au plafond aura p>=44/145=30,34% pour natif et >=49/145=33,79% pour fusion. Il est **mathématiquement impossible de détecter au seuil de 5%**, même si la résolution nominale 1/145=0,69% paraît suffisante. Tous les 15 masques de classes ont un minimum effectif >=9/145 (6,21%). Le modèle simple, 6 CAL au plafond, a un minimum effectif 7/145=4,83%.
 
La couverture «100%» du code primaire est nominale car son statut NO_EVIDENCE vérifie seulement la résolution p nominale. Ne pas créditer les zéro faux positifs des maxima rang natif/fusion comme un succès de contrôle opérationnel: ces tests sont structurellement non-informatifs à alpha 5%. Le futur contrat devrait distinguer `INSUFFICIENT_EFFECTIVE_P_RESOLUTION` à côté de `INSUFFICIENT_P_RESOLUTION` et de `NO_EVIDENCE`, avec évaluation de plafond et multiplicité réelle avant d'engager une campagne HELD.
 
## Annexe continue — secondaire seulement
L'annexe séparée est formulée après diagnostic CAL, **avant toute lecture des résultats HELD**, et gelée. On remplace le rang individuel borné par |contraste−médiane FIT|/(Q90−Q10 FIT), en gardant les mêmes qualifications et recalibration du maximum sur CAL. C'est une variante de recherche non adoptable sans nouvelle réserve; les résultats ne changent pas le protocole primaire.
 
| Variante continue | Couverture | FP/192 | Détections/288 |
|---|---:|---:|---:|
| Natif | 480/480 | 3 | 22 |
| Simple | 480/480 | 31 | 244 |
| Fusion | 480/480 | 6 | 115 |
 
Le score natif continu détecte davantage que le brut natif (22 vs 12) et génère moins de fausses alertes agrégées (3 vs 8), mais reste loin du simple et échoue au garde-fou conditionnel par famille (2/32 FP AR1+, 1/32 AR2). Le simple continu améliore la sensibilité face au simple rang (+17 détections propres, −4 perdues, p apparié descriptif 0,00360) mais aggrave les fausses alertes (31 vs 24), notamment AR1− (14/32). La fusion perd 130 détections du simple continu et n'en ajoute qu'une. Ce dernier constat illustre le coût de la multiplicité et non l'inutilité universelle de l'information native. Aucun modèle ne remplit les conditions pour adoption, et les courbes à risque égal n'ont pas été testées dans cette annexe.
 
## Tests de contrat / indépendance
- Six cas segmentaires (constante nulle/non nulle, taille 63, NaN, Inf, lacune terminale) rejetés entièrement sans compaction; statut UNQUALIFIED_SUPPORT.
- Quatre résolutions contrôlées: 4 CAL (pmin 0,20, INSUFFICIENT_P_RESOLUTION), 19 CAL (pmin 0,05, INSUFFICIENT_CALIBRATION), 39 CAL (pmin 0,025), 144 CAL (pmin 0,00690). Ces tests illustrent résolution nominale; le diagnostic de plafond est une qualification additionnelle nécessaire.
- Contrôle relationnel exact: les tables à trois variables Rademacher indépendante et XOR ont exactement les mêmes marginales et toutes les paires; moyenne du produit triple 0 contre 1. Ce contrôle mathématique n'est pas une découverte physique.
- Export descriptif de 48 960 rangs/contrastes signés HELD, p-values marginales non corrigées, aucune interprétation confirmatoire isolée.
- Vérificateur indépendant (ne réimporte pas run.py): 78 336 contrastes reconstruits, 102 coordonnées FIT, 19 méthodes CAL, 9 120 décisions HELD et 1 023 bornes Clopper-Pearson auditées. Graines entièrement disjointes, 144 +144 +480.
 
## Suite proposée
1. Calculer le plafond effectif du test avant toute réserve; annoncer la puissance impossible explicitement.
2. Tester des scores continus à robustesse qualifiée ou des agrégations d'ordre statistiques (top-k ou somme) pré-gelés, calibrés conjointement et à budget identique; préserver l'identité et le signe local des contradictions.
3. Calibrer par famille identifiable ou développer abstention hors distribution; vérifier des familles indépendantes et augmenter les effectifs des témoins pour obtenir des bornes de risque pertinentes.
4. Comparer à fausse alerte égale; distinguer pouvoir descriptif, capacité opérationnelle et information physique. Ne pas optimiser après consultation de la réserve.
5. Conserver la théorie, les quatre classes et les trois outils gelés, sans fusion.

## Rejeu final et état de livraison
Les six groupes HELD réservés au rejeu, soit 24 batteries natives sans accélération, reproduisent exactement les profils conservés. Les trois fichiers d'analyse (decisions.json, summary.json, audits.json) reproduits dans cette exécution indépendante ont les mêmes SHA-256. Les 768 shards de reprise ont été vérifiés individuellement identiques aux trois fichiers complets FIT/CAL/HELD avant retrait des duplications. Toutes les données sont synthétiques; aucune donnée tierce ni individuelle. Protocole, gels, scripts, profils, résultats, diagnostics, rapport et manifest sont éligibles au lot public.
