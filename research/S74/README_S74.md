# S74 — Carte H7, rôles observables et hypothèses concurrentes

**Objectif :** distinguer confinement/étendue/retour (C1), saturation-rugosité (C2), géométrie/transition (C3), ralentissement/réponse (C4), complexité (C5), chaos (C6) et contrôles nuls/qualification (C7). Ces rubriques de mesure ne sont pas nécessairement sept phases ni une chaîne ordonnée. Elles peuvent s'intersecter, se superposer, disparaître sous une projection ou dépendre de l'horizon. Les textes théoriques historiques C1–C4, le nouveau C1–C5 de l'auteur (original privé intact), et la V3.2.5 restent distincts et non modifiés. H7 est un candidat à tester, non une adoption. À la demande de l'auteur pendant S74, une proposition séparée [H8](H8_PROPOSITION_FR.md) scinde le nul statistique (C7) et métrologie/observabilité (C8). Aucun critère S74 n'a été modifié par cette proposition.

## D — audit théorique et 29 estimands

Le registre de la V3.2.5 a été audité complet : 29 champs et types, unités, supports et dépendances algébriques ; 754 contrôles analytiques et huit empreintes du paquet D vérifiés. H4 opérationnel a 7/5/6/11 champs. Le nouveau H5 littéral conserve ces regroupements et ouvre C5 nul transversal, donc 7/5/6/11/0. H7 littéral déplace ces blocs vers C2/C3/C5/C6 et comporte C1 et C4 sans nouveaux observables, C7 transversal, donc 0/7/5/0/6/11/0. Renommer sans modifier champs, masques, poids ou modèle ne peut pas changer les prédictions. H7 typé exploratoire différent [0,7,4,0,14,1,3] rend explicite le rôle propre des estimands et ne doit pas être amalgamé au H7 littéral. Le registre `D_theory/H7_REGISTRY.json` ne réattribue pas les champs de l'outil.

Le monolithe compte des témoins, catégories et dérivés et non 29 dimensions physiques; DANCo, homologie persistante et Kolmogorov exact restent exclus ; Grassberger-Procaccia est une implémentation de D2, pas un estimateur indépendant additionnel. Certaines valeurs F3 (Higuchi clippé [1,2], dimension spectrale qualifiée [1,2]) ont un signe négatif par construction autour de 4; les estimateurs natifs ne sont pas tous clippés. La borne de recherche de plateau D2 natif 2 log10 n limite le passage de 4 pour n<100. d,r,n,w et unités ne sont pas interchangeables ; n>1 à d/r fixes ne change pas le signe de T_log. 

Le rapport D et l'amendement exploratoire H7 proposent des observables indépendants pour confinement, relaxation/response et sensibilité, sans imposer que toute dimension coïncide avec 4. Les témoins exacts de dynamique bornée sensible vs translation non bornée régulière et géométrie égale mais réaction distincte ne sont pas des nouvelles données expérimentales. Le texte original C1–C5 est conservé (19 291 octets, empreinte privée vérifiée); il n'est pas diffusé dans le paquet public. Aucun changement au texte historique.

## A — falsification factorielle des rôles

610 groupes indépendants (112 TRAIN,141 CAL,117 références nuls,240 HELD), 1344 observations bruit/branche, 4032 enregistrements batterie dont 3660 calculs distincts (partage exact des observations alias), 116928 objets champ. Neuf orientations entre 64/128/256. La vitesse de retour linéaire (.55 ou .97) varie indépendamment du changement d'offset futur ; le bruit de mesure est un autre facteur, q1/q3 structure source. Le témoin modulo donne une dynamique compacte à branches uniformes et un relèvement non borné ayant le même observable et taux tangent positif ln b. L'alias est exact, aucune prédiction des deux labels opposés (bornage et chaos compact) ne peut être meilleure que Brier .25 sur paires équilibrées à observations identiques. 40 paires réservées ; l'alerte compact power = lift FPR. H4 14/40 simultanément, H4 IID faux 5/40, rapides et lents 0/40. Ce critère de détection simultané est impossible sous le contrat d'observation, pas une invitation à ajuster les seuils. La dérive de l'offset est une vérité opérationnelle, non une transition physique universelle.

| Variante | Brier |
|---|---:|
| Simple duplicata | .110793 |
| Simple sonde | .120711 |
| H4 = H5 = H7 littéral | .113610 |
| H5_NULL = H7_NULL | .144846 |
| mêmes champs + sonde non groupés | .136769 |
| H7 groupé + sonde | .136693 |
| H7 typé + sonde | .135696 |

**0/4 portes**, malgré petite différence de pondération H7 typée +.000997 (IC positif, Holm 5.88e−8) sous marge .005. Gain sonde global −.009918; seulement l'axe lenteur s'améliore localement .184126→.169521. La mesure de réponse requiert qualification indépendante : avec ln(.55)=−.597837, seulement 14/120 vues faible bruit qualifiées (médiane estimée −.07703), avec ln(.97)=−.030459, 90/120 (médiane −.01420). À bruit fort 1/120 vues pour chacune ; vues corrélées, pas unités indépendantes. Le support de mesure ne certifie pas la dynamique. Bibliothèque nulle de 117 groupes en trois familles, 29 champs ×6 références, rangs et disponibilité séparés (292320 objets), pas preuve causale ni FPR universelle. Les caractéristiques des mêmes champs et les poids identiques donnent EXACTEMENT les mêmes prédictions H4/H5/H7 ; nul C5/C7 identique aussi. 48 464 contrôles du banc, vérification de l'ordre des caractéristiques sur les 189 fits par refit DEV/CAL et max probabilités exactes, 2 groupes rejoués, indépendante de la réserve. Toute décision d'adoption rejetée.

## C R0 → C R1 — défaut de déploiement découvert et nouvelle réserve

**R0 invalide pour l'évaluation scientifique prévue.** L'entraînement des statistiques simples ordonnait S0...S10 ; le rechargement JSON trié ordonnait S0,S1,S10,S2...S9. L'audit indépendant (1 566 assertions sur les données archivées) a reproduit les prédictions incorrectes et confirmé le changement de colonnes pour les 94 modèles. Le rejeu exact d'un logiciel défectueux n'est pas une validation ! Les résultats 2/4 calculés sur R0 ne contribuent pas aux conclusions. L'archive et les résultats originaux sont conservés et explicitement invalidés pour la preuve. H4/H5/H7core à mêmes données reste une équivalence mathématique.

R1 a restauré l'ordre numérique de fit, sans refit, sans changer le modèle ni les seuils, fit original SHA cacc53a283b656b0db41396e251879a006d549e5dade3d6d31dadd88ae03d092. Exposé R0 corrigé **post-hoc** donne H7extra .234613, H7core .244922, H7red .255563, UniformExtra .238077, Simple+extra .260842 ; 3/4 portes numériques mais aucun poids confirmatoire. Protocole R1 et fit original ont été gelés et relus en privé avant la nouvelle réserve. 64 nouveaux groupes tous nouveaux (même générateur HELD factoriel, seed namespace 7403991), six cibles qui peuvent coexister (bornage, tanh, changement imposé, relaxation AR, modes, carte expansive). Capteurs complémentaires de bornage et réponse comparés à deux mesures redondantes, même nombre de lectures; données synthétiques. 94 modèles gelés, 36096 prévisions fraîches, 72 batteries fraîches dont 8 témoins de qualification. Tous 94 équivalents à l'ordre de fit et prédictions contrôlées exactes ; audit indépendant 4 250 assertions, 576 tableaux régénérés, rejeu intégral 3 vs2 workers exact.

| Variante | Brier réserve fraîche |
|---|---:|
| Simple | .273472 |
| RAW29 non groupés | .238492 |
| H4=H5=H7core | .239635 |
| Simple+extra | .243653 |
| UniformExtra | .232979 |
| H7red | .245175 |
| H7extra | .228652 |
| Chaîne forcée | .291667 |

Deux des quatre portes passent : H7extra vs H7core +.010983 (IC [.007599,.014600]) et vs H7red +.016523 (IC [.012030,.021008]); H7extra vs UniformExtra +.004327 sous marge .01 ; vs Simple+extra +.015002 mais Holm .266154. **Gain des mesures complémentaires dans ce modèle, non supériorité spécifique H7**. Ralentissement seul Simple+extra Brier .0375 (1/64 erreur), H7extra .0848 (2/64), H7core .1423 (9/64). H7extra dégrade même l'axe chaos (.3504 vs .3454 core). Une des 16 partitions pseudo égale/surpasse H7extra, diagnostic descriptif. Le code de chaîne forcée 7 codes pour 64 combinaisons, reconstruction exacte au mieux 7/64 dans ce code, non borne des représentations libres. C7 stress : 4/4 refus gap/constant, 4/4 quantifié/clean disponibles descriptivement, pas un nouveau régime. 

## B — criticité géométrique et ralentissement : mécanismes séparés

36 DEV et 48 HELD (6 familles : fold cubique, Hopf supercritique, changement abrupt de moyenne OU, approche du fold sans franchissement, dérive instrumentale de OU, stationnaire OU), 504 batteries ; 9 horizons passés/futurs et rétrospectives séparées. Les seuils de contrôle, relaxations et réponses sont calculés à partir du mécanisme analytique indépendamment des 29 champs. Les mesures dites directes incluent contrôle courant, tendance passée, amplitude finie et sondes physiques idéalisées τ/χ ; ce sont des informations complémentaires dans le simulateur, pas une intervention expérimentale ni un comparateur à observations identiques. Les cibles de transition sont l'événement de paramètre/abrupt dans l'horizon futur, non un verdict basé d=4 ; ralentissement ratio τ_cut/τ_start≥1.25. Les fenêtres avant/autour/après ne sont jamais des caractéristiques prospectives supplémentaires.

**Correction R1 avant HELD**, préservant R0 : le schéma Euler initial du Hopf donne un rayon linéarisé qui peut dépasser 1 pour μ<0. 12/42 témoins de cette erreur, 42 solutions non réservées testées incluant μ=0, pas exact radial+rotation à μ constant sur chaque intervalle, bruit additif en splitting (pas intégration SDE exacte), erreur max 4.27×10⁻¹² contre solve_ivp. 30 groupes DEV non Hopf recopiés bit à bit, six Hopf recalculés, oracles/labels/sondes inchangés; refit avant réserve. Actual fit R1 sauvegardé privé et relu à l'octet près. Audit ordre des caractéristiques 6600 contrôles, 2100 modèles, colonnes explicites, matrices/coefficients refit et digests exacts ; écart de layout mémoire BLAS 1.22×10⁻¹⁵ dans un essai différent, mêmes valeurs et layout contigu recomparés exactement. Aucun ajustement post-HELD.

Tous neuf horizons estimables; HELD 9/48,18/48,24/48 événements paramétriques/abrupt futurs ; 24/48 ralentissement (fold/Hopf qui franchissent et fold qui ne franchit pas). Les passages d'état observé sont 7/8 fold, 7/8 Hopf et 8/8 abrupt ; un de chaque bifurcation reste censuré par la fenêtre. Les ratios τ fold 1.63–3.73, Hopf 1.99–11.2, approche sans franchissement 1.518 ; Hopf susceptibilité DC ratio 1.067–1.132, distincte de l'enveloppe (la phase limite peut rester neutre). Abrupt τ ratio 1 mais ACF autour-avant augmente 8/8 : une statistique descriptive peut réagir à un saut de moyenne sans ralentissement analytique. Abrupt et stationnaire partagent la loi de préfixe sans connaissance du futur changement, pas paires exactes.

| Duel | L2 gain | ET gain |
|---|---:|---:|
| simple → +29, transition | −.030880 | +.005195 |
| mesures directes → +29, transition | −.001622 | −.007518 |
| H7 C4 direct → C3+C4, transition | −.003806 | −.001680 |
| H7 C3 → C3+C4 direct, ralentissement | +.169632 | **+.072182** |

**1/8 portes**, la dernière ET ralentissement (IC [.04812,.09838], Holm2.84e−14; L2 Holm .38991 malgré gain positif). Le Brier ET C3 .08923→.01704 diagnostique le ralentissement dans ce banc à sondes directes, non un test d'anticipation d'événement. Les 29 champs supplémentaires ne démontrent pas un gain prospective de transition, ni une référence universelle 4. Les nuls stationnaires présentent encore des faux positifs, aucune alerte de régime adoptée. Oracle τ et susceptibilité sont propriétés différentes, C3 géométrique ≠ C4 réponse. Les cibles et horizons sont corrélés, les scores restent agrégés groupe. Tous échecs conservés.

## Conclusion, ce qui est démontré et ce qui ne l'est pas

S74 apporte trois résultats : (a) le renommage H4/H5/H7 à entrées égales est une identité ; (b) le confinement ne se déduit ni de la rugosité ni du chaos, et le ralentissement peut être observé sans changement de régime ; (c) des observables d'acquisition complémentaires peuvent être utiles (C-R1, B axe ralentissement) mais ne valident pas la supériorité spécifique H7. Le contrôle de qualité a découvert un défaut de déploiement du banc C-R0, explicitement conservé et invalidé. C-R1 utilise le même fit, des colonnes correctement ordonnées, et une nouvelle réserve ; B corrige un défaut du générateur avant réserve. Les tests et les rapports prouvent la cohérence d'exécution, pas une loi des régimes universelle. Aucune nouvelle version de monolithe ne s'impose scientifiquement.

Je recommande de conserver la carte H7 en tant que **rubriques d'observation**, sans imposer leur ordre ; la proposition H8 offre une séparation du nul statistique et de l'observabilité, à formaliser et falsifier séparément. [Audit de théorie D](D_theory/RAPPORT_S74_D_FR.md), [amendement expérimental H7](D_theory/H7_AMENDEMENT_EXPLORATOIRE.md), [proposition H8 non testée](H8_PROPOSITION_FR.md). Le texte original privé C1–C5, les deux textes historiques et la source universelle sont conservés ; aucun document privé ni pickle distribué dans la sélection publique. [Archives et empreintes](ASSETS.md). La source V3.2.5 `e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc` a repassé vérification théorie/sections/registre et tous tests unifiés. Les résultats sont des simulations ou contrôles analytiques, aucune expérience physique réelle nouvelle de S74 n'est revendiquée.
