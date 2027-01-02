# S124-E — V3.6.2 candidate : contrat de référentiel et de métrique

**Candidature logicielle descriptive**, monolithe unique autonome (NumPy/SciPy). Le parent V3.6.1 est conservé, les 29 estimateurs, les classes, les nuls, leurs résultats numériques et les textes théoriques ne sont pas modifiés. Le nouveau composant facultatif est placé dans la section H8 (03A), au sein du contrat d'observabilité existant, plutôt que dans une nouvelle route autonome.

Trois grandeurs différentes sont conservées sans les fusionner : dimension spatiale physique D déclarée, nombre de coordonnées et rang externe déclaré avec méthode/tolérance, et dimension ambiante m du plongement de Takens déjà construit par le moteur, extraite du diagnostic C8 des deux estimateurs de voisinage. Le contrat ne calcule ni D ni le rang externe. Le nombre m est une borne ambiante de la représentation, non une mesure de dimension physique. L'incertitude des estimations et celle du repère restent distinctes.

## Utilisation

```sh
python TLog_V3_6_2_Universel_Candidate.py --verify
python TLog_V3_6_2_Universel_Candidate.py --selftest-unified
python TLog_V3_6_2_Universel_Candidate.py --h8 --input example_reference_frame.json
python TLog_V3_6_2_Universel_Candidate.py --h8 --input example_reference_frame.json --figures-dir nouveau_dossier
```

L'exemple est entièrement synthétique, ses déclarations ne prétendent pas refléter un dispositif physique. Pour un H8 multiflux, utiliser le **nom exact du rôle** déclaré dans `roles` (axis, target, contrôle ou flux) pour chacun des un à huit référentiels ; pour H8 monoflux, utiliser exclusivement `signal`. Les déclarations sont liées aux unités, à la source et au support d'axe du rapport existant. En multiflux, l'identifiant déclaré d'acquisition est comparé au membre correspondant. Une égalité textuelle n'est pas une vérification indépendante ; des identifiants distincts ne prouvent pas l'absence de bruit partagé. Pour monoflux, l'identifiant d'acquisition est externe au rapport historique et reste non vérifié.

Le composant `observability.reference_frame` demande le schéma `tlog-h8-reference-frame-v1`, un instant de disponibilité exclusif (`available_at_exclusive`) et une liste `frames`. La disponibilité est exprimée sur l'horloge de slots source déclarée, **pas une horloge physique vérifiée**. Si l'information n'est pas disponible au cutoff, elle n'est pas décodée. Les fenêtres, préfixes et estimateurs historiques restent inchangés. La coupe du préfixe ne révèle jamais le suffixe.

### Signification des déclarations

| Champ | Signification |
|---|---|
| `role`, `frame_id`, `source`, `acquisition_id` | Identifiants textuels du flux, du repère, de la source et de l'acquisition. ID acquisition nullable. |
| `value_unit`, `axis_kind`, `axis_unit`, `axis_provenance` | Unités, ordre/axe déclaré et provenance. Aucune conversion ni resynchronisation. Provenance nullable. |
| `orientation`, `orientation_provenance` | oriented/unoriented/unknown ; orientation de l'espace déclarée, jamais inférée du signe. |
| `physical_dimension` | D entier spatial (1–128) et provenance, ou null : lecture externe déclarée. |
| `observed_geometry` | Nombre de coordonnées (1–128), rang (0..coordonnées), tolérance non négative, base de rang et provenance, ou null. |
| `coordinate_metric` | Métrique de l'espace externe déclarée : raw_euclidean, column_standardized_euclidean, other, unknown. |
| `expected_neighbor_metric` | Chemin de calcul de voisinage attendu du moteur : raw_euclidean, column_standardized_euclidean, unknown. |
| `measurement_bound` | Borne absolue non négative déclarée, unité et provenance, ou null. Ce n'est pas un IC calibré. |
| `marker` (optionnel) | Déclaration de repère externe, acquisition/source, repère, axes, unités, orientation, borne et booléen explicite independence_declared. Aucun vecteur de valeurs du marqueur ingéré. |

Le backend natif normalise globalement la série puis utilise des distances euclidiennes dans le plongement : il ne standardise pas les colonnes séparément. Les distances F3 TwoNN/LevinaBickel utilisent la standardisation par colonne après sous-échantillonnage, avec exclusion possible des colonnes standardisées non finies. Le contrat compare le **chemin logiciel**, non les distances réalisées ni l'équivalence métrique avec la géométrie physique externe. Un champ refusé conserve son statut et son diagnostic ; aucun calcul supplémentaire de voisinage. Aucune distance physique brute ne peut être déduite de la seule étiquette `raw_euclidean`.

Le marqueur de même source ou acquisition déclarée entraîne un conflit de qualification. Un marqueur de source/acquisition distinctes et déclarations cohérentes reste un témoin **conditionnel**, sans preuve d'indépendance, simultanéité, covariances d'erreur ou l'identifiabilité du déplacement intrinsèque. En cas de métadonnée manquante ou incohérente, la raison est explicitement conservée. Aucune soustraction de repère, recalibration, sélection automatique, détrendage, changement de métrique, causalité, verdict de régime, ni substitution de la référence 4. C9 (métrologie) et C10 (acquisition) restent des rôles candidats, pas des classes physiques validées.

Les diagnostics JSON sont disponibles dans `observability.reference_frame`; la page SVG facultative est purement descriptive. Elle n'ajoute aucun calcul ni information prédictive.

## Contre-tests
`audit.py` compare V3.6.1 et V3.6.2 (seule la version est ignorée), vérifie les chemins natif/F3 sur les axes temps/index/non ordonné, les refus de schéma, les cas marqueur indépendant déclaré/de même source, les refus de support joint, les 29 estimateurs et les deux textes, la CLI réelle et les SVG.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python audit.py --parent /chemin/TLog_V3_6_1_Universel_Candidate.py
```

Cette extension est un contrat déclaratif mesurable par des tests logiciels. Elle ne confirme pas une théorie universelle ni une relation empirique de causalité.

## Empreintes et contrôles

- Parent V3.6.1 : `b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732`.
- Candidat V3.6.2 : `c30565f7d5cb82f1a817515dc27622dd445f26491299b9ece0d95ccf084ac259`, 27 264 lignes.
- 25 sections scellées, 20 inchangées ; les cinq sections touchées correspondent à la version/lignée, au composant H8, au manifeste, aux capacités et à la table d'autotests. Registre et textes originaux vérifiés.
- 299/299 contrôles unifiés (24 natifs rapides, 9 F3, 266 extensions) et 139/139 assertions externes. Rejeu unifié et manifeste exacts, exemple JSON exact avec et sans export SVG.
- Suite complète **348/348** (49 natifs complets + 299 de la suite unifiée), exécutée avec le candidat final exact. Le manifeste est également reproduit à l'identique dans un dossier ne contenant que le monolithe. La suite unifiée et les 139 assertions externes ont chacun un rejeu JSON exact. La suite complète est une validation logicielle, pas une réplication scientifique ; les durées éventuelles des anciens contrôles natifs dépendent de l'exécution.
