# S43 — Banc réel indépendant : accélérations, force et classe nulle

## Résumé et portée

Source primaire : Lendt (2025), DOI 10.5281/zenodo.17629131, CC BY 4.0. Le téléchargement primaire a échoué (HTTP 403). Les 21 fichiers de la copie harmonisée, révision e22b4040d0dfd7d7694a3054f96d4d54cfdb57dd, ont été vérifiés par les empreintes SHA-256 LFS. Voir SOURCE_FR.md.
Le banc vise la cadence de contact mesurée par semelles chez des participants sains, pas l'inférence clinique ni la détection d'une phase. 22 fenêtres DEV, 20 réservées issues de 10 participants distincts. Les groupes réservés n'ont été téléchargés qu'après le gel des modèles. Les fenêtres non disponibles sont conservées dans le bilan. Le signal de force et les annotations IC ne sont pas fournis aux modèles.
Les trois axes ont produit 126 batteries natives valides, chacune accompagnée de cinq tirages de permutation, cinq IAAFT et cinq AR(1), soit 1890 batteries de substitution. 252 orientations contrôle-cible descriptives. Six parités batterie native/adapter float64 et six contrôles F1 directs; aucun changement du monolithe. F2 B3 et 3 axes externes sur pilote sont descriptifs uniquement.

## Comparaison hors échantillon

| Modèle | Ridge MAE contacts/min | ExtraTrees MAE contacts/min |
|---|---:|---:|
| Référence simple | 2.173889 | 1.707539 |
| +29 bruts | 2.104169 | 1.699316 |
| +C1–C3 bruts | 2.430832 | 1.697012 |
| +C4 brut seul | 1.550855 | 1.661465 |
| +nulls calibrés | 2.852266 | 2.287891 |
| +contradictions C4 calibrées | 2.570196 | 2.688086 |
| +bruts et nulls | 2.430018 | 2.255957 |
| +bruts + nulls + contradictions | 2.546782 | 2.438574 |
- ridge complet vs simple, delta MAE moyen par sujet +0.372894, IC95 % [-0.710860; +1.384909], participants améliorés 30.0%.
- ridge complet vs raw_z, delta MAE moyen par sujet +0.116765, IC95 % [-0.206254; +0.480188], participants améliorés 60.0%.
- trees complet vs simple, delta MAE moyen par sujet +0.731035, IC95 % [-0.273398; +1.626409], participants améliorés 40.0%.
- trees complet vs raw_z, delta MAE moyen par sujet +0.182617, IC95 % [-0.167169; +0.503692], participants améliorés 40.0%.
- Comparateur physique direct, fréquence spectrale dominante axe x (ambiguïté harmonique non corrigée) : MAE 50.859375 contacts/min.

### Signal secondaire C4 brut, non confirmatoire
- ridge: C4 brut seul + référence simple, MAE 1.550855 vs 2.173889, réduction 28.66%; delta IC95 % descriptif [-1.179194; -0.091966], 70% groupes améliorés.
- trees: C4 brut seul + référence simple, MAE 1.661465 vs 1.707539, réduction 2.70%; delta IC95 % descriptif [-0.294043; +0.162777], 50% groupes améliorés.
Cette comparaison était incluse dans les modèles gelés, mais l'intervalle est une analyse secondaire post-hoc non corrigée pour multiplicité. Le gain Ridge n'atteint pas le même niveau pour ExtraTrees. Il soutient une hypothèse d'utilité des témoins C4 bruts dans ce domaine, sans démontrer une valeur ajoutée de la tension ni une nouvelle classe physique. La prochaine réplication devra geler C4 brut contre la référence simple comme contraste primaire.

Critères de confirmation préétablis satisfaits : 0/12. Adoption du modèle de contradictions : **NON**. Les autres comparaisons d'ablation sont exploratoires et toutes conservées (masques de classe, ajouts/retraits de chaque méthode), aucune sélection après examen réservée.

## Tautologies et validité

- AR1: Hurst+DFA calibrés, 60/60 identités à 1e-10; beta+SpectralDimensionBruteInfo calibrés, 60/60.
- iaaft: Hurst+DFA calibrés, 60/60 identités à 1e-10; beta+SpectralDimensionBruteInfo calibrés, 60/60.
- perm: Hurst+DFA calibrés, 60/60 identités à 1e-10; beta+SpectralDimensionBruteInfo calibrés, 60/60.
- C3 natif/LevinaBickel : 60/60 identités; C4 natif/SpectralDimension : 0/0 identités.
- La porte C4 F2 ne doit jamais être comprise comme détecteur automatique de chaos ; états HELD : {'NON_APPLICABLE_NON_POWERLAW': 10}. La Voie 1 non calibrée donne {'saturation': 60}, sans qualification de régime physique.
- Les écarts numériques sont conservés dans les deux orientations. 19764 valeurs d'écarts C4 numériques appariés IAAFT sur HELD. SpectralRegime est nominal : nouveauté catégorielle et covariation descriptive avec chaque score numérique, pas une soustraction de catégories.
- Audit post-hoc ancres × 29 : 42480 cellules orientées réservées possibles, 26424 numériques. C3/LevinaBickel calibrés donnent exactement zéro sur 60/60 IAAFT. C4 spectral ne dispose d'aucune valeur qualifiée; ses 11 champs et leur disponibilité sont toutefois tous détaillés.
- L'écart calibré entre deux mesures algébriquement inverses reste une tautologie, même sous nul. Pour les modèles enrichis, une seule orientation et les représentants de l'information algébriquement redondante sont retenus; pour l'audit descriptif, tout est conservé.
- B=5 ne permet pas d'inférer au niveau de 5%; la qualification robuste n'est pas une garantie statistique. Les supports nuls dégénérés, insuffisants, non applicables et manquants sont séparés (RESULTATS_AGREGES.json). Les intervalles bootstrap portent uniquement sur l'erreur prédictive par participant, pour dix groupes au maximum.

## Limites et suite
Le banc a comparé des conditions fixes et non une transition temporelle. Aucune analyse de causalité, aucun filtrage sur la référence pour choisir une fenêtre, aucune optimisation après HELD. La contrepartie est que la localisation avant/après un contact connu ne fait pas partie du test prédictif (elle impliquerait un choix de fenêtre informé par la vérité). La durée de fenêtre est 12,8 secondes, pas une taille physique. Les conclusions sont spécifiques à cette copie de source et à ce sous-protocole.
La généralisation de toute propriété de C4 exige des répétitions sur d'autres appareils et populations indépendantes. Les dépendances exactes de C4 signalent un risque de comptage double, non une découverte physique. L'approche la plus défendable demeure le désaccord calibré par instrument, avec une vérité physique indépendante et des comparateurs simples.

## Reproduction et publication
Voir REPRODUCTION_FR.md et les empreintes des protocoles avant jeu réservé. Les modèles gelés et sorties individuelles restent privés. Les agrégats contiennent toutes les performances, non seulement le meilleur modèle.
