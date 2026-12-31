# S45 — V2.6.1 candidate : correction ciblée de l'invariance d'unité de Levina–Bickel

## 1. Décision et portée

La candidate statique **TLog_V2_6_1_Candidate_Pipeline_Universel.py** conserve le fichier S44 V2.6.0-candidate intact. Elle corrige uniquement l'éligibilité numérique de Levina–Bickel sur nuage brut. La théorie, le registre de 29 champs, les quatre classes, la formule historique, les politiques de verdict physique et la totalité du legacy 07B ne changent pas. Aucun banc S45 ni donnée de recherche n'est incorporé au monolithe, hormis cinq petites assertions de sécurité logicielle dans son mécanisme --selftest-fast existant. La candidate ne vaut pas validation scientifique.

- Parent SHA-256 : f292a6dc4bada9addfcee6fdfc3e702fd751aa162b303fb033947d2d1d8f89e3.
- Candidate SHA-256 : 7357aebb361c8d5f1c2c0c31ac6ee44e0fdfb3b137f1cdb3dac2be8680b29e92.
- Théorie originale et V2.4 : empreintes exactes a9cf6880aa0a51697b21fdc49af921af845c13ba4728e68028251e4b82657df5 et faab22711c3cca45ac2f630422955b57f10b3d4522b8638a599e174a68afc146.
- Legacy figé 07B : empreinte de section 9ebde60aecd44472eea59863052e5b3495519516d7e859d53ca6dbe7e121d5f3, inchangée. Dix sections vérifiées; sections modifiées 01 (version), 02A (contrat documenté), 03 (estimateur), 08 (manifeste et fixtures).
- Le correctif différentiel `PATCH_UNIFIE.diff` permet une revue humaine. `build_candidate.py` vérifie le parent exact avant de réappliquer le correctif, et refuse les modifications non prévues des autres sections.

## 2. Contrat numérique

Pour un nuage de points P, la méthode native retourne la médiane des inverses des moyennes positives de log(r_k/r_j) pour j=1,...,k−1 sur les voisinages qualifiés. Une homothétie isotrope aP+b (a non nul, b vecteur fixe) multiplie tous les rayons par |a|. La statistique théorique est donc inchangée. En V2.6.0, l'exclusion du premier rayon lorsqu'il est ≤1e−12 en unités brutes rompt cette invariance. Les calculs euclidiens à échelle extrême peuvent aussi sous-déborder ou déborder.

La candidate suit la garde relative déjà employée dans TwoNN : u = 64 ε S, où S est le maximum de l'étendue par coordonnée, ε la précision machine float64. Sur l'intervalle d'étendue [1e−100,1e100], les distances sont calculées dans les coordonnées brutes comme auparavant. En dehors de cet intervalle, afin que les carrés restent représentables, Q=(P−P[0])/S; le plancher u devient alors 64 ε dans ce référentiel global. Il ne s'agit pas d'une normalisation par écart-type de chaque variable. L'étendue S non finie ou nulle conduit à NON_ESTIMABLE_COORDINATE_SPAN. Ce garde concerne la représentation numérique et la stabilité de ratios, non une mesure d'erreur instrumentale physique.

Le reste demeure strictement identique : minimum 10 voisinages éligibles, au moins 5 moyennes positives et majorité stricte, tolérance logarithmique 64 ε max(1,max |logs|), égalité des rayons donnant log(1)=0 sans epsilon fictif. La sortie détaillée ajoute l'étendue brute, le système de coordonnées des distances et le plancher dans ces unités; la sortie scalaire et les signatures d'appel restent inchangées. Aucun plafonnement arbitraire des dimensions estimées.

## 3. Réserve pré-gelée et résultats

Le protocole `PROTOCOLE_GELE_FR.md` et le script `verify_lb.py` ont été scellés avant construction de la candidate dans GEL.sha256. L'oracle de contrôle balaie toutes les paires de distances en longdouble au lieu de cKDTree; il applique le même contrat d'éligibilité. Les graines, k et tolérances sont fixés dans le script. 32 nuages latents indépendants, 8 familles continues et 4 graines; les transformations d'un même nuage sont appariées et **ne sont pas des observations indépendantes**. 24 trajectoires temporelles indépendantes de ces nuages, 6 familles à 4 tailles, servent au contrôle de non-régression.

| Test numérique | Parent V2.6.0 | Candidate V2.6.1 |
|---|---:|---:|
| Invariance relative métamorphique, y.c. statuts et comptages | 288 / 736 | **736 / 736** |
| Accord avec l'oracle indépendant en longdouble | 288 / 736 | **736 / 736** |
| Nuages de base disponibles | 32 / 32 | 32 / 32 |
| Cas de stress dégénérés/quantifiés/extrêmes | 20 / 27 | **27 / 27** |
| API complète voie2_cloud, seule valeur LB évaluée | 4 / 6 | **6 / 6** |
| Parité exacte nuages ordinaires avec parent | — | **32 / 32** |
| Parité exacte des 29 champs sur 24 séries | — | **696 / 696** |

Erreur relative maximale candidate comparée au nuage d'origine : 7,3974e−11 (translation représentable incluse). Écart relatif maximal à l'oracle : 5,8179e−15. Aucune alerte d'avertissement sur les 736+27 appels détaillés.

Les sept échecs du parent dans le stress incluent des données à échelle 1e±240 (duplicats partiels, grilles), un résultat fini d'environ 1,9959746 pour un nuage dont l'étendue coordonnée atteint 2e308 (max float64 dépassé), une colonne constante à 1e300 mêlée aux coordonnées 1e−240 et un nuage quantifié subnormal. La candidate refuse explicitement l'étendue non représentable. Elle retrouve l'oracle sur les autres cas, ce qui ne signifie pas que l'hypothèse de densité locale continue est vraie sur grille ou sous quantification. Les duplicats totaux, simplexes exacts et quasi-simplexes demeurent non estimables. Aucun résultat fictif de type 1/epsilon restauré. Voir BEFORE.json, AFTER.json, PARITY.json pour toutes les sorties et étiquettes.

### Rejeu historique (supplément descriptif post-gel)

Le générateur des 64 nuages continus publié par S44/review/audit.py est reproduit séparément dans replay_s44_historical.py, avec les mêmes graines et changements d’unité ×1e−9, ×1e9. Le parent reproduit exactement sa qualification historique de **47/64** nuages invariants (17 échecs), contre **64/64** pour V2.6.1. Deux exécutions du diagnostic HISTORICAL_S44.json concordent à l’octet près (SHA f96ed10cd61b6ad46445fc2f1ac063e02de18fa729c98dac9287349ba264af16). Ces cas historiques ne sont évidemment pas une réserve nouvelle, et n’ont conduit à aucune retouche de la candidate.

## 4. Limites conservées

- Seule l'invariance numérique **isotrope de Levina–Bickel** est testée. Une modification relative d'unités entre variables change la métrique du nuage; elle n'est pas une simple homothétie. Une translation suffisamment grande peut effacer des variations par arrondi des entrées float64; rien dans ce correctif ne les reconstruit.
- **PCAIntrinsic95 directe sur nuage reste sensible aux unités** : dans les deux appels de voie2_cloud sur nuages gaussiens ×1e−12, PCA95 renvoie None alors que le même nuage aux unités originelles donne 3. Cette autre limite observée est explicitement hors correction. La voie2_cloud complète (bootstrap, calibrations, standardisation, autres estimateurs) n'est pas déclarée invariante; B=2 dans ces six appels n'est pas une validation inférentielle.
- Le seuil relatif est un garde de précision, pas une vérification des hypothèses statistiques. Les voisinages se recouvrent; il n'en résulte ni un test indépendant de dimension, ni une garantie d'homogénéité, ni un diagnostic physique. Une grille peut être décrite par LB sans que cette valeur représente sa dimension physique; le contrôle oracle vérifie seulement le calcul. Le modèle de la théorie et les rôles de C1/C2/C3/C4 restent distincts.
- **Témoin supplémentaire de la revue indépendante S45** (non inclus dans notre gel) : simplex quasi-équidistant perturbé à 1e−12, dimension rapportée de l’ordre 1,63e12 à 1,98e12 dans les deux versions. Le garde de majorité ne suffit donc pas à diagnostiquer le conflit de modèle lorsque les ratios sont très proches de 1 mais dépassent encore la tolérance flottante. Le test quasi-simplex à epsilon du gel n’autorisait aucune revendication sur ces quasi-ties intermédiaires. Il faudra tester explicitement un critère de qualification du modèle conditionnel à la dimension ambiante, la géométrie quasi-régulière et la taille locale, avec une réserve nouvelle indépendante; ne pas tronquer une grande valeur au plafond de façon arbitraire. La candidate reste figée sans retouche post-réserve.
- Les 29 champs sont paritaires sur les 24 séries ordinaires de cette réserve, non une certification d'invariance de toute la batterie sur tous supports extrêmes.
- Le traitement des p-valeurs proches et des quasi-égalités dans le Blackbox est une tâche distincte de S45; aucun réglage de p-valeur n'est glissé dans cette candidate universelle.

## 5. Reproductibilité

Depuis la racine du dossier S45/universal, suivre REPRODUCTION.md. Le parent exact est nécessaire et peut être récupéré dans la publication historique S44. La construction ne coupe aucun texte théorique et requiert aucun réseau. Les tests sont exécutables hors monolithe. Les données synthétiques sont reconstruisibles par graines et générateurs inclus, sans données tierces.

La suite CLI --verify valide l'intégrité; --selftest-fast est passée à **26/26** (21 contrôles antérieurs et 5 nouveaux contrôles). Les avertissements Fontconfig/Matplotlib du démarrage de la branche historique ont été produits par un cache non inscriptible et un cache temporaire; aucune erreur pipeline n'est rapportée. Les trois fichiers d'analyse BEFORE/AFTER/PARITY ainsi que la candidate reconstruite concordent à l'octet près lors du second rejeu, contrôlés par REPLAY.sha256.

La CLI **--selftest-all termine avec code 0 : 49/49 natifs (298,301 s), 26/26 rapides.** La partie rapide reproduit exactement les 26 résultats de l’appel CLI rapide séparé, sans erreur de branche historique. Les résultats sont dans selftest_all.json et selftest_fast.json, les logs et le code de retour sont conservés dans le dossier privé. Aucun test prévu de cette branche ne reste à exécuter.
