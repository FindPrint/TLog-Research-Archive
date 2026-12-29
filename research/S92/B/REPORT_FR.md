# S92-B — Atlas de réactions dynamiques des 29 champs, contrôles H8

**Verdict : 0/4 gates. Les dynamiques de signes sont nombreuses mais leur gain diagnostique et leur ordre ne se transfèrent pas ici.** L’outil V3.4.0 R2 reste inchangé (SHA e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e).

## Banc et portée
44 groupes synthétiques indépendants : 12 DEV,12 CAL,20 HELD; familles HELD complètement distinctes des familles de développement. 4 cas appariés sur dynamique, bruit et préfixe (nul, modification physique injectée, défaut instrumental, mixte). Vérité indépendante construite par intervention sur paramètres latents; ni état physique universel, ni mesure expérimentale réelle. Les sept dates sont −64,−32,0,+32,+64,+96,+128 relativement à l’instant connu. Chaque fenêtre ne lit que les points strictement antérieurs au cutoff. Trois grilles : (48,dt1), (96,dt1), (48,dt2); les deux dernières même durée nominale, pas les mêmes timestamps. Supports emboîtés et interdépendants. 2508 batteries F3 uniques calculées (1368 DEV/CAL,1140 HELD), 3696 vues décisionnelles dont 1680 HELD (960 post), 1138 modèles et 1 911 840 prédictions réservées. Natif 8+8 batteries en audit ciblé, aucun amalgame. Les sept dates ne représentent pas sept acquisitions indépendantes. Le modèle emploie premier cutoff, dernier cutoff causal et courant; la cible physique post est évaluée après intervention connue, et non une prédiction indépendante de son apparition.

Les 29 champs sont conservés individuellement à chaque date, sans moyenne entre estimands. Vecteurs de changements signés et valeurs brutes, statuts, catégories et non-estimabilité. Imputation médiane DEV seulement dans le modèle, jamais dans les valeurs livrées. C1 confinement/C4 ralentissement réponse : observables directes universelles absentes, étendue/lag simples sont seulement proxys. C2/C3/C5/C6 H8 = familles pilotes historiques; C7 nul statistique apparié, C8 qualification; témoins C6 ne certifient pas le chaos.

## Comparaison pré-enregistrée
| Modèle | Gain Brier post | IC95% groupe | FP groupes /20 | TP groupes /20 | borne Wilson haute | Gate |
|---|---:|---|---:|---:|---:|---|
| ET_FULLMIX | -0.00505 | [-0.01453,0.00537] | 2 | 1 | 0.30104 | FAIL |
| ET_MIX | -0.01527 | [-0.02578,-0.00297] | 0 | 0 | 0.16113 | FAIL |
| LR_FULLMIX | -0.04490 | [-0.05990,-0.03165] | 13 | 11 | 0.81881 | FAIL |
| LR_MIX | -0.04490 | [-0.05953,-0.03155] | 13 | 11 | 0.81881 | FAIL |

Gain≥.01, IC basse>0, FPR≤.1, Wilson haut≤.25, sensibilité groupe≥.5. FPR = une seule fausse alerte parmi tous cutoffs pré et cas nul/instrument post. Seuil strict max CAL sur 12 groupes, aucun réglage HELD. ET déredondé ne produit pas de fausse alerte mais ne détecte **aucun** groupe positif; ce n’est pas un succès. Les gains sont négatifs et LR dégrade statistiquement dans ce banc. LR filtré/non filtré sont exactement le même ensemble, deux critères redondants (IC bootstrap indépendantes de quelques décimales, pas de double preuve).

| Modèle | LR Brier | LR erreurs post/960 | ET Brier | ET erreurs post/960 |
|---|---:|---:|---:|---:|
| S | 0.42084 | 529 | 0.30693 | 542 |
| ALL | 0.48226 | 526 | 0.33329 | 546 |
| S_ALL | 0.48905 | 532 | 0.31405 | 560 |
| S_INDEP | 0.48387 | 525 | 0.32322 | 566 |
| MASK | 0.30715 | 527 | 0.32606 | 509 |
| MIX3 | 0.47015 | 548 | 0.33105 | 560 |
| MIX5 | 0.46574 | 547 | 0.32292 | 574 |
| MIX8 | 0.47385 | 544 | 0.31625 | 542 |
| MIX12 | 0.48743 | 546 | 0.32220 | 531 |
| FULLMIX3 | 0.47015 | 548 | 0.33105 | 560 |
| FULLMIX5 | 0.46574 | 547 | 0.32292 | 574 |
| FULLMIX8 | 0.47036 | 545 | 0.31199 | 530 |
| FULLMIX12 | 0.48441 | 555 | 0.32090 | 551 |

Erreurs à .5 descriptives, distinctes du seuil global. S = 60 statistiques simples à trois dates et différences; LR régularisé et ExtraTrees 16 arbres, profondeur 4. Tous mixes choisis CV DEV seulement, aucun nouveau gagnant adopté avec HELD.

- LR MIX5: Higuchi, Katz, Sevcik, PCAIntrinsic95, LocalPCA
- LR FULLMIX5: Higuchi, Katz, Sevcik, PCAIntrinsic95, LocalPCA
- ET MIX12: Katz, Higuchi, Sevcik, PCAIntrinsic95, SpectralBeta, LocalPCA, Petrosian, SpectralR2, LZ76_Witness, SampleEn, HurstRS_Raw, DFA_Dim
- ET FULLMIX8: Katz, Higuchi, Sevcik, PCAIntrinsic95, SpectralBeta, SpectralDimensionBruteInfo, LocalPCA, Petrosian

| Famille | LR S | LR mix | ET S | ET mix |
|---|---:|---:|---:|---:|
| phase_oscillator | 0.40445 | 0.46649 | 0.29809 | 0.33154 |
| delay_feedback | 0.37331 | 0.42957 | 0.27746 | 0.29551 |
| threshold_switch | 0.41109 | 0.42751 | 0.27299 | 0.29631 |
| bilinear_coupling | 0.49451 | 0.53939 | 0.37920 | 0.36543 |

## Atlas de variations individuelles et ablations

Les inversions sont les changements de signe stricts entre variations brutes adjacentes. Aucune liaison à travers une valeur manquante. Le registre conserve type, unités et dépendances.

| Champ | H8 | Hausse | Baisse | Zéro | Non-estimable/catégorie | Inversions | LR seul | ET seul | Δajout LR/ET | Δretrait LR/ET |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|
| Higuchi | C2 | 649 | 757 | 34 | 0 | 591 | 0.40655 | 0.36985 | -0.04898/-0.02107 | 0.00508/0.01101 |
| Katz | C2 | 715 | 725 | 0 | 0 | 636 | 0.38348 | 0.31112 | -0.00246/-0.00610 | 0.00192/-0.00510 |
| Petrosian | C2 | 586 | 641 | 213 | 0 | 428 | 0.33964 | 0.31624 | -0.00794/-0.00017 | -0.00016/0.00439 |
| Sevcik | C2 | 735 | 705 | 0 | 0 | 662 | 0.32528 | 0.27076 | -0.00857/0.01800 | -0.00326/-0.00483 |
| BoxCounting | C2 | 685 | 755 | 0 | 0 | 756 | 0.24560 | 0.24856 | -0.01819/0.00128 | 0.00020/0.01164 |
| DFA_Dim | C2 | 688 | 685 | 0 | 67 | 704 | 0.24797 | 0.24783 | -0.00595/-0.00346 | 0.00045/0.01055 |
| PermutationEntropy | C2 | 647 | 785 | 8 | 0 | 653 | 0.32411 | 0.30965 | -0.01012/0.00150 | -0.00309/-0.00493 |
| CorrelationD2 | C3 | 713 | 727 | 0 | 0 | 688 | 0.25284 | 0.26529 | 0.00581/0.00087 | 0.00327/-0.00559 |
| InformationD1 | C3 | 705 | 735 | 0 | 0 | 715 | 0.24876 | 0.24845 | 0.00392/0.00268 | 0.00037/-0.00307 |
| TwoNN | C3 | 695 | 745 | 0 | 0 | 754 | 0.26638 | 0.25951 | -0.00763/0.00235 | -0.00019/-0.00337 |
| VisibilityGraph | C3 | 732 | 708 | 0 | 0 | 823 | 0.26566 | 0.25796 | -0.00289/0.00147 | 0.01142/-0.00044 |
| FisherInfo | C3 | 717 | 723 | 0 | 0 | 745 | 0.25013 | 0.25743 | -0.01731/0.00341 | 0.00526/-0.00136 |
| LevinaBickel | C5 | 692 | 748 | 0 | 0 | 738 | 0.25914 | 0.25506 | -0.00042/-0.00104 | -0.00221/-0.00295 |
| PCAIntrinsic95 | C5 | 739 | 701 | 0 | 0 | 692 | 0.33916 | 0.31503 | -0.00559/0.00399 | -0.00436/0.00202 |
| LocalPCA | C5 | 249 | 244 | 611 | 336 | 159 | 0.37350 | 0.30943 | -0.01686/-0.00400 | 0.00075/0.01387 |
| GraphDimension | C5 | 651 | 649 | 14 | 126 | 654 | 0.28123 | 0.27579 | -0.00865/-0.00681 | 0.00173/0.01192 |
| MFA_Dim | C5 | 80 | 84 | 316 | 960 | 69 | 0.27665 | 0.26412 | -0.00798/-0.01425 | -0.00378/0.01648 |
| LZ76_Witness | C5 | 477 | 502 | 461 | 0 | 431 | 0.29722 | 0.28501 | -0.00837/-0.00087 | -0.00127/-0.00269 |
| SpectralBeta | C6 | 782 | 658 | 0 | 0 | 815 | 0.34230 | 0.33343 | -0.01139/-0.00278 | 0.00066/0.00229 |
| SpectralR2 | C6 | 742 | 698 | 0 | 0 | 781 | 0.33209 | 0.34186 | -0.01170/0.00038 | 0.00223/0.00311 |
| SpectralDimension | C6 | 21 | 25 | 0 | 1394 | 9 | 0.26967 | 0.27417 | -0.00379/0.00687 | 0.00231/-0.01376 |
| SpectralDimensionBruteInfo | C6 | 658 | 782 | 0 | 0 | 815 | 0.34230 | 0.33082 | -0.01139/0.00079 | 0.00066/-0.00578 |
| SpectralRegime | C6 | 0 | 0 | 0 | 1440 | 0 | 0.26999 | 0.26943 | -0.00423/-0.01547 | 0.00340/-0.00938 |
| Hurst | C6 | 685 | 688 | 0 | 67 | 704 | 0.24797 | 0.24554 | -0.00595/0.00313 | 0.00045/-0.00751 |
| HurstRS_Raw | C6 | 736 | 704 | 0 | 0 | 641 | 0.27096 | 0.30129 | 0.00070/0.00113 | 0.00041/-0.00913 |
| SampleEn | C6 | 751 | 657 | 32 | 0 | 687 | 0.28910 | 0.28661 | -0.00899/0.00213 | -0.00614/-0.00979 |
| MaxLyapunov | C6 | 219 | 261 | 0 | 960 | 234 | 0.25505 | 0.25918 | -0.02102/-0.00358 | -0.00224/0.01256 |
| MultifractalDeltaAlpha | C6 | 246 | 234 | 0 | 960 | 245 | 0.26057 | 0.26725 | -0.01663/-0.00484 | -0.00167/0.01342 |
| SingularityFmax | C6 | 235 | 245 | 0 | 960 | 242 | 0.25241 | 0.25324 | -0.01988/-0.00544 | 0.00363/0.01345 |

Δ positif signifie ajout/retrait améliore le comparateur concerné (retrait de S+29). Toutes variations conditionnelles sont dans HELD_AUDIT.json.gz, pas réduites au tableau global. Total 16 071 inversions adjacentes; 16 230 hausses /16 571 baisses/1689 zéros /7270 valeurs non-estimables ou catégorielles sur 41 760 entrées adjacentes. SpectralRegime est catégoriel (pas d’ordre numérique).

## Familles et contrôles de partitions

| H8 | LR Brier | LR partitions aléatoires égales/meilleures /12 | ET Brier | ET partitions égales/meilleures /12 |
|---|---:|---:|---:|---:|
| F_C2 | 0.45948 | 12 | 0.30829 | 5 |
| F_C3 | 0.27741 | 0 | 0.25367 | 0 |
| F_C5 | 0.40377 | 8 | 0.32206 | 9 |
| F_C6 | 0.41038 | 3 | 0.32384 | 10 |

C3 historique semble particulièrement utile descriptivement (aucune partition de taille 5 parmi les 12 ne le bat dans aucun modèle). Ce n’est ni un gate pré-enregistré ni preuve de criticité : petit nombre de partitions, regroupement choisi historiquement et cible non critique. À répliquer sur réserve neuve. Les 15 combinaisons familles sont conservées.

| Sous-ensemble | LR Brier | ET Brier |
|---|---:|---:|
| F_C2 | 0.45948 | 0.30829 |
| F_C2_C3 | 0.45994 | 0.31234 |
| F_C2_C3_C5 | 0.45078 | 0.31180 |
| F_C2_C3_C5_C6 | 0.48226 | 0.33329 |
| F_C2_C3_C6 | 0.47863 | 0.31242 |
| F_C2_C5 | 0.44271 | 0.32527 |
| F_C2_C5_C6 | 0.46537 | 0.30152 |
| F_C2_C6 | 0.48280 | 0.32643 |
| F_C3 | 0.27741 | 0.25367 |
| F_C3_C5 | 0.38711 | 0.31490 |
| F_C3_C5_C6 | 0.45527 | 0.33490 |
| F_C3_C6 | 0.45228 | 0.31249 |
| F_C5 | 0.40377 | 0.32206 |
| F_C5_C6 | 0.43616 | 0.32249 |
| F_C6 | 0.41038 | 0.32384 |

406 paires par modèle, chacune conservée y compris les dérivations et paires avec support non-estimable. Le classement HELD est exploratoire.

LR: 9/406 gains vs meilleur singleton (peuvent exploiter masques); 5 meilleurs descriptifs sans dérivés :

| Paire | Gain |
|---|---:|
| DFA_Dim + CorrelationD2 | 0.00441 |
| BoxCounting + DFA_Dim | 0.00339 |
| DFA_Dim + InformationD1 | 0.00151 |
| BoxCounting + InformationD1 | 0.00116 |
| DFA_Dim + LevinaBickel | 0.00037 |

ET: 18/406 gains vs meilleur singleton (peuvent exploiter masques); 5 meilleurs descriptifs sans dérivés :

| Paire | Gain |
|---|---:|
| Sevcik + GraphDimension | 0.01229 |
| Sevcik + LZ76_Witness | 0.00971 |
| Sevcik + HurstRS_Raw | 0.00505 |
| Sevcik + CorrelationD2 | 0.00440 |
| Sevcik + PermutationEntropy | 0.00369 |

## Synchronisation, opposition et ordre temporel — C7/C8

| Cas | Paires-dates valides | Signes concordants | Signes opposés | Zéros | Ordres qualifiés |
|---|---:|---:|---:|---:|---:|
| 0 | 116787 | 46094 | 44854 | 25839 | 3 |
| 1 | 116773 | 46293 | 45135 | 25345 | 3 |
| 2 | 116584 | 46653 | 44607 | 25324 | 3 |
| 3 | 116627 | 45940 | 45035 | 25652 | 3 |

0 nul,1 physique,2 instrument,3 mixte. Comptages cumulés, le premier cutoff est inclus et son delta nul partagé. Pas d’indépendance statistique entre paires/dates. Le fichier des 97 440 fiches de paires donne chaque signe conjoint, masque de dérivation et ordre censuré; une opposition de signes ne signifie pas une contradiction physique. Hurst=2−DFA, Spectral brute=(5−Beta)/2, spectrale qualifiée=brute lorsque disponible : contrôles HELD {'Brute': 1680, 'Hurst': 1631, 'Qualified': 201} résidus zéro. SpectralRegime dépend Beta/R²; DeltaAlpha/Fmax même fit multifractal. Les dérivations ne corroborent pas une preuve indépendante; 4 champs dérivés exclus seulement du mix déredondant.

MaxT apparié = maximum global des écarts standardisés par champ/grille/cutoff d’après médiane/MAD nul DEV, puis maxima par groupe nul CAL; seuil 13.68391. 12 CAL implique résolution minimale 1/13 sous échangeabilité et aucune garantie de 5% sous changement de famille. Le nul réel de simulation est contrôlé, pas la vérité physique universelle.

| Cas | Groupes avec au moins un franchissement /20 | −32 | 0 | +32 | +64 | +96 | +128 | Aucun |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 4 | 2 | 4 | 0 | 1 | 0 | 0 | 1733 |
| 1 | 4 | 2 | 4 | 0 | 0 | 0 | 1 | 1733 |
| 2 | 3 | 2 | 4 | 0 | 0 | 0 | 0 | 1734 |
| 3 | 4 | 2 | 4 | 0 | 0 | 0 | 1 | 1733 |

Quatre groupes nuls franchissent le seuil au moins une fois; la plupart des franchissements ont lieu avant intervention, reproduits à l’identique dans les cas appariés (ce ne sont pas quatre événements physiques). Les 12 ordres qualifiés sont tous simultanés; aucun ordre décalé robuste, aucune cascade confirmée. C8 interdit d’ordonner une paire avec un support antérieur manquant. Le délai est un intervalle de lecture dépendant de n, dt et fenêtre, pas une estimation causale.

## Vérification native séparée

8 batteries natives DEV, 8 HELD. 116 comparaisons HELD (4 familles ×29 champs), 65 signes égaux, 19 différents, 32 non comparables. Les dates comparées sont 0 et +64 (pas premier cutoff de l’atlas). F3 et natif ont des estimands/supports différents, aucune interchangeabilité.

## Rejeu et traçabilité
Checkpoint avant réserve SHA 3d7483b613b18ef941ad24b5337a9efde5e9644691db51befaa775a5acb3357c privé, vérifié octet à octet par parent. 1 276 289 assertions CAL, 2126024 HELD : égalité source/fenêtres, identité préfixes, vecteurs de features invariants à suppression du futur, recalcul scores et dépendances algébriques. Rejeu décrit REPLAY.json : 1140 batteries F3 réservées et analyse gelée; fit non réentraîné, audit natif ciblé non rejoué. Aucune nouvelle valeur sélectionnée sur HELD.

**Suite recommandée :** répliquer spécifiquement l’information de C3 sur de nouveaux mécanismes, avec vraies mesures de transition/réponse et des contrôles de rang 5 indépendants; mieux calibrer les nuisances d’observation, mesurer la latence induite par fenêtres et préfixes, et distinguer les réponses instrumentales des interventions physiques. Ne pas transformer les inversions ou contradictions en loi universelle.
