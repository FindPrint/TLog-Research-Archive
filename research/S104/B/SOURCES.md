# Sources et recette locale S104-B

## Source effectivement téléchargée
- Heldt T, Mark R. *Physiologic Response to Changes in Posture*, PhysioNet, v1.0.0 (2016), DOI [10.13026/C2PC7R](https://doi.org/10.13026/C2PC7R). [Source, métadonnées et licence ODC-BY 1.0](https://physionet.org/content/prcp/1.0.0/).
- Heldt T, Oefinger MB, Hoshiyama M, Mark RG. *Circulatory response to passive and active changes in posture*. Computers in Cardiology 30:263–266 (2003), [article](http://www.cinc.org/Proceedings/2003/pdf/263.pdf).
- Goldberger AL et al. *PhysioBank, PhysioToolkit, and PhysioNet: Components of a New Research Resource for Complex Physiologic Signals*. Circulation 101:e215–e220 (2000), DOI [10.1161/01.CIR.101.23.e215](https://doi.org/10.1161/01.CIR.101.23.e215).
- Format officiel [MIT WFDB annotation](https://www.physionet.org/physiotools/wag/annot-5.htm), [WFDB signal](https://physionet.org/physiotools/wag/signal-5.htm).

Les acquisitions contiennent ABP (mmHg), ECG (mV) et angle de table (degrés). Le code ignore toutes les informations démographiques figurant dans les commentaires des en-têtes. Le DOI et les empreintes publiques permettent le téléchargement direct depuis le dépôt source. L'index SHA-256 du fournisseur a été vérifié contre les 30 fichiers utilisés, son empreinte est `4456afb1685d6e2133e6a5915b3aff6cf2645c0f46adf23c7ed1763e368be791`.

### Rejeu local
1. Télécharger V3.4.5 source officielle, [fichier .py](https://github.com/FindPrint/TLog-Research-Archive/releases/download/s103-visual-multiscale-evidence/TLog_V3_4_5_Universel_Candidate.py), SHA-256 `45a3bcef40910374855a9bab8c056e0fe4353e393354a05bf5f39878288d8880`. Placer le fichier dans `../frozen/` ou déclarer `TLOG` avec son chemin.
2. Exécuter `python download_source.py` pour télécharger localement les fichiers officiels (env. 55 MB) et vérifier les empreintes de l'éditeur. Ne pas copier les fichiers dans une archive publique.
3. Exécuter `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 WORKERS=4 python analyze.py result_replay.json`. Dépendances observées : NumPy 2.3.5, SciPy 1.17.0, scikit-learn 1.8.0; Python 3.12.16.
4. Comparer le JSON obtenu à `result.json`. `python audit.py` vérifie les contrats des agrégats et le gel.

Cette campagne ne redistribue aucune ligne individuelle, aucun signal médical brut, aucun identifiant de sujet avec résultat, ni timestamp d'événement. Les fenêtres ne sont jamais concaténées, rééchantillonnées ou inventées.

## Sources prospectives, non consommées

- [Two-Tank Water System Dataset – Zenodo 17688567](https://doi.org/10.5281/zenodo.17688567) : 25 expériences distinctes, 1 Hz et indicateur de perturbation. API et téléchargement officiel ont répondu 403 lors de cet essai : pas de données numériques analysées et statut de licence non confirmé.
- [Two-tiered response of cardiorespiratory-cerebrovascular networks to orthostatic challenge](https://doi.org/10.13026/73w7-x881) : source distincte, 9 participants exploitables déclarés, ABP/TCD/NIRS et marqueurs, mais données interpolées à 3 Hz, conditions différentes et licence PhysioNet Contributor Review Health Data License/DUA 1.5.0. Pas de consommation ni prétention de transfert.
- [Cerebral Vasoregulation in Elderly with Stroke](https://doi.org/10.13026/C2DW96), v1.0.0 ODC-BY 1.0 : étude de 120 participants déclarés, ECG/ABP/BFV pendant des épreuves posturales ; source particulièrement intéressante pour une validation indépendante. Protocoles, disponibilité réelle de marqueurs et concordance des mesures doivent être qualifiés avant tout gel. Non téléchargée et non analysée.

### CSV local facultatif (pas de redistribution)
Les données utilisées étaient les fichiers WFDB, pas des CSV inventés. La conversion préserve tous les échantillons et sépare les annotations. Après téléchargement, choisir le numéro de fichier dans `prcp/RECORDS` et exécuter :

```bash
python convert_local_csv.py --record NUMERO --waveforms acquisition_local.csv --annotations annotations_local.csv
```

Le CSV de mesures contient `sample_index,elapsed_seconds,ABP_mmHg,ECG_mV,Angle_degrees`; les valeurs ADC manquantes restent vides. Le CSV séparé des événements contient `sample_index,elapsed_seconds,annotation_code,source_note`. Une acquisition par fichier, aucune mise en commun des chronologies. Ne pas publier ces résultats locaux.
