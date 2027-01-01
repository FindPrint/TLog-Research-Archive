# S112-B — Qualification de la réserve externe (Lenze-MB et KAIST)

**Statut : NO_GO_EXTERNAL_CONFIRMATION.** Aucune mesure brute téléchargée, aucun couple de flux extrait, aucun modèle évalué, aucun score calculé. La version V3.5.0 de TLog reste gelée. Il s'agit d'une vérification documentaire, distincte d'une validation expérimentale. Date de contrôle UTC : 2027-01-01.

## 1. Lenze-MB, candidat initial

Source : Peter Wißbrock, Philipp Nikolas Müller, Lenze SE (2025). *Lenze Motor Bearing Fault Dataset (Lenze-MB)*, version V1.0, DOI [10.5281/zenodo.14762423](https://doi.org/10.5281/zenodo.14762423). Licence [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/legalcode), confirmée par DataCite. Catalogue [Zenodo](https://zenodo.org/records/14762423).

Le rapport technique associé, dont des pages sont indexées par le moteur documentaire, décrit :

- une machine synchrone à aimants permanents pilotée par le variateur i950 et un codeur SinCos ; les données sont acquises par le variateur industriel, et non par un accéléromètre externe.
- des roulements cylindriques FAG NU2205-E-XL-TVP2, avec états sains et défauts de piste intérieure (pitting local et lésion artificielle large). Il ne s'agit pas d'un suivi daté de l'apparition d'un défaut.
- une acquisition simultanée à 16 kHz ; courants de phase v/w et leur différence, amplitude de courant dans le repère rotorique calculée par le dispositif, fréquence de rotation et signal brut du codeur permettant de calculer l'accélération du rotor. Ces dérivées ne sont pas des observations indépendantes supplémentaires.
- quatre vitesses 900, 1000, 1375, 1500 tr/min ; deux couples de charge 0 et 2 N·m ; deux niveaux de tension de courroie identifiés B250 et B500. L'unité de la tension est ambiguë dans la rédaction de la p.5 (N·m indiqué pour la tension) et n'est pas corrigée par conjecture. Paramètres constants au sein de chaque identifiant de mesure.

**Références techniques** : [p.1](https://zenodo.org/records/14762423/files/Lenze_Motor_Bearing_Fault_Dataset_%28Lenze-MB%29.pdf#page=1), [p.2](https://zenodo.org/records/14762423/files/Lenze_Motor_Bearing_Fault_Dataset_%28Lenze-MB%29.pdf#page=2), [p.3](https://zenodo.org/records/14762423/files/Lenze_Motor_Bearing_Fault_Dataset_%28Lenze-MB%29.pdf#page=3), [p.5](https://zenodo.org/records/14762423/files/Lenze_Motor_Bearing_Fault_Dataset_%28Lenze-MB%29.pdf#page=5). Lecture documentaire indexée ; **pas** de PDF téléchargé ni hash vérifié du PDF. Aucune observation des exemples de signaux ou de leurs associations aux étiquettes.

Le catalogue déclare les empreintes MD5 suivantes (non vérifiées sur fichier) :

| Fichier | Taille approximative annoncée | MD5 fournisseur |
| --- | ---: | --- |
| Data.zip | 3,2 GB | e9e37447032c2d433bba54ada35ac7ce |
| Lenze_Motor_Bearing_Fault_Dataset_(Lenze-MB).pdf | 663,5 kB | 3fddcea989d973ca552031094702794a |
| Meta_Data.xlsx | 20,6 kB | 5394bf733f35ad1405f58b832433be05 |
| Quick_Start_Script.ipynb | 256,8 kB | 045dc28467b60f032485942471b595d4 |

Le GET DataCite officiel a répondu 200 et le JSON a été empreinté localement ; les accès Zenodo documentés dans PROBES.json (API publique, métadonnées, PDF et notebook) ont répondu HTTP 403. Un premier HEAD de métadonnées a également répondu 403. Aucun fichier brut n'a été demandé. Les documents accessibles via index ne permettent pas de certifier les unités et gains des colonnes, leurs longueurs, la synchronisation effective, l'identité physique des roulements ou l'indépendance des répétitions. Le tableau de métadonnées originel et les données restent nécessaires pour cela.

### Verdict Lenze

Le protocole Paderborn utilise courant statorique et vibration physique. Lenze-MB ne qualifie pas la seconde modalité : la dérivée du codeur mesure une accélération angulaire, non une accélération vibratoire de logement. Substituer cette grandeur à la vibration sans contrat de transfert ferait changer l'expérience. Les mesures de courant sont potentiellement exploitables dans une étude séparée à une seule modalité, mais la définition du courant (phase ou différence/transformée), la cadence commune anti-repliement, les unités, le nombre de spécimens indépendants et les strates de contexte doivent d'abord être qualifiés. La vitesse 900/1500 partiellement commune ne suffit pas : couples, radialité, type de moteur, type de roulement et chaîne de mesure diffèrent. Les coûts physiques et l'incertitude de mesure ne sont pas certifiés ; un budget en nombre d'échantillons n'est qu'un proxy.

L'absence d'une modalité, la non-certification des métadonnées et l'absence de transition réelle dans un enregistrement empêchent la confirmation externe de la sélection adaptative des deux flux ou des cascades. **Réserve intacte, 0 score.**

## 2. Alternative documentaire unique : KAIST

Jung, Kim, Yun, Bae et Park (2023), *Vibration, acoustic, temperature, and motor current dataset of rotating machine under varying operating conditions for fault diagnosis*, [Data in Brief 48, 109049](https://doi.org/10.1016/j.dib.2023.109049). [Données à charges fixes, version 6](https://doi.org/10.17632/ztmf3m7h5x.6), [données vitesse variable, sous-ensemble 1, version 7](https://doi.org/10.17632/vxkj334rzv.7) ; les deux pages fournisseur indiquent CC BY 4.0. [Article p.4](https://pmc.ncbi.nlm.nih.gov/articles/PMC10036499/pdf/#page=4), [tableaux 2–3, p.17](https://pmc.ncbi.nlm.nih.gov/articles/PMC10036499/pdf/#page=17).

Ces données comportent de véritables mesures de courant (A) et de vibration (g, convertible en m/s² sous définition de l'unité). La branche à charge fixe comporte plusieurs défauts, trois couples 0/2/4 N·m, et vitesse 3010 tr/min ; le courant et la vibration sont échantillonnés à 25,6 kHz. Le document indique 120 s pour le normal et 60 s pour les défauts. La branche à vitesse variable décrit 680–2460 tr/min, charge 0 N·m, vibration 25,6 kHz, courant 100 kHz ; sept acquisitions de 300 s par état, et un flux tachymétrique. Du fait des fréquences différentes et des chaînes d'acquisition, l'alignement temporel doit être audité, ainsi que la position du capteur, sans simplement apparier les fichiers par leur nom.

Cette documentation n'identifie pas sept spécimens indépendants par état ; les réplications d'acquisition ne valent pas réplications de roulements. La branche fixe est hors support de vitesse du banc Paderborn (900/1500 tr/min). La branche variable implique des coupes et une harmonisation temporelle distinctes des états à vitesse constante. Les interfaces de téléchargement brut n'ont pas été utilisées ; voir les accès de métadonnées dans KAIST_PROBES.json. **Pas de cohorte externe admissible certifiée pour le protocole gelé.**

## 3. Décision de clôture

- Aucun score externe, ni succès ni échec prédictif : impossible de conclure à l'efficacité ou l'inefficacité externe.
- Pas de fusion de mesures, pas de reconstitution de temps, pas de sélection post hoc d'une fréquence ou d'un canal pour sauver un résultat.
- Les étiquettes de défauts physiques ne certifient ni la criticité, ni la dimension spatiale, ni la référence 4, ni une cascade.
- Une future réserve admissible exige les deux modalités mesurées indépendamment selon un contrat de support commun, des identifiants physiques séparés (pas des fragments de la même acquisition), des conditions documentées accessibles sans cible, des mesures temporelles synchronisées, un coût d'acquisition explicite, une définition externe indépendante de l'état et des incertitudes instrumentales. Fixer avant observation de résultats les comparateurs et les règles d'abstention.
- Ne redistribuer aucun signal brut ni archive fournisseur de licence non commerciale. Les sources sont référencées par DOI et les checksums déclarés sont distincts de nos propres vérifications.
