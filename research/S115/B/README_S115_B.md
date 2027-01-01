# S115-B — Instabilité élastique réelle (Oxford) : qualification et comparaison descriptive

**Verdict : NO-GO confirmatoire pour la batterie TLog, mais signal physique local bien présent.**
Le jeu de données est une source expérimentale primaire et non une simulation. Il permet de confronter le délai de basculement à une commande physique indépendante, mais pas d'établir la supériorité des 29 estimateurs ni de mesurer un temps de récupération indépendant.

## Source et droits

- Gomez, Moulton et Vella, *Critical slowing down in purely elastic snap-through instabilities*, Nature Physics 13, 142–145 (2017), [DOI 10.1038/nphys3915](https://doi.org/10.1038/nphys3915).
- Archive de données et scripts : [Oxford ORA](https://ora.ox.ac.uk/objects/uuid:d47813f6-1f8d-4c05-86e3-77b7b2e160c8), [DOI données](https://doi.org/10.5287/bodleian:RyGXnqJGk), [fichier original](https://ora.ox.ac.uk/objects/uuid:d47813f6-1f8d-4c05-86e3-77b7b2e160c8/files/mf97fa7a074aa19b4f47ef2a7ff54b41e). Récupéré le 1 janvier 2027. SHA-256 `72fc416372649453ead23eb3993d975162ece895e7c8730a22af2361df377803`; 432 entrées ZIP, CRC vérifié.
- Le catalogue renvoie aux [conditions ORA](https://ora.ox.ac.uk/terms_of_use) et non à une licence ouverte de redistribution. Lecture non commerciale pour étude privée explicitement permise ; pas de redistribution de l'archive, des CSV, des scripts auteurs, ni des valeurs sources. Ce dossier livre uniquement code d'analyse original et résultats agrégés.

## Qualification indépendante des observations

Le protocole a été écrit après l'inspection de la structure des noms, tailles, dimensions et descriptions des scripts, avant lecture des résultats numériques. Il s'agit de 120 trajectoires, répétées trois fois pour chaque commande, réparties entre cinq bandes expérimentales (trois PET, deux acier). Les instructions MATLAB de Figure 3 (PET2) et Figure S5 (les quatre autres) donnent une caméra à 1000 images/s, un axe temporel et une mesure de déplacement au milieu de la bande, échelle en mètres/pixel. Les lignes CSV sont des mesures extraites, et non toutes les images du film : les temps sont parfois fractionnaires en unités image. L'origine du déplacement n'est pas fixée. Le premier point est décrit comme la hauteur statique au pli ; l'origine temporelle de relâchement est **ajustée** sur les premiers points mouvants et le délai est déduit du premier maximum, non d'une perturbation indépendante ou d'un horodatage externe.

| Bande | Trajectoires | Points par trajectoire | Résolution déclarée approximative | Échantillonnage régulier |
|---|---:|---:|---:|---:|
| PET1 | 24 | 31–55 | ±0,3153 mm | 0/24 |
| PET2 | 24 | 35–85 | ±0,3171 mm | 0/24 |
| PET3 | 27 | 44–64 | ±0,3364 mm | 0/27 |
| Acier 1 | 24 | 26–40 | ±0,3159 mm | 0/24 |
| Acier 2 | 21 | 25–33 | ±0,2277 mm | 0/21 |

Les 120 axes sont strictement croissants, mais **0/120** sont régulièrement espacés et 0/120 ont tous les pas de 1 ms. 94 trajectoires ont au moins 32 points, 2 au moins 64 et aucune 128, même en incluant l'événement futur. Les durées enregistrées (premier au dernier point exporté) varient de 0,03425 à 0,486625 s. Les trois fenêtres physiques préfixées ne sont donc pas comparables. Il n'y a que cinq objets expérimentaux et deux matériaux, aucune cohorte externe. Répétitions et points ne sont pas des objets indépendants.

Le manuscrit étudie un délai inertiel de fuite au voisinage d'un pli, pas une relaxation stationnaire OU après une perturbation. Le temps de basculement calculé à partir du même déplacement que les estimateurs ne serait pas une réponse indépendante. Transformer les points irréguliers en série régulière par interpolation, ou prendre un préfixe défini par la durée future de la trajectoire, produirait une information artificielle. Ces opérations sont refusées.

## Résultat physique descriptif, comparateurs sans ajustement de seuil

Les fichiers de Figure 4 contiennent 40 couples agrégés dimensionless associant une distance géométrique au pli estimée par contrôle indépendant et un délai normalisé par le temps inertiel. Toutes les valeurs sont positives et finies. Ce délai n'est pas une dimension ni un temps de relaxation mesuré. L'incertitude au voisinage du pli et la dépendance entre répétitions demeurent. Comparaison en log-log avec retrait d'une bande à la fois, intercept appris sur les quatre autres; aucune normalisation à partir de la bande retenue. Les 40 erreurs sont descriptives et non 40 mesures indépendantes.

| Modèle | MAE log | RMSE log |
|---|---:|---:|
| Constante | 0,213791 | 0,267374 |
| Puissance théorique -1/4 | 0,119530 | 0,133391 |
| Exposant libre | 0,112617 | 0,128154 |
| Puissance alternative -1/2 | 0,302347 | 0,375685 |

La loi locale en puissance -1/4 réduit le MAE logarithmique par rapport à la constante de 44,09 %, mais l'exposant libre fait légèrement mieux (47,32 %). Les pentes descriptives par bande vont de -0,2430 à -0,1831 ; les cinq corrélations de rang entre commande et délai sont négatives (-1 à -0,9643). L'exposant n'est donc pas identifié de façon unique par ces données. Ce n'est pas un test de l'universalité de TLog, ni de (d=4), ni un test de détection précoce.

## Conséquences pour C1–C8 et les 29 estimateurs

Le registre des 29 champs est détaillé dans `results.json`, avec les refus explicites pour chaque champ et famille : C2 (7), C3 (5), C5 (6), C6 (11). Aucun score n'est inventé. C1 ne possède pas de témoin indépendant de confinement, C4 pas de mesure indépendante de relaxation, C7 pas de nul temporel/exchangeable qualifié, C8 identifie les défauts d'échantillonnage, d'unités expérimentales, de cible et de fenêtres. Il serait injustifié d'inférer que seul C4 peut capter le ralentissement. Mais ces observations ne permettent pas de décider quelles autres familles réagissent indépendamment au ralentissement. Aucune moyenne entre estimateurs, aucun TLog de signe, aucune référence adaptive ou 4, aucune nouvelle classe.

La prochaine acquisition décisive sur ce modèle serait un horodatage de relâchement fixé avant expérience, les séries originales à cadence connue sur une durée fixe avant l'événement, et une mesure indépendante après perturbation calibrée (raideur/temps de relaxation), avec davantage de bandes et une validation séparée sur un autre matériau/laboratoire. Une même structure de contrôle peut alors être testée sur C1–C8 sans assimiler le délai de fuite au temps de récupération.

## Reproduction

Obtenir soi-même le ZIP à la source. Python + numpy + scipy.

```sh
python audit.py /chemin/ORA_Data.zip --out results.replayed.json
cmp results.json results.replayed.json
```

Le rejeu sur deux exécutions a donné des JSON identiques à l'octet près. L'option `--private` produit un inventaire de qualification par trajectoire, pas les observations brutes. Aucun résultat primaire de validation n'a été déclaré.
