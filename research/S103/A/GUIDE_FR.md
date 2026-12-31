# TLog V3.4.5 — figures optionnelles H8

Monolithe autonome : toutes les fonctions analytiques historiques restent inchangées. Nouvelle option `--figures-dir` sur `--h8` et son alias `--analyze`, sans installation d’un moteur graphique, sans nouvelle route et sans données de campagne intégrées.

```sh
python TLog_V3_4_5_Universel_Candidate.py --h8 --input request.json --output rapport.json --figures-dir figures_neuves
```

Le dossier et le rapport JSON ne doivent pas exister ; leurs parents doivent exister et ne pas être des liens symboliques. Le dossier ne doit pas contenir le chemin du JSON. Sans `--figures-dir`, l'interface précédente ne change pas. Sans `--output`, le JSON strict reste émis sur stdout, après le succès de l’export SVG. Ouvrir chaque fichier SVG dans un navigateur ou logiciel de dessin ; aucune connexion ni script requis. Les textes complets (titres de cellules) restent dans le SVG et dans le JSON, les libellés longs visibles marqués « … » peuvent être inspectés au survol. Les SVG sont des projections de résultats, pas une nouvelle analyse.

- `*_support.svg` : qualification conjointe ou individuelle, rôles, cutoff, n déclarés/finis/étendue réelle, support C8, C1/C4 mesures et proxies séparés, nuls nommés C7, références distinctes.
- `*_champs.svg` : les 29 valeurs de chaque rôle et représentation (brut/tendance/résidu s'ils existent), fenêtres micro/méso/macro ; valeurs exactes dans leurs unités, catégories et zéros séparés des refus. Couleur d'état, non couleur de diagnostic.
- `*_nuls.svg` : chaque famille demandée et disponible dans le rapport, p rang brut, Holm individuel/conjoint si présents, effectifs et statuts ; référence déterministe sans p explicite, pas de rang inventé.
- `*_signes.svg` et `*_paires.svg` : profils H8 **déjà exportés** par le moteur joint. Aucun signe ajouté au rapport single, aucune agrégation entre champs, aucun ordre causal. Les signes servent à explorer les désaccords.
- `*_echelles.svg` : contrat externe déclaré b, b/b0, n, durée réelle, états, segments et contributions signées, ou refus explicite. Les bornes physiques S102 ne sont pas importées. Aucune courbe de rupture n’est affichée quand le rapport H8 n’en produit pas.

Le fichier `MANIFEST.json` est écrit en dernier ; vérifier les SHA-256 et tailles de chaque SVG. `report_sha256` correspond au JSON canonique strict (UTF-8, LF, clés triées, indent=2, newline finale), pas aux octets du fichier texte Windows si la traduction LF→CRLF intervient. Pour vérifier la digest depuis un fichier, charger JSON, redumper canoniquement en UTF-8 LF ; aucun résultat numérique n'est modifié. Sur un système qui ne supporte pas la création exclusive de lien physique dans le dossier, l'export échoue au lieu d'écraser un fichier. Si une erreur d'export intervient après création demandée du fichier JSON, le JSON demeure disponible ; le dossier incomplet peut rester mais n'a pas de manifeste final. Choisir un nouveau dossier pour reprendre. Aucun remplacement automatique.

Limites : 150 pages, 32 MiB de SVG, hauteur 16 000 px par page (refus explicite et pas de troncature des champs). L'exporteur ne garantit pas une isolation contre une substitution concurrente hostile du répertoire parent par un acteur ayant déjà des permissions locales. Le PNG facultatif est une conversion de lecture humaine hors monolithe. Les couleurs et symboles sont descriptifs (hausses/baisses dans un même champ), pas un classement d'amplitudes entre unités ou une prédiction de régime. Aucune donnée privée ou image n'est publiée automatiquement.
