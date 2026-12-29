# S87-A — Ordre RR et anticipation d'un changement de rythme

**Recherche méthodologique uniquement : aucun diagnostic, alerte clinique ou recommandation individuelle.**

## Protocole et intégrité

Développement sur LTAFDB, réserve externe AFDB entièrement distincte dans le protocole. Les étiquettes .atr sont indépendantes des entrées RR dérivées des détecteurs QRS; aucune tension ECG brute utilisée. Les marqueurs non-battement (dont T ajouté manuellement dans LTAFDB) sont exclus dans la préparation vérifiée. Le rythme connu par référence sert uniquement à définir le risque de nouvelle transition AFIB; il ne constitue pas une entrée prédictive et n'est pas un diagnostic automatique en temps réel. Landmarks chaque heure entière à partir de zéro; suivi de 30 min requis, AFIB déjà actif exclu, autres rythmes retenus. On ne sélectionne pas les fenêtres d'après le futur événement. Les segments de fin d'enregistrement insuffisants sont censurés. Une transition AFIB après landmark et avant 5/15/30min est l'étiquette binaire. Les enregistrements constituent les unités de séparation et d'inférence, pas les battements ni nécessairement les personnes.

### Groupes et qualification

Développement: 1859 landmarks bruts, 843 éligibles, 968 AFIB déjà présent, 18 rythme inconnu, 30 suivi incomplet. 37 groupes train / 16 CAL, 607 / 236 landmarks.
AFDB: 226 landmarks bruts, 136 éligibles sur 22 enregistrements, 88 AFIB déjà présent, 0 rythme inconnu, 2 suivi incomplet.

| Support | Couverture technique des éligibles | Durée réelle Q10/Q50/Q90 secondes | Qualification |
|---|---:|---|---|
| micro | 100.00% | 38.8 / 53.0 / 63.7 | OK:136 |
| meso | 100.00% | 75.4 / 105.8 / 127.0 | OK:136 |
| macro | 100.00% | 151.1 / 212.8 / 251.2 | OK:136 |

Les supports 64/128/256 battements ne constituent pas trois fenêtres de durée physique fixe. Refus des supports avec manque de battements, RR non valides ou lacunes >10s. Les valeurs ne sont pas compactées. Ordre réel ou permutation déterministe du même multiset; les descripteurs d'ordre sur permutation n'ont pas d'interprétation temporelle. La distribution simple est rigoureusement identique. La régression logistique et le Platt sont entraînés uniquement sur LTAFDB, par groupes et avec pondération égale des enregistrements. Les 29 champs F3 qualifiés de V3.3 sont utilisés, non des dimensions spatiales. C7 se limite au contrôle d'ordre/erreurs sur les non-événements et C8 qualification/disponibilité, pas des garanties d'observabilité.

## Résultats réservés (pondération d'enregistrements)

| Support / horizon | n | Événements | Prévalence | Brier distribution | Brier simple chron | Brier +29 chron | Brier +29 perm | AP +29 chron | AUC +29 chron |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| micro / 5min | 136 | 9 | 6.58% | 0.0676 | 0.0734 | 0.0809 | 0.0722 | 0.0739 | 0.5340 |
| micro / 15min | 136 | 27 | 22.70% | 0.1709 | 0.1722 | 0.1692 | 0.1803 | 0.3715 | 0.6344 |
| micro / 30min | 136 | 33 | 25.93% | 0.1873 | 0.1813 | 0.1734 | 0.2013 | 0.4835 | 0.7099 |
| meso / 5min | 136 | 9 | 6.58% | 0.0711 | 0.0768 | 0.0767 | 0.0832 | 0.1219 | 0.6553 |
| meso / 15min | 136 | 27 | 22.70% | 0.1762 | 0.1743 | 0.1959 | 0.1802 | 0.2170 | 0.4503 |
| meso / 30min | 136 | 33 | 25.93% | 0.1967 | 0.1904 | 0.1945 | 0.2146 | 0.3426 | 0.5832 |
| macro / 5min | 136 | 9 | 6.58% | 0.0678 | 0.0726 | 0.0737 | 0.0784 | 0.1827 | 0.8144 |
| macro / 15min | 136 | 27 | 22.70% | 0.1722 | 0.1693 | 0.1687 | 0.1771 | 0.3902 | 0.6963 |
| macro / 30min | 136 | 33 | 25.93% | 0.1953 | 0.1947 | 0.1877 | 0.1843 | 0.3786 | 0.6390 |

## Duels appariés (gain relatif Brier, IC95 différence absolue par bootstrap d'enregistrements)

| Support / horizon | +29 vs simple chron | IC95 | Chron29 vs perm29 | IC95 |
|---|---:|---|---:|---|
| micro / 5min | -10.27% | [-0.0184;0.0036] | -12.05% | [-0.0282;0.0114] |
| micro / 15min | 1.74% | [-0.0055;0.0133] | 6.18% | [-0.0082;0.0323] |
| micro / 30min | 4.33% | [-0.0056;0.0223] | 13.85% | [-0.0075;0.0684] |
| meso / 5min | 0.09% | [-0.0144;0.0175] | 7.80% | [-0.0112;0.0243] |
| meso / 15min | -12.40% | [-0.0601;0.0065] | -8.74% | [-0.0343;0.0019] |
| meso / 30min | -2.18% | [-0.0282;0.0167] | 9.38% | [-0.0137;0.0590] |
| macro / 5min | -1.54% | [-0.0182;0.0136] | 5.95% | [-0.0242;0.0381] |
| macro / 15min | 0.38% | [-0.0344;0.0379] | 4.74% | [-0.0236;0.0431] |
| macro / 30min | 3.61% | [-0.0171;0.0326] | -1.82% | [-0.0426;0.0338] |

## Alertes méthodologiques, abstention, et risque

| Support / horizon | FPR | TPR | Couverture | Risque parmi décisions | Alertes / landmark-heure | Avance médiane vrais positifs (min) |
|---|---:|---:|---:|---:|---:|---:|
| micro / 5min | 12.66% | 0.00% | 36.09% | 34.18% | 0.1324 | NA |
| micro / 15min | 4.03% | 11.13% | 5.64% | 55.26% | 0.0588 | NA |
| micro / 30min | 5.11% | 15.82% | 7.89% | 48.00% | 0.0956 | 11.6805 |
| meso / 5min | 6.41% | 0.00% | 36.54% | 17.76% | 0.0735 | NA |
| meso / 15min | 5.58% | 0.00% | 9.20% | 52.35% | 0.0588 | NA |
| meso / 30min | 2.13% | 7.79% | 4.75% | 43.83% | 0.0368 | NA |
| macro / 5min | 4.37% | 9.87% | 47.66% | 8.57% | 0.0588 | NA |
| macro / 15min | 4.00% | 9.09% | 22.76% | 18.03% | 0.0662 | NA |
| macro / 30min | 5.63% | 9.90% | 7.38% | 56.42% | 0.0882 | NA |

**0/6 critères primaires préfixés.**
Critères : gain29=FAIL, ordre=FAIL, AP=FAIL, FPR=FAIL, couverture=FAIL, TPR=FAIL.

Les alertes par landmark-heure sont une fréquence sur les opportunités éligibles d'une grille horaire, pas un taux d'alertes en monitoring continu. La couverture/risque est conditionnelle aux supports techniquement qualifiés; il faut aussi compter les refus techniques ci-dessus. Le seuil CAL n'assure pas un risque clinique; seuil négatif p<.05 fixé. L'avance correspond à la première transition annotée dans l'horizon, uniquement parmi les alertes vraies. Aucune intervention n'a été proposée. Faible nombre d'événements et d'enregistrements, différences de cohorte/détecteur et définition AFIB constituent des limitations majeures.

## Ablations (exploratoires)

Nombre d'ajouts de champs/familles meilleurs que le simple; nombre de retraits meilleurs que tous les champs. Pas de sélection nouvelle après consultation de la réserve.

| Vue (meso) | Horizon | Famille | Ajouts | Retraits |
|---|---:|---|---:|---:|
| chron | 5 | H4 | 1/4 | 2/4 |
| chron | 5 | H8 | 2/5 | 2/5 |
| chron | 5 | typed | 11/23 | 10/23 |
| chron | 5 | individual | 14/29 | 12/29 |
| chron | 15 | H4 | 0/4 | 1/4 |
| chron | 15 | H8 | 0/5 | 2/5 |
| chron | 15 | typed | 3/23 | 10/23 |
| chron | 15 | individual | 6/29 | 11/29 |
| chron | 30 | H4 | 2/4 | 2/4 |
| chron | 30 | H8 | 3/5 | 2/5 |
| chron | 30 | typed | 6/23 | 11/23 |
| chron | 30 | individual | 9/29 | 13/29 |
| perm | 5 | H4 | 4/4 | 3/4 |
| perm | 5 | H8 | 4/5 | 3/5 |
| perm | 5 | typed | 14/23 | 11/23 |
| perm | 5 | individual | 16/29 | 12/29 |
| perm | 15 | H4 | 2/4 | 2/4 |
| perm | 15 | H8 | 2/5 | 2/5 |
| perm | 15 | typed | 6/23 | 12/23 |
| perm | 15 | individual | 9/29 | 12/29 |
| perm | 30 | H4 | 1/4 | 1/4 |
| perm | 30 | H8 | 1/5 | 1/5 |
| perm | 30 | typed | 7/23 | 13/23 |
| perm | 30 | individual | 10/29 | 15/29 |

## Conclusion et reproductibilité

Le protocole distingue information distributive et information liée à l'ordre. Une permutation refuse toute chronologie physique mais conserve exactement les acquisitions; un gain sur l'ordre réel n'établit ni reconstruction temporelle unique, ni causalité, ni universalité de T_log ou de la référence 4. Les résultats négatifs et tous contrastes d'ablation prédéfinis sont conservés dans summary_public.json (agrégats exclusivement). Les probabilités, identifiants, labels, événements, profils individuels et modèles ajustés ne sont pas publics.

Monolithe V3.3.0 intact (SHA-256 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3); prédictions reproduites exactement et audit indépendant de 4529 assertions. Données originales, versions et licences dans ATTRIBUTION_S87.txt; scripts de conversion et source hashes permettent la reconstruction sur données autorisées. Le pré-gel privé contient les modèles, profils et manifeste, mais aucun identifiant n'est donné dans ce fichier. python run.py freeze, puis après gel python run.py held; python run.py replay; python analyze.py, python audit.py, python report.py. Le protocole nécessite les deux CSV séparés par cohorte et le monolithe exact au chemin relatif déclaré. Une petite fixture synthétique est exécutée par audit.py, sans donnée humaine publiée.
