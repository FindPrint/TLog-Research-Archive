# S97-D — Pilote EEG externe : résultats et limites

Comparaison d'acquisitions de même budget de valeurs (256) : temporelle O1 sur une seconde, complémentaire O1+F3 sur 0,5 seconde, transversale O1+F3 sans chronologie. Les 29 champs sont calculés séparément en F3 V3.4.2 figée. Le modèle adaptatif ne consulte que O1 dans la première demi-seconde pour choisir la suite temporelle ou le canal complémentaire.

| Source et partition | Groupes qualifiés | Essais | Batteries |
|---|---:|---:|---:|
| EXT development | 6/6 | 48 | 144 |
| EXT calibration | 1/2 | 8 | 24 |
| UCI development | 10/10 | 80 | 240 |
| UCI calibration | 4/4 | 32 | 96 |
| OpenNeuro HELD | 4/4 | 32 | 96 |

## Apprentissage EXT — HELD externe
Portes pilotes : **2/10**.

| Configuration | Brier | Erreurs | Couverture | Risque retenu |
|---|---:|---:|---:|---:|
| ADAPT_RAW29|ET | 0.293856 | 19/32 | 0.812 | 0.654 |
| ADAPT_RAW29|LR | 0.322182 | 14/32 | 0.688 | 0.364 |
| COMP_RAW29|ET | 0.270690 | 18/32 | 0.875 | 0.571 |
| COMP_RAW29|LR | 0.322182 | 14/32 | 0.688 | 0.364 |
| COMP_RAW|ET | 0.265432 | 18/32 | 0.469 | 0.467 |
| COMP_RAW|LR | 0.336673 | 17/32 | 0.375 | 0.500 |
| TEMP_RAW29|ET | 0.320688 | 19/32 | 0.906 | 0.621 |
| TEMP_RAW29|LR | 0.463097 | 21/32 | 0.438 | 0.643 |
| TEMP_RAW|ET | 0.279860 | 18/32 | 0.844 | 0.556 |
| TEMP_RAW|LR | 0.279479 | 17/32 | 1.000 | 0.531 |
| TRANS_RAW|ET | 0.261592 | 16/32 | 1.000 | 0.500 |
| TRANS_RAW|LR | 0.261848 | 17/32 | 1.000 | 0.531 |

| Contraste (ancien → nouveau) | Gain Brier | IC99 par sujets | Porte |
|---|---:|---:|---|
| COMP_RAW->COMP_RAW29|ET | -0.005258 | [-0.013378; +0.000571] | non |
| COMP_RAW->COMP_RAW29|LR | +0.014491 | [-0.101805; +0.129667] | non |
| COMP_RAW29->ADAPT_RAW29|ET | -0.023166 | [-0.051803; +0.003713] | non |
| COMP_RAW29->ADAPT_RAW29|LR | +0.000000 | [+0.000000; +0.000000] | non |
| TEMP_RAW->COMP_RAW|ET | +0.014428 | [+0.002094; +0.028377] | oui |
| TEMP_RAW->COMP_RAW|LR | -0.057193 | [-0.147388; +0.007719] | non |
| TEMP_RAW->TRANS_RAW|ET | +0.018268 | [-0.004555; +0.042689] | non |
| TEMP_RAW->TRANS_RAW|LR | +0.017632 | [-0.066122; +0.108671] | non |
| TEMP_RAW29->ADAPT_RAW29|ET | +0.026832 | [-0.003714; +0.045139] | non |
| TEMP_RAW29->ADAPT_RAW29|LR | +0.140915 | [+0.072661; +0.202217] | oui |

Politique préfixe, seuil DEV = 1.75473; choix CAL {'ET': ['COMP_RAW29|ET', 'TEMP_RAW29|ET'], 'LR': ['COMP_RAW29|LR', 'COMP_RAW29|LR']}.

## Apprentissage UCI — HELD externe
Portes pilotes : **0/10**.

| Configuration | Brier | Erreurs | Couverture | Risque retenu |
|---|---:|---:|---:|---:|
| ADAPT_RAW29|ET | 0.268989 | 16/32 | 0.781 | 0.520 |
| ADAPT_RAW29|LR | 0.500000 | 16/32 | 1.000 | 0.500 |
| COMP_RAW29|ET | 0.271889 | 16/32 | 0.719 | 0.478 |
| COMP_RAW29|LR | 0.500000 | 16/32 | 1.000 | 0.500 |
| COMP_RAW|ET | 0.280397 | 18/32 | 1.000 | 0.562 |
| COMP_RAW|LR | 0.500000 | 16/32 | 1.000 | 0.500 |
| TEMP_RAW29|ET | 0.268989 | 16/32 | 0.781 | 0.520 |
| TEMP_RAW29|LR | 0.500000 | 16/32 | 1.000 | 0.500 |
| TEMP_RAW|ET | 0.271326 | 16/32 | 1.000 | 0.500 |
| TEMP_RAW|LR | 0.500000 | 16/32 | 1.000 | 0.500 |
| TRANS_RAW|ET | 0.312025 | 16/32 | 1.000 | 0.500 |
| TRANS_RAW|LR | 0.500000 | 16/32 | 1.000 | 0.500 |

| Contraste (ancien → nouveau) | Gain Brier | IC99 par sujets | Porte |
|---|---:|---:|---|
| COMP_RAW->COMP_RAW29|ET | +0.008508 | [-0.002858; +0.018782] | non |
| COMP_RAW->COMP_RAW29|LR | +0.000000 | [+0.000000; +0.000000] | non |
| COMP_RAW29->ADAPT_RAW29|ET | +0.002900 | [-0.011569; +0.021802] | non |
| COMP_RAW29->ADAPT_RAW29|LR | +0.000000 | [+0.000000; +0.000000] | non |
| TEMP_RAW->COMP_RAW|ET | -0.009071 | [-0.048235; +0.023448] | non |
| TEMP_RAW->COMP_RAW|LR | +0.000000 | [+0.000000; +0.000000] | non |
| TEMP_RAW->TRANS_RAW|ET | -0.040699 | [-0.090065; +0.004256] | non |
| TEMP_RAW->TRANS_RAW|LR | +0.000000 | [+0.000000; +0.000000] | non |
| TEMP_RAW29->ADAPT_RAW29|ET | +0.000000 | [+0.000000; +0.000000] | non |
| TEMP_RAW29->ADAPT_RAW29|LR | +0.000000 | [+0.000000; +0.000000] | non |

Politique préfixe, seuil DEV = 0.0785801; choix CAL {'ET': ['TEMP_RAW29|ET', 'TEMP_RAW29|ET'], 'LR': ['TEMP_RAW29|LR', 'COMP_RAW29|LR']}.

## Interprétation
À titre descriptif, sur cette sélection équilibrée, une probabilité fixe de 0,5 obtient exactement un Brier de 0,25 : aucun des modèles ne descend sous ce comparateur trivial. Les gains entre configurations sont relatifs, pas une capacité utile démontrée. Le transfert UCI n'est pas un test d'équivalence cognitive : objet contre couleur, montage et référence différents. Les personnes HELD qualifiées sont indépendantes des DEV/CAL, mais trop peu nombreuses pour une conclusion confirmatoire; les intervalles bootstrap par groupes sont exploratoires et les vingt portes pilotes n'ont pas de correction de multiplicité. Aucun résultat ne démontre une loi universelle, la référence 4, une causalité ou une utilité clinique. Le coût égal est le nombre de valeurs consommées par le modèle, non le coût matériel. La calibration externe de l'abstention repose sur une seule personne qualifiée sur deux prévues : seuils non généralisables, politique strictement pilote. Les événements sont datés, mais leur cible est le statut du stimulus, pas la réponse individuelle. La classification post-stimulus n'est pas une prévision de l'événement.

## Intégrité et accès
Les en-têtes et métadonnées du tag sont contrôlés; la taille intégrale des EEG est comparée aux clés annexées, mais leur empreinte intégrale n'est pas vérifiée. Provenance locale par extrait SHA256, et digest agrégé publié. Les résultats et replays sont à l'octet près sur les extraits locaux. Aucune donnée individuelle n'est exportée (ni signaux, identifiants, ni prédictions).
Contrôles d'audit : 167, rejeu exact : True.
