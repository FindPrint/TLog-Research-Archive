# S136-B — Choix conditionnel C2/C6 et mécanismes
**0/4 portes principales franchies.** Pas d'intégration du sélecteur au monolithe V3.6.7 inchangé. Certaines familles aident localement, mais leur sélection CAL ne tient pas. Données réelles S135-D déjà ouvertes non réutilisées; campagne entièrement synthétique.

## Protocole
128 groupes indépendants (32 par DEV/CAL/HELD/TRANSFER, huit par contexte), deux mondes appariés aux innovations communes. Deux blocs de 192 mesures, fenêtres 64/128/192. THERMAL = AR(1) discret à relaxation plus lente, PERIODIC = fréquence changée, COMPLEX = carte logistique à paramètre changé, ARTIFACT = même dynamique dans le nul avec gain observationnel vs changement de relaxation positif. Labels générateurs indépendants des estimateurs; thermique = analogue de relaxation, pas dimension spatiale. Carte logistique avec bruit d'observation. Blocs réinitialisés, pas de date d'alerte avant acquisition complète.
1 536 demandes, 1 128 F3 distincts (408 réutilisations exactes intra-groupe), 44 544 positions de registre. 78 ajustements, toutes individuelles, C2/C3/C5/C6, C2+C6 et signes. C1/C4 = comparateurs directs étendue/variance/retards, non partitions du registre historique. Budget d'acquisition identique. CSD sous-ensemble BASE. Catégories/états de disponibilité séparés, constantes et dispersion DEV non résolues écartées; z bornés à ±20, choix instrumental gelé, pas calibration dimensionnelle. Pas de moyenne inter-ancres. C7 nul apparié mécanisme constant (pas test universel), C8 états du moteur, C9 extrapolations hors min/max DEV (pas IC métrologique), C10 transfert. Aucun signe ne devient verdict physique.

## Brier réservé (plus bas préférable)
| Modèle | LR HELD | ET HELD | LR TRANSFER | ET TRANSFER |
|---|---:|---:|---:|---:|
| CSD | .0144 | .0158 | .1839 | .1437 |
| BASE | .0143 | .0188 | .1653 | .1458 |
| +C2 | .0138 | .0152 | .1353 | .1379 |
| +C6 | .0138 | .0205 | .1645 | .1543 |
| +C2+C6 | .0133 | .0188 | .1543 | .1418 |
| +29 | .0162 | .0211 | .1483 | .1454 |
| +signes C2/C6 | .0133 | .0218 | .1519 | .1487 |
| Global CAL | .0162 | .0152 | .1483 | .1379 |
| Sélecteur contextuel CAL | .0162 | .0165 | .1474 | .1410 |

Résultats exacts et individuelles dans aggregate.json. Secondaires descriptives, aucune sélection sur HELD. CAL global +29 LR, +C2 ET. Contexte modifie LR uniquement PERIODIC (+C2+C6), ET uniquement ARTIFACT (+C6). ET C2 seul bat le sélecteur; LR C2+C6 meilleur descriptivement.
| Gain Brier du sélecteur | Gain HELD | IC98,75% Bonferroni, 4000 bootstrap groupes stratifiés |
|---|---:|---:|
| LR vs BASE | −.0019644 | [−.0177116,.0139993] |
| LR vs global | .00000134 | [−.00000041,.00000551] |
| ET vs BASE | .0022270 | [−.0048337,.0061435] |
| ET vs global | −.0013195 | [−.0025633,.0000332] |

### Couverture/risque
Seuils CAL au quartile inférieur de confiance. HELD sélecteur LR 49/64, ET 45/64; toutes acceptées correctes (non indépendantes entre modèles). BASE 48/64 et 44/64 également exactes. TRANSFER sélecteur LR 38/64 acceptées et 33/38 correctes, ET 19/64 et 17/19; CSD LR 49/64 et 42/49, ET 14/64 et 14/14. Pas de supériorité d'abstention à couverture égale. Classement post-hoc exactement 75% (48/64): HELD tous ces modèles exacts, TRANSFER sélecteur LR 42/48 ET 41/48 vs CSD 41/48 chacun. Descriptif, non nouveau seuil; ex æquo départagés par ordre de ligne pouvant favoriser artificiellement un monde d'une paire, conclusions sur alias utilisent toutes paires.

## Pourquoi?
* OU stationnaire q=.09: Var(x)=q/(1−phi²), Var(Δx)=2q/(1+phi). Pour phi=.45→.69, variance .11285→.17179, variance incrément .12414→.10651: signes opposés pour même ralentissement. Rapport exact 2(1−phi) redondant si variances connues. Identité analytique auditée; estimations finies pas exactes.
* Gain sensoriel transforme variance par carré du gain mais pas phi et corrélation normalisée hors bruit/quantification. Normalisation des estimateurs peut annuler cette amplitude; une opposition n'est pas automatiquement mauvaise. Mesures complémentaires requises.
* HELD thermique LR BASE .0512, +C6 .0322, mais artefact .0056→.0230: même ajout aide/nuit selon contexte. ET thermique BASE .0528→+C2 .0442 mais +C6 .0582. Associations descriptives, pas contributions causales individuelles. Périodiques/complexes: comparateurs directs presque au plafond (fréquence, corrélation, spectre et non-linéarité mesurées).
* Oppositions simultanées à la même échelle: nul thermique 3798 vs 3657 positif; nul artefact 3658 vs 3738 positif. Paires recouvrantes non indépendantes. Cascade de signes ne démontre pas causalité.
* TRANSFER change bruit, paramètres, cadence/quantification. Huit groupes alias exacts (16 mondes) = probabilités égales par paire dans chaque modèle, accuracy 50%; sélecteur LR Brier .4611, ET .3544, trop confiants malgré inidentifiabilité. Contexte erroné sur huit autres groupes: accuracy .875 LR/ET vs nominal .96875/1; groupes différents aussi par paramètres/réalisation, donc différence non attribuable exclusivement au contexte. 
* Aucun seuil4, exposant spatial ou dimension commune testé; OU, périodique, logistique ne donnent pas dimensions physiques interchangeables. 

## Reproduction
Source V3.6.7 gelée SHA256 37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75. Protocole et script générateur/mesure gelés avant exécution; analyse gelée avant calcul scores. Exécuter replay.sh CHEMIN_MONOLITHE DOSSIER_SORTIE (NumPy, SciPy, sklearn, deux workers). Données synthétiques et prédictions détaillées dans privé, régénérables via scripts publics. 96 841 assertions audit: groupes, alias, scores, couvertures, sélection CAL, bootstrap et identité OU. Pas d'assertion clinique ou universelle. Une limite: les quatre contextes constituent un petit catalogue, aucune validation externe réelle.
