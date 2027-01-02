# S134-E — V3.6.7 candidate : alignement métrologique explicite

## Résultat et portée

Une seule source Python autonome, avec les 29 sorties historiques inchangées. C8 expose les conditions numériques réellement connues, C9/C10 restent des rôles candidats. Le contrat supplémentaire est facultatif. Il n'existe pas de conversion automatique entre dimension spatiale D, dimension de plongement m, rang, nombre de composantes PCA et estimateur local. Ni causalité, ni calibration probabiliste, ni universalité de R=4, ni prédiction physique ne sont certifiées.

Parent gelé V3.6.6, SHA-256 `6f022d1f9b4152a7476b99f6595702e4814e49656b646dfe536c37bd0e2827ca`. V3.6.7 R4 `37e1e3f994c8669755e35a45e5e4403d613b62eff2f39d0cc3f791f1be388e75`. Théorie et registre exacts ; 19/25 sections identiques, 6 modifiées pour intégration optionnelle, métadonnées, tests/CLI et sceau.

## Pourquoi les mesures natives et F3 divergent

| Champ | Natif | F3 |
|---|---|---|
| CorrelationD2 | Courbe m=2…10, plateau entre dimensions, A2 ou D | Pente unique d'une plage finie, distances sur coordonnées standardisées, m≤6 |
| InformationD1 | Entropie des cellules d'une grille, cible m=4 | Log-masse locale, m≤6 ; écrêtage [.1, 1.5m+2] ; application éventuelle inconnue (pente brute non exportée) |
| TwoNN | Distances euclidiennes après z-score global, pas d'exclusion temporelle | Standardisation de colonnes, décimation et fenêtre de Theiler ; m≤6 |
| LevinaBickel | Médiane d'inverses locaux, distances euclidiennes, pas de Theiler, cible m=8 | Inverse de moyenne des sommes logarithmiques, colonnes standardisées, Theiler ; m≤8 |
| PCAIntrinsic95 | Nombre entier de composantes nécessaires à 95 %, covariance centrée, cible m=8 | Fraction interpolée des composantes, colonnes standardisées ; m≤8 |
| SpectralBeta | Périodogramme Hann, détrendage linéaire, bande basse et éventuelle sélection active | FFT Hann après retrait de la moyenne, bande centrale des fréquences retenues |

Même m/tau/Theiler et mêmes points ne suffisent donc pas à établir l'équivalence de deux estimateurs. L'ancien rapport S57 de F3 mettait le même argument Theiler sur GraphDimension et MFA_Dim, bien que ces primitives ne l'utilisent pas ; le nouveau profil ne le présente pas comme effectivement appliqué. Il ne corrige pas rétroactivement les sorties historiques. Le support F3-D2 n'exportait pas son m/tau ; la nouvelle projection les relie à TwoNN qui partage exactement le même nuage c2. Natif D2 conserve les neuf supports et leurs valeurs distinctes au lieu d'inventer un m unique.

F3 limite historiquement m à 6 ou 8 suivant le champ, réduit d'abord tau puis m lorsque le support n'a pas assez de vecteurs, et limite la fenêtre de Theiler à 1..6 slots selon tau pour les primitives qui l'emploient. L'exclusion est en **slots de départ**, pas une horloge physique vérifiée. La décimation historique F3 est par pas ceil(N/cap), et le nombre de lignes retenues peut donc être inférieur au cap ; D2 cap220, LB/TwoNN/D1 cap420, GraphDimension cap140 (sans Theiler). Natif D2 cap400 et GraphDimension cap180 emploient un sous-échantillonnage linspace dans l'ordre ancien. Les nombres planifiés ne sont ni un nombre de voisins valides, ni un n indépendant. Les colonnes inutilisables peuvent être exclues implicitement par certaines primitives historiques ; le m construit n'est pas un rang effectif. Les dépassements S116 restent signalés, jamais écrêtés par ce contrat.

## Utilisation

Installer les dépendances habituelles NumPy et SciPy (le dépôt conserve son verrou de reproductibilité). Le .py est autonome ; aucun fichier de campagne nécessaire.

```bash
python TLog_V3_6_7_Universel_Candidate.py --verify
python TLog_V3_6_7_Universel_Candidate.py --selftest-unified
python TLog_V3_6_7_Universel_Candidate.py --qualified-battery --input signal.csv --column signal --backend f3 --m-embed 8 --tau-override 2 --metrology-alignment
python TLog_V3_6_7_Universel_Candidate.py --h8 --input examples/mono_request.json
python TLog_V3_6_7_Universel_Candidate.py --h8 --input examples/joint_request.json
```

Le CSV ci-dessus est un fichier à fournir avec la colonne `signal`. Pour H8, conserver le contrat d'observation habituel et ajouter un composant à `observability` :

```json
{
  "schema": "tlog-h8-observability-v1",
  "metrology_alignment": {
    "schema": "tlog-h8-metrology-alignment-v1",
    "available_at_exclusive": 128,
    "expected": {"m": 8, "tau": 2, "theiler": 2},
    "f3_probe": {"role":"signal", "m_embed":8, "tau_override":2},
    "reference_grid":true
  }
}
```

- Le cutoff doit être explicite. La disponibilité future du paquet est refusée sans décoder sa charge. Les métadonnées de disponibilité sont déclaratives, pas des preuves de simultanéité.
- `expected` : trois attentes séparées, chacun des nombres potentiellement `null`. Comparaison **seulement** et non une commande de réajustement. Les divergences sont conservées ; une égalité numérique ne certifie pas un estimand équivalent.
- `f3_probe` facultatif : un seul rôle (signal en mono, un nom déclaré en multiflux), au maximum trois fenêtres H8 de 4096 slots. Recalcul auxiliaire des 29 champs F3 sur le **brut** du préfixe déclaré, m=2..8, tau_override entier 1..4096 ou null, refus par fenêtre si tau au-delà de celle-ci. La sonde n'est pas incorporée aux nuls historiques ni au verdict. Les sorties H8 ordinaires restent m=6 et tau adaptatif en F3.
- `reference_grid:true` : R=1..10 pour TwoNN et LevinaBickel **uniquement**, et seulement offsets numériques d−R si valeur disponible, d>0, m connu, d≤m et R≤m, ordre non explicitement non qualifié. L'absence de dépassement ne qualifie pas physiquement le modèle local ; une référence R=m ne permet pas un vrai franchissement intérieur. Pas de TLog calculé via n, pas de significativité, pas de meilleur R, pas de référence universelle. Le rapport `reference_4_unchanged` est explicite.
- Le mode CLI `--metrology-alignment` de `--qualified-battery` expose la même projection avec les paramètres effectivement demandés par l'appel, sans autre calcul des 29 valeurs.

## Vrai nuage conjoint

Sur `tlog-h8-multiflux-v1`, ajouter au même `metrology_alignment` par exemple :

```json
"joint_cloud": {
  "roles":["y","c","z"],
  "representation":"unordered_simultaneous_raw_rows",
  "metric":"column_standardized_euclidean",
  "max_points":72,
  "seed":134,
  "k":10
}
```

Les coordonnées sont des rôles déclarés et distincts, explicitement choisis. Ne pas inclure automatiquement la coordonnée axe. Unité textuelle égale obligatoire ; ceci ne prouve ni unités physiques identiques, ni indépendance. Aucun tri de l'axe ou interpolation des valeurs ; préfixe conjoint exact, disponibilité déclarée et résolution de chaque colonne doivent passer. Une colonne constante est explicitement conservée comme constante puis exclue du calcul actif. Une variation non constante au-dessous de la résolution numérique/instrumentale est refusée avant standardisation, et les trous ne sont pas compactés.

La méthode réemploie **S80** (TwoNN et LevinaBickel F3 de nuages non ordonnés), sélection canonique lexicographique du multiensemble, PCG64 sans remise, doublons préservés, cap choisi de 6..420, k=3..cap−1, seed fixé. Theiler=0 ici car les lignes représentent un nuage instantané non ordonné : l'analyse ne fait **aucune** lecture dynamique. La permutation conjointe des lignes conserve la géométrie déclarée, mais permuter chaque colonne séparément modifie les points et donc l'objet. Les coordonnées sont standardisées ; une rotation ou un changement de métrique externe ne garantit pas le même résultat. Le nombre de coordonnées ne constitue pas D. La carte H8 multiflux historique n'était que des batteries marginales appariées : le nuage conjoint est une mesure supplémentaire, pas leur remplacement. Aucune moyenne inter-ancres, aucun label de régime, aucun nouvel estimand des 29.

## Vérification et reproductibilité

`audit.py` utilise le parent gelé et le candidat. Les scénarios sont synthétiques : m8 demandé/cap6, adaptation tau, m2/m8, n=48..520, différences de fonctionnelles, exactitude des 29 valeurs, test H8 et CLI strict JSON, refus des champs inconnus, préfixe futur, incompatibilité d'unités, résolution, multiensemble et constante.

```bash
python audit.py --parent TLog_V3_6_6_Universel_Candidate.py --candidate TLog_V3_6_7_Universel_Candidate.py --out audit_replay.json --examples replay_examples
```

Les exemples et résultats sont entièrement synthétiques ; des tuples Python internes sont comparés après sérialisation JSON sans NaN/Infinity. Le dossier d'essai n'inclut aucun secret, donnée individuelle ou données tierces. Les versions intermédiaires R0–R3 sont maintenues en sauvegarde privée comme étapes d'ingénierie (pas des campagnes scientifiques). R4 ne change aucune primitive numérique. Le succès de ces contrôles logiciels ne démontre pas les résultats physiques de S134-A/B/C/D/F.

### Bilan de R4

- 352/352 contrôles unifiés ; 401/401 suite complète.
- 264 assertions ciblées (audit.py), dont les cinq configurations F3 indépendamment reconstruites : pour n=48, m demandé 8 et tau demandé 47, tau devient 2, m effectifs 6 et 8. Rien ne permet de lire ces résultats comme une dimension physique mesurée.
- 3 678 assertions S130 (360 configurations spectrales rationnelles, protocole d'ancienne régression inchangé sauf liste des sections intentionnellement modifiées).
- 6 057 assertions de contre-régression S132 (l'ancien script S132 rejoué à l'identique contre le parent V3.6.5 ; contrats C9/MC/C10 et résultats historiques inchangés).
- Runner CI standalone local avec le verrou de dépendances publié : 352/352. Les jobs GitHub sont intégrés séparément par le responsable de publication ; aucun contrôle GitHub n'est affirmé ici.
- Contre-audit indépendant de l'intégrateur : 478 assertions supplémentaires sur API/CLI et les refus. Ces contrôles ne constituent pas une réplication physique.

Rejouer les régressions historiques avec les sources du dépôt :
```bash
python regression_S130.py --parent TLog_V3_6_6_Universel_Candidate.py --candidate TLog_V3_6_7_Universel_Candidate.py --output regression_S130_replay.json
python research/S132/E/audit.py --parent research/S130/E/TLog_V3_6_5_Universel_Candidate.py --candidate research/S134/E/TLog_V3_6_7_Universel_Candidate.py --s131-run research/S131/E/run.py --out regression_S132_replay.json --examples regression_S132_examples
```

Les chemins peuvent être adaptés à la disposition de l'archive (le test S132 et les témoins S131 proviennent de leurs propres livraisons scellées).
