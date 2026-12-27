# Maintenance scientifique et publication

Chaque campagne nouvelle ajoute des preuves, et n'écrase ni les monolithes précédents ni un résultat négatif. Créer une branche de travail, mettre à jour l'index, le registre de sources et les niveaux de preuve. Ne jamais mettre les données de tiers dans le dépôt par défaut. Les nouvelles preuves synthétiques doivent être qualifiées par leur provenance et par des contrôles SHA-256, CRC et chemins; les résultats non estimables sont conservés. La [licence MIT](../LICENSE_SCOPE.md) concerne les droits originaux, pas les droits des tiers.

### Mise à jour d'une publication

1. Vérifier les modifications (liste, tailles, provenance, licences, absence de secrets et de données individuelles non approuvées). Préparer et contrôler les archives séparées; chaque archive possède son propre manifeste interne.
2. Ajouter explicitement à l'index Git les seuls fichiers publics audités. Utiliser git diff --cached --stat et git diff --cached --name-only pour revoir le périmètre. Éviter git add . lorsque l'espace contient des données téléchargées.
3. Produire un manifeste à partir des fichiers Git suivis ou déjà mis en index, jamais à partir de fichiers privés non suivis :

    python reproduce/generate_manifest.py --write
    git add MANIFEST_PUBLICATION.sha256
    python reproduce/reproduce.py verify

4. Exécuter les tests logiciels et le rejeu scientifique pertinent en espace neuf selon [le guide](../reproduce/README.md), et publier les anomalies au lieu de les supprimer. Les hashes sont des empreintes d’intégrité et ne constituent pas une signature de l’auteur ni une validation scientifique.
5. Créer une PR. Vérifier le commit et la sélection depuis un clone neuf avant fusion. Ne pas réécrire les commits publiés. Citer l'empreinte du commit et la version exacte lors d'une release. Pour les nouvelles preuves historiques, conserver les chemins/empreintes des sources d'origine.

Les fichiers générés et non suivis par Git sont ignorés par le générateur, mais un fichier sensible mis par erreur dans l'index peut être inclus : le contrôle de périmètre reste obligatoire. Aucun script de maintenance ne publie automatiquement le contenu ni ne transmet des données.

S47 : ne publier que la sélection contrôlée, conserver V3.0.0 intacte et la nouvelle V3.0.1 unique candidate active; les segmentations restent expérimentales. L'échec de CI historique après fusion S46 est documenté et le contrôle exact ne doit pas être relâché.
