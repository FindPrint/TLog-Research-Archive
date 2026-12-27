# S67 — implémentation locale de la migration approuvée
Le propriétaire a autorisé l'allègement du HEAD le 27 décembre 2026. La disposition moderne est construite dans une candidate distincte; la publication, la vérification de la PR et la fusion relèvent des contrôles de dépôt. Aucun nouveau calcul scientifique ni changement du monolithe V3.2.4.

## Correspondance des originaux
| Périmètre S66 | Chemin identique + octets exacts | Déplacés et suivis, octets exacts | Référencés à l'ancien snapshot | Total |
|---|---:|---:|---:|---:|
| Racine originale |3|133|209|345|
| Sous-répertoires |3|30|6|39|
| Ensemble |6|163|215|384|

L'ajustement d'une ligne par rapport au plan initial (7/162/215) conserve l'ancien CITATION.cff à l'octet près sous provenance/S66/layout/CITATION.cff; le CITATION.cff de la racine publie la citation actuelle V3.2.4 de la consolidation S67. La carte finale [CSV](migration_map.csv) et [JSON](migration_map.json) inclut cette modification. Tous les originaux restent disponibles au commit exact, y compris le manifeste historique lui-même et les 215 ZIP. Aucun fichier historique n'est réécrit, aucun ZIP de recherche n'est republié individuellement. 169 originaux restent suivis au nouveau HEAD; les 215 pointeurs représentent des références à l'ancien layout, pas un nouvel actif GitHub Release par fichier.

[Archive historique](https://github.com/FindPrint/TLog-Research-Archive/releases/tag/archive-s66-2026-12-27) · [ZIP source exact épinglé](https://codeload.github.com/FindPrint/TLog-Research-Archive/zip/efae97b02e8db79891c33d49a8e00188cff0c6e1) · [outil léger](https://github.com/FindPrint/TLog-Research-Archive/releases/tag/v3.2.4-candidate).

## Navigation et documents S67
La consolidation documentaire pré-migration est conservée byte-exact sous provenance/S67/stage/ (36 fichiers, manifeste pré-migration inclus). Les projections modernes de navigation utilisent les chemins actuels ou les URL épinglées; les pièces sources et le protocole proposé, non exécuté, sont conservés intacts. Les tableaux CSV et JSON de synthèse qui citent des anciens noms désignent des identifiants de provenance; les résoudre via le registre de migration plutôt que supposer que les fichiers restent à la racine. Les archives d'audit S67 sont des assets de Release distincts, avec leurs SHA dans ASSETS_S67.sha256; aucun ZIP d'audit ne fait partie du monolithe ni de ce HEAD léger.

## Vérification
Le monolithe actif SHA-256 f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464 et les deux textes théoriques sont inchangés. Le workflow historique vérifie toujours le layout figé, ses manifestes exacts et son smoke S45 strict, dans un checkout du commit épinglé; le workflow moderne contrôle le manifeste et la carte de migration, puis les tests logiciels actuels. Les chemins historiques et les manifests d'origine ne sont pas adaptés artificiellement pour faire passer les contrôles. Aucun succès CI distant n'est affirmé avant son exécution effective sur la PR. Un test logiciel ne valide pas une théorie physique.

Audit indépendant de la proposition de CI : [rapport](CI_AUDIT_FR.md) et [empreintes](CI_INTEGRATION.sha256). Le contrôle local final porte sur tous les originaux et les fichiers nouveaux; les vrais checkouts Git épinglés seront contrôlés sur la PR.
