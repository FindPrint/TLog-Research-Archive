# S101-A — Résolution numérique et réponses conditionnelles des 29 estimateurs
**Campagne synthétique, moteur V3.4.2 gelé.** Pas de nouvelle version, ni correction rétroactive, ni référence universelle 4. Le protocole R0 est scellé avant DEV; R1 corrige avant la lecture de CAL/HELD le test de permutation pour échanger les deux étiquettes d'un monde. Les réserves sont indépendantes par graine et par famille de mécanismes.

## 1. Résultat historique (développement uniquement)
Le delta MaxLyapunov de S100-C (flux S_kmin, 512–256) a une étendue DEV de 1,0408340856e-16, un écart-type 2,3245006894e-17. Le rayon numérique 32 ULP des deux opérandes, propagé dans la soustraction, atteint 8,8817841970e-16. La dispersion est sous ce rayon. Le score standardisé extrême |z|=6,32955741167e14 est reproduit exactement (trois cibles). Une ancienne observation réservée sur douze est extérieure au support numérique ainsi défini. **Cela ne constitue pas une nouvelle confirmation** : S100 est maintenant un témoin de développement. Le défaut historique appartient au prétraitement statistique expérimental, pas à l'évaluation native de la fonction MaxLyapunov.

## 2. Méthode
80 mondes : DEV 32, CAL 16, HELD 32. Chaque monde a deux états, deux flux complémentaires, trois observations préfixées 128/256/512. DEV/CAL : AR et oscillateur; HELD : AR impulsif, chirp, GARCH, carte logistique. 960 batteries F3 principales, 27 840 entrées. C2/C3/C5/C6 gardent leurs 29 entrées historiques; C1/C4 proxies simples; C7 permutation appariée; C8 métrologie. Les étiquettes sont construites, le second flux contient une composante sinusoïdale liée à l'état, donc le jeu ne démontre pas une loi physique. Les contrôles d'unités sont une transformation affine 2x+3, quantification q=.125, permutation, moteur natif descriptif (48 batteries supplémentaires).
Chaque estimateur est conservé, pas de moyenne de dimensions. Une différence d'un même estimateur entre échelles porte un rayon d'arrondi (somme des 32 ULP des deux valeurs et de leur différence), pas un intervalle de confiance statistique. ZERO_EXACT est descriptif, BELOW_RESOLUTION refuse une direction, NON_ESTIMABLE conserve l'indisponibilité. Une colonne sans variation DEV résolue est désactivée; hors du support DEV des colonnes encore résolues, RES_OOD masque et conserve le drapeau. Limite de la procédure : le drapeau OOD n'est pas calculé après désactivation d'une colonne non résolue; son absence ne veut donc pas dire que la colonne a un support valide. Pour ces colonnes la non-résolution est prioritaire. L'archive conserve toutes les valeurs. 
Les valeurs indisponibles des matrices du modèle sont imputées par médiane DEV (en cas d'absence totale, zéro technique), masques conservés pour RES. **Ce zéro n'est pas une mesure.** Les paramètres du modèle Ridge/ExtraTrees sont fixes, aucune recherche sur CAL/HELD. Le simple comparateur comprend moments, autocorrélation, étendue et différences des deux flux à chaque échelle. C7 n'est pas un test de stationnarité : il évalue un nul d'échangeabilité des étiquettes appariées, non la causalité ou l'identité des modèles. 4095 permutations plus observation, Holm sur quatre tests. Ni taux de fausses alertes opérationnel global ni garantie de couverture hors support.
Le témoin FLOOR utilise un plancher absolu 1e-6; ce nombre dépend des unités et n'est pas adopté. Le rayon ULP décrit seulement la précision de représentation, pas l'incertitude algorithmique, la convergence d'estimateur, ni la résolution physique. La résolution q de l'entrée ne fournit pas automatiquement une borne d'erreur de sortie.

## 3. Résultats HELD (Brier, plus faible = meilleur)
| Modèle | Ridge | ExtraTrees |
|---|---:|---:|
| BASE qualifiée | .298638 | .216723 |
| +29 brute | .270958 | .172793 |
| +29 RES_OOD | .188967 | .173877 |
| C2 qualifiée | .211309 | .180889 |
| C3 qualifiée | .342088 | .218168 |
| C5 qualifiée | .315353 | .217202 |
| C6 qualifiée | .218414 | .190487 |
| SIGN brute | .247073 | .192194 |
| SIGN plancher | .247073 | .192194 |
| SIGN RES | .239790 | .218346 |
| SIGN RES_OOD | .210506 | .215285 |

Aucun avantage conjoint des contrastes face à +29 : SIGN RES_OOD est moins bon dans les deux modèles. Quatre tests Holm, 0/4 sous .05 (minimum .1064453125). 0/2 modèles franchissent ensemble les critères scientifiques. Pour SIGN, 320 colonnes non résolues sur DEV et 2 409 slots dérivés sous résolution en HELD (différences, signes et produits), 2 316 slots OOD résolus. Max |z| baisse de 47,98 à 7,94 avec RES_OOD (garde numérique réussie); FLOOR et RAW concordent dans ce jeu. L'explosion historique n'est pas reproduite dans les nouveaux mondes; les gains du garde ne sont ni une démonstration universelle, ni une calibration physique. Les performances de BASE et +29 incluent les masques OOD et ne certifient pas une prédiction en dehors du support. Aucun seuil d'abstention prospective validé.

## 4. Réponses individuelles et interactions
ATLAS.json : chaque champ, flux et fenêtre, nombre de réponses UP/DOWN/ZERO_EXACT/BELOW_RESOLUTION/NON_ESTIMABLE; catégories traitées séparément. Les 378 paires numériques possibles par flux et fenêtre sont conservées sans moyenne. Sur HELD 30 095 paires de réponses de même signe, 29 305 opposées, 13 176 non comparables; ce sont des comparaisons dépendantes, pas autant d'échantillons ou de cascades. 11 tests directionnels de signe franchissent Holm dans l’atlas descriptif, sur 174 entrées (tests calculés uniquement pour les champs numériques avec signes non nuls); ils ne sont ni des preuves supplémentaires indépendantes ni des critères préenregistrés. Aucune orientation physique globale imposée.
C8 sur les quatre premiers mondes HELD (état 0, préfixe 256, premier flux) : 108/108 numériques comparables invariants sous 2x+3, permutation change 101/108, quantification change 97/105. Les autres champs sont non comparables: catégorie ou valeur indisponible. Natif/F3 67/106 valeurs numériques comparables changent, pas d'équivalence présumée. Ces contrôles ne sont pas des taux généraux.
Le micro-témoin UNIT_WITNESS.json démontre l'invariance du garde ULP sous mise à l'échelle en puissances de deux normales finies, contrairement au plancher absolu. Il ne démontre pas l'invariance du calcul d'un estimateur quelconque.

## 5. Bilan
Ne pas introduire un coefficient libre dans TLog, ni un seuil universel en unités arbitraires. La distinction zéro exact, sous résolution, indisponibilité, hors support est complémentaire de C8. Une vraie incertitude d'estimateur exige propagation d'intervalle, répétitions, ou modèles d'erreur indépendants. L'ajout de cette métrologie n'établit ni criticité, ni causalité, ni référence 4. Les modèles et les dérivés ne doivent pas être déployés sans qualification indépendante.

## Rejeu
Depuis la racine de l'archive locale, placer le monolithe gelé au chemin relatif documenté dans run.py (source publique V3.4.2, SHA vérifiée). Dépendances Python numpy/scipy/scikit-learn. Dans ce dossier, python run.py DEV/CAL/HELD --workers 3 (commandes séparées), python run.py infer, python audit.py, python atlas.py, python replay.py. HISTORICAL.json est le rejeu de S100 historique via historical.py (requiert ses archives séparées). Les sorties préservées sont dans le ZIP. 84 142 assertions, 8 re-mesures à deux workers identiques. Les sorties de modèles et mesures d'origine sont indépendantes de tout ajustement après HELD.

Le gel PRE_EXECUTION.sha256 désigne le fichier alors nommé run.py, conservé ici sous run_R0.py; R1.sha256 désigne le run.py actuel. Seule la statistique de permutation a été corrigée avant HELD. Le témoin de changement d'unité multiplie le score calculé avec floor par un facteur 2^40 sans changer le statut de dispersion sous résolution. La limite est illustrée, pas masquée par réajustement des résultats.
Deux rejeux modèles (RESULTS/PRED) identiques octet pour octet.
