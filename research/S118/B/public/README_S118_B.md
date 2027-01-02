# S118-B — Ising classique et transversal 2D, acquisitions complémentaires

**Verdict :** les observables physiques simples distinguent déjà très bien les réglages extrêmes. Les 29 estimateurs apportent des gains locaux pour la classification du réglage proche de l'ancre avec la régression logistique, mais pas de manière reproductible avec ExtraTrees. Les acquisitions complémentaires améliorent certaines comparaisons, pas toutes. Le rôle de la géométrie et du budget d'observation reste une piste. Le présent banc n'est ni une expérience réelle, ni une chronologie physique, ni une preuve de la référence 4 ou d'une nouvelle phase.

## 1. Modèles physiques, axes, provenance

Le programme indépendant simule :

- Ising carré classique, J=1, L=16 et conditions périodiques, β=0,30 / 0,4406867935 / 0,60. L'ancre thermodynamique analytique est βc=ln(1+sqrt(2))/2.
- Hamiltonien transverse de spins de Pauli sur réseau carré, H=−∑ ZZ−Γ∑ X, J=1, L=8, β=2, Γ=4,5 / 3,044 / 1,5. La représentation de Suzuki–Trotter emploie M=16 tranches d'axe imaginaire périodique, couplage spatial β/M et couplage imaginaire ln(coth(βΓ/M))/2. Γ≈3,044 est l'ancre **à température zéro et après convergence Trotter**, non un seuil exact de notre petit système fini. Cette convention de Pauli est décrite dans [étude du TFIM](https://arxiv.org/abs/1503.01077) ; voir aussi [étude de thermalisation quantique sur réseau carré](https://pmc.ncbi.nlm.nih.gov/articles/PMC5131304/). Le code utilise le poids d'équilibre de la grille Trotter, pas les quenchs en temps réel des articles cités.
- L'algorithme est un Gibbs/heatbath en damier pour une grille paire périodique, avec comparaison exacte aux différences de log-poids pour vérifier la convention des interactions. La relation exp(−2Kτ)=tanh(βΓ/M) et les bornes des observables sont testées.

Le protocole initial a été gelé avant calcul (`protocol.json`, SHA c6f078d76c54f09ff1697892ee75030e178f51587c1dce091fca8a4ccc927782). **Correction de traçabilité :** le premier protocole a épinglé par erreur le draft R1 (SHA 1041711de21ffab35a7603b667236c0b0efb534a972abd63c16c4b4d1dd7d1bf), plutôt que la candidate publique finale R2 (SHA 4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a). Le protocole corrigé `protocol_R2.json` ne change **que** ce hash. Les données et graines d'origine, toutes les options, fenêtres, groupes, modèles et métriques restent identiques. Les 1 008 batteries ont été recalculées sur R2, tous les 29 232 champs comparés et la sortie complète est identique octet par octet ; voir `engine_parity.json`. Les versions et sorties initiales restent traçables.

Deux systèmes × deux partitions DEV/HELD × 12 blocs × 3 réglages × 2 chaînes par cellule (mesure et réponse indépendante) : 288 chaînes, 73 728 configurations mesurées. Après 600 balayages de chauffe, on enregistre 256 configurations espacées de six balayages. Les tirages de groupes et partitions sont distincts dans le générateur. Le nombre réellement indépendant de blocs HELD par système est 12, et pas le nombre de points ou d'estimateurs. Le mélange thermodynamique demeure une qualification empirique : pas de preuve de convergence Trotter ni de taille infinie.

### Contrat d'acquisition

A = module de l'aimantation globale ; B = corrélation des liaisons spatiales de voisinage positif ; C = intensité du premier mode spatial non nul, intégrée sur les tranches imaginaires dans le modèle transverse. La commande β ou Γ est connue pour générer les étiquettes, jamais utilisée comme prédicteur. Aucune notion de cible physique déduite des 29 champs.

À budget FAST de 128 observations scalaires, RED regarde A[0:128] ; AB A[0:64] et B[64:128] ; AC A[0:64] et C[64:128]. Budget ROBUST 256 : même principe avec deux portions de 128. Ainsi les configurations ne sont pas comptées deux fois gratuitement. C'est **l'égalité du nombre de scalaires**, pas l'égalité du coût réel d'un instrument, d'un calcul de structure spatiale ou de l'acquisition quantique. Aucun ordre chronologique physique : l'ordre Monte Carlo est algorithmique, et la direction Trotter imaginaire n'est pas le temps physique. Le noyau est appelé avec order='undeclared', sans cadence physique.

## 2. Référence indépendante simulée

Une autre chaîne indépendante au même réglage fournit l'aimantation, les corrélations, le Binder et χ_abs=βL²(<m²>−<|m|>²) (proxy des fluctuations du module en taille finie, **pas** la susceptibilité de réponse à un champ physiquement appliqué). Les chaînes dont l'ESS heuristique initial-positive de |m| ou B est inférieure à 16 sont exclues de ces agrégats descriptifs, selon le protocole ; les résultats prédictifs ne sont pas purgés. Les écarts entre les deux demi-chaînes et ESS minimales restent disponibles.

| Système HELD, réglage | Références qualifiées | module moyen m | Binder | χ_abs proxy |
|---|---:|---:|---:|---:|
| Classique β=0,30 | 12/12 | 0,1337 | 0,0130 | 0,7656 |
| Classique β≈0,44069 | 12/12 | 0,7132 | 0,6115 | 3,7399 |
| Classique β=0,60 | 12/12 | 0,9730 | 0,6661 | 0,0594 |
| Transverse Γ=4,5 | 12/12 | 0,0810 | 0,0487 | 0,4541 |
| Transverse Γ≈3,044 | 11/12 | 0,4450 | 0,5638 | 2,8597 |
| Transverse Γ=1,5 | 12/12 | 0,9290 | 0,6661 | 0,0481 |

Les deux modèles simulés présentent un maximum du proxy au réglage intermédiaire de cette grille (une valeur proche d'une ancre connue n'établit pas la localisation précise de la transition). La référence et les prédicteurs sont des observations de chaînes indépendantes, mais d'un même modèle simulé ; la preuve ne s'étend pas à un dispositif physique extérieur. Dans le TFIM, une chaîne de référence proche de l'ancre échoue en DEV et une en HELD ; pas de remplacement.

## 3. Q1 et Q2 — Comparaison des observables simples et des 29 champs

1 008 batteries F3 distinctes (7 vues par chaîne de mesure), 29 232 entrées, dont 26 778 valeurs numériques, 1 008 catégories et 1 446 non-estimables. Les 29 noms préservés sont analysés individuellement, en quatre familles C2/C3/C5/C6, par les six couples de familles et conjointement sans moyenne inter-ancre. 41 variantes par combinaison système/budget/acquisition/question ; 1 968 ajustements LR/ET sur DEV seulement, 12 blocs HELD. Les simples utilisent moyenne physique du flux, écart-type, quantiles 10/50/90 et moyenne quadratique. Les valeurs hétérogènes des estimateurs ne sont jamais moyennées ; catégorie, statut et valeurs manquantes restent séparés. La standardisation à médiane/MAD est apprise sur DEV, avec refus de dispersion non résolue (32 ULP), bornage ±8, et aucun ajustement à HELD.

Q1 = extrêmes du réglage (0 contre 2) ; Q2 = réglage proche de l'ancre (1 contre 0/2). Une classification du réglage imposé ne constitue pas un détecteur des phases. Brier ↓. Les 12 combinaisons de systèmes/budgets/acquisitions sont gelées et comparées par tâche, sans sélection sur HELD.

| Ajout à la baseline simple | Q1 LR améliorations/12 | Q1 ET /12 | Q2 LR /12 | Q2 ET /12 |
|---|---:|---:|---:|---:|
| C2 | 2 | 0 | 10 | 3 |
| C3 | 6 | 2 | 6 | 1 |
| C5 | 1 | 2 | 10 | 2 |
| C6 | 0 | 0 | 8 | 1 |
| C2+C3 | 4 | 0 | 10 | 1 |
| C2+C5 | 1 | 0 | 10 | 2 |
| C2+C6 | 1 | 0 | 10 | 2 |
| C3+C5 | 3 | 0 | 10 | 1 |
| C3+C6 | 0 | 0 | 9 | 2 |
| C5+C6 | 0 | 0 | 9 | 1 |
| Tous les 29 | 2 | 0 | 10 | 1 |

Toutes les 29 additions individuelles et résultats de chaque bloc sont dans le JSON, y compris les dégradations ; aucun « meilleur » champ n'est sélectionné a posteriori. Exemples : Q2/RED ROBUST classique LR passe de Brier 0,02474 à 0,00044 avec les 29, mais ET de 0,00023 à 0,00811 (dégradation). Q2/RED ROBUST transverse LR 0,01665→0,00005, ET 0,00045→0,00160. Ces différences illustrent le rôle de l'apprenant et les effets de représentation. Q1 est déjà presque parfaitement distingué par des descripteurs simples. Il n'existe aucune supériorité générale démontrée ; aucun test de confirmation avec multiplicité n'est déclaré.

## 4. Q3 — Une mesure différente vaut-elle une mesure supplémentaire identique ?

À coût abstrait égal, nombre de comparaisons (sur 4 combinaisons système/budget) où AB ou AC obtient un Brier inférieur à RED :

| Représentation et apprenant | Q1 AB | Q1 AC | Q2 AB | Q2 AC |
|---|---:|---:|---:|---:|
| Simple LR | 4 | 4 | 4 | 2 |
| Simple ET | 1 | 1 | 2 | 0 |
| 29 + simple LR | 1 | 3 | 2 | 0 |
| 29 + simple ET | 4 | 4 | 1 | 0 |

La complémentarité de la corrélation spatiale B avec A donne un gain local particulièrement net avec LR simple, sans besoin de nouveaux estimateurs. Dans les variantes extrêmes, certains Brier simples sont déjà proches de zéro, de sorte que de petits écarts ne constituent pas des gains pratiques établis. C ne remplace pas toujours utilement des observations A. Une politique d'acquisition universelle n'est pas confirmée ; les modèles et les flux sont conservés séparément.

## 5. Q4 — Changements signés et limites algébriques

19 488 comparaisons orientées des champs entre réglages adjacents dans les blocs appariés : 8 373 hausses, 8 546 baisses, 843 égalités à 32 ULP et 1 726 indisponibilités ou catégories. Le registre contient 28 champs numériques et une catégorie, SpectralRegime. Le complément de qualification Q4 (sans réentraînement ni nouveau seuil) distingue précisément 1 054 comparaisons numériques indisponibles, 588 catégories inchangées et 84 transitions de catégorie (42 nonqualified_spectrum→powerlaw_fbm, 42 sens inverse). Les raisons déclarées de non-disponibilité, statuts et supports avant/après sont dans q4_qualification.json : SpectralDimension 672, MaxLyapunov 288, MFA_Dim 76, LocalPCA 14, GraphDimension 2, DFA_Dim 1, Hurst 1. Aucune transition catégorielle ne devient un signe numérique ni une phase physique. 2 478/2 688 cas famille/bloc/vue présentent simultanément une hausse et une baisse. C6 paraît le plus systématique ; **mais son effet systématique n'est pas une preuve dynamique** :

- Le duo SpectralBeta et SpectralDimensionBruteInfo suit exactement la relation SpectralDimensionBruteInfo=(5−SpectralBeta)/2, erreur ponctuelle maximale 0.
- 672/672 comparaisons des deux estimateurs ont des signes opposés, et C6 présente une opposition 672/672. Ainsi, toute cette signature omniprésente d'opposition dans C6 peut être produite par une dépendance algébrique, sans nouvel état physique.

Les autres familles ne sont pas exonérées de l'analyse de leurs dépendances. Les valeurs orientées sont un langage descriptif utile, pas des cascades causales. Les deux réglages d'un bloc sont des chaînes de configurations distinctes, et non une transition observée en temps. Aucun indicateur de chaos ou Lyapunov n'est physiquement certifié.

## 6. Décision et reproduction

C1/C4 : confinement/fluctuations et réponse ne sont pas interchangeables avec la dimension fractale. C7 : absence d'un nul temporel physique qualifié. C8 : tailles finies, axe Trotter imaginaire et qualification de convergence. C9 : aucune calibration métrologique indépendante d'un instrument réel. C10 : budget scalaire et complémentarité conditionnelle seulement. Préserver les 29 champs et les résultats négatifs ; ne rien déplacer autour de la référence 4.

Les 89 contrôles mathématiques du générateur passent, son script reproduit les 288 chaînes et l'archive NPZ à l'octet près. Les mesures R1 puis R2 (workers 3 et 2) reproduisent toutes les entrées, et les calculs 1 968 modèles sur les mesures R2 redonnent exactement le JSON de scores R1. L'audit indépendant des structures, statuts, parité, comptages groupés et identité spectrale passe 43 624 assertions.

```sh
# Générer les données avec le protocole initial conservé.
python generate.py --protocol protocol.json --out equilibrium.npz --receipt generation_replay.json
cmp generation_receipt.json generation_replay.json
# Recalculer avec la candidate publique V3.6.0 R2 (SHA 4aa04a6f...).
python measure.py equilibrium.npz /path/TLog_V3_6_0_Universel_Candidate.py --out measurements_R2.json --summary measure_replay.json --workers 2
cmp measurement_summary_R2.json measure_replay.json
python analyze.py equilibrium.npz measurements_R2.json --out results.replay.json --private reference.replay.json --workers 2
cmp results.json results.replay.json
# Audit de parité R1/R2 : utiliser les mesures R1 d'origine conservées, ou les récréer
# avec measure_R1.py et le draft identifié dans protocol.json.
python audit.py equilibrium.npz measurements_R1.json measurements_R2.json results.json --out audit.replay.json
cmp audit.json audit.replay.json
python q4_qualification.py measurements_R2.json --out q4.replay.json
cmp q4_qualification.json q4.replay.json
sha256sum -c SHA256SUMS
```

Le dossier permet une régénération déterministe. Les fichiers de tirage et mesures sont entièrement synthétiques ; ils sont conservés séparément du moteur. Python, NumPy et SciPy via le noyau, scikit-learn pour les comparateurs. Les valeurs absolues des scores ne prétendent pas transférer aux données humaines ni à d'autres Hamiltoniens.
