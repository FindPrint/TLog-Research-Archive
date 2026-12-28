# S77 — Réponse dynamique aux perturbations contrôlées

Campagne du 27 décembre 2026 (Toronto). Quatre bancs synthétiques ou analytiques et contre-audit indépendant. V3.2.5, les textes historiques et H8 restent inchangés. Les six rubriques dynamiques C1–C6 de H8 ne sont ni des régimes exclusifs, ni les identifiants du registre historique des 29 champs. C7 modèle nul nommé et C8 métrologie/observabilité restent distincts et transversaux.

## Questions et discipline

- C1 : confinement, retour et sortie d'une enveloppe explicitement définie.
- C4 : susceptibilité, temps de relaxation et réponse à une impulsion dans une métrique et un temps connus.
- C6 : divergence contrôlée entre deux trajectoires, à horizon fini ou tangent quand il existe; ne pas assimiler une expansion transitoire à du chaos.
- C2, C3 et C5 : formes, transition et complexité, avec les 29 mesures séparées, sans fabriquer une moyenne de dimensions incompatibles.
- C7/C8 : préciser le modèle nul, les statistiques, les directions d'excitation réellement couvertes, la qualité de l'instrument et le coût de mesure; distinguer rejet, qualification, abstention et absence présumée.

Égalité de lectures/interventions à l'intérieur des plans déclarés, non égalité démontrée des coûts de laboratoire. Tous les gels et poids réels ont été relus en privé avant réserve; aucune fusion d'échantillons dépendants, aucun ajustement HELD. Une mesure du modèle synthétique n'est pas une expérimentation physique réelle. Un échec de puissance ou une cible non-estimable ne constitue pas un succès.

## C — Exciter et observer : un mode instable peut rester invisible

S=diag(.85,.85), stable; U=diag(.85,1.06), mode instable dans y; T=[[.85,.8],[0,.85]], stable non normal avec expansion transitoire de norme maximale 2,1946 sur 64 pas dans la métrique fixée. Les réponses exactes A^t e_i à des impulsions ±δ e_i ont des vérités indépendantes du capteur. L'expansion à temps fini de T ne prouve pas chaos et le système U instable n'est pas non plus une preuve de chaos.

512 groupes appariés, trois vérités et cinq vues (7 680 lignes non indépendantes), 64 lectures et quatre impulsions par vue. Excitation e1 puis lecture x donne la même loi exacte pour les trois modèles; mesurer y en plus de x, sans modifier l'excitation, est toujours indiscernable. Exciter e2 et mesurer seulement x permet de détecter T, sans séparer S et U. Le plan JOINT e2→x et e2→y distingue les trois. Ce plan a des distances de Mahalanobis déclarées 21,6204, 24,1305, 32,3994; C8 qualifie si minimum≥4. Modèles/templates entièrement connus a priori, donc la classification ne mesure pas un avantage de TLog.

| Plan | S correct/512 | U correct/512 | T correct/512 | Refus de classification |
|---|---:|---:|---:|---|
| Répéter e1→x | 0 | 0 | 0 | 512/512 chacun |
| Changer uniquement direction, e2→x | 0 | 0 | 0 | 512/512 chacun (C7 partiel T distinguable) |
| Changer uniquement observation, e1→y | 0 | 0 | 0 | 512/512 chacun |
| Excitation et capteurs complémentaires | 512 | 512 | 512 | 0 |
| Capteur y déclaré mais réellement x | 512 | 0 | 512 | 0 : 512 U faussement stables |

Sous S dans JOINT, 23/512 faux rejets C7 d'au moins un des deux contrastes, borne Wilson supérieure <.10. Tests propres U et T 512/512. La classification et les rejets sont des sorties distinctes; une règle préspécifiée retient S par vraisemblance même quand l'un des deux contrastes est rejeté, ne pas effacer ce désaccord. Six vérifications sur six, dont contrôles structurels G1/G4/G6 et contre-exemple annoncé G5, pas six gains scientifiques. C7 peut tester la différence de réponse même si l'ensemble des mécanismes est non identifiable, C8 ne certifie pas l'implémentation du capteur déclaré. Une mesure ou intervention complémentaire peut apporter de l'information réellement nouvelle.

## D — Même équilibre, mobilités et réponses différentes

Deux modes de champ gaussien spatial idéalisé avec même covariance stationnaire χ_j=(mass+q_j)^−1 mais dynamiques OU différentes, mobilité M=1 ou M=q_j, réponse exacte λ_j=M_j(mass+q_j). Le mode bas peut être plus rapide sous mobilité conservée à L=4 (q≈2) et plus lent à L=8 et 16 (q<1). La susceptibilité statique ou la géométrie n'est pas le taux de réponse. La dimension spatiale D=2/4/6, les deux coordonnées actives projetées, les observables et les dimensions estimées sont distinctes. Ce modèle gaussien n'est pas une validation de la dimension critique supérieure d=4 d'un modèle quartique.

72 groupes appariés, 1 584 vues de géométrie, 3 168 appels, 36 batteries natives complètes, 1 728 contrôles exacts du classement à même n, erreur de récurrence de réponse maximale ≈2,13×10^−14. À coût de lecture fixé, le comparateur gaussien privilégié (modèle connu) passe de Brier .029508 passif à .019786 avec impulsion. Gain .009722, IC [.001320,.019821], sous la marge .02 prédéfinie : non adopté. Le comparateur dur de retard 1 obtient .243056 mais ne fournit pas la même signification probabiliste. 1/6 portes : uniquement l'identité structurelle stationnaire/IID, pas d'adoption. Concordance du classement par d pour le taux plus rapide 42/72 (TwoNN), 51/72 (Levina–Bickel), sous le critère fixé. Catégorie autour de 4 stable dans toutes variations n,w,m,τ seulement 24/144 et 33/144 vues; m8→4 change la catégorie 84/144 et 99/144. Variation d'unité ×2/÷2 exacte. Ces variations changent le support de mesure, pas la dimension spatiale physique.

Dans les 36 batteries natives, 34/36 MaxLyapunov bruts positifs malgré des taux de réponse OU tous négatifs; les sorties de croissance natives sont qualifiées LOCAL_DESCRIPTIVE, pas preuves de chaos. CorrelationD2 0/36 estimables, dimension spectrale 15/36 disponibles. Ne pas imputer ces absences comme dimensions nulles. Les tests numériques/contrôles indépendants reproduisent les probabilités et réponses, pas une expérience physique nouvelle.

## B — Interactions et réponse future à une impulsion

64 DEV, 32 REF, 64 HELD; 2^6 facteurs croisés par split : confinement cubique, couplage, bistabilité, relaxation, modes de drive et rétroaction. Impulsion randomisée selon deux amplitudes et quatre axes signés, trajectoires témoins et deux doses partageant la même réalisation de forcing. Les six cibles sont des réponses futures calculées sur les trajectoires jumelles : sortie d'enveloppe, sous-linéarité de dose, franchissement relatif, récupération terminale, réponse des deux coordonnées et expansion terminale. Elles ne déclarent pas le chaos. Les 29 champs de A et les features simples sont comparés sur le même flux; deux bras de sondage (quatre lectures à t257) à budget égal, répétition A vs mesure orthogonale y. C1/C4 évalués par les cibles définies, pas une dimension; les 35 contrastes factoriels de paires/triplets sont descriptifs, pas une matrice de causalité entre les classes.

0/6 portes R0 au primaire w128/h64. Brier joint simple .116616, +29 .127568, H8 .136146; répétition .119313 vs mesure orthogonale .120349 à même budget (aucune supériorité). C8 à couverture .50, risque .182292 vs confiance .119792. Dans DEV et HELD, la cible expansion terminale n'a aucun positif à h64 et h128; à h16 un cas positif sur 64 respectivement. **Discrimination C6 non estimable** à h64/h128 : les scores numériques d'une cible constante sont descriptifs, pas un test confirmé. La récupération est elle-même très déséquilibrée aux horizons tardifs.

Amendement R0a **pré-HELD après consultation des vérités DEV** (pas après résultats réservés): une régression du log-gain terminal continu, avec sa borne de résolution, afin de conserver une cible informative même quand l'expansion binaire est nulle. R0 inchangé; fit et protocole R0a sauvegardés dans le même gel privé avant HELD. 0/3 critères supplémentaires. MSE log-gain simple 12.4543, +29 17.0839; sondage complémentaire 12.4775 vs répétition 12.5812, gain .10376, IC [−.12015,.32626], Holm .588. Aucun ajustement sur le test. Ce supplément n'est pas une réplication indépendante de R0.

189 modèles, 217 728 prédictions originales et 18 modèles/3 456 prédictions continues, 86 822 assertions audit interne, 8 groupes/24 batteries exacts. Le contre-audit séparé reconstruit les sorties, les 105 entrées d'atlas, les cibles et les poids sans HELD refit. Ce banc stable/récupérateur donne précisément les limites de la conception pour une discrimination de C6; ne pas régler les seuils de classe après la réserve.

## A — Perturber deux fois : prédire la réponse d'une réalisation nouvelle

48 DEV +12 REF +48 HELD indépendants, six familles d'oracles (spirales contractantes, non-normal stable, rotation neutre, expansion faiblement non bornée, baker idéal, flot bistable). Trois politiques appariées : duplicate deux mesures du contrôle, controlled contrôle plus perturbation, mismatch perturbation plus erreur de gain. À fenêtres 48/96/192 et horizons 16/64/192. Les prédictions utilisent uniquement un premier probe de durée connue, avant la réponse cible d'un deuxième état initial indépendant du même système. Les cibles sont sortie finie C1 d'un rayon, retour de séparation C4, expansion C6 d'au moins facteur deux; aucune n'est équivalente à une preuve de chaos. Les taux asymptotiques idéaux/tangents directionnels distincts sont tracés. Le comparateur vrai état antérieur est privilégié et n'est pas un comparateur à information sensorielle égale. Les rangs C7 des 12 témoins sans intervention sont descriptifs, pas des p-valeurs à 5%.

À w96/h64, résultats des cinq portes :
- SIMPLE acquisition redondante .107823 → acquisition perturbée .098727 (gain .009096, IC [−.005718,.024167], seuil .01).
- SIMPLE perturbé .098727 → +29 .090503 (gain .008224, IC [−.007850,.026863]).
- C6 ajouté à RAW29 sur l'expansion réelle : .137593→.127877 (gain .009713, IC [−.019763,.042880]).
- C6 seul .11775→C6+rangs .13362, détérioration.
- Couverture appariée .50: risque erreur de confiance .090278 contre C8 challenge .152778, détérioration. Sélection au niveau du lot, pas seuil opérationnel prospectif. Coût du challenge indépendant non compté.
**0/5 portes passent.** Le vrai état privilégié du premier probe obtient un Brier .042417 (décrit la valeur potentielle d'une acquisition mieux observée, pas un gain TLog). C1 sortie à h16 aucun positif développement ni réservé, h64 seulement 1/48 HELD; ne pas lire une bonne perte numérique comme discrimination. À h64, 18/48 expansions réelles, dont deux systèmes stables non normaux. MaxLyapunov brut positif à w96 controlled pour 6/8 spirales contractantes, 8/8 non normaux stables et 7/8 rotations neutres, malgré taux asymptotique non positif.

Important : le script gelé R0 a produit les 432 batteries HELD et les prédictions sérialisées, mais le rapport s'est interrompu après calcul des cinq portes par KeyError de la variable de fenêtre d'un comptage MaxLyapunov descriptif. R1 est un **adaptateur de rapport post-HELD** d'une ligne, correction de ce champ de fenêtre vers w96 primaire (règle annoncée). R0, fit, HELD et prédictions restent inchangés, journal d'erreur et diff publiés. R1 recalcule les résultats uniquement à partir des prédictions gelées. Le contre-audit indépendant vérifie que les statistiques des portes R0 sont exactement celles de R1, sans nouvel ajustement ni réserve. Ne pas traiter R1 comme nouvelle confirmation scientifique.

## Conclusion pour S77

Les bancs A et B ne confirment pas de bénéfice prédictif général des 29 estimations pour une réponse future. B comporte une cible expansion trop rare pour être évaluée au primaire; son supplément continu déclaré avant HELD échoue aussi. C est un **témoin contrôlé particulièrement instructif** : une bonne observation sans excitation du mode pertinent peut ne rien révéler, de même qu'une bonne excitation avec mauvaise observation. Les deux sont nécessaires dans ce modèle à modes cachés. Une calibration fausse détruit cette information. D rappelle que la dynamique de réponse n'est pas déterminée par la géométrie d'équilibre ni par une dimension de référence.

Conserver C1 confinement, C4 relaxation et C6 expansion/chaos **distincts**, C2/C3/C5 structure et transition complémentaires, C7/C8 transversaux. La piste future serait de qualifier conjointement le plan d'excitation et de mesure, et sa validité lorsqu'une intervention n'est pas faisable. Vérifier des réponses indépendantes, pas fabriquer un seuil de confiance par moyenne de dimensions. Aucune nouvelle classe ni modification de r=4 n'est adoptée. V3.2.5 reste seule référence, H8 texte candidat intact, expériences séparées.

[Archives et empreintes](ASSETS.md) · [A](A_response/README_S77_A.md) · [B](B_interactions/README_S77_B.md) · [C](C_excitation/REPORT_FR.md) · [D](D_field_response/README_S77_D.md) · [V](V_review/README_S77_V.md).

### Reproductibilité
A : 396 fit heads, 171 072 probabilités réservées, 6 groupes/54 batteries rejoués exactement, toutes prédictions/résultats exacts. 7 247 contrôles locaux et 338 714 assertions du contre-audit (dont vérification du correctif R1). B : 464 876 assertions du contre-audit, tous modèles principaux et continus et leur atlas vérifiés. C : 578 153 assertions indépendantes. D : 30 553 contrôles locaux et 137 727 assertions du contre-audit. Chaque nombre de vérification est un compteur d'opérations et non une unité expérimentale indépendante. Les fichiers lourds de données et fit sont inclus dans les ZIP; aucun monolithe embarqué.

### Rejeux et audit
A : 396 modèles, 171 072 probabilités, 54 batteries sur six groupes rejouées exactement avec prédictions/résultats exacts; 7 247 contrôles locaux, 338 714 vérifications séparées. Le journal R0 public masque le seul chemin absolu d'exécution; l'original exact est conservé séparément en privé. B : 464 876 assertions du contre-audit, modèles binaires et continus et atlas vérifiés. C : 578 153 assertions indépendantes; D : 137 727 vérifications indépendantes en plus des 30 553 locales. Le compte des assertions ne représente pas autant de groupes indépendants. Cinq archives avec manifestes, répliques de calcul et données synthétiques. 
