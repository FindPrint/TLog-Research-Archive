# S70-C — Atlas relationnel des classes et familles d'estimands
**Expérience prospective synthétique**, sans modification du monolithe. V3.2.5 gelé SHA e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc. Protocole et script gelés avant réserve; DEV distinct rôle99. Les graines sont des tuples SeedSequence [703000, rôle, famille, groupe, flux]; pas d'emprunt de réserve S69.

## 1. Quelle information est mesurée ?
319 trajectoires indépendantes (120 TRAIN, 79 CAL dont 39 indépendantes, 120 HELD dont 40 indépendantes et 16/famille restante). Deux oscillateurs de phase simulés et un canal contexte : indépendants, X→Y, Y→X, bidirectionnels, cause commune et collider (canal somme des deux observations plus bruit). Les couplages sont connus par construction; seules les observations cosinus bruitées et le contexte disponible entrent dans les modèles. La phase latente sert uniquement à établir la vérité synthétique de synchronisation, mesurée par PLV et tours relatifs. Ce n'est pas une preuve expérimentale de causalité. Chaque source a trois fenêtres passées se terminant au même cutoff 512 et trois futures, 64, 128, 256 pas (6,4;12,8;25,6 unités de temps du générateur). Les neuf associations croisant passé et futur sont toutes analysées, pas seulement la même taille. Différents horizons ont des budgets différents; dans un horizon, comparer tous les modèles à données identiques. DEV n=32 : refus F3 des 29 champs, pas de valeur inventée.

Registre opérationnel 29 : C1 7, C2 5, C3 6, C4 11, distinct des 27 entrées conceptuelles originelles (7/7/7/6 avec recouvrements et exclusions), sans changement théorique. Les 11 familles d'estimands du script couvrent exactement les 29 noms : géométrie courbe, ordinal/complexité/entropie, mémoire, masse du nuage, voisinage, graphe, Fisher, PCA, spectral, croissance locale et multifractales. C'est une partition de travail, pas une preuve que les méthodes d'une même famille mesurent exactement la même quantité. F3 D2 pente finie, pas plateau natif. TwoNN et Levina–Bickel ne sont commensurables qu'à support/métrique comparables. Aucune moyenne de dimensions d'unités différentes.

3828 batteries F3 et 111012 objets des 29 champs; valeurs individuelles, types, états, unités, supports, avertissements dans les JSON bruts. 136/3828 SpectralDimension disponibles, 2552/3828 MaxLyapunov, 3747/3828 DFA/Hurst; absences conservées. Hurst+DFA=2 exactement 3747/3747 comparaisons et SpectralDimensionBruteInfo=(5−Beta)/2 exactement 3828/3828. Les trois valeurs numériques algébriquement dépendantes sont retirées du modèle numérique principal (Hurst et les deux dimensions spectrales); catégorie SpectralRegime et masques traités séparément. Les ablations individuelles de valeur incluent aussi ces variables à titre de sensibilité, masque fixé; catégorie ajout/retrait distinct. Pas d'agrégation arbitraire des catégories.

## 2. Prédiction prospective de la PLV
Ridge fixé alpha10, standardisation TRAIN seulement, variance sous résolution refusée. 1143 prédictions-modèles sur grille/variantes, 137160 prédictions HELD (319 par modèle au total, mais observations non indépendantes entre modèles). Simple brut = résumés des observations, lags, corrélation; BASE = simple+contexte observé+masques et catégorie; comparaison principale BASE + toutes classes numériques distinctes, à acquisition identique. Meilleure classe seule choisie en CV TRAIN sans réserve. 15 sous-ensembles non vides, 29 ajouts/retraits de valeur, 11 regroupements typés, 16 pseudo-C4 de taille numérique égale avec base refit sans groupe testé (les pseudo peuvent recouvrir C4/C123, contrôle de représentation et non test de nouvelle information).

| Variante | MSE moyenne des neuf horizons (120 groupes HELD) |
|---|---:|
| Simple | .0451904 |
| BASE sans contexte | .0466614 |
| BASE | .0426072 |
| BASE + C4 | .0444454 |
| BASE + C1+C2+C3 | .0487691 |
| BASE + quatre classes | .0505403 |
| BASE + 28 numériques avec alias | .0510259 |
| BASE + quatre classes sans contexte | .0555892 |

Gain absolu préfixé quatre classes vs BASE = **−.007933** (IC95 groupé [−.011884,−.003842]); vs meilleure classe choisie TRAIN = **−.006477** (IC95 [−.009902,−.003150]). Négatif = dégradation. Aucun des deux seuils de gain n'est satisfait. Les neuf grilles et toutes ablations sont dans summary.json/predictions.json; meilleure famille typée a posteriori différente selon grille, sans sélection HELD autorisée. Le modèle C4 seul améliore localement BASE pour quelques horizons mais pas sa moyenne. Son ajout à C123 gagne faiblement sur les trois grilles passé128 (.000432 à .001269) et dégrade les six autres. Aucune grille ne bat 15/16 pseudo-groupes (meilleur 14/16). L'ajout de valeurs alias au modèle complet dégrade légèrement, illustrant que même une duplication algébrique modifie la pénalité Ridge. Aucun critère de spécificité démontré.

## 3. Les directions, les triplets et les quadruplets
L'analyse relationnelle distincte prédit **chaque champ numérique futur qualifié de la classe cible** depuis la classe source passée (Ridge par champ, normalisation TRAIN, support cible disponible uniquement), non les valeurs de dimension d'une classe moyennées. Trois fenêtres passées × trois futures × deux sens physiques X/Y × douze couples ordonnés de classes différentes = **216 cellules**, 1332 détails de champ cible effectivement ajustés, avec gains par groupe. Comparaison marginale à intercept, conditionnelle à l'histoire propre de la cible et au résumé du contexte. Les moyennes suivantes portent sur des différences d'erreur dimensionless, non des moyennes inter-estimands; elles sont descriptives (cellules et groupes corrélés).

| Générateur | Gain marginal descriptif | Gain conditionnel descriptif | Alertes globales HELD |
|---|---:|---:|---:|
| Indépendants | +.27544 | −.01073 | 1/40 |
| X→Y | +.21492 | −.00814 | 1/16 |
| Y→X | +.25711 | −.00611 | 1/16 |
| Bidirectionnel | +.48409 | +.00449 | 0/16 |
| Cause commune | +.35314 | +.00229 | 1/16 |
| Collider observé | +.07361 | −.01359 | 2/16 |

**Les 216/216 cellules marginales ont un gain moyen positif sur l'indépendance synthétique**, même en absence de couplage des phases. Cette comparaison marginale ne démontre donc pas de lien causal. Des paramètres d'observation partagés (notamment bruit commun en distribution, taille fixe, sources d'oscillation semblables) et une persistance de caractéristiques peuvent rendre une prédiction utile sans couplage physique. Conditionner change le résultat; le contexte n'est qu'un canal partiel et peut être lui-même collider. L'alerte globale prend le maximum des gains conditionnels sur toutes les cellules disponibles, 39 CAL indépendants, rang inclusif au seuil .05. 1/40 faux (2,5%, IC95 Wilson [.00443,.12882]) : le critère de taux ponctuel passe, celui de précision (borne haute <=.10) échoue. Les contre-exemples cause commune/collider restent. Pas de bonne puissance sur couplage vrai, pas d'admission.

Pour la PLV, 24 permutations des quatre classes et leurs quatre préfixes donnent 864 lignes sur neuf grilles, dont 36 singletons, 108 doubles ordonnés, 216 triples et 216 quadruples distincts après déduplication. Les différences de MSE d'ajout successif sont dans ordered_chains.json; une chaîne n'est pas une intervention physique. L'interaction d'ordre trois ou quatre est une autre question : cinq produits (4 triplets, 1 quadruplet) de scores PCA des blocs standardisés uniquement sur TRAIN, ajoutés aux effets principaux sur neuf grilles (45 essais). Meilleur gain moyen +.000449, Holm min=1 sur les p approximatives par bootstrap centré. Aucun gain significatif; ce test est limité à cette représentation et ce type d'interaction, ne réfute pas toutes les interactions possibles.

## 4. Une confusion d'échelle à conserver
Même phases indépendantes donnent PLV moyenne .894, .690, .446 en passant de 64 à 128 à 256 points; cause commune .976, .939, .926; bidirectionnel .992, .990, .990. La mesure sur fenêtre brève confond des fréquences proches/non encore déphasées avec une synchronisation persistante. La PLV et le winding relatif sont des vérités opérationnelles de cette simulation, pas une étiquette universelle de criticité. Observer un même système à une autre durée change la question. Aucune nouvelle classe physique.

## 5. Reproductibilité
Audit indépendant 319 identités exactes/disjointes, 1914 recalculs PLV+tours à partir de phases, 1143 MSE recalculées, 12 batteries passées identiques après remplacement intégral du futur, 216 cellules distinctes et structure des préfixes conforme. Deux rejeux (TRAIN indépendant0 et HELD collider15) JSON exact à l'octet près, mêmes graines et pas de nouvelle validation indépendante. Tous résultats négatifs conservés.
Pour reproduire, pointer TLOG_SOURCE vers le fichier V3.2.5 exact (vérifié au chargement); fixer OPENBLAS_NUM_THREADS=1, OMP_NUM_THREADS=1, MKL_NUM_THREADS=1. python run.py design produit les tuples; python run.py group ROLE FAMILLE GROUPE, puis python run.py analyze; python audit.py. Les ZIP de partitions si fournis se décompressent dans un dossier commun; chaque manifeste est distinct. Code/protocole gelés avant acquisition; audit indépendant séparé après. Aucun téléchargement de données nécessaire. Le modèle Ridge n'est pas une preuve d'impossibilité pour d'autres modèles; la validation concerne ce protocole, ce générateur, ces horizons et ces seuils. Ne pas extrapoler au monde physique ni modifier le monolithe.
