# F25-S8-RYDBERG-QPU-01 — Recuit quantique mesuré sur atomes neutres

## Acquisition, provenance et limites

Source primaire : Bruno Camino, Mao Lin, John Buckeridge, Scott M. Woodley, « Thermodynamic sampling of materials using neutral-atom quantum computers », npj Quantum Information 12, 183 (2026), https://doi.org/10.1038/s41534-026-01323-x. Dépôt de publication https://github.com/cmc-ucl/thermodynamic_sampling_neutral_atoms_QC, commit vérifié 338155da7d602a5eae5aee2d89ced7e4fd9ccd2c. MIT © cmc-ucl 2026; licence d'origine incluse. Données archivées par les auteurs également https://doi.org/10.5281/zenodo.21391718. L'article décrit la mesure de l'occupation de 28/78 sites du dispositif QuEra Aquila, pour un Hamiltonien Rydberg représentant une nanostructure de graphène dopé. **Les fichiers utilisés ici sont tous des registres de 78 sites**, et ne sont pas un Ising transverse homogène, ni une mesure directe de phase thermodynamique.

Onze fichiers de tirs publics téléchargés, SHA256 et objet Git vérifiés (voir input_manifest.json) : dix résultats sous 4.1micrometers (1590 tirs) et un résultat Braket sous 5micrometers (1000 tirs; taskMetadata.deviceId se termine explicitement par /qpu/quera/Aquila, 17 novembre 2024, 1000 succès). Les dix fichiers courts ne possèdent pas d'identifiant matériel individuel, leur provenance QPU est celle du dépôt et de l'article. Un JSON de programme est conservé comme contexte, jamais comme tirs. Les noms de dossiers numériques sont **des étiquettes d'archive, non des mesures physiques de désaccordage** : le programme du dossier -1250 a une valeur finale +1250; dans le vrai résultat 5µm sous -125000000, le balayage Braket est −125000000→+125000000 rad/s, amplitude plateau 15.7 Mrad/s, durée 4 µs. On ne suppose pas de correspondance exacte des positions, durées ou conditions entre les fichiers. Le dossier 4.1µm a un programme avec positions déclarées, mais pas de programme apparié à chaque résultat; aucune interprétation spatiale précise des indices n'est postulée.

Filtrage fixé avant ajustement : tous statuts valides (2590/2590), conservation uniquement des tirs où les 78 bits pré-séquence sont 1. Ainsi 1721/2590 tirs éligibles (869 incomplets, explicitement exclus), sans examiner les bits post pour l'éligibilité. Deux acquisitions de dix tirs (neuf complets chacune) restent dans l'inventaire, pas d'ajustement individuel; 9 acquisitions analysées, 1703 tirs éligibles, 1187 entraînement et 516 réserve disjointe. Un bit post=0 signifie atome non observé (compatible avec excitation Rydberg mais également pertes/erreurs de lecture); on n'infère pas l'état quantique ou l'intrication. Pas d'hypothèse de chronologie : indices stockés utilisés uniquement pour un tirage sans remplacement. Le découpage 70/30 est à l'intérieur de chaque fichier, pas une réplication matérielle indépendante, les tirs partageant la préparation.

### Autres sources essayées, non testées

- PennyLane Ising, https://pennylane.ai/datasets/ising ; Bowles & Ahmed, CC BY-SA 4.0, lien recherche https://arxiv.org/abs/2503.02934. Description primaire : configurations de modèle Ising *classique* 2D périodique, couplages aléatoires positifs [0,2], MH à température 3. Ce sont des configurations calculées, pas des tirs QPU. Le foldermap officiel accessible ne liste pas Ising. Essai de chemin HDF5 conventionnel retourne 403 et requête GraphQL officielle expire (10 s). Aucun fichier ni score de ce dataset. Ne pas interpréter ce problème d'accès comme une indisponibilité générale du dataset.
- Rydberg Zenodo 15203442 — https://doi.org/10.5281/zenodo.15203442 ; API 403 (trafic inhabituel). La description publique annonce des données expérimentales/numeriques traitées de figures et les logiques atomiques brutes seulement sur demande. Aucune demande envoyée.
- Jeu « Quantum computing dataset of maximum independent set problem on king lattice of over hundred Rydberg atoms », https://doi.org/10.1038/s41597-024-02926-9 ; tentative Figshare API 23828004, HTTP 403. Non acquis.
- RydbergGPT sur PennyLane : HDF5 officiel accessible en HEAD mais 22,133,310,591 octets (~20.6 GiB), le papier décrit des occupations simulées. Non téléchargé.

## Protocole et résultats

Gel avant ajustement SHA e3249a25320018dce0257c2bd552504b84e2cdcf0383cc8a9485185c2626ffe9. Les dix panneaux non superposés (neuf de 8 bits, dernier 6 bits) couvrent tous les 78 indices sans supposer que les sites adjacents dans le fichier sont voisins physiques. Aucun score de densité jointe des 78 bits; chaque panneau et job est appris séparément. Comparateurs : uniforme, produit de marginales (Jeffreys), maximum d'entropie exact sur les moments jusqu'à ordre 2 ou 3 avec λ L2=.01 fixé, histogramme joint lissé (masse a priori 2). Tous utilisent les mêmes observations d'entraînement. MaxEnt est un modèle classique probabiliste, pas une mesure directe des interactions de l'Hamiltonien.

Moyennes égales par panel puis par acquisition (n=9), NLL naturelle par panneau, plus bas meilleur :

| Modèle | NLL | NLL/bit | TV jointe | TV paire | TV triple |
|---|---:|---:|---:|---:|---:|
| Uniforme | 5.40655 | .69315 | .93547 | .56257 | .65547 |
| Produit | 2.31090 | .29648 | .34527 | .07969 | .12245 |
| MaxEnt ordre2 | 2.18307 | .27965 | .25150 | .06854 | .09819 |
| MaxEnt ordre3 | 2.29813 | .29410 | .24520 | .06777 | .09676 |
| Histogramme joint | 2.33002 | .29822 | .25702 | .07572 | .10658 |

Ordre2 contre produit : gain NLL moyen −.127826 mais seulement 4/9 acquisitions (deltas −.86810 à +.30220). Les trois jobs avec le plus de tirs d'apprentissage gagnent, plus un petit job presque constant; cela est descriptif et confondu avec les réglages, pas une preuve que le nombre de tirs explique causalement la performance. Ordre3 perd face à ordre2 9/9 (+.115061 en moyenne; +.00254 à +.29162); histogramme perd également 9/9 (+.146950). La TV moyenne de l'ordre3 s'améliore légèrement, illustrant la dépendance au score. Pas d'estimation d'IC universel au niveau système : neuf fichiers hétérogènes, un seul pour la plupart des réglages. Les panneaux de même tir ne sont pas des réplications indépendantes.

### Transfert réservé au niveau de fichiers

1. Deux fichiers de 10 tirs dans dossier nominal 1250 entraînent sur 18 complets; fichier de 80 tirs dans même dossier tenu entièrement à part, 47 complets. NLL panneau produit 2.45236, ordre2 3.40838, ordre3 3.99308, histogramme 3.25881 : avantage relationnel absent sur cette tâche, à faible apprentissage; dossier commun ne garantit pas pulsation commune.
2. Fichier 4.1µm sous -125000000 (64 tirs complets) entraîne, fichier 5µm sous même étiquette nominale tenu entièrement à part (662 complets) : produit14.12194, ordre2 13.69828, ordre3 12.51351, histogramme8.87706, tous pires que l'uniforme 5.40655. Transfert entre conditions non appariées, **échec**, pas une preuve concernant la seule distance physique.

Aucun nouvel état, aucune validation de TLog ou de la classe C4, aucune prétention d'intrication ou d'avantage quantique. Contribution : tester des distributions d'observations réelles et identifier les limites de modèles relationnels lorsqu'ils changent de répartition ou de budget.

## Rejeu

Depuis S8/quantique avec ../frozen.py SHA 0f7257e867c2b421f4e05561e7b8c5c36aa8352b4c706587b82db7a50acd9f21 et fichiers publics exacts sous input/ :
```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -u run.py > execution.log
python audit.py > audit.log
```
Aucun réseau ni package tiers non standard nécessaire au rejeu (NumPy/SciPy). Aucun code des auteurs exécuté. `input_manifest.json` liste hashes Git/SHA256 de chacun des 14 fichiers (11 résultats + programme + README + licence). `results.json` contient les IDs des tirs éligibles, les listes train/test, histogrammes et probabilités complètes de chaque panneau, scores et diagnostics d'optimisation; toutes les réserves sont conservées. Audit PASS, 110 panneaux recomputés bit-exacts (max prob et NLL écart0), répartition/compte exacts, mutation du hold sans influence sur fit. Source a247d7b980780b2f453e2f36a6b09f035c1a32df57a9d4239910c873377bc74b ; résultats 2ce922f72c5521f893cc2b0be0c94849839a5e87d25ef11b3f0f7c6dfcbc6070 ; audit 922ca9734ebe2e43ee586878c524152dc38e769bb576603ca6d2f2d6a2e98e37.
