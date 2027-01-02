# Rejouer S121

Le monolithe gelé est V3.6.1 candidate de S120 (SHA-256 b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732). Les expériences restent externes ; aucun remplacement de V3.6.1 et aucun nouveau registre introduit.

Le ZIP public contient les rapports, scripts, protocoles gelés, données synthétiques et résultats agrégés. Les dossiers nommés private dans les chemins d'origine des simulations désignent leurs zones de calcul ; ils sont exclusivement synthétiques. Les sources réelles D ne sont pas recopiées, même dans ce ZIP : le rapport D donne les liens directs, licences d'usage, SHA des fichiers, splits, recettes de qualification et calculs. Reconstituer ces entrées seulement selon les conditions des auteurs. Paderborn n'a pas été consommé. Les seuils, refus et erreurs de calibration restent visibles.

Contrôles exacts de la racine :
```sh
python markov_return_identity.py markov_results_replayed.json
cmp markov_results.json markov_results_replayed.json
python orientation_alias.py orientation_results_replayed.json
cmp orientation_results.json orientation_results_replayed.json
```

Les rapports A/B/C/D donnent les commandes de chaque banc. Le contre-audit dans review/check.py part de l'arborescence d'origine (s121/root, s121/{A,B,C,D}, version gelée dans s120/A) ; les scripts de production ne sont pas importés pour les identités exactes. L'audit de publication independent_review.py recompte les prédictions du rapport D depuis ses agrégats publics, sans importer de donnée de trajectoire réelle. Les replays privés du développeur ne sont pas une nouvelle expérience indépendante. Le graphique de synthèse utilise les résultats archivés, sans ajustement.

Les contrôles GitHub historiques, incluant S45 et V3.6.1, restent inchangés.
