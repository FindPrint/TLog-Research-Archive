# S76-B — Croisement non linéaire des six axes et transitions réelles de la carte dynamique

## Objet, protocole et unité statistique

Cette campagne synthétique indépendante teste la portée prospective de C6 dans des observations scalaires qui mélangent six facteurs contrôlés. Elle prolonge S75-B (six proxys artificiels) en introduisant un **changement du mécanisme d'évolution** après le cutoff : un composant passe réellement de la contraction forcée à une application en tente à deux branches expansives, ou inversement. Ce n'est pas une rupture ajoutée après coup dans le signal observé; la carte d'évolution du composant latent change. Aucune donnée de terrain ni causalité physique générale n'est démontrée.

Les six bits sont croisés exactement (64 configurations dans chaque split DEV et HELD; une réalisation indépendante par configuration). 32 groupes de référence distincts REF. Les espaces de graines 7610211, 7610212, 7610213 sont disjoints. Chaque groupe donne 3 fenêtres 64/128/256, toutes terminées au slot 255, et 3 horizons futurs (32/96/192, donc jusqu'aux slots 287/351/447). Les neuf cellules sont dépendantes dans chaque groupe. Les probabilités portent sur les six axes; C3 et C6 sont les seules cibles véritablement évolutives, C1/C2/C4/C5 sont des propriétés des composants latents fixées pendant le groupe. On ne dénomme ni six phases exclusives, ni huit régimes.

### Générateur et vérités indépendantes

- **C1** : mise à jour u[t+1] = rho1 × u[t] + epsilon[t], epsilon dans [-.1,.1], avec rho1=.84 (borne .1/(1−.84)=.625 pour départ nul) ou rho1=1 (marche aléatoire IID à incréments bornés, globalement non bornée presque sûrement). Une perturbation de 1e-3 suivie sous exactement la même suite d'incréments produit le rapport de retour attendu rho1^12, effectivement vérifié. Le signal mélangé peut ne pas montrer la borne de son composant.
ho_1=.84) (borne (0.1/(1-.84)=.625) pour départ nul) ou (
ho_1=1) (marche aléatoire à incréments bornés, non bornée globalement presque sûrement sous les hypothèses IID). Le signal mélangé peut ne pas montrer la borne de son composant. Une perturbation de (10^{-3}) suivie sous exactement la même suite d'incréments produit le rapport de retour attendu (
ho_1^{12}), effectivement vérifié.
- **C2** : composant indépendant v égal à un pilote AR(1) ou à sa transformation tanh(v) ; compression d'amplitude explicite, réponse locale par deux perturbations de la valeur d'entrée ±.01. Ce n'est pas une définition universelle de saturation/rugosité. La rugosité observée peut varier dans l'autre sens, et aucun signe d−4 ne définit cette cible.
- **C3** : franchissement programmé du contrôle à l'un des slots 272, 322, 414, tous après cutoff. Les contrôles sans switch suivent une rampe similaire qui plafonne à .93, sous le niveau de franchissement 1. Le contrôle est présent comme faible précurseur dans le mélange, mais le moment futur ou le bit ne fait pas partie des entrées prédictives. La cible indique si la carte dynamique a changé avant ou au dernier slot de l'horizon.
- **C4** : composant de relaxation z[t+1] = rho4 × z[t] + f[t], rho4=.965 ou .53, contrôlé indépendamment de la transition. Temps de retour distincts ; réponse à une perturbation appariée calculée indépendamment, rho4^12.
ho_4=.965) ou .53, contrôlé indépendamment de la transition. Temps de retour distincts; réponse à une perturbation appariée calculée indépendamment, (
ho_4^{12}).
- **C5** : un ou trois modes quasi périodiques, puissances nominales comparables; richesse modale comme proxy opérationnel, non théorème de complexité.
- **C6** : carte scalaire déterministe par morceaux à deux branches, f_p(x)=x/p pour 0≤x<p, (1−x)/(1−p) sinon, p dans [.34,.46]. Elle couvre [0,1] sur chacune des branches et a une dérivée en valeur absolue strictement supérieure à 1 (hors sommet). En phase contractante, x[t+1]=.62x[t]+.38a[t], où a[t]=.5+.32 sin(.18t+phase) est un forçage régulier : la réponse tangentielle conditionnelle au forçage est exactement .62, exponent log(.62)<0. Phase expansive : exponent local log(1/p) ou log(1/(1−p))>0. On conserve pour chaque horizon la vraie phase terminale, la fraction de slots expansifs et la moyenne des log-dérivées de la trajectoire latente. Ces trois notions peuvent diverger autour d'un switch ; une transition vers la contraction n'efface pas instantanément une expansion accumulée, et une moyenne finie positive ne certifie pas un régime asymptotique. L'échantillonnage numérique fini n'est pas une preuve mathématique pour toute orbite exceptionnelle de la tente ; ce sont des mécanismes contrôlés à dérivées connues.

Le mélange d'observation contient les produits (v_t z_t) et (u_t(x_t-.5)); ces interactions sont dans la mesure, non des liens causaux entre les composantes latentes. Elles permettent une analyse de non-convergence et d'interactions d'ordre supérieur. Les quatre profils instrumentaux (clean, quantification .2, lacune explicite 5 slots, bruit additionnel .72) sont attribués dans chaque split par permutation équilibrée indépendante des bits. Le modèle de génération et les oracles sont publiés. Toutes les caractéristiques sont calculées avant cutoff; les seules utilisations des labels/horizons futurs sont l'ajustement DEV et les mesures de score HELD. Le comparateur privilégié «phase latente au cutoff persistante» est rapporté séparément, à information plus riche que le signal brut (pas une comparaison d'acquisition équivalente).

## Contrats logiciels et C7/C8

Source native de référence V3.2.5 inchangée, SHA-256 e7d5fd136e5535653d7e6acfa0aad9ca0cc4fdc6bb5b8ce5fde5d7c5fd2894fc ; source récupérable au commit public 20c6d3056b95e08a12bcb8b653e07e8222ee0ea8. Les 29 champs sont conservés individuellement avec leurs types, états, supports, avertissements et masques. Pas de moyenne des dimensions; vieux groupes C1/C2/C3/C4 sont les classes H8 C2/C3/C5/C6 dans cette affectation littérale expérimentale. Les dimensions, entropies, composantes PCA, catégories et proxys du chaos ne constituent pas un estimand commun. C1 et C4 n'ont pas d'estimand universel correspondant dans les 29 champs.

C7 : 16 références IID gaussiennes et 16 AR(1) stationnaires de paramètre .8, de support et de cadence propres aux vues propres et de longueur égale. Les rangs par champ ne sont calculés que pour l'instrument clean et les valeurs disponibles : les autres vues conservent les rangs indisponibles. Les références n'ont pas la résolution de p-valeurs à 5% par famille (min 1/17 pour un rang de test conventionnel) et ne sont pas certifiées comme nuls adaptés aux mélanges. Elles sont des transformations descriptives dans ce modèle. Un test de rang de permutation du score absolu lag-1 est en plus appliqué exclusivement aux 16 REF IID (199 permutations, rang conservateur incluant égalités), où l'échangeabilité sous le nul est connue par construction. Ce contrôle, non puissance ni validation globale de FPR, ne s'étend pas à l'AR ou aux mélanges.

C8 : préflight natif, états de champ et support, plus profil de mesure bruité déclaré (connue dans la construction). Une lacune ne fait l'objet d'aucune compaction silencieuse dans la batterie. Les statistiques simples utilisent les valeurs finies et les paires réellement consécutives avec fraction disponible; ce traitement distinct est explicite. Le modèle H8 ajoute des colonnes de rangs/états, et l'indicateur de profil de bruit connu alors que le modèle brut ne le reçoit pas. La comparaison H8 vs RAW29 n'est donc pas strictement à information et capacité égales. C7 ne transforme pas un refus métrologique en non-rejet. C8 ne prouve pas que la calibration déclarée est vraie.

## Comparaisons et critères gelés

Un seul estimateur de probabilités Ridge fixe (λ=4, projection à [1e-6,1–1e-6]), préprocesseur DEV uniquement avec garde de dispersion et masque distinct, clipping standardisé fixe ±12. Comparateurs : simples, +29, chacun des champs (ajout au simple), chaque famille, retrait de familles, pondération H7 des mêmes colonnes avec énergie de pondération totale égale, 16 pseudo-partitions de tailles égales, C7, C8, H8. Les poids sont des pénalisations algorithmiques et pas des probabilités d'interprétation physique.

Six portes primaires à l'orientation 128/96 : gain Brier de famille C6 vs simple sur la phase C6 future ; gain de +29 vs retrait de C6 sur cette même cible ; gain joint six axes de +29 vs simple ; pondération H7 vs RAW29 ; représentation C7/C8 vs RAW29 sur C6 ; comparaison entre sélection par métrologie et confiance du même modèle H8 à couverture égale (au moins .5), risque de décision non supérieur. Minimums, CI et Holm figurent dans protocol.json. Les 4 000 bootstrap et 19 999 permutations de signe sont au niveau du groupe, pas du champ ou de la fenêtre; la symétrie d'échange des signes est une hypothèse du diagnostic, pas une randomisation physique du modèle. La sélection de confiance prend le nombre d'acceptations C8 dans le lot HELD (sans labels); ce n'est pas un seuil prospectif déployable par individu. Les masques de sélection sont fixés lors du bootstrap.

Les 35 interactions des plans factoriels de paires et de triplets (15+20) sont **descriptives**. Elles conservent le contraste d'absence de champ et le contraste de valeur conditionnellement à disponibilité séparément. Les moyennes utilisées dans ce plan portent sur des répétitions d'une même mesure, jamais sur des ancres hétérogènes. Le conditionnement à disponibilité peut changer la composition des groupes ; aucune causalité ou p-valeur multiple n'est inférée.

## Reproduction

Vérifier le manifeste et la source monolith.py, fichier fourni séparément dans le dépôt (pas inclus ni téléchargé automatiquement). Dans un dossier neuf : `python s76b.py dev --workers 3`, vérifier le SHA du fit gelé, puis `python s76b.py held --workers 3 --token 74076da2aa2fd3657768645898e1bf005607189705fe30ad87d27c56ab882530`; `python s76b.py replay --workers 2 --token 74076da2aa2fd3657768645898e1bf005607189705fe30ad87d27c56ab882530`; `python interaction.py`; `python audit_s76b.py`. Le SHA exact du code et des résultats est dans le manifeste. Les dépendances sont NumPy, SciPy et le monolithe vérifié; aucun pickle. Résultats réservés et scripts séparés des textes théoriques et du code universel.

## Résultats réservés

Le fit réel a été gelé et rejoué exactement sur DEV/REF, puis sauvegardé et relu **avant la réserve** : parent privé commit add7bb98656acd17c4a3c5a922e857d49edddc1d. L'archive du gel (S76_B_PREHELD.zip) a pour SHA-256 0a162886033365f71f812aeaf392a9d8abbe5798cb91cba725f63c08ea3564f5. Fit JSON : 74076da2aa2fd3657768645898e1bf005607189705fe30ad87d27c56ab882530. Aucune modification du code, du protocole, du fit ou des portes avant/après réserve.

**0/6 critères primaires réussis** à w128/h96. Les différences sont en Brier : une valeur positive signifie que la variante de droite réduit l'erreur.

| Duel (cible) | Brier gauche → droite | Gain | IC apparié à 95 % | Holm |
|---|---:|---:|---:|---:|
| Simple / famille C6 (C6) | .297224 → .382792 | −.085567 | [−.146997 ; −.030306] | 1 |
| Sans C6 / +29 (C6) | .355027 → .413246 | −.058219 | [−.134127 ; .014537] | 1 |
| Simple / +29 (six axes) | .247495 → .305300 | −.057805 | [−.087217 ; −.028426] | 1 |
| +29 / regroupement H7 (six axes) | .305300 → .305102 | .000198 | [−.002652 ; .002995] | 1 |
| +29 / représentation H8 (C6) | .413246 → .407356 | .005890 | [−.045427 ; .053926] | 1 |
| Confiance / métrologie à même couverture (C6) | même risque 19/32 | .136973 | [−.040461 ; .332836] | .4899 |

La dernière différence de Brier est favorable mais incertaine; à 50 % de couverture, les deux sélecteurs commettent exactement 19 erreurs/32 (59,375 %). Le gain ne remplit pas le critère préétabli : l'IC recouvre zéro et Holm n'est pas significatif. Le seuil par confiance est calculé sans labels à couverture du lot HELD, non un seuil de déploiement prédéfini. Les sept pseudo-partitions parmi seize égalent ou battent H7 sur le score conjoint. La pondération H7 ne confère pas d'information nouvelle.

### Le test prospectif de neuf orientations

Pour la phase C6 future (simple / famille C6), Brier par fenêtre/horizon :

| Fenêtre | h32 | h96 | h192 |
|---|---:|---:|---:|
| 64 | .237812 / .294183 | .289209 / .376955 | .290821 / .321761 |
| 128 | .232048 / .238882 | .297224 / .382792 | .304131 / .375969 |
| 256 | .222587 / .227804 | .277739 / .322042 | .272208 / .330462 |

La famille C6 ne bat le simple dans aucune cellule. Le modèle +29 se détériore aussi sur le score conjoint dans les neuf orientations. À w128/h96, la détection du passage C3 n'est pas améliorée : Brier .253813 avec le simple, .344960 avec +29 et .352390 H8. Aucun gain de chaos n'est confirmé. Les autres champs et regroupements individuels sont tous dans results.json/predictions.json ; ne pas sélectionner les exceptions descriptives comme confirmations.

### Phase terminale, changement de dynamique et expansion finie

| Horizon | Changements effectifs de carte /64 | Phase finale expansive /64 | Log-dérivée moyenne future positive /64 | Désaccord phase finale / signe moyen |
|---|---:|---:|---:|---:|
| 32 | 10 | 38 | 40 | 2 |
| 96 | 26 | 34 | 38 | 16 |
| 192 | 32 | 32 | 34 | 6 |

Le mécanisme change de phase, mais sa réponse tangentielle accumulée peut rester positive après cessation ou négative après onset. **Même l'oracle d'expansion moyenne n'est pas l'état terminal.** Ce contre-exemple est distinct d'un défaut d'estimateur. La persistance de la phase latente connue au cutoff donne une erreur/Brier de .15625, .40625 et .5 aux trois horizons, séparée des comparaisons à information égale. Les sous-strates onset/cessation/phase inchangée de phase_summary.json sont une analyse auxiliaire descriptive, ajoutée hors des six portes principales ; elles ne servent à aucun ajustement.

C1 et C4 : la réponse à une perturbation indépendante sous même forçage coïncide avec rho^12 à une erreur absolue maximale de 4.27e−14 et 2.32e−13 respectivement sur HELD (les quantités latentes directement mesurées ne sont pas des entrées prédictives). C2 : réponse médiane aux petites perturbations .37804 dans le bras saturant et exactement 1 dans l'identité; ce sont des mesures de réponse, non des dimensions. Les mécanismes latents ont donc leurs vérités distinctes.

### C6 : le mélange observé peut produire une fausse lecture de chaos

Sur w128, le champ MaxLyapunov natif est positif dans 20/21 cas disponibles issus d'un composant latent à contraction forcée au cutoff, et 27/27 cas disponibles issus de la véritable phase expansive. Médianes .028677 (contractant) et .035873 (expansif). Même dans les vues clean (sans lacune ni bruit additionnel de qualité), 9/10 contractantes et 6/6 expansives sont positives. Les autres composants et les termes de mélange demeurent, donc ce n'est pas un test isolé de l'estimateur sur une seule trajectoire de la carte. Il interdit néanmoins, dans ce problème spécifique, d'attribuer ce signe à la dynamique du composant latent. L'exposant exact de contraction est log(.62)≈−.478 par slot, alors que le mélange scalaire n'est pas cette seule carte. Aucun résultat ne démontre une positivité physique globale du mélange.

Sur w128, D2 est disponible seulement 4/64 (44 non estimables, 16 lacunes explicitement refusées) et SpectralDimension 3/64 (45 non estimables, 16 refus). Aucun remplissage par un faux d=0. Les 480 batteries demandées incluent 96 refus de lacunes (trois fenêtres de 32 groupes DEV+HELD), et 13 920 champs historiques au total.

### Atlas d'interactions non linéaires

Les 35 contrastes (15 paires, 20 triplets) des facteurs contrôlés sur les trois fenêtres et les 29 champs donnent 3 045 objets de contraste par champ-fenêtre, plus leurs disponibilités et scores. Les contrastes du cube sont la somme des valeurs de cellule signées par la parité, sans moyenne entre ancres. Par exemple, les deux produits explicitement présents dans l'équation de mélange (C1×C6 et C2×C4) donnent, pour SampleEn à w128, des contrastes conditionnels +.483805 et +.517355. Le contraste de disponibilité est respectivement −.125 et 0. Les cellules ont 10/14/11/13 et 11/11/13/13 valeurs disponibles. D2 est non estimable comme contraste dans les deux cas faute de cellule remplie : les valeurs conditionnelles sont gardées avec les effectifs, sans faire disparaître le biais de sélection. Il ne s'agit pas d'interactions physiques causales nouvelles : la non-linéarité est dans le mélange, et les facteurs générateurs sont indépendamment croisés. Le triplet C1×C4×C6 est aussi conservé, sans hypothèse de hiérarchie des classes.

### Reproductibilité et limites

- 160 groupes au total, 480 batteries, 13 920 champs, 177 fits, 203 904 probabilités HELD. Chaque groupe est l'unité de réplication ; les cellules, axes et estimateurs ne sont pas des observations indépendantes.
- Fit DEV exact au rejeu. Rejeu de 8 groupes (4 DEV, 4 HELD) et 24 batteries exact. Toutes les prédictions HELD et résultats sont recalculés à l'identique avec le fit figé.
- Audit de structure et de calcul : 19 982 assertions, invariance exacte au changement du suffixe non observé de DEV, vérification de l'ordre des colonnes, de la qualification, des labels et des perturbations latentes, du fit par stationnarité Ridge (max gradient 2.28e−12), des 203 904 prédictions (max différence 2.45e−15 par ordre arithmétique différent). Aucun refit HELD.
- Référence IID : un seul test de rang sur 16 rejette à 5 %, insuffisant pour qualifier un FPR; aucun nul n'est étendu arbitrairement à la dynamique mélangée. Les masques et supports C7 sont conservés. C8 ne garantit pas que l'instrument révèle le mécanisme latent.

**Verdict S76-B : aucune adoption.** La distinction C6 (chaos du composant, conditionnel à une dynamique) et C8 (ce qu'on mesure et ce qu'on peut identifier) reste indispensable, mais la famille C6 actuelle ne prédit pas mieux le changement de régime prospectif. H8 ne crée pas d'information indépendante en ajoutant des transformations du même mélange. Les six axes sont des questions non exclusives ; aucun ordre de transition universel n'est établi. Aucune modification de V3.2.5, de la théorie historique ou du texte candidat C1–C8. Les résultats négatifs sont conservés.
