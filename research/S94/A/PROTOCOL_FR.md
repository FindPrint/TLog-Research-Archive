# S94-A — Candidature technique V3.4.1, contrat W explicite

**Périmètre : logiciel uniquement.** Aucune redéfinition de la loi physique de TLog, aucune modification des 29 estimateurs et de leurs unités, statuts, nuls ou ancrages, aucune fusion de C1–C8. La V3.4.0 reste gelée; SHA-256 parent `e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e`.

## 1. Spécification

L'interface existante `--h8 --input fichier.json` (ou `--analyze`) accepte désormais une option JSON `scale_contract`, uniquement si le cutoff exclusif est explicitement déclaré. Le schéma global reste `tlog-h8-v1`. L'option possède son propre schéma `tlog-h8-scale-v1` :

- `scale_definition`, `scale_unit`, `scale_relation` : définition, unité, et lien explicite de l'échelle externe b à l'axe déclaré. `independent_declared` n'assimile jamais automatiquement b au span de l'axe, même si les unités coïncident. `observed_axis_span` exige l'égalité numérique b = dernier − premier et l'identité des unités déclarées, jamais b = n×cadence.
- `quantity`, `quantity_unit`, `reference_unit`, `provenance`, `reference_provenance` : Q et sa référence R de même unité déclarée. Q et R sont des observables positives fournies explicitement par l'appelant, distinctes des 29 champs, pas des ancres d ni d'informations automatiquement estimées par H8. La concordance des chaînes d'unités est sensible à la casse, sans conversion ni validation indépendante.
- `points` : 2 à 3 points, chacun contient `window`, `b`, `observed` (= Q), `reference` (= R) et `available_at_exclusive`. La liste nomme toutes les fenêtres H8 exactement une fois. L'ordre est déclaré, jamais trié ou reconstruit. Les fenêtres doivent être strictement imbriquées avec fin commune. Les valeurs externes doivent être déclarées disponibles après le support de la fenêtre et au plus tard au cutoff. Cette disponibilité est déclarée, non vérifiée indépendamment.

Chaque rapport conserve les n_slots, n_finite, n_used_external, le support de l'axe déclaré (w_obs = dernier−premier), l'unité, la cadence, la taille de la fenêtre source, la régularité et le b indépendant. Le contrat requiert un axe temps/échelle ordonné, cadence déclarée compatible, données brutes continues et non rognées, et disponibilité du diagnostic brut existant (pas de seuil rajouté). Ce choix est volontairement conservateur : une Q externe pourrait rester mesurable avec un signal H8 trop court ou constant, mais ce contrat conjoint s'abstient alors. Les fenêtres non imbriquées, les acquisitions indépendantes à cadence différente, les combinaisons multi-flux ou les axes non ordonnés ne sont pas assimilés à ce chemin.

Les valeurs et références externes ne sont pas converties ni lues numériquement si leurs fenêtres d'observation ou la déclaration d'accessibilité sont refusées. Le contrat n'inspecte pas les valeurs après le cutoff. Il ne certifie pas l'origine de Q, l'horloge, ni la chronologie physique.

## 2. Calcul et unités

Soient b_i > 0 croissants et Q_i,R_i > 0. Utiliser le `scale_tension` historique sur ces valeurs déclarées sans changer son comportement pour les anciennes routes. Pour chaque intervalle :

- largeur Δln b_i = ln(b_{i+1}) − ln(b_i) > 0 ;
- différence signée δ_i = ln(Q_{i+1}/R_{i+1}) − ln(Q_i/R_i) ;
- pente logarithmique locale δ_i / Δln b_i ;
- conserver δ_i et son signe dans l'ordre, ainsi que la tension nette (différence des extrémités), la masse positive somme max(δ_i,0), la masse négative signée somme min(δ_i,0), et leur variation absolue.

Sur les rapports rationnels exactement égaux **des valeurs binary64 décodées**, l'égalité est préservée : la première valeur logarithmique du même rapport exact est réutilisée pour éliminer les signes artificiels causés par l'arrondi de log(Q)−log(R). En cas de contraste exact de signe détruit par la représentation logarithmique, de ratios b/b0 non représentables ou d'écrasement de Δln b, refus explicite. Aucune tolérance scientifique nouvelle. La précision physique d'entrée n'est pas vérifiée.

La masse signée n'est ni une moyenne de classes, ni un estimateur de D, ni la formule T_log(d,n) calculée avec une nouvelle référence. Aucun poids automatique par géométrie, rang, support ou incertitude. Les références physiques et statistiques historiques restent intactes. Le C7 des 29 champs concerne ses propres hypothèses nulles, **pas** les valeurs Q/R externes ; aucune p-value de la trajectoire. C8 désigne une qualification numérique déclarative, sans certification de validité physique, causalité, indépendance ou prédictivité.

## 3. Validation prévue

- Source intégrale et 25 sections scellées; parent, théorie et mapping H8 29 exacts. Rebuild déterministe dans un dossier temporaire.
- Commandes `--verify`, `--selftest-unified` et `--selftest-all`, chacune en JSON strict.
- Rejouer le contrat H8 original via CLI, garder les anciennes sorties identiques modulo seule version de la version H8. CLI publics 27 routes d'aide, tests valides de qualification/batterie/croissance, deux textes exacts. Le nouvel affichage d'aide H8 et les métadonnées de manifeste/inventaire sont intentionnellement enrichis.
- Préfixe, horodatages entiers > 2^53 et chaînes décimales relatives, trous, cadence, unités sensibles à la casse, fenêtres non imbriquées, disponibilité après cutoff, refus d'accessibilité ambiguë et chemins b non positifs/repliés.
- Polarités et annulation; subdivision logarithmique, changement d'unité, limite de précision; comparaison à `scale_tension` du parent sur 300 cas déterministes. Vérifier C7 externe et C8 sans fausse certification. JSON non standard/clé dupliquée et sortie sans écrasement.
- Les tests sont des témoins logiciels et algébriques, pas une réplication scientifique ni une preuve de la loi originale. Aucun échantillon réel réservé utilisé pour qualifier ce candidat.

Les fichiers texte `scale_impl.txt`, `scale_selftest.txt` et `build_candidate.py` documentent uniquement la dérivation reproductible dans ce dossier de campagne. Le fichier .py livré est autonome ; ils ne sont pas des dépendances d'exécution.
