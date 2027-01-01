# S106-D — Qualification géométrique, temporelle et métrologique d'une cohorte physiologique indépendante (GE-71)

**Décision : `NOT_QUALIFIED_STOP_BEFORE_WAVEFORMS`.** Contrairement à la cohorte CVES examinée en S105-A, le dossier actif GE-71 contient bien des canaux issus d'une plateforme de force. C'est une piste réelle d'acquisition complémentaire. Néanmoins, leur interprétation physique et le repérage indépendant d'un contact/événement de lever ne sont pas établis par la documentation consultée ; le contrat d'échelle temporelle et la conversion physique restent insuffisamment qualifiés. La règle d'arrêt est appliquée avant téléchargement des signaux. Ce n'est ni un échec prédictif de TLog, ni une conclusion clinique, ni une répudiation de la source. V3.4.6, le registre des 29 estimateurs, la théorie originale et la référence 4 n'ont pas été modifiés.

## 1. Périmètre gelé et source

- **Cerebral Vasoregulation in Diabetes**, PhysioNet v1.0.0, DOI [10.13026/m40k-4758](https://doi.org/10.13026/m40k-4758), licence CC BY 4.0. La description annonce 37 participants diabétiques et 49 témoins ; ce total 86 n'est pas l'effectif réellement exploitable. L'étude d'origine indique une évaluation à plusieurs visites. Le présent volet concerne exclusivement les données actives assis-debout et reste distinct de PRCP (inclinaison passive) de S104-B et de CVES audité en S105-A.
- Les critères de qualification et le choix des huit en-têtes ont été consignés dans `protocol.json` et gelés (empreinte `08fc222c127d2ff3651780d179fc2b82cdb34bf1420fb93de8bd0f55c5ddaa2d`) **avant** téléchargement des métadonnées. Aucune évaluation de résultat ou adaptation du critère n'a été effectuée. Aucun signal `.dat`, table clinique individuelle ou table de marqueurs individuels n'a été téléchargé.
- `RECORDS` contient 171 chemins distincts, dont 31 chemins actifs distincts. Les liens des 31 en-têtes du répertoire officiel [Sit-to-stand](https://physionet.org/content/cerebral-vasoreg-diabetes/1.0.0/Data/Labview/Converted/Sit-to-stand/) concordent exactement avec l'index. Les 31 préfixes codés sont distincts dans ces chemins ; ce constat n'établit pas l'indépendance clinique ou la comparabilité des personnes, visites ou groupes. Les chemins et les identifiants ne sont pas reproduits ici.
- Sélection reproductible : ordre croissant de SHA-256 de `S106-D-R0:` + chemin relatif de l'en-tête. Les huit premiers ont été vérifiés. Le fichier `qualification.json` contient les empreintes des documents et uniquement les agrégats de contrôle.

## 2. Ce que les métadonnées établissent réellement

| Contrôle sur l'échantillon préfixé | Résultat |
|---|---:|
| En-têtes récupérés et décodables selon le format strict | 8/8 |
| Format 16 intercalé, 15 canaux, fréquence export déclarée 1000 Hz | 8/8 |
| ECG mV et ABP mmHg (déclarations d'en-tête) | 8/8 |
| Cinq canaux de plateforme fx, fy, fz, px, py, déclarés mm | 8/8 |
| Marqueur NU (sans unité) | 8/8 |
| Durée déclarée ≥ 16 minutes | 8/8 |
| Unités `Radi: xm/s` et `flow_rate: NU` préservées telles quelles, sans correction | 8/8 |

Le dictionnaire officiel décrit une plateforme Kistler et associe ses cinq canaux à des trajectoires/positions de déplacement ou de pression ; le protocole décrit le passage assis-debout sur cette plateforme. Le même fichier exporté contient ECG, pression artérielle et canaux de mouvement. **La présence d'une observation potentiellement indépendante est donc mieux documentée que dans S105-A**, sans pour autant valider ni sa synchronisation réelle, ni le contact des pieds, ni la conversion physique. Le décodeur n'attribue pas de signification aux valeurs physiologiques, de plateforme ou de marqueur. Une fréquence déclarée dans un en-tête n'est pas un échantillonnage physique confirmé.

## 3. Les trois verrous qui empêchent le transfert

**A. Origine d'événement.** Les quatre phases de l'essai actif sont décrites dans le tableau de canaux (ligne 77), mais ni leur code numérique ni leur polarité, origine de déclenchement ou correspondance avec le contact physique ne sont donnés. Le répertoire [Data Description](https://physionet.org/content/cerebral-vasoreg-diabetes/1.0.0/Data_Description/) ne liste que les deux tables dédiées aux marqueurs des inclinaisons passives (jour 1 et jour 2), pas de table dédiée à l'essai actif. Nous ne transférons aucun code de la tâche passive. La durée de station debout nominale est de trois minutes dans le protocole et la description de phase de la ligne 77, contre cinq minutes dans le descriptif de tâche du tableau (ligne 72). Les bornes d'échantillonnage exactes du mouvement réellement accompli ne sont pas déductibles de ces durées.

**B. Qualification de la plateforme et des unités.** Le tableau `GE-71_File_and_channels.csv` associe les lignes 87–91 aux canaux fx/fy/fz/px/py, tous en mm ; les cinq champs de calibration sont vides. Les deux descriptions de centre de pression px et py désignent le même axe x dans le tableau. Cela peut être une coquille, mais le sens du canal ne doit pas être corrigé tacitement ; `fz` est décrit comme déplacement et déclaré mm, et non comme force verticale en N. Un seuil de charge ne peut donc pas être défini sans documentation supplémentaire. Le facteur *100 de l'ABP est documenté au tableau (ligne 79), et ses unités sont mmHg dans les en-têtes, mais on ne possède pas la chaîne de conversion et d'étalonnage exportée permettant de confirmer que ce facteur a déjà été appliqué. La déclaration `flow_rate` en ml/s (ligne 84) diffère de l'unité NU vue dans les huit en-têtes ; `Radi` est noté `xm/s` dans les en-têtes (unité typographique non résolue). Ces différences sont des incertitudes documentaires, pas des erreurs physiques quantifiées. Aucune correction arbitraire n'est appliquée.

**C. Contrat temporel.** Dans la description de la visite 2 du PDF officiel, l'acquisition des signaux analogiques est indiquée à 500 Hz. Le tableau de l'essai actif (ligne 75) et les huit en-têtes donnent 1000 Hz. Le tableau mentionne aussi une variante 10 canaux `ch1-10` (ligne 93) et nomme les dispositifs séparés. La cadence majorée n'établit pas une fréquence indépendante effective pour chacun des capteurs, leur absence de latence, ou l'interpolation éventuelle. On ne connaît ici ni le transfert de synchronisation ni la provenance individuelle de cette différence. Le fichier export commun peut être utile à une analyse descriptive après qualification, mais ce n'est pas la preuve d'un événement actif synchronisé et daté de manière indépendante.

Le test de qualification documenté s'arrête **avant** tout calcul sur les signaux. Un changement de plateau détecté a posteriori dans un canal de plateforme, si le mouvement et la calibration sont établis, pourrait constituer une observation descriptive complémentaire ; il ne constitue pas automatiquement une vérité indépendante d'événement, et l'on ne doit jamais lui fixer un seuil ou un alignement après consultation des réponses ECG/ABP. La plateforme peut être réellement informative sans suffire à lever le défaut de provenance actuel.

## 4. Critères de décision

| Porte gelée | Statut |
|---|---|
| Repère indépendant de mouvement réellement horodaté | Plateforme candidate présente, règle de contact/événement non qualifiée |
| Unités et étalonnage physiques | Non résolus |
| Cadence et synchronisation | Non résolues (500 Hz vs 1000 Hz, transfert non établi) |
| ≥10 sujets réservés qualifiés et provenance indépendante | Non testé après règle d'arrêt |

Effectif qualifié inconnu (pas zéro déclaré). Zéro waveform téléchargée ; zéro événement humain évalué, zéro batterie des 29 estimateurs, zéro ajustement de modèle. Nous ne prétendons donc ni avoir mesuré la performance externe de TLog, ni disposer d'une cohorte de validation de référence 4. Les métadonnées du fichier d'export ne sont pas une mesure expérimentale en elles-mêmes.

## 5. Vérification et export CSV **local** facultatif

Deux relectures du même instantané documentaire, puis un nouveau téléchargement des mêmes documents et huit en-têtes auprès de PhysioNet, produisent `qualification.json` identique à l'octet près ; `audit.py` vérifie indépendamment l'index, la sélection des chemins, l'arithmétique des en-têtes et les critères documentaires (49 assertions). Il ne prétend pas prouver l'absence universelle d'une autre documentation. La recette d'export a passé 64 assertions sur trois lignes synthétiques (WFDB format 16) et deux exécutions identiques. Les scripts ont aussi été rejoués après extraction de l'archive dans un autre dossier. `replay_verification.json` atteste ces égalités (relecture de la même source, pas réplication clinique). Le fichier `SYNTHETIC_example.csv` est fictif, sans aucune ligne humaine. Les scripts n'émettent pas d'identifiants individuels dans le résultat agrégé.

Sur un poste disposant de Python, NumPy, curl et Poppler (`pdftotext`) :

```sh
python -m pip install -r requirements.txt
sha256sum -c SHA256SUMS.txt
sha256sum -c GEL.sha256
python fetch_metadata.py --dest metadata_locale   # uniquement documents/index et 8 en-têtes
python qualify_metadata.py --dest metadata_locale > qualification_replay.json
cmp qualification.json qualification_replay.json
python test_csv.py > csv_test_replay.json
cmp csv_test.json csv_test_replay.json
python audit.py --dest metadata_locale
```

Le dossier `metadata_locale` n'est pas à redistribuer. Les empreintes des documents source et en-têtes sélectionnés sont vérifiées ; une éventuelle révision de la version source doit être signalée plutôt que déclarée identique.

Conversion facultative d'une paire de fichiers officiels déjà disponibles localement :

```sh
python convert_local_csv.py --header /chemin/local/acquisition.hea --output acquisition_locale.csv
```

Les fichiers `.hea` et `.dat` doivent avoir le même préfixe et être dans le même dossier. Le script refuse les formats, unités déclarées ou dispositions autres que le contrat des huit en-têtes 15 canaux ; il vérifie la longueur, le checksum WFDB et les premiers ADC. Il conserve les valeurs manquantes en cellules vides sans compacter la série, le temps sur la grille d'export **déclarée** et les marqueurs ADC bruts non interprétés. Les colonnes `*_declared_*` préservent les unités d'en-tête (y compris `xm/s` et NU) ; elles ne certifient pas l'étalonnage physique. Aucun fichier d'événements n'est créé et aucun CSV individuel n'est redistribué.

## 6. Sources primaires

- Novak V, Mendez L. *Cerebral Vasoregulation in Diabetes*, PhysioNet v1.0.0, [DOI 10.13026/m40k-4758](https://doi.org/10.13026/m40k-4758), [description et licence](https://physionet.org/content/cerebral-vasoreg-diabetes/1.0.0/).
- [Index RECORDS](https://physionet.org/files/cerebral-vasoreg-diabetes/1.0.0/RECORDS), [protocole GE-71](https://physionet.org/files/cerebral-vasoreg-diabetes/1.0.0/GE-71_Protocol.pdf), [table des canaux](https://physionet.org/files/cerebral-vasoreg-diabetes/1.0.0/Data_Description/GE-71_File_and_channels.csv), [répertoire des métadonnées](https://physionet.org/content/cerebral-vasoreg-diabetes/1.0.0/Data_Description/), [dossier actif](https://physionet.org/content/cerebral-vasoreg-diabetes/1.0.0/Data/Labview/Converted/Sit-to-stand/).
- Heldt T, Mark R. [PRCP](https://physionet.org/content/prcp/1.0.0/), DOI 10.13026/C2PC7R, et Novak V. [CVES](https://physionet.org/content/cves/1.0.0/), DOI 10.13026/C2DW96 : sources des précédents travaux S104-B/S105-A, non utilisées ici pour transférer un code ou une interprétation.
- [Format WFDB](https://physionet.org/physiotools/wag/signal-5.htm).

**Suite envisagée :** qualifier un repère de mouvement effectivement mesuré et étalonné (par exemple contact sur plateforme avec force verticale en N, si une telle mesure et sa provenance existent, ou journal commandé/mesuré séparément), le délai de synchronisation des dispositifs et les règles de lecture de marqueurs avant toute étude de performance. L'agnosticisme du moteur ne dispense jamais de vérifier les déclarations de l'observation : une lecture transversale, temporelle ou conjointe ne peut résoudre une ambiguïté métrologique non observée.
