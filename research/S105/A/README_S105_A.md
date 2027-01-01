# S105-A — Qualification externe physiologique CVES (avant toute mesure de performance)

**Décision : `NOT_QUALIFIED_STOP_BEFORE_WAVEFORMS`.** La base de données est intéressante, mais la preuve d'un événement passif indépendamment horodaté et d'une mesure physiquement comparable manque. L'arrêt est une application du contrat C8, non un échec prédictif de TLog. Aucune donnée individuelle de signaux n'a été téléchargée ni analysée. Aucune batterie d'estimateurs, aucun ajustement de modèle, aucun résultat de transfert; V3.4.6 reste gelée.

## Ce qui a été réellement vérifié

- Base CVES publique v1.0.0, étude annoncée de 120 participants, DOI 10.13026/C2DW96. L'étude liée est distincte de PRCP; son analyse publiée comporte 110 participants (43 AVC, 67 témoins). Ce total n'est ni l'effectif du sous-dossier head-up-tilt ni son nombre de cas exploitables.
- Index officiel `RECORDS`: 136 entrées de tilt, mais **68 enregistrements distincts**, chacun listé exactement deux fois. Il ne faut ni compter les doublons ni supposer que les 68 acquisitions sont qualifiées.
- Échantillon métadonnées de 8 chemins uniques, déterminé avant inspection par tri du SHA-256 de `S105-A-R0:` suivi du chemin relatif. 8/8 en-têtes disponibles et compatibles avec le contrat de format 16, 10 canaux, 500 Hz, gains déclarés finis positifs, unités ECG mV, ABP mmHg, Doppler bilatéral cm/s. 8/8 comportent un canal marker en NU; **0/8 n'a de canal d'angle physique identifié**. 8/8 déclarent une durée ≥ 20 min, ce qui ne suffit pas pour dater l'événement. Les données individuelles et l'index ne sont pas inclus; le script reconstruit exactement la sélection depuis la source.
- Les métadonnées et le contrat de décodage ont été évalués, pas la qualité du signal, l'exactitude physique des unités, la synchronisation inter-instruments, la précision des capteurs, la résolution indépendante ou les valeurs manquantes.

## Pourquoi le transfert s'arrête

**1. Marqueur non démontré.** Le tableur éditeur, onglet *Files and channels*, lignes 89–104 (en particulier ligne 95), nomme le canal de marqueur et les phases successives de repos, Valsalva, hyperventilation, re-respiration CO2, tilt puis repos. Il ne fournit pas la correspondance des valeurs numériques et de leurs polarités avec les événements. Le notebook de conversion, section 6, garde ce canal analogique tel quel, sans générer des annotations datées pour head-up-tilt. Dans l'onglet *Data Conversion*, lignes 17/43, la documentation décrit une visualisation Windaq et un relevé des bornes de segments; cela ne démontre pas que la transition encodée soit une mesure indépendante du mouvement de la table. Aucun code n'est donc inféré, ni depuis la réponse ABP/ECG, ni depuis un horaire nominal.

**2. Protocoles physiques non interchangeables.** Les deux documents DOCX décrivent une inclinaison de 80° pendant 10 min (le zéro supérieur est bien formaté en exposant). L'article associé indique au contraire 70°. Le tableur mentionne 5 min de repos pré-tilt, alors que le protocole complet en mentionne 10. Il peut s'agir de différentes versions/protocoles; nous ne décidons pas laquelle correspond aux acquisitions. Le protocole complet identifie un autre événement pour le test actif, le contact des pieds au sol, qui est prospectivement intéressant mais distinct du tilt passif et encore à qualifier. PRCP, utilisé dans S104-B, dispose en revanche de son propre canal d'angle et de ses annotations spécifiques.

**3. Divergence de calibration documentée.** L'onglet *Data Conversion*, cellules A12/A19, indique un facteur 41 pour convertir les vitesses BFV du LabView d'origine. La section 6 du notebook de conversion multiplie explicitement la pression artérielle et les deux gaz par leurs facteurs documentés, mais ne contient pas l'application du facteur BFV ×41 tout en attribuant aux trois canaux de vitesse l'unité cm/s. Une calibration amont reste possible; on ne peut ni certifier que les vitesses sont erronées d'un facteur 41, ni corriger ces fichiers de notre propre initiative. Le tableur mentionne également 100 Hz pour l'instrument ABP et 50 Hz pour l'instrument TCD, tandis que le fichier exporté a une grille commune à 500 Hz. Le nombre de lignes ne donne donc pas le nombre de mesures indépendantes ni un budget comparable à PRCP par simple égalisation de n. Aucun facteur ni interpolation corrective n'a été appliqué.

**4. Indépendance des exports.** L'éditeur prévient que certains fichiers se recouvrent. Le TCD séparé, les essais actifs et les autres exports n'ont pas été téléchargés ou combinés. Une cohorte externe reste une piste, sans vérification nominative d'identité; ni 120, ni 68, ni 8 n'est un dénominateur de validation clinique. L'effectif éligible reste inconnu.

## Bilan des critères préfixés

| Porte | Conclusion |
|---|---|
| Ancrage événementiel indépendant et codage lisible | Échec de qualification |
| Comparabilité physique et absence de réemploi d'acquisition | Non résolu |
| Structure déclarée des en-têtes | 8/8, uniquement métadonnées |
| ≥10 sujets réservés avec événements qualifiés | Non testé, règle d'arrêt préalable |

Ce résultat ne contredit pas les résultats S104-B (déjà limités par 4 sujets réservés), et ne constitue pas une validation médicale ni un test de la référence 4. Le modèle ne doit pas être évalué sur des étiquettes créées à partir de ses propres réponses physiologiques. C7 exige une hypothèse nulle valide; C8 exige une acquisition et une référence identifiable. La simple disponibilité d'un fichier n'établit ni l'une ni l'autre.

## Reproduction et CSV local (aucune redistribution personnelle)

`qualification.json` contient uniquement les agrégats et empreintes documentaires. L'examen des documents a été réalisé avant tout résultat de signal. Les deux exécutions de `qualify_metadata.py` produisent un JSON identique octet pour octet. Les décisions de provenance sont des conclusions de lecture conservatrices et non une preuve automatique de l'absence d'un code ailleurs.

```bash
python -m pip install numpy openpyxl
sha256sum -c GEL.sha256
python fetch_metadata.py                       # 5 fichiers documentaires + 8 .hea, pas de .dat
python qualify_metadata.py > qualification_replay.json
cmp qualification.json qualification_replay.json
python test_csv.py > csv_test_replay.json
cmp csv_test.json csv_test_replay.json
```

**Aucun CSV de mesures humaines n'a été utilisé.** Le fichier `SYNTHETIC_example.csv` est un exemple entièrement fictif issu de 48 assertions de décodage, incluant valeurs ADC manquantes, unités déclarées, contrôle des sommes WFDB, chronologie, rejet d'un mauvais format, et protection contre l'écrasement. Le code local facultatif convertit un seul fichier officiel déjà disponible chez l'utilisateur :

```bash
python convert_local_csv.py --header /chemin/local/record-head-up-tilt.hea --output acquisition_local.csv
```

La paire source .dat doit porter le même préfixe, se trouver à côté de l'en-tête et être récupérée directement auprès de PhysioNet si l'utilisateur dispose des droits nécessaires. Le CSV conserve les échantillons manquants sans compactage, l'index, temps relatif, marqueur ADC signé et NU non interprété, unités déclarées. **Les colonnes BFV cm/s relatent les unités d'en-tête, dont la calibration reste non qualifiée**, et ne produisent aucune étiquette. Aucun CSV d'événements n'est généré. Ne pas redistribuer le CSV individuel.

## Sources primaires

- Novak V. *Cerebral Vasoregulation in Elderly with Stroke*, PhysioNet v1.0.0, DOI [10.13026/C2DW96](https://doi.org/10.13026/C2DW96), [dépôt et licence ODC-BY 1.0](https://physionet.org/content/cves/1.0.0/).
- [RECORDS](https://physionet.org/content/cves/1.0.0/RECORDS), [day1-day2-protocol.docx](https://physionet.org/content/cves/1.0.0/day1-day2-protocol.docx), [full-study-protocol.docx](https://physionet.org/content/cves/1.0.0/full-study-protocol.docx), [files-and-variables.xlsx](https://physionet.org/content/cves/1.0.0/files-and-variables.xlsx), [notebook de conversion (section 6)](https://physionet.org/content/cves/1.0.0/conversion/convert-final.ipynb).
- Novak V, Hu K, Desrochers L, et al. *Cerebral flow velocities during daily activities depend on blood pressure in patients with chronic ischemic infarctions*, Stroke 41(1), 61–66, 2010. [Article et méthodes](https://pmc.ncbi.nlm.nih.gov/articles/PMC2811046/), DOI [10.1161/STROKEAHA.109.565556](https://doi.org/10.1161/STROKEAHA.109.565556).
- Heldt T, Mark R. [PRCP v1.0.0](https://physionet.org/content/prcp/1.0.0/), DOI [10.13026/C2PC7R](https://doi.org/10.13026/C2PC7R).
- [Format de signal WFDB](https://www.physionet.org/physiotools/wag/signal-5.htm).

La suite raisonnable est une source externe ayant une horloge et un ancrage événementiel indépendant documentés, ou une clarification vérifiable du codage CVES. On ne fixe pas après coup un seuil analogique pour sauver la validation de TLog.
