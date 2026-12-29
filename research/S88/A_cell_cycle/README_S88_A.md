# S88-A — Cycle cellulaire, relations conjointes et ordre déclaré

**Étude méthodologique in vitro, non clinique.** Aucune prédiction de phase certifiée, aucun diagnostic, aucune recommandation médicale ou preuve de causalité.

## Sources et rôles

Source Cell Cycle Browser (UNC Chapel Hill / RENCI / Purvis Lab): [site officiel](https://cellcycle.renci.org/download_all_data/), [archive originale](https://cellcycle.renci.org/download/), [article de présentation](https://pmc.ncbi.nlm.nih.gov/articles/PMC6214685/). Membres du ZIP utilisés : u2os_53bp1_pcna.csv, rpe_53bp1_pcna.csv et u2os_cdt1_gemenin.csv. Aucun terme explicite régissant la licence des fichiers CSV n'a été identifié sur la page de téléchargement ni dans l'archive. Les originaux sont donc conservés localement et ne sont pas redistribués dans ce kit.

1. **Lignée** : historique 53BP1 (nombre de foyers), réponse future PCNA (variance) ; U2OS DEV, RPE-1 HELD, cadence commune *20 minutes* obtenue en retenant uniquement les timestamps RPE multiples de 20 min (pas de moyenne/interpolation). La RPE a fait l'objet d'un aperçu de schéma et de six premières lignes d'exemple, déclaré avant gel; aucune cible ou métrique n'a été calculée avant HELD. La différence d'échelle numérique absolue PCNA entre lignées exclut l'usage de cette grandeur brute comme contrôle transversal.
2. **FUCCI** : Cdt1 et Geminin mesurés comme flux, variance PCNA future comme réponse, 10 min, séparation déterministe de 18 cellules DEV et 7 cellules HELD par identité de la colonne. La phase calculée SphaseClassification n'est utilisée ni comme cible ni comme prédicteur. Il ne s'agit pas d'une réserve de sujets ou de lignées indépendantes certifiées.

Le temps écoulé déclaré est l'axe d'observation, non une estimation d'âge cellulaire biologique. Le contrôle observationnel est le PCNA courant normalisé par la médiane du passé uniquement; il ne représente pas une intervention, et il est mathématiquement lié à la cible log(PCNA futur/PCNA courant). Dans FUCCI seulement, PCNA courant brut est aussi disponible à la lecture transversale. Axe, contrôle et flux sont combinés et retirés séparément. Les landmarks partent de l'index 39 puis tous les 5 pas sur l'axe du fichier : aucun centrage par fin de piste. 40, 48 et 64 observations passées définissent micro, méso, macro; horizons 1/2/4 pas, durée physique différente entre sources. Lacunes/valeurs PCNA non positives entraînent abstention, pas de compactage. Le choix de n ici est un budget d'observation, pas une dimension spatiale. Les 29 champs F3 de chaque flux sont conservés, ainsi que leurs statuts; aucun calcul de moyenne d'ancres. Le témoin C7 permute conjointement les historiques sauf le dernier point, sans changer le nombre de valeurs; C8 conserve support et disponibilité, non une qualification physique universelle. Les bancs ne fournissent aucune vérité indépendante de confinement, criticité ou chaos.

## Populations de mesure

| Banc | DEV cellules | HELD cellules | DEV landmarks courant observable | HELD idem |
|---|---:|---:|---:|---:|
| lineage | 21 | 21 | 95 | 63 |
| fucci | 18 | 7 | 356 | 149 |

Les compteurs de refus (support trop court, lacunes, absence de mesure au landmark) sont conservés dans summary_public.json. La couverture ci-dessous a pour dénominateur les landmarks observables dont la réponse à l'horizon est disponible, pas tous les enregistrements source. Chaque vue compare les mêmes landmarks qualifiés; la lecture transversale est évaluée sur le sous-ensemble commun aux supports historiques, non sur une population sans passé.

## Performances réservées

MAE de la variation logarithmique descriptive, pondération égale par cellule. NE signifie vue/modèle/score non estimable ou moins de quatre cellules avec réponse observable.

| Banc / support / horizon en pas | n / cellules | Couverture support | Persistance | Ligne sans axe | Ligne + axe | Ligne + axe + ctrl | Flux simple | Joint simple | Joint29 chron | Joint29 perm |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| fucci / micro / 1 | 146 / 7 | 100.00% | 0.2132 | 0.2160 | 0.2172 | 0.2201 | 0.2169 | 0.2203 | 0.2388 | 0.2553 |
| fucci / micro / 2 | 144 / 7 | 100.00% | 0.2208 | 0.2246 | 0.2248 | 0.2556 | 0.2325 | 0.2486 | 0.2615 | 0.2959 |
| fucci / micro / 4 | 143 / 7 | 100.00% | 0.2765 | 0.2771 | 0.2758 | 0.3098 | 0.2984 | 0.3344 | 0.3486 | 0.3721 |
| fucci / meso / 1 | 132 / 7 | 90.41% | 0.2131 | 0.2147 | 0.2148 | 0.2195 | 0.2181 | 0.2253 | 0.2534 | 0.2582 |
| fucci / meso / 2 | 130 / 7 | 90.28% | 0.2229 | 0.2265 | 0.2291 | 0.2597 | 0.2380 | 0.2497 | 0.2716 | 0.2865 |
| fucci / meso / 4 | 129 / 7 | 90.21% | 0.2783 | 0.2803 | 0.2791 | 0.3128 | 0.3054 | 0.3353 | 0.3767 | 0.3544 |
| fucci / macro / 1 | 111 / 7 | 76.03% | 0.2218 | 0.2236 | 0.2237 | 0.2274 | 0.2225 | 0.2402 | 0.2478 | 0.2811 |
| fucci / macro / 2 | 109 / 7 | 75.69% | 0.2307 | 0.2358 | 0.2387 | 0.2705 | 0.2527 | 0.2631 | 0.3197 | 0.3283 |
| fucci / macro / 4 | 108 / 7 | 75.52% | 0.2911 | 0.2955 | 0.2939 | 0.3303 | 0.3210 | 0.3768 | 0.4494 | 0.4385 |
| lineage / micro / 1 | 55 / 20 | 90.16% | 0.4621 | 0.4609 | 0.4600 | 0.4600 | 0.4619 | 0.4677 | 0.4695 | 0.5043 |
| lineage / micro / 2 | 51 / 20 | 89.47% | 0.7226 | 0.7218 | 0.7208 | 0.7208 | 0.7206 | 0.7245 | 0.7447 | 0.7483 |
| lineage / micro / 4 | 44 / 19 | 88.00% | 1.1150 | 1.1065 | 1.1066 | 1.1066 | 1.1319 | 1.0270 | 0.9961 | 1.0127 |
| lineage / meso / 1 | 21 / 13 | 34.43% | 0.2570 | 0.2472 | 0.2463 | 0.2463 | 0.2499 | 0.2379 | 0.2368 | 0.2425 |
| lineage / meso / 2 | 18 / 12 | 31.58% | 0.2930 | 0.2657 | 0.2660 | 0.2660 | 0.2979 | 0.2857 | 0.3434 | 0.3115 |
| lineage / meso / 4 | 13 / 10 | 26.00% | 0.6904 | 0.6801 | 0.6822 | 0.6822 | 0.6383 | 0.6365 | 0.6254 | 0.6745 |
| lineage / macro / 1 | NE / NE | NE | NE | NE | NE | NE | NE | NE | NE | NE |
| lineage / macro / 2 | NE / NE | NE | NE | NE | NE | NE | NE | NE | NE | NE |
| lineage / macro / 4 | NE / NE | NE | NE | NE | NE | NE | NE | NE | NE | NE |

## Duels primaires méso, horizon 2

Gain relatif positif = réduction de MAE par rapport au comparateur désigné. IC95 apparié par bootstrap de cellules, 2 000 tirages. Ce ne sont pas des intervalles cliniques.

| Banc | Duel | Gain | IC95 de différence MAE | Critère |
|---|---|---:|---|---|
| fucci | simple_vs_persist | -12.02% | [-0.0527; -0.0015] | FAIL |
| fucci | 29_vs_simple | -8.77% | [-0.0429; -0.0025] | FAIL |
| fucci | chron_vs_perm | 5.21% | [-0.0096; 0.0374] | FAIL |
| fucci | joint_vs_row_axis | -9.00% | [-0.0465; 0.0027] | FAIL |
| fucci | control | 0.10% | [-0.0498; 0.0503] | FAIL |
| fucci | coverage | 90.28% | NE | PASS |
| **fucci** | **1/6 portes** | | | |
| lineage | simple_vs_persist | 2.50% | [-0.0468; 0.0715] | FAIL |
| lineage | 29_vs_simple | -20.20% | [-0.1021; -0.0131] | FAIL |
| lineage | chron_vs_perm | -10.25% | [-0.0948; 0.0330] | FAIL |
| lineage | joint_vs_row_axis | -7.42% | [-0.0773; 0.0424] | FAIL |
| lineage | control | 0.23% | [-0.0172; 0.0176] | FAIL |
| lineage | coverage | 31.58% | NE | FAIL |
| **lineage** | **0/6 portes** | | | |

## Ablations exploratoires (méso, h=2, chron)

Ajouts de famille donnant une MAE inférieure au joint-simple, retraits donnant une MAE inférieure au joint29. Ces décomptes ne sont pas une sélection confirmatoire sur HELD.

| Banc | Famille | Ajouts | Retraits |
|---|---|---:|---:|
| fucci | H4 | 0/4 | 1/4 |
| fucci | H8 | 0/5 | 1/5 |
| fucci | typed | 4/23 | 14/23 |
| fucci | individual | 7/29 | 19/29 |
| lineage | H4 | 1/4 | 2/4 |
| lineage | H8 | 1/5 | 1/5 |
| lineage | typed | 10/23 | 9/23 |
| lineage | individual | 12/29 | 11/29 |

## Conclusion et provenance

L'évolution future d'un reporter sur un axe temporel peut contenir une information exploitable, mais une relation conditionnelle n'est ni une preuve de mécanisme cellulaire ni une calibration de la référence 4. Le contrôle actuel PCNA est structurellement lié à la définition de la réponse, donc un gain éventuel du contrôle ne constitue pas une nouvelle information indépendante. Les reporters Cdt1/Geminin/53BP1/PCNA ont des significations biologiques différentes; l'outil reste agnostique des estimands et ne les assimile pas à une même dimension. Le banc lignée teste une autre lignée et subit un changement de mesure; FUCCI est une petite réserve de cellules du même fichier, sans réplication physique indépendante. Les estimations non disponibles, résultats négatifs, permutations et refus de support ne sont pas éliminés du rapport.

Monolithe V3.3.0 intact (SHA 84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3); rejeu exact et 8159 assertions d'audit indépendant, fixture synthétique intégrée. Pré-gel avant calcul HELD; code/protocole/source et agrégats seuls dans le kit public. Les coefs et normalisations agrégées figés sont sauvegardés en privé. Aucune trajectoire, valeur individuelle, identité de cellule ou CSV d'origine transféré dans les archives d'expérience. Rejeu local : placer l'archive d'origine et extraire datasets.zip dans le dossier, disposer du monolithe exact au chemin relatif déclaré, python run.py freeze (DEV), python run.py held après gel, python run.py replay, python analyze.py, python audit.py, python report.py.
