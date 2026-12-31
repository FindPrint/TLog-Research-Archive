# S44 réel — réplication indépendante de l'apport secondaire de C4

## Verdict
La validation externe est terminée : **22/22 fenêtres réservées, 11/11 participants indépendants**. Le signal directionnel S43 se retrouve dans les deux familles de modèles, mais le protocole confirmatoire n'est pas satisfait. Le choix de C4 n'est pas adopté comme amélioration générale de TLog.

Sur S43, la réduction de MAE de cadence par C4 brute atteignait 28,7 % avec Ridge, mais seulement 2,7 % avec ExtraTrees, sur dix personnes réservées. S44 visait à falsifier ce signal sur une mesure analogue et indépendante, non à optimiser un seuil.

## Source et protocole
Camargo, Ramanathan, Flanagan et Young (2021), *J Biomech* 119, 110320, [DOI 10.1016/j.jbiomech.2021.110320](https://doi.org/10.1016/j.jbiomech.2021.110320). La [description officielle du laboratoire EPIC](https://www.epic.gatech.edu/opensource-biomechanics-camargo-et-al/) confirme une acquisition IMU et forces de réaction sur tapis roulant. Dépôt primaire [DOI 10.17632/fcgm3chfff.2](https://doi.org/10.17632/fcgm3chfff.2). Données utilisées : dérivation Parquet documentée, révision fixe 28cd14a6e123c8eb8bfb47c5ef01ba29e55bd402 de [aicognition/mrsd-exo-ankle](https://huggingface.co/datasets/aicognition/mrsd-exo-ankle/tree/28cd14a6e123c8eb8bfb47c5ef01ba29e55bd402), CC BY 4.0, empreintes SHA256 vérifiées contre les objets LFS. La dérivation n'a pas été comparée octet à octet au dépôt primaire. Les alternatives GEDS et MAREA n'ont pas été utilisées (accès/volume indisponibles, aucune procédure d'accès contournée).

Le split par hash sépare totalement les 11 participants DEV et les 11 HELD. Pour chacun, deux fenêtres disjointes fixes de 12,8 s (128 blocs de 20 points IMU à 200 Hz). Trois axes accélérométriques de cuisse sont utilisés comme entrées. La référence de cadence d'une jambe provient de contacts mesurés par la forceplate droite (30 N / 50 N, durée minimale haute/basse). Les signaux de force et les identifiants ne sont pas des entrées des modèles. La référence est quantifiée par pas de 4,6875 contacts/min. Tapis, population et instrumentation diffèrent de S43 : il s'agit d'une réplication indépendante analogue, pas d'une identité de mesure.

Les critères, les modèles, le prétraitement, les fenêtres et le split ont été fixés avant le calcul HELD. Les 162 modèles ont été ajustés uniquement sur DEV et scellés au SHA256 374292306e17dc14abd8d5a5bb2834198a2c99b24d0835ab3356d6e3435b9db1 avant le premier téléchargement HELD. La reprise après interruption du téléchargement n'a entraîné aucun réajustement.

## Résultat primaire (contacts/min, 22 fenêtres, 11 groupes)
| Comparaison | Ridge MAE | ExtraTrees MAE |
|---|---:|---:|
| Comparateur simple | 3,48378 | 2,81983 |
| Simple + C4 brute | **3,11350** | **2,67120** |
| Simple + valeurs numériques C4 uniquement | 3,09258 | 2,61642 |
| Simple + statut / masque C4 | 3,43240 | 2,79986 |
| Simple + C4 d'un autre participant (appariement erroné, même fenêtre) | 3,57979 | 2,81314 |
| Simple + C1–C3 (sans C4) | 3,23655 | 2,97724 |
| Simple + C1–C4 | 3,17327 | 2,92628 |

Le protocole prévoyait trois conditions conjointes dans **chacune** des deux familles de modèles : réduction de MAE ≥5 %, borne supérieure de l'IC95 % par bootstrap apparié de participants <0 et au moins 70 % de groupes améliorés.

| Test primaire : C4 brute contre simple | Ridge | ExtraTrees |
|---|---:|---:|
| Réduction relative de MAE | +10,63 % | +5,27 % |
| Δ MAE (négatif=favorable) | −0,37028 | −0,14863 |
| IC95 % apparié, participants | [−1,12152; +0,30984] | [−0,43678; +0,08512] |
| Participants améliorés | 7/11 (63,64 %) | 5/11 (45,45 %) |
| Réduction ≥5 % | Oui | Oui |
| Borne IC95 % supérieure <0 | Non | Non |
| ≥70 % participants améliorés | Non | Non |
| **Adoption** | **Non** | **Non** |

La tendance est favorable dans la même direction que S43, mais la définition confirmatoire de la réplication échoue (2/6 critères). Les deux IC incluent une absence d'effet, voire une légère dégradation. Les 22 fenêtres ne constituent pas 22 sujets indépendants; l'unité du bootstrap est le participant (11).

## Information propre, qualification et ablations
La distinction valeurs/status est intéressante : C4 numérique seule améliore de 11,23 % et 7,21 % les deux modèles, mais ses deux IC incluent zéro. Le statut/masque seuls améliorent de 1,47 % et 0,71 %. C4 issue d'un participant différent dégrade Ridge de 2,76 % et n'améliore ExtraTrees que de 0,24 %. C4 correctement appariée fait mieux en moyenne que C4 mal appariée (+13,03 % Ridge, +5,05 % ExtraTrees), mais leurs deux IC95 % incluent zéro. Cela est compatible avec un apport numérique propre et correctement apparié; **ce n'est pas une démonstration confirmatoire d'information conditionnelle**.

Après C1–C3, l'ajout de C4 n'améliore que de 1,96 % et 1,71 % la MAE. Les IC appariés restent compatibles avec une dégradation. La fusion des quatre classes améliore Ridge de 8,91 %, mais dégrade ExtraTrees de 3,77 % face au simple. Les 16 sous-ensembles de classes et les 29 ajouts/suppressions isolés sont tous consignés (deux modèles). C4 seule est le meilleur sous-ensemble ExtraTrees parmi ces 16 comparaisons; Ridge C1+C3 (3,10215) ressemble fortement à C4 seule (3,11350). Des sélections rétrospectives parmi les 16 ou les 29 champs ne constituent pas de nouvelles validations. Aucune méthode n'a été choisie sur HELD.

Les comparateurs directs, pics spectraux et autocorrélation par axe, donnent des MAE comprises entre 14,14 et 53,27 contacts/min. Ils ne doivent pas être assimilés à toutes les méthodes possibles d'estimation de cadence : la fréquence dominante peut correspondre à une harmonique ou à une cadence bilatérale. Les comparateurs appris sont donc plus pertinents dans ce protocole.

## Contrôles d'instrument et cohérence native
- 44 fenêtres qualifiées et 132 batteries natives V2.5.5, 29 champs enregistrés; F1 saturation 132/132. Cela ne valide pas une interprétation physique de régime de la marche.
- Aux deux phases, CorrelationD2 est calculable sur 39/66 profils. SpectralDimension qualifiée n'est disponible sur aucun profil; les informations spectrales brutes restent présentes. Les absences ne sont ni compactées ni assimilées à zéro.
- Sur le sous-banc préfixé groupe ordinal 0 (6 profils DEV et 6 HELD), V2.6 vs V2.5.5 et avant/après transformation affine instrumentale 2x+1, référence de force inchangée : **321 paires numériques simultanément estimables dans chacune des comparaisons**, sans variation > rtol10⁻⁸/atol10⁻¹⁰ ni changement de disponibilité numérique V2.6. Des écarts d'arrondi existent; ne pas annoncer une parité bit à bit globale. Aucun avantage d'efficacité V2.6 n'a été évalué ici.
- Accélération locale de médiane : 134 cas d'oracle exacts et fonction source identique V2.5.5/V2.6; 3 batteries natives V2.5.5 entre original et accélération concordantes. La série complète initialement envisagée de tests de parité native V2.6 n'a pas été achevée séparément; ceci reste une limitation documentée.

## Complément descriptif B3, non inférentiel
Le sous-banc préfixé a été calculé sur six profils DEV et six HELD. Au total, 72 batteries de substituts (3 permutations et 3 IAAFT par profil). Les quatre diagnostics de bruit sont évaluables sur les douze profils. Différences orientées numériques qualifiées : DEV 1944 permutation et 1926 IAAFT; HELD 1872 permutation et 1908 IAAFT. F2 allégé : DEV {'pas de plateau': 1}, HELD {'indéterminé': 1}. Les rangs signés et contradictions ne sont pas des p-valeurs valides avec B3, et n'ont été utilisés ni pour réajuster les modèles ni pour annoncer un avantage prédictif. Le banc complet des nuls sur les 44 fenêtres reste non exécuté; ne pas assimiler ce complément à une calibration de puissance.

## Reproductibilité et reprise
Le premier transfert HELD a été interrompu par une restriction d'environnement. Le rapport provisoire historique et son résumé agrégé sont conservés (RAPPORT_ETAT_AVANT_REPRISE_FR.md et STATUS_AU_REFUS_AGREGES.json). Le propriétaire a explicitement autorisé une reprise dans le cloud Dot, sans nouvelle tâche Work/Codex. La reprise idempotente a validé les 16 premiers fichiers existants et téléchargé les six manquants, jusqu'à 22/22, sans changer les modèles. Aucun réentraînement ni modification de split.

Rejeux exacts des fenêtres natives DEV et HELD prédéfinies; le second calcul agrégé avec les modèles scellés confirme l'identité octet à octet des agrégats et des prédictions privées. Les résultats agrégés et toutes les prédictions sont conservés séparément des données sources; les fichiers individuels dérivés, le modèle scellé et les empreintes par sujet sont exclusivement privés. Le manifeste couvre les preuves ainsi que le code. PUBLIC_SELECTION.txt liste les seules pièces publiques autorisables; aucun signal ni donnée individuelle n'est redistribué.

## Recommandation scientifique
Le signal C4 numérique est plus crédible qu'une simple tautologie de statut ou de manque, car la tendance apparaît également sur cette source indépendante et dans deux familles de modèles. Néanmoins, les incertitudes ne permettent pas d'affirmer qu'il s'agit d'un apport robuste, encore moins d'une structure universelle ou d'une propriété spéciale de la formule T_log. Il faut qualifier cette piste sur une cohorte indépendante plus grande et une tâche complémentaire physiquement définie, en conservant comparateurs forts, appariement négatif et ablation. N'ajouter au monolithe aucun réglage entraîné sur cette réserve.
