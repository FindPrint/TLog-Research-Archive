# S34-R — Hautes concentrations réelles en chambre et perturbations injectées
## Données et provenance
Source indépendante de Rouen/EPA : Burgués (2018), *Gas sensor array temperature modulation*, [UCI DOI 10.24432/C5S302](https://doi.org/10.24432/C5S302). Protocoles instrumentaux documentés par Burgués et al. [10.1016/j.aca.2018.01.062](https://doi.org/10.1016/j.aca.2018.01.062), Burgués & Marco [10.1016/j.aca.2018.03.005](https://doi.org/10.1016/j.aca.2018.03.005). Concentration générée par contrôleurs de débit, incertitude relative annoncée <5,5%; pas dosage indépendant. 14 MOX, chauffe modulée, humidité variable; R1 et R8 de deux types. Une seule plateforme, scission chronologique des 13 jours; pas de validation inter-appareils. Référence CO seule sert aux labels; ni humidité, ni chauffe, ni temps absolu, ni injection connue n’entrent dans les features. Les valeurs naturelles sont des observations réelles; la modification de huit lectures est une intervention numérique, **pas une faute instrumentale réelle**. Les classes P/I désignent concentration haute et intervention, pas C1–C4. Pas causalité générale ou découverte.
Budget fixé avant résultats : 128 points × deux canaux, soit 256 lectures. Dix périodes nominales par jour, fenêtres non chevauchantes. Pas compaction; lecture physique contiguë et pas local strictement croissant <=0,6 s. Les pas effectifs sont archivés. La fréquence nominale publiée est 3,5 Hz; aucune régularisation ni interpolation.
### Répartition exacte
| Phase | Jours | Fenêtres naturelles | Cas appariés | Hautes naturelles | Basses naturelles |
|---|---:|---:|---:|---:|---:|
|train|6|60|120|18|42|
|cal|3|30|60|9|21|
|held|4|40|80|12|28|
Fenêtres valides 130/130; 260 cas. 390 batteries uniques, 520 références de batteries, 520 axes orientés. Les deux orientations sont enregistrées, elles ne prouvent pas causalité. 12 panneaux F1/F2, B=3, exploration de compatibilité.
## Résultats confirmatoires dans les quatre jours réservés
| Modèle | Brier/4 | Logloss | Erreurs jointes | Erreurs P | Erreurs I | Hautes naturelles ratées | Acceptées confiance | Risque |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|simple_clip|0.066148|0.483956|14|8|6|0|46|0.021739|
|simple_raw|0.083064|0.621101|14|8|7|0|44|0.090909|
|simple_signlog|0.074617|0.570786|13|9|6|0|42|0.000000|
|simple_overflow|0.065423|0.481059|13|7|6|0|45|0.000000|
|full_clip|0.048786|0.387541|8|8|0|0|43|0.023256|
|full_raw|0.071966|0.824631|12|12|2|0|40|0.075000|
|full_signlog|0.051150|0.401594|9|8|1|0|36|0.000000|
|full_overflow|0.048754|0.390508|9|9|0|0|43|0.023256|
Lecture: toutes les 12 concentrations hautes naturelles sont détectées par les huit variantes principales. Le modèle complet overflow améliore descriptivement le Brier et les erreurs jointes par rapport au simple overflow, essentiellement grâce à la détection de l’injection (I : 6→0 erreurs, P : 7→9). Sa baisse Brier ~0,0167 ne franchit pas 0,02; le modèle complet clip a même une erreur jointe de moins. Jour 20161014 : le Brier complet se dégrade. La comparaison à rang égal de 40 décisions donne 0 erreur simple et 1 complète. La garde globale rejette 70/80, celle par blocs accepte 41/80 sans erreur observée; le simple overflow accepte 45/80 sans erreur, donc aucune supériorité de la garde complexe. Aucun gain sur la concentration vraie et aucune preuve d’un bon traitement d’un événement hors domaine réel. La position fixe et le facteur connu de l’injection limitent fortement la portée de ce résultat.
**Portes gelées** : {"coverage": true, "gain_vs_clip": false, "gain_vs_simple": false, "natural_high": true, "nonnegative_days": false, "risk": true}. Aucune adoption automatique, même si un contraste passe. Les ablations exploratoires ne sélectionnent pas de nouveau modèle sur la réserve.
### Abstention et extrapolation
| Modèle | OOD cas | OOD valeurs | z max | confiance accept/erreurs | globale accept/erreurs | blocs accept/erreurs |
|---|---:|---:|---:|---:|---:|---:|
|simple_clip|25|95|49.9|46/1|25/0|46/1|
|simple_raw|25|95|49.9|44/4|23/0|44/4|
|simple_signlog|25|95|49.9|42/0|23/0|42/0|
|simple_overflow|25|95|49.9|45/0|25/0|45/0|
|full_clip|66|191|55.7|43/1|10/0|41/0|
|full_raw|66|191|55.7|40/3|8/0|39/3|
|full_signlog|66|191|55.7|36/0|9/0|35/0|
|full_overflow|66|191|55.7|43/1|10/0|41/0|
Le statut hors domaine est une règle de representation, non une vérité de mesure. Les gardes doivent être évaluées à couverture égale, pas uniquement par un risque conditionnel. Les données appariées partagent leur référence et leur acquisition; les quatre jours réservés sont le vrai niveau de scission. Aucune garantie statistique de risque faible.
### Sensibilité post-score au seuil de CO
8 cas sur 80 peuvent traverser le seuil illustratif avec une variation relative ±5,5%; scénario descriptif inspiré de l’incertitude générateur, pas intervalle exact ni exclusion du critère primaire. Niveaux médian CO uniques : [np.float64(0.0), np.float64(2.22), np.float64(4.44), np.float64(8.89), np.float64(11.11), np.float64(13.33), np.float64(15.56), np.float64(17.78), np.float64(20.0)].
simple_overflow: 11/72 erreurs jointes hors bande; aucune sélection refaite.
full_overflow: 8/72 erreurs jointes hors bande; aucune sélection refaite.
### Ablations
97 modèles : comparaisons des quatre transformations (simple, complet), ajouts/retraits de cinq blocs, 29 ajouts et 29 retraits individuels, masques des quatre classes, remplacement ancre→Tlog, orientations et flux natifs. Tous prédictions, verrous et scores conservés; le retrait de features ne supprime pas les lectures. Le retrait individuel porte sur colonne brute, non recalcul end-to-end des effets de classe; LOO recalcule les ancres dans les batteries descriptives. Les scores des ablations sont exploratoires. Les résultats incluent Brier, logloss, erreurs P/I séparées, erreurs naturelles/injectées, rang à couverture 50%, et chaque journée.
## Diagnostics natifs
29 champs × 520 = 15080 places, 14810 non-None. C1–C4 disponibles : [520, 520, 520, 473]; 4 diagnostics qualifiés (pass non-null): [520, 520, 520, 520]. Contrastes d’ancres signés : 5958/6240. Contrastes conservés, inverse dédoublonné dans la représentation. Tlog à n fixe ne constitue pas nouvel observable indépendant.
F1/F2 : cas 0 flux 0 before, F1 saturation; F2 indéterminé.
F1/F2 : cas 0 flux 1 before, F1 saturation; F2 pas de plateau.
F1/F2 : cas 0 flux 0 around, F1 saturation; F2 pas de plateau.
F1/F2 : cas 0 flux 1 around, F1 saturation; F2 pas de plateau.
F1/F2 : cas 0 flux 0 after, F1 saturation; F2 pas de plateau.
F1/F2 : cas 0 flux 1 after, F1 saturation; F2 pas de plateau.
F1/F2 : cas 1 flux 0 before, F1 saturation; F2 indéterminé.
F1/F2 : cas 1 flux 1 before, F1 saturation; F2 pas de plateau.
F1/F2 : cas 1 flux 0 around, F1 saturation; F2 indéterminé (porte C4).
F1/F2 : cas 1 flux 1 around, F1 saturation; F2 pas de plateau.
F1/F2 : cas 1 flux 0 after, F1 saturation; F2 pas de plateau.
F1/F2 : cas 1 flux 1 after, F1 saturation; F2 pas de plateau.
## Reproductibilité
Haute précision numérique sur mêmes entrées/environnement uniquement. Source ZIP cb5ce4a6af1a51b933d1979952d7845f0e9baac54e15a81a1e3599e8b85905d4; script fetch_source.sh vérifie empreinte. ZIP original non inclus; toutes tranches X et références Y retenues sont incluses, avec registre des dates, support, source et hash. Le monolithe 631850f0cb1fb7dc9686b13415a3ae63ba1b11ae8d11d889e30fdf44dcb0ab67 reste inchangé. Le registre d’extrapolation n’efface pas les données brutes. Le verrou d’ajustement est gelé avant ouverture des scores réservés; les vérités de réserve sont empoisonnées dans audit, et  toutes inférences correspondent exactement.
{'axes_recomputed': 4, 'extraction_exact': ['source_manifest.json', 'rows.json', 'ledger.json', 'X.npy', 'Y_reference.npy'], 'held_reference_replaced_train_lock_unchanged': True, 'inference_without_reference': 97, 'native_recomputed': 2, 'numpy': '2.3.5', 'paired_injections': 130, 'pandas': '2.2.3', 'panels_replayed': False, 'python': '3.12.16 (main, Dec  8 2026, 22:30:23) [Clang 23.1.3 ]', 'replay': {'LOCK.json': 'fa2028fa012019da3db65dbf4929e7595881921881541e9679814091599398a1', 'predictions.json': '855d73aaa05b751bf4ee1d1e9ee6d2ba1dc45d9ef306f2f3926b8dd5eab5c7cf', 'qualification.json': 'cb7b18c27d053ea41e792c5401880e772d4a5122a28503b2e3ce7ead384532f8', 'results.json': 'af5424dd910dc9c5bb653cdbd47cdd41c1f1050e2b5bccab25d483a8354ca0ab'}, 'scipy': '1.17.0'}
Panels F1/F2 non rejoués exhaustivement. Tous échecs et avertissements préservés. Exécuter reproduce.sh nouveau_dossier depuis la branche ou audit.py pour rejeu sélectif; les délais et les versions peuvent modifier des derniers bits sans signification physique.
