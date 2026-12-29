# S84-C — Échelles physiques déclarées et qualification de l'observation

**Conclusion prédéfinie : 0/8 portes scientifiques franchies.** Un changement déterministe de coordonnées peut améliorer localement ExtraTrees, mais ne crée aucune mesure indépendante et n'est pas une validation de TLog. La calibration physique de D et le test de la référence 4 sont **NON ESTIMABLES** sur cette source ; le monolithe V3.3.0 est resté intact.

## 1. Expériences indépendantes du développement

Jeu primaire réel UCI/NASA *Airfoil Self-Noise* ([DOI 10.24432/C5VW2C](https://doi.org/10.24432/C5VW2C), licence CC BY 4.0 ; détails, URL exacte et empreintes dans SOURCE.md). Dans une soufflerie anéchoïque, les auteurs ont varié l'incidence, la longueur de corde et la vitesse du flux. La réponse publiée est le niveau de pression acoustique mis à l'échelle en dB ; l'épaisseur de déplacement de la couche limite côté succion est une mesure de longueur distincte. Nous ne supposons pas que le dB publié soit une mesure de couplage scalaire, ni que la variation de taille soit seule responsable de la réponse.

106 configurations distinctes `(incidence, corde, vitesse)`, 1 503 lignes et six longueurs de corde physiques `0,0254; 0,0508; 0,1016; 0,1524; 0,2286; 0,3048 m`. Une configuration contient 8 à 19 fréquences distinctes (Hz), pas des instants ; l'origine temporelle ou la dynamique de l'acquisition ne sont pas fournies. Aucun remplissage, rééchantillonnage, concaténation ni mélange entre configurations.

| Partition figée sur métadonnées uniquement | Configurations | Lignes |
|---|---:|---:|
| DEV | 61 | 865 |
| HELD_SETTING, conditions inédites aux tailles déjà observées | 15 | 213 |
| HELD_CHORD, deux tailles réservées | 30 | 425 |

L'une des tailles réservées est intérieure à la plage DEV (0,0508 m ; 18 configurations), l'autre extérieure (0,3048 m ; 12). Aucun recours aux valeurs cibles réservées pour partitionner, choisir les représentations ou entraîner. Huit modèles et protocole scellés (archive PREHELD SHA-256 `9fc3bf3d070412f99ab46b26b6180e7928ad3f38062f92775880631e16b72334`), puis sauvegarde privée vérifiée octet à octet le 29 décembre à 13:08 UTC avant GO. Aucun réajustement HELD. Ce sont des groupes expérimentaux dans un même corpus et une même installation, non des réplications interlaboratoires indépendantes.

## 2. Quels effets de représentation ?

Les quatre représentations conservent exactement les mêmes cinq observables, dont quatre sont positives (l'incidence peut être nulle) : fréquence, incidence, longueur de corde, vitesse et épaisseur de déplacement de la couche limite. Les logarithmes utilisent des ratios de références numériques explicites (voir protocole). Avec (l_f,l_c,l_U,l_\delta) les logarithmes sans dimension :

- brute : ((l_f,\theta,l_c,l_U,l_\delta)) ;
- St corde : ((l_f+l_c-l_U,\theta,l_c,l_U,l_\delta-l_c)) ;
- St épaisseur : ((l_f+l_\delta-l_U,\theta,l_c,l_U,l_\delta-l_c)) ;
- placebo : le signe du terme vitesse est inversé, ((l_f+l_\delta+l_U,\theta,l_c,l_U,l_\delta-l_c)). C'est un contrôle dimensionnellement construit mais sans interprétation physique attribuée.

L'audit vérifie le déterminant +1 des quatre matrices. La transformation St épaisseur, par exemple, permet de retrouver (l_\delta=(l_\delta-l_c)+l_c), puis (l_f=(l_f+l_\delta-l_U)-l_\delta+l_U). Reconstruction à moins de (6,67\times10^{-16}) sur l'ensemble. Aucune acquisition supplémentaire, aucun gain d'information au sens strict : toute amélioration possible relève du biais inductif, du découpage d'arbres ou de la régularisation d'une base de représentation.

Deux modèles à capacité fixée : Ridge quadratique après standardisation DEV ; ExtraTrees, 128 arbres. Pondération égale de chaque configuration entière à l'entraînement et à l'évaluation, non des lignes. Les quatre représentations contiennent les mêmes cinq observations initiales.

**MAE moyenne par configuration, en dB (plus faible est meilleure).**

| Réserve | Modèle | Brute | St corde | St épaisseur | Placebo |
|---|---|---:|---:|---:|---:|
| 15 réglages | Ridge | 3,29171 | 3,27649 | 3,36362 | 3,34736 |
| 15 réglages | ExtraTrees | 2,80801 | 2,81198 | 2,49659 | 2,81541 |
| 30 tailles | Ridge | 2,32236 | 2,33662 | 2,37501 | 2,37665 |
| 30 tailles | ExtraTrees | 2,40599 | 2,14164 | 2,27900 | 2,41700 |

St épaisseur était la comparaison primaire fixée, St corde un résultat secondaire descriptif. Critères : gain moyen ≥0,25 dB ; borne inférieure IC percentile par groupe >0 ; p de permutation de signes à un côté corrigée Holm ≤0,05 sur huit portes. 20 000 bootstraps et 50 000 permutations, graines figées.

| Réserve / modèle | Référence | Gain dB | IC95 % | p Holm |
|---|---|---:|---:|---:|
| Réglages Ridge | Brute | −0,07191 | [−0,13161 ; −0,00760] | 1,00000 |
| Réglages Ridge | Placebo | −0,01626 | [−0,03868 ; 0,00522] | 1,00000 |
| Réglages ExtraTrees | Brute | +0,31142 | [−0,14450 ; 0,73577] | 0,61007 |
| Réglages ExtraTrees | Placebo | +0,31881 | [0,01574 ; 0,61903] | 0,27215 |
| Tailles Ridge | Brute | −0,05264 | [−0,11327 ; 0,00862] | 1,00000 |
| Tailles Ridge | Placebo | +0,00165 | [−0,01233 ; 0,01490] | 1,00000 |
| Tailles ExtraTrees | Brute | +0,12699 | [−0,10141 ; 0,35189] | 0,71139 |
| Tailles ExtraTrees | Placebo | +0,13800 | [−0,00482 ; 0,28154] | 0,27215 |

**0/8 portes.** L'amélioration ExtraTrees face au placebo sur réglages inédits a un intervalle nominal positif, mais ne satisfait pas le contrôle multiple. La sensibilité au choix du modèle limite l'interprétation. Les intervalles et permutations sont conditionnels au modèle gelé et à une hypothèse d'échangeabilité des configurations non démontrée ; les fréquences répétées dans une configuration ne sont pas traitées comme réplications indépendantes.

Contrôle hors-support : pour St épaisseur, 1/15 groupes et 1/213 valeurs prédictives sortent des bornes marginales DEV sur réglages ; sur tailles réservées, 13/30 groupes et 190/425 lignes. La taille extérieure est réellement extrapolative ; les prédictions restent explicitement conservées à titre descriptif, sans autorisation de décision. La boîte marginale n'est pas un support multivarié complet.

Post-hoc audit, sans nouveau seuil : sur 0,0508 m intérieur, ExtraTrees brute / St épaisseur 2,72991 / 2,72383 ; sur 0,3048 m extérieur, 1,92012 / 1,61176. Ces sous-groupes décrivent les erreurs, ils ne constituent pas de nouvelles confirmations.

## 3. Le logarithme de la longueur physique

Témoin apparié par incidence nulle, même vitesse et fréquence mesurée effectivement présente. Ancre DEV (c_0=0,1016\,m), (b=c/c_0), réponse (Δy) en dB relatifs à la valeur mesurée de cette ancre. 133 paires DEV (autres tailles disponibles) et 103 paires HELD de 8 configurations à quatre vitesses, sur les deux tailles réservées. L'ancre appartient à DEV, donc le test ne ré-estime pas son niveau HELD. Les paires partagent les mêmes spectres et parfois la même ancre : un test traitant les 103 lignes comme indépendantes serait trompeur ; cette comparaison est secondaire, descriptive, sans porte de validation.

Modèles ajustés uniquement sur DEV et pondérés par configuration :

- zéro ;
- (Δy=β\ln b) ;
- (Δy=β(b-1)) ;
- (Δy=β(b^p-1)/p), grille figée (p\in[-3;3]) par 0,1 ; limite logarithmique à (p=0). La sélection sur DEV donne (p=0,3), (β=-4,97758) dB.

| Forme | MAE HELD dB |
|---|---:|
| Zéro | 5,62724 |
| Logarithme | 3,68983 |
| Linéaire en ratio | 3,42644 |
| Forme puissance libre DEV | 3,38863 |

Le logarithme décrit une partie de la réponse associée à la taille, mais n'est pas la forme la plus précise ici et n'est pas identifié de manière unique. La forme libre ajoute un paramètre. (p) est un paramètre de courbure du modèle de réponse, **pas D** ; l'épaisseur de déplacement co-varie avec la corde; l'incidence est nulle et chaque vitesse/fréquence est effectivement appariée, mais les données ne fournissent pas d'intervention isolant la corde de tous les autres facteurs. Les quatre vitesses ne sont pas quatre laboratoires indépendants. Le dB publié ne justifie pas une inversion d'échelle brute en couplage physique. On ne compare donc pas artificiellement (p) à la référence dimensionnelle 4.

## 4. V3.3.0 — C8 observabilité et C7 hypothèses nulles

Les 106 courbes réelles ont été soumises aux batteries de qualification **native et F3** du monolithe exact SHA-256 `84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3`. Native exige au moins 20 échantillons, F3 40 ; chaque courbe n'en comporte que 8 à 19. 212 batteries directes ×29 champs = **6 148 valeurs refusées**, aucune dimension inventée. Une affine rétrospective sur l'axe (\ln(f/1000\,Hz)), avec écart maximal déclaré (ln(2,01)), est possible sur les 106 courbes, mais ne confère aucun ordre temporel. Les 106 ensembles communs brut/tendance/résidu × trois batteries ×29 = 9 222 positions d'estimateurs supplémentaires refusées par support. Aucun nœud C7 de causalité temporelle n'est imposé à cet axe spectral.

La commande de calibrage a été appelée avec un contrat fidèle à la source : niveau de pression en dB, géométrie de longueurs, aucune ancre D indépendante, aucune fausse observation. Refus vérifié : `flow calibration requires the raw positive measured coupling, never a residual or TLog-derived score`. La calibration conditionnelle de D, et donc la comparaison de la référence 4 à des références libres, sont **non estimables**. Même si un rapport de longueurs physiques b est connu, il faut également une mesure de couplage légitime, une interaction et des ancres D connues à différents niveaux ; la différence entre un exposant de taille et D ne peut être effacée par une normalisation. La géométrie de corde est utile, mais aucune vérité terrain D fractale n'est établie ici.

## 5. Reproductibilité et limites

- Source publique originale CC BY 4.0, référencée, sans fichier brut recopié dans l'archive.
- Deux sorties DEV reconstruites à l'octet près (modèles JSON et bilan) ; résultat HELD rejoué à l'octet près.
- Audit arithmétique indépendant, 1 657 assertions : empreintes, divisions par groupes, modèles JSON réévalués, prédictions groupées, IC et p Holm, contrastes physiques appariés, refus de qualification. Une erreur de sérialisation NumPy dans la première tentative d'export du script d'audit a été corrigée sans modifier le calcul HELD scellé ; tous les contrôles étaient déjà exécutés. Aucun modèle pickle dans l'archive.
- Les seules sorties individuelles sont les métriques dérivées par configuration expérimentale non humaine, dans le cadre de la licence. Pas de reproduction exhaustive du laboratoire ni de validation indépendante multi-site.
- Aucun ajustement du monolithe ni de la théorie ; aucun gain scientifiquement adopté. On recommande un prochain banc avec **véritable dimension ou interaction indépendante établie**, grandeur couplée positive explicitement mesurée, géométrie et intervention répétées séparément. Ne pas multiplier la taille du tableau pour satisfaire un contrat d'observation : les bandes ne sont ni des recaptures, ni des instants.

Voir REPLAY.md pour reproduire cette analyse.
