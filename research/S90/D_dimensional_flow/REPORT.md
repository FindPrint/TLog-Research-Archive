# S90-D — Réplication indépendante des signatures dynamiques et du flot à deux observables

## Précautions d'interprétation
Ce banc confronte des mécanismes synthétiques dont les vérités sont déterminées indépendamment des 29 champs. Il ne démontre ni loi physique universelle, ni diagnostic, ni nouveau régime naturel. D est une dimension latente déclarée de 1 à 10 ; la marginale temporelle observable n'est que la première coordonnée, tandis que les autres sont des nuisances indépendantes non observées. La dimension géométrique est étudiée séparément sur des nuages de points uniformes indépendants du flot. D, d estimé, n des points, m de plongement, largeur de fenêtre et rapport d'échelle b ne sont jamais substitués sans test.

## Protocole temporel
Les mondes de développement ont D=1,3,5,7,9; ceux réservés D=2,4,6,8,10. Deux réplications par D, six mécanismes appariés par monde (60 trajectoires par phase, 10 groupes). Chaque trajectoire possède 96 observations et ses trois préfixes 32/64/96 sont exactement conservés. Toutes les méthodes reçoivent le même préfixe, pas de futur ni de réassemblage des temps. Au temps micro, la transition future n'est pas un label : les trajectoires n'ayant pas encore subi le changement restent étiquetées confinement. Les mécanismes DEV et HELD diffèrent par vitesses, loi de croissance, loi de confinement, et multiplicateur expansif circulaire. L'application idéale expansive est une définition mathématique de dynamique expansive; la simulation modulaire entière est finie et ne constitue pas une preuve de chaos physique.

Le comparateur simple reçoit des descripteurs déclarés d'ordre, de direction circulaire, de tendance, croissance, retard, résidus de modèles AR linéaire/non linéaire, et contraste de sous-sections. Il est entraîné, et sa famille Ridge ou ExtraTrees est sélectionnée par validation leave-one-world-out exclusivement DEV. Chaque représentation concurrente utilise les mêmes deux familles et la même procédure gelée, avec ajustements exportés en JSON. Les champs natifs et F3 sont calculés par V3.3.1 sans modification. Les valeurs manquantes gardent leur masque et sont imputées par moyenne DEV dans le classificateur, jamais comme preuve d'une mesure. La standardisation et l'omission des axes constants n'utilisent que DEV. Les ablations historiques C1–C4 sont explicitement distinctes de la carte théorique H8; elles n'agrègent pas des dimensions incompatibles.

Le sous-ensemble de rotations signées et d'application expansive circulaire partage la loi marginale uniforme idéale et offre un contrôle indépendant plus difficile que les six mécanismes dont certains ont une amplitude ou un support différents. Une règle physique directe, prédéfinie pour ce sous-ensemble, utilise la concentration circulaire supérieure à 0,8 pour reconnaître une rotation et le signe de l'incrément pour son sens. La règle ne s'applique pas aux autres mécanismes. Les deux duels joints avec les 29 champs sont principaux pour chaque horizon : amélioration d'exactitude ≥5 points et borne inférieure de l'IC bootstrap par monde >0. Les intervalles sont descriptifs, non corrigés pour multiplicité, avec seulement dix mondes par phase. Les résultats hors mécanismes connus sont traités séparément; dix nuls indépendants de stress (permutations et iid) ne suffisent pas à certifier une calibration de taux de fausses alertes.

## Flot à deux observables et référence : réserve sur dimensions et tailles nouvelles
Le modèle réduit est explicitement déclaré, et sa forme génératrice n'est pas une découverte :

```
du/dt = ((r−D) − γ v^p)u − a u²
dv/dt = −λv − βuv
t = ln(b), b = L/L₀.
```

Le second canal v est mesuré avec bruit multiplicatif indépendant sur 25 positions entre la taille initiale et chaque taille cible. Le flux cible u n'est observé qu'à la fin pour le score T=−ln(u/u₀) bruité. Les prédicteurs utilisent u₀ et le trajet v mesuré, pas le u cible. La condition de mesure complémentaire est identique pour tous les comparateurs, même lorsqu'ils ignorent v. L'interaction entre les deux équations change dans HELD (λ=0,5 contre 0,35, β=0,15 contre 0,07). Le prédicteur réduit ne suppose pas cette évolution v : il conditionne sur sa mesure. Le paramètre r et le coefficient γ sont calibrés sur DEV; les références fixes 2,3,4,5,8 ajustent seulement γ. Les fonctions alternatives de taille sont ancrées à la même valeur à b=2. Les noms quartique/sextique désignent ici des modèles réduits impartis de r=4 ou 3, non des Hamiltoniens réels.

La réserve contient quatre familles × 15 mondes × cinq nouveaux rapports d'échelle (1,5;3;6;12;24), soit 300 observations finales avec toutes les dimensions D également nouvelles. Les familles quartique, sextique et couplée gardent leurs références déclarées; la quatrième famille entièrement réservée introduit le couplage en v². Cette alternative est testée par transfert explicite de l'ajustement en v de DEV sans modification du coefficient ni de r. Toutes les données brutes sont régénérables par code; aucune mesure expérimentale externe n'est invoquée.

| Mécanisme | r et γ calibrés DEV | RMSE log conditionnel | RMSE scalar (γ=0) | RMSE LB remplace D |
|---|---|---:|---:|---:|
| Quartique r4 | 4,00613; 0,00906 | 0,02634 | 0,02586 | 1,34577 |
| Sextique r3 | 3,00586; 0,01172 | 0,02262 | 0,02198 | 1,37868 |
| Couplé r4 | 3,99644; 0,58504 | 0,02810 | 0,16425 | 1,25683 |
| Nouveau couplé v² | transfert sans ajustement | 0,19457 | 0,29544 | 1,05498 |

Le vrai coefficient dans les deux familles couplées vaut 0,6. Sur le nouveau couplage v², le transfert du même γ et r dans le modèle carré prédéclaré donne **0,02352**, sans réajuster le seuil. Le contrôle en v linéaire est donc une mauvaise description de l'interaction; un modèle physiquement spécifié correctement retrouve le niveau de bruit. C'est un contrôle conditionnel du générateur, pas une inférence de cette loi à partir de seules observations inconnues.

| Référence fixe (γ calibré DEV) | Quartique | Sextique | Couplé | Couplé v² (hypothèse linéaire) |
|---|---:|---:|---:|---:|
| 2 | 3,76711 | 1,93368 | 3,28738 | 3,54443 |
| 3 | 1,83653 | 0,02157 | 1,36377 | 1,63654 |
| 4 | 0,02577 | 0,89418 | 0,02821 | 0,19275 |
| 5 | 0,93330 | 2,52100 | 0,76394 | 0,79903 |
| 8 | 5,18050 | 7,08003 | 5,39192 | 5,14845 |

Le modèle calibré ne bat pas la référence correcte déclarée: elle est légèrement meilleure pour quartique et sextique, et presque identique pour le couplé. L'ajustement d'une référence unique donne r=3,58392 et γ≈0, et ses erreurs réservées sont 0,75307; 1,08461; 0,31707; 0,57608 respectivement. Quand D est remplacé par LB n512, le couplé ajuste artificiellement r≈3,53093 et γ≈1,35489, au lieu de r≈4 et γ≈0,6. Le paramètre absorbe donc simultanément les biais géométriques et le défaut d'interaction. Dans les trois familles vues DEV, le bon log bat fortement les alternatives linéaire, racine et saturante sur tailles réservées, malgré leur propre ajustement DEV: ce succès est attendu du générateur logarithmique. Dans la nouvelle famille v², le log linéaire-v reste favorable vs ces alternatives mais ne décrit pas le bon mécanisme, preuve qu'un gain de comparaison ne garantit pas une calibration scientifique correcte. Les intervalles groupés du résultat sont descriptifs (15 mondes par famille, 20 000 rééchantillonnages).

## Métrologie séparée
Les 15 nuages réservés (D=2,4,6,8,10, trois réplications par D) sont indépendants des observations de flot. n256 et n512 sont deux supports de points, non des tailles du système. La MAE LB passe de 0,87997 à 0,82995; celle de TwoNN de 0,89435 à 0,73459. Pour D4 à n512, LB moyenne 3,72692 et TwoNN 3,88343; pour D10, 8,12584 et 8,21528. Les deux méthodes sont seules des estimands géométriques et les résultats ne justifient pas de remplacer D spatial dans le flot. Le seuil physique doit être calibré indépendamment et conditionnellement au mécanisme, pas déplacé pour compenser un estimateur. La référence 4 n'est pas universelle: les comparaisons sont explicitement mécanisme-dépendantes.

## Résultat réservé des signatures : la complémentarité S89-D ne se réplique pas contre le comparateur renforcé

| Représentation | Micro 32 | Méso 64 | Macro 96 |
|---|---:|---:|---:|
| Simple entraîné (Ridge sélectionnée DEV) | 60/60 | 60/60 | 60/60 |
| Natif seul | 44/60 | 45/60 | 45/60 |
| F3 seul | NON ESTIMABLE | 50/60 | 39/60 |
| Simple + natif | 60/60 | 60/60 | 60/60 |
| Simple + F3 | 60/60 | 60/60 | 60/60 |
| Simple + F3, chacune des ablations C1/C2/C3/C4 | 60/60 | 60/60 | 60/60 |

Les deux représentations jointes ne franchissent **aucun des six duels principaux** préfixe × backend (gains nuls, intervalles [0;0]). Le meilleur score possible est déjà atteint par le comparateur simple sur ce banc construit. Le modèle réduit F3 seul perd 35 points au macro; le natif seul perd 25 points. Ce résultat est une réplication indépendante négative de l'idée d'un gain général de F3 après le résultat local S89-D, et non une réfutation de l'existence de gains locaux dans d'autres contextes. Aucun ajustement des seuils ni des familles après lecture de la réserve.

Dans le sous-ensemble circulaire de même loi marginale idéale, la règle directe et le comparateur simple entraîné réussissent 30/30 aux trois horizons. Natif seul réussit 14/30, 20/30, 18/30 ; F3 seul 20/30 au méso, 9/30 au macro. Les 29 champs génériques confondent donc fréquemment des mécanismes qui partagent un support mais dont l'information de dynamique différentielle est accessible à des observables simples et adaptées. Le fait que l'ablation de C1, C2, C3 ou C4 ne change aucun résultat de classification joint ne prouve pas leur inutilité générale : la tâche est au plafond, et des représentations dérivées du même flux n'ajoutent aucune mesure indépendante.

### Qualification, chronologie, abstention
- F3 refuse correctement les 60 préfixes n=32 (seuil de préflight) ; la classification « simple + F3 » à cet horizon est un modèle simple de facto, aucun champ F3 n'y est fabriqué. Natif renvoie une batterie descriptive, pas un verdict physique; F3 à n64 et n96 renvoie également une batterie descriptive. Les valeurs/masques exacts par scénario sont conservés.
- À n32, 20/60 labels sont confinement (dix mécanismes de transition future n'ont pas encore changé). À n64 seuls cinq changements ont été observés; à n96 dix. Aucune réussite anticipée n'est comptabilisée.
- Le témoin d'inversion temporelle renverse le signe de la rotation et la correction d'un changement connu d'unité restaure le signal à la précision numérique, mais ces contrôles ciblés ne démontrent pas que toute signature ou transformation est invariante. Le signe est un observable dynamique, pas une direction de la dimension.
- Au macro, le seuil de pseudo-confiance 0,8 ne conserve **aucune des 60 décisions connues ni aucun des dix nuls** pour chaque modèle étudié, malgré l'exactitude des prédictions non censurées. Les scores de Ridge convertis par softmax ne sont pas des probabilités calibrées. Au méso, certains modèles d'arbres conservent 47/60 (joint natif), 11/60 (F3 seul), ou davantage selon l'ablation, tous correctement dans ce petit banc, mais les nuls ne sont pas évalués sur cet horizon. L'absence de sortie sur dix nuls avec couverture nulle est un refus global, non une maîtrise des alertes. C7 reste à calibrer sur des nuls nommés et support approprié; C8 ne peut pas transformer l'exactitude forcée des six mécanismes en décision qualifiée sur un système inconnu.

## Bilan scientifique
S90-D confirme la nécessité de séparer d estimé, D spatial et référence r calibrée, et montre comment le second canal mesuré permet une condition d'interaction correcte. Le succès sur le couplage nouveau en v² appartient à une hypothèse déclarée et transférée, non à une découverte indépendante du mécanisme. Les classes/signes de régimes ne sont pas des conséquences automatiques du seuil 4. La réplication des performances de signatures ne soutient aucune adoption : face à des observables directes adaptées du même flux, 0/6 portes positives, et aucune famille historique ne démontre un apport propre. La meilleure suite est une observation complémentaire réellement indépendante ou l'évaluation sur mécanismes indiscernables et données physiques réservées, plutôt que la multiplication des dérivés. V3.3.1 reste inchangée.

## Intégrité et portée du rejeu
Les 347 contrôles indépendants d'intégrité, cohérence numérique, périmètre, et rejeu mesuré réussissent. Les six fichiers de résultats/ajustements dérivés (DEV quatre, HELD deux) ont été reproduits exactement à l'octet près par régénération intégrale des flots et par apprentissage/reprédictions des matrices de batteries conservées. Indépendamment, 54 contrôles de recalcul par phase (18 descripteurs simples, 36 vecteurs complets de batteries et statuts, six mécanismes × trois préfixes × deux backends du premier D, rep0) passent exactement ; 108 contrôles de sous-échantillon au total. **Les matrices complètes de 29 champs n'ont pas été intégralement régénérées une seconde fois**. Le script complet est livré pour cette tâche, et le rejeu partiel ne doit pas être présenté comme l'équivalence exacte de tous les calculs natifs/F3. Les empreintes du gel, du moteur et des matrices complètes sont vérifiées. Le préheld a été sauvegardé et relu à distance (SHA256 14819b2db7c4a20b066f6265b1abbe1ea05a4f39f0e2b21c2d08c20709f0df1d) avant toute lecture HELD.
