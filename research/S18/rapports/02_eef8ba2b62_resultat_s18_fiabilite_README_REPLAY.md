# S18 — archive autonome des checkpoints et rejeu
Cette annexe contient 1 792 checkpoints natifs/cache dans **checkpoints.zip** ; ne pas livrer un second répertoire checkpoint. L'archive ZIP fixe les timestamps au 1-1-1980, trie les entrées et utilise un format déterministe. Chaque CRC et SHA-256 a été contrôlé à l'ouverture, et une seconde fabrication a produit le même SHA-256 de l'archive.

Dans ce dossier :
1. `python checkpoint_archive.py verify` : vérifie CRC, chemin autorisé et SHA-256 de chaque entrée contre les empreintes de results.json et le manifeste d'archive.
2. `python checkpoint_archive.py restore` : restaure uniquement les fichiers relatifs whitelistés dans checkpoint/ (aucun extractall, aucun chemin absolu ou symlink). Les fichiers existants sont comparés et jamais remplacés s'ils diffèrent.
3. `python replay.py` : régénère les signaux, masques, tables conditionnelles et IPF, recalcule les fits, seuils, métriques et scores depuis le cache natif ; aucun recalcul de batterie native. Compare aux résultats scellés.
4. `sha256sum -c MANIFEST_FINAL.sha256` : vérification des fichiers livrés. Le manifeste exclut le dossier restauré, lui-même couvert par checkpoint_archive_manifest.json.

Pour une nouvelle exécution native exacte, placer le monolithe gelé parent sous ../frozen.py (SHA-256 dans protocol.json), utiliser runner.py et seed.json. Ne pas écraser l'archive historique.
