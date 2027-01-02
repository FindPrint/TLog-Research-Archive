# S132-D — retour et transport près d’une paroi (données physiques réelles)

**Décision : NO-GO pour une référence physique universelle ou une transition non-4 confirmatoire ; étude de cas conditionnelle positive pour le comparateur de transport fini.**

Source primaire : Fares et al. (PNAS 2024), DOI 10.1073/pnas.2411956121. Holographie XYZ près d'une paroi, huit trajectoires publiques, dépôt auteur MIT, commit et Git blob SHA-1 figés dans `SOURCE_INVENTORY.json`. Voir `SOURCES.md` pour provenance, autres pistes physiques et obstacles d'accès. Aucune donnée brute tierce incluse dans l'archive.

## Test et qualification

Pilote 200 Hz réservé au schéma (112 279 positions), jamais aux scores. Avant téléchargement des sept autres fichiers, gel du protocole et des trois dates DEV/trois dates HELD; deux vidéos du même jour agrégées ensemble. 1 803 957 lignes XYZ brutes dans 7 trajectoires (789 391 DEV, 1 014 566 HELD). Il s'agit de positions physiques, en mètres convertis en micromètres. Horodatages individuels absents : cadence déclarée dans les noms et utilisée dans les fonctions source, pertes de frames non vérifiables. Pas de reconstruction de temps transversal, pas de garantie de stationnarité.

Retour dans une boîte de demi-largeur constante 0,08 µm, projections Z, XY, XYZ d'une même acquisition, sept retards nominaux 0,02–1,28 s. Première partie 40 % calibrage local, dernière partie 60 % évaluation disjointe ; aucun déplacement ne chevauche les parties. Comparateurs :
- gaussien de largeur finie, produit des probabilités marginales sous hypothèse d'indépendance, variance de déplacement de référence extrapolée linéairement en temps ;
- puissances q/2 (projection q), 2 (comparateur formel R4), et puissance libre ajustée aux trois petits retards ; ancrage sur probabilité à 0,02 s du préfixe.
- analyse de quatre retards longs (0,16 à 1,28 s), MAE de probabilité, MAE logarithmique si au moins 20 retours à chaque retard. Moyenne des scores par date, puis moyenne des dates ; pas de moyenne d'estimateurs. Paires de déplacements chevauchantes = descriptives, aucun IC IID.

Le contrôle R0 refuse toute ligne x=0, ce qui exclut intégralement les 4 trajectoires DEV (315 802 lignes x=0, dernier triplet nul dans chaque trajectoire). Les trois HELD sont disponibles. Dans les neuf lectures HELD (3 dates × 3 projections), aucune ne satisfait simultanément la garde asymptotique « petite boîte » (r ≤ 0,5 minimum des écarts-types par axe et par retard). On ne peut donc interpréter ces pentes comme dimensions spectrales. Le fait que le modèle de puissance R4 soit moins bon dans ces conditions finies ne falsifie pas une transition 4D.

| Projection HELD | MAE Gaussien | MAE puissance q/2 | MAE R4 | MAE libre | pente empirique retour | pente MSD |
|---|---:|---:|---:|---:|---:|---:|
| Z | .19214 | .54590 | .76470 | .16010 | .19648 | .77379 |
| XY | .06549 | .17876 | .23138 | .25644 | .88143 | 1.01615 |
| XYZ | .02125 | .18295 | .19429 | .25969 | 1.06294 | .98535 |

Pente retour = opposé de la régression log des probabilités sur log(t); pente MSD = régression log MSD sur log(t). L'étendue finie de la boîte compte : même un transport gaussien exact ne suit pas une loi q/2 à un seuil de retour saturé. La pente verticale sous-linéaire est compatible avec contrainte près de paroi, mais l'effet identifiable (confinement, résolution, mobilité changeante, dérive) n'est pas départagé. Le comparateur fini gagne sur XY et XYZ, mais la puissance libre obtient la plus faible MAE en Z. Le calibrage est **local par trajectoire**, pas un fit DEV transporté sur HELD : ce n'est pas une validation de transfert entre dates.

## R1 exploratoire distinct : origine du refus

Le code source auteur définit des traitements de zéros de fin. Après consommation R0 (donc NON confirmatoire), une variante retire uniquement le suffixe contigu exact XYZ=(0,0,0), sans compacter ni corriger l'intérieur. R0 reste intact. 315 802 lignes retirées, toutes quatre lignes de contrôle DEV deviennent exploitables (473 589 positions DEV restantes), résultat HELD exactement inchangé, 3 dates DEV/3 HELD. Une seule vue DEV XY franchit la garde petite boîte ; toujours zéro HELD. La MAE gaussienne DEV Z/XY/XYZ devient .08969/.01590/.00377 (R4 .48867/.07508/.04443). La différence de qualification est instrumentale/fichier, et ne valide aucun changement de régime.

Le banc ne mesure ni D intrinsèque ni référence critique, ne comporte aucune dimension physique supérieure à 3, aucun changement de phase daté, aucune observation indépendante de la trajectoire; axes issus de la même image. Les deux populations matérielles et viscosités sont confondues avec les dates. V3.6.5 inchangée ; pas d'analyse comparative 29 estimateurs prédictive sur 3 dates HELD, faute d'endpoint indépendant et d'effectif; ne pas ajouter de score artificiel. Les 29 ne sont pas rejetés par ce banc. La piste décisive reste retour local mesuré sur plusieurs dimensions et plusieurs mécanismes de transport, référence instrumentale indépendante et résolution de petite boîte vérifiée avant réserve.

## Rejeu
Python 3, numpy, scipy. Depuis le répertoire de cette archive : `python fetch.py /chemin/source`, `python analyse.py /chemin/source r0.json` et `python analyse_padding_R1.py /chemin/source r1.json`. Données source téléchargées sur demande, jamais regroupées dans l'archive; empreintes des blobs vérifiées. Les agrégats R0 et R1 ont été rejoués à l'identique dans cet environnement, hors promesse de stabilité numérique interplateforme.
