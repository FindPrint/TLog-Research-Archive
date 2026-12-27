# Décision proposée au propriétaire — ne rien retirer avant accord
L'archive historique est déjà figée au commit efae97b02e8db79891c33d49a8e00188cff0c6e1 et tag archive-s66-2026-12-27 (vérification du coordinateur). Rien ne requiert 215 nouvelles publications de ZIP. Le but est de rendre le HEAD courant lisible et léger, avec toutes preuves accessibles par leur ancien chemin au commit exact.

| Portée | Même chemin + mêmes octets | Déplacés à l'intérieur du nouveau HEAD | Référencés au snapshot historique, retirés UNIQUEMENT du HEAD courant après accord | Total ancien |
|---|---:|---:|---:|---:|
| Racine originale |4|132|209|345|
| Sous-dossiers originaux |3|30|6|39|
| Ensemble |7|162|215|384|

Les 4 pièces racine intactes sont le monolithe actif, LICENSE, LICENSE_SCOPE.md, CITATION.cff. Les 3 pièces sous dossiers sont data/SOURCES.csv/json et data/fetch_source.py. Les 162 déplacées restent présentes à l'octet près, dont 18 monolithes historiques et les anciens documents/manifestes. 169 originaux restent suivis dans le nouveau HEAD (125 729 511 octets avant nouveaux fichiers), dont 7 sans déplacement.

## Aperçu racine proposée
- TLog_V3_2_4_Universel_Candidate.py (unique outil actif)
- README.md, README.en.md (nouvelle navigation)
- LICENSE, LICENSE_SCOPE.md, CITATION.cff (intacts)
- ATTRIBUTIONS.md, DATA_AVAILABILITY.md, CHANGELOG.md (projections liens historiques seulement, originaux conservés)
- MANIFEST_PUBLICATION.sha256 (nouveau manifeste strict; ancien archivé)
- theory/ ; docs/current/ ; archive/monoliths/ ; research/Sxx/ ; data/ ; provenance/S66/ ; reproduce/ et tests/ ; .github/workflows/ (à contrôler sur PR)
La racine n'a plus 209 ZIP. Le preview ne contient que 48 documents de navigation, il ne constitue pas encore un checkout complet.

**Accord requis avant toute action de déplacement/retrait dans le dépôt courant.** Si approuvé: PR séparée, contrôle de la carte de 384 fichiers et disponibilité historique, contrôle du manifeste courant, exécution exacte des tests/rejeu S45 sur checkout épinglé et tests actuels, vérification de clone indépendant; fusion seulement après résultats confirmés et accord/cadre convenu. Aucune réécriture Git, aucune perte ni effacement historique. En cas de blocage, abandon/revert de PR, snapshot toujours accessible.
