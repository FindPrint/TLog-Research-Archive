# S20 — Transitions posturales physiques, observations complémentaires et contradictions

Source publique UCI v341 HAPT, https://archive.ics.uci.edu/dataset/341/smartphone+based+recognition+of+human+activities+and+postural+transitions, source SHA-256 4ac4ae064227c07045a99551876b54d204837e995e298b6488559e209b3deb09. Même corpus que S19, nouvelle question et nouvelles fenêtres : transition STAND_TO_SIT (7) versus station debout (5), et non montée/descente d'escalier. Les labels d'activité vidéo et indices d'expérience sont fournis par la source ; ils ne mesurent pas la fiabilité instrumentale. Accélération en g, gyro en rad/s, cadence 50 Hz. Les paires de fichiers possèdent la même longueur de support ; aucun timestamp indépendant ni garantie de skew hardware documentée. L'origine exacte des indices n'étant pas explicitée, convention 1-based adoptée avant calcul, incertitude ±1 échantillon au bord de la transition ; contrôle éloigné de la limite. Aucune extrapolation de localisation aveugle.

Protocole gelé : premier événement éligible par expérience, 64 points pré et post du changement de label, contrôle de 128 points dans le segment debout précédent, sans recouvrement avec le préfixe de transition, deux canaux acc x/gyro x. 118 fenêtres appariées (59 expériences) ; deux expériences rejetées (21, sujet10 et 26, sujet13) faute de paire admissible ; pas de lacune observée dans les fenêtres retenues. 62/24/32 fenêtres train/cal/test par 16/6/8 sujets sans chevauchement. Les huit sujets réservés sont les unités de bootstrap, non les 32 fenêtres. Sélection à labels connus ; pas d'annonce prospective du changement. 472 batteries natives, 29 emplacements par profil. Les statistiques et contradictions utilisent le même budget de mesure ; les classes sont des profils dérivés, non de nouvelles dimensions physiques.

| Méthode | NLL réservée (32) | Erreurs /32 | Erreurs /16 retenues |
|---|---:|---:|---:|
| Simple | .265962 | 4 | 0 |
| Médianes de classe | .243030 | 3 | 0 |
| Profils bruts | .211938 | 3 | 0 |
| Contradictions seules + simple | .278461 | 6 | 0 |
| Bruts + contradictions + simple | .237088 | 4 | 0 |
| C4 indirecte | .179045 | 4 | 0 |
| Simple + d/T | .294588 | 5 | 1 |
| Combiné + d/T | .236198 | 4 | 0 |
| Axes orientés (quatre) + simple | .243369 | 4 | 0 |

Contrastes principaux gelés du combiné : versus simple Δ logloss moyenne-sujet −.028875, IC97,5 % [−.165449;+ .104522] ; versus brut +.025150, IC [−.080781;+.127402]. Aucun critère pilote ne passe. C4 indirecte donne un logloss localement inférieur, mais plus d'erreurs totales que brut et résultat secondaire sans confirmation ; impossible de conclure à un gain robuste. La performance à couverture rétrospective 50 % est au plancher (zéro erreur pour la plupart). Couverture opérationnelle simple 14/32, brut11/32, combiné16/32, toutes sans erreur parmi les retenues ; comparaisons de risque nécessitent la couverture. C1–C4 (15 sous-ensembles + vide), 29 ajouts/retraits avec reconstruction des agrégats, d/T et deux orientations lag-OLS dans chacune des époques figurent dans results.json. Les axes sont des gains de prédiction descriptive sur demi-bloc, pas une identification causale. Les contradictions comparent un seul post au pré : aucune persistance de longue durée revendiquée.

La disponibilité des 472 emplacements-profil est 472 pour la majorité des champs, D2 31, dimension spectrale physique 150, MFA et MaxLyapunov 340, SampleEn 465. N/A conservés. La dimension d proxy est une agrégation de quatre champs, pas une référence physique ; T_log=(d−4)ln64 reste affine à longueur fixe, scores et décisions pratiquement identiques. F1/F2 deux fenêtres de développement, MC réduit 5, preuve de compatibilité seulement.

Rejeu exact cache réussi : 118 hashes fenêtres, 472 axes et profils archivés, ajustements/seuils/scores/métriques identiques. Pas de nouvelle batterie lors du rejeu. Les fenêtres raw sélectionnées, labels, fichiers sources/empreintes sont joints. Le ZIP officiel complet n'est pas dupliqué (URL et SHA). Noyau gelé intact. Aucun nouveau résultat de fiabilité instrumentale, nouvelle classe ou régime physique établi.
