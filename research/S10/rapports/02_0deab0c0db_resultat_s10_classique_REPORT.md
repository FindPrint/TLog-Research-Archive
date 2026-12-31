# F25-S10 classique — acquisition complémentaire à budget égal
## Données et protocole
Les 144 chaînes S9 sont réutilisées à leur partition originale (72 dev L48/64, 72 held L96/128) avec huit configurations temporellement espacées, indices 0,16,32,48,64,80,96,112. Les 144 SHA bruts contrôlés; quatre rejeux indépendants exacts de l'extraction des caractéristiques et des cibles. L'unité demeure la chaîne; les deux orientations transposées et les huit observations restent appariées. Ce sont de nouvelles analyses, pas 144 nouvelles chaînes ou une réplication indépendante de S9. S9 qualification physique globale 22/24 (held12/12) ne satisfait pas le critère strict, donc tous les scores de S10 sont exploratoires.

Chaque accès initial B observe N/8 spins uniques (lignes 0 modulo4, colonnes paires). Une seule mesure supplémentaire C_j est autorisée, exactement N/8 spins différents de B, soit N/4 vus au total. C0 = ligne voisine1 modulo4, colonnes paires; C1 = ligne2 modulo4, colonnes paires; C2 = même ligne, colonnes impaires; C3 = ligne1, colonnes impaires. Transposition séparée du réseau, sans pseudo-temps ni ajout d'information. Chaque choix est construit d'après B seul. Les quatre choix sont évalués hors politique pour comparaison contrefactuelle sur les mêmes états.

Cible principale: moyenne fraction du plus grand domaine géométrique périodique égal-spin à quatre voisins, calculée sur tous les spins des huit configurations. Secondaires: corrélations physiques le long des deux axes au lag L/4+1 et amplitude de leur anisotropie. Les observations sont résumées par aimantation, corrélations sur paires réellement observées, dispersion des profils physiques et géométrie à deux graphes: arêtes physiques NN réelles et grille comprimée susceptible de franchir des trous (arêtes hypothétiques, non revendiquées comme vrais domaines). Pas de remplissage des spins invisibles; absence de paires représentée par indicateur de disponibilité. log L est une dimension de capteur connue; T est absent des prédicteurs.

Les modèles ridge λ1 prédisent chaque cible séparément dans un système linéaire commun. Les erreurs de prédiction des candidats sont produites hors pli dev (leave-one-L/T-stratum-out, les deux orientations restent ensemble), puis la politique adaptative prédit ces erreurs sur B seul. La référence fixe minimise la MSE OOF dev. Toutes les valeurs de fit sont scellées avant ouverture des données held. C1 choisi dev (MSE OOF 7.2968e−5, contre C0 1.11586e−4, C2 1.29724e−4, C3 1.36321e−4). Contraste primaire adaptatif vs dev-fixe: gain relatif RMSE ≥5% et borne supérieure IC95 différence MSE<0, bootstrap de chaînes stratifié L/T et les deux orientations appariées.

## Résultats physiques et choix
Plage réservée cible domaine .42527–.93872. RMSE principales:
| Politique | RMSE |
|---|---:|
| Base seule (12.5%, pas même budget) | .01165649 |
| Fixe C0 | .01052499 |
| Fixe C1 choisi dev | .01170120 |
| Fixe C2 | .01247686 |
| Fixe C3 | .01592527 |
| Aléatoire à graine fixe | .01191865 |
| Heuristique d'anisotropie base | .01169708 |
| Adaptative apprise | .01430773 |
| Oracle non déployable | .00646398 |

L'adaptative aggrave de 22.2758% vs fixe choisi sur dev, IC95 gain [-39.8570%,-10.0058%]. ΔMSE +6.7793e−5, IC95 [+3.6351e−5,+9.4416e−5], seulement 10/72 chaînes améliorées. Le critère numérique échoue. Choix C0/C1/C2/C3 = 8/36/100/0 sur 144 lignes orientées. Les leave-one-candidate (frozen scores) ne dépassent pas la référence fixe. RMSE adaptive orientation originale .014580 et transposée .014031, référence fixe .011701 chacune. L'évaluation des orientations et sous-échantillonnages demeure appariée par chaîne, pas des unités indépendantes. Le fixe C0 est meilleur sur held, mais il ne doit pas être adopté après inspection sans nouveau test. La base 1/8 seule est même comparable à la référence 1/4; donc un budget additionnel n'est pas bénéfique automatiquement. L'oracle montre une marge potentielle en sachant la vraie erreur (information non accessible lors de l'acquisition), non une performance de politique réelle.

Secondaires même choix fait sur domaine: corrélation axis0 RMSE adaptive .016983 vs fixe .015271; axis1 .017484 vs .015271; anisotropie .012029 vs .012499. Aucun test confirmatoire sur ces axes. Le gain anisotropie est descriptif et ne corrige pas l'échec principal.

## Limites
Les motifs de mesure et les modèles sont spécifiés; aucune généralisation à tous les capteurs, aucune causalité. Les résultats de S9 ont été disponibles avant le plan S10, donc éviter d'appeler ce test une validation indépendante sur nouvelles chaînes. Les cibles S10 distinctes sont maintenues secrètes à l'algorithme de choix held et les fit sont scellés. Les signatures pleine grille S9 ne peuvent pas servir d'entrée équitable à 12.5% de budget; une extension distincte utilise exclusivement les profils mesurés B. Aucun nouveau domaine physique inédit ni validation de TLog.

## Extension indépendante de procédure : politique à signatures natives sur capteur B
Le budget est respecté: uniquement les spins B des huit mêmes configurations. Les profils spatiaux ordonnés correspondent à la moyenne absolue des colonnes mesurées, longueur L/2; orientation transposée traitée séparément. 288 batteries natives (deux orientations par chaîne) avec parité série/fork exacte pour une chaîne de chaque split. Pas de profil pleine grille S9 ni reconstruction de données invisibles. Les valeurs de signatures et leur disponibilité sont enregistrées. L'entraînement utilise les mêmes erreurs OOF dev pour une régression de ces erreurs à partir de B et des signatures; imputation et standardisation exclusivement dev, puis paramètres scellés avant extraction des signatures held. Les modèles aval par candidat restent strictement ceux du test principal. Classes du registre V25R_CLASSES, toutes quatre, classe unique et leave-one-classe-out (pas de validation théorique); aucune optimisation à la lumière du test.

| Politique native (B seul) | RMSE domaine | Gain vs fixe dev | IC95 gain |
|---|---:|---:|---:|
| Toutes classes |.01050034|+10.263%|[-4.512%,19.636%]|
| C1 seule |.01396472|−19.344%|[-36.936%,−6.759%]|
| C2 seule |.01117452|+4.501%|[-11.580%,15.889%]|
| C3 seule |.01035059|+11.542%|[-4.362%,22.033%]|
| C4 seule |.01401089|−19.739%|[-35.466%,−9.236%]|
| Sans C1 |.01075244|+8.108%|[-8.633%,19.187%]|
| Sans C2 |.01077757|+7.893%|[-7.509%,17.387%]|
| Sans C3 |.01115375|+4.679%|[-11.841%,16.079%]|
| Sans C4 |.01054274|+9.900%|[-4.974%,19.341%]|

Le modèle « toutes classes » sélectionne C0 (ligne adjacente) 142/144 fois, C1 et C2 chacun une fois; C3 seule choisit C0 138/144. Ce qui ressemble à un bénéfice est essentiellement le choix presque fixe de C0, dont la RMSE vaille déjà .01052499 sur held. Les gains ne sont pas significatifs vs fixe dev, même avant contrôle de multiplicité de neuf variantes exploratoires; la qualification physique préalable globale reste en outre non satisfaite. Le modèle tout classe améliore de 26.61% vs adaptation simple dégradée, C3 de 27.66%, mais cet effet ne constitue pas un gain sur la référence fixe. Enlever C3 diminue le gain descriptif; aucune attribution causale ni validation universelle de cette classe. Ni moyenne, ni C4, ni TLog ne sont démontrés supérieurs.

## Audit et replay
S9 raw source original ledger SHA 8b36ebc4c04a6d42f17e8bb42a203243948beb38ff0e77289098d8b866ef6d15, result SHA 15011a0cc265be9ad7c01e1891638ac4a24fe57fa44a42bfd0f2e193ae54d007, archive lossless SHA 8ed4e30845e4759db41c77b96241281c9dff66c8073554467de53d57d963267c. Réutilisation sans duplication des données. 144 contrôles SHA et quatre replays d'extraction identiques, 288 appels natifs et parité série/fork sur deux chaînes (quatre profils). Fit core et native scellés avant scores held, toutes valeurs et décisions enregistrées, conditions des cibles inchangées. Le runner autonome reçoit le monolithe S9 gelé et le dossier S9 raw restauré, sans nouveau calcul simulation.
