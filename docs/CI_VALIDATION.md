# Chaîne de validation publique après S96

**Objet exclusivement logiciel :** réduction des transferts historiques redondants, validation directe du fichier candidat publié, maintien du contrôle complet de l'archive. Aucune modification de la théorie, des 29 estimateurs, de V3.4.2 ni de la référence historique active V3.2.5. Aucun remplacement de test historique par un résultat mémorisé.

## Diagnostic mesuré
Le lancement S95 #52840204782 a attendu 8 379 secondes avant attribution des exécuteurs (incident général GitHub Actions), puis ses deux jobs ont duré 174 et 222 secondes. Les jobs suivants se sont lancés en 2–3 secondes. Sur S95 et S96, le checkout immuable S66 prend de 10 à 107 secondes par job, le rejeu exact S45 de 55 à 72 secondes. Une modification de notre dépôt ne peut pas supprimer la file d'attente d'un incident de plateforme.

## Modifications
- Conserver les noms des deux jobs `verify` et `verify-current-monolith`.
- `verify` exécute **toutes les 29 définitions de pas historiques distinctes**, dont les deux profils S45, les checks de provenance, dépendances, manifests, CRC, auto-tests de V3.0 à V3.2.5 et l'enregistrement des sorties. Les 8 pas identiques des deux anciens jobs ne sont exécutés qu'une seule fois. Les tests restent obligatoires sur la PR, main et tags. Un défaut ne peut pas être présenté comme un contrôle réussi. En cas d'échec d'un pas, les pas suivants peuvent ne pas s'exécuter, conformément au comportement standard de GitHub Actions ; le résultat reste en échec. Les artefacts historiques restent conservés.
- `verify-current-monolith` s'exécute en parallèle avec le verrou de dépendances SHA-256 inchangé, sans checkout S66/S67. Il télécharge la candidate publiée indiquée dans `reproduce/candidate_ci.json` depuis la release officielle, sans jeton privé. Il refuse les octets ou le nombre de tests inattendus, valide le manifeste et les 225 tests unifiés dans un dossier autonome externe au checkout sur PR et main. Sur les tags et les rejeux manuels, les 274 tests complets sont également obligatoires (225 est un sous-ensemble, pas 499 tests indépendants). Le natif complet V3.4.2 prend environ 252 secondes sur le cloud Dot ; le réserver au tag et à l’exécution manuelle évite de rallonger chaque PR sans abandonner de contrôle historique. Les logs JSON/stderr sont conservés comme preuve, pas comme certificat physique. Douze tests adversariaux contrôlent la porte sous Python -O.
- Les événements push sont limités à main et aux tags ; les PR conservent les contrôles complets et workflow_dispatch permet un rejeu volontaire. Ainsi un push vers une branche de travail ne déclenche pas inutilement un deuxième workflow en plus de sa PR. Pas de cache de preuves de réussite, pas de suspension ou suppression de S45.
- La définition exacte du workflow antérieur S96 est conservée dans `provenance/S96-published/layout/.github/workflows/reproduce.yml` et au commit S96. Toutes les versions, données et preuves scientifiques restent inchangées.

## Usage et limites
La candidate publiée est un objet distinct de l'outil historique actif. Lorsqu'une nouvelle candidate a été publiée et ses octets revérifiés, mettre à jour explicitement le fichier de pin (tag, nom, SHA, taille, version et nombre de tests). Ce nouveau workflow valide la candidate **publiée épinglée**, pas des octets non encore publiés. Avant publication d'une future candidate, ses essais locaux/indépendants restent requis. Les deux chemins de validation ne constituent pas une validation scientifique. Des temps d'exécution variables et un premier incident externe restent possibles. Un run plus rapide n'est pas nécessairement plus exhaustif ; comparer à périmètre et runner explicitement déclarés. L'ancien historique et sa dépendance verrouillée sont vérifiés intégralement, et aucune preuve ancienne ne peut être remplacée par un cache non qualifié.

Rejeu local (Python compatible avec le lock) : `python -O tests/test_published_candidate_ci.py`, puis `python -O reproduce/verify_published_candidate.py --full --out /tmp/tlog-candidate-proof-new`. Le paramètre `--local-source` permet un audit hors réseau à empreinte identique ; la CI utilise la release.

## S101 — conservation du candidat S95 et contrôle logiciel de V3.4.3
La vérification distante de V3.4.2 publiée reste strictement inchangée, ainsi que les 29 étapes historiques, le rejeu S45 et le lock. La correction V3.4.3 est testée séparément, avant toute fusion, depuis la seule copie source de la branche S101, avec une empreinte et un contrat de compte distincts (`reproduce/candidate_ci_s101.json`). Le même vérificateur strict sert de bibliothèque, et le programme est copié dans un dossier isolé. Sur tags et rejeux manuels, les suites unifiées et natives complètes sont obligatoires pour les deux candidats. Aucun changement du registre ou du modèle scientifique. La release de S101 est ensuite comparée à la copie Git octet par octet.

## S102 — candidat V3.4.4

Ajout d’un troisième job indépendant, pour éviter d’empiler une troisième suite complète dans le délai du job historique existant. Le contrôle S102 lit le fichier versionné exact depuis le checkout, le copie dans un dossier isolé et conserve les mêmes vérifications de sceau et de JSON strict. PR et main : 229 tests unifiés ; tag et lancement manuel : aussi 49 tests natifs, soit 278 au total. Les deux jobs antérieurs (S45, V3.4.2 et V3.4.3) restent inchangés, ainsi que le verrou des dépendances. Aucune validation physique implicite.

## S103 — candidat V3.4.5

Job isolé supplémentaire, sans modification des trois jobs précédents et du verrou des dépendances. Source versionnée relue dans un dossier isolé ; vérifications de sceau, JSON strict, option SVG contrôlée par l’autotest H8. PR et main : 230 tests unifiés ; tag et déclenchement manuel : également 49 natifs, soit 279. Les essais visuels externes et de parité CLI sont archivés séparément.

## S104

Ajout du job parallèle `verify-s104-candidate` pour V3.4.6 à l’octet près, suite unifiée sur PR/main, suite unifiée et native sur tag. Les quatre jobs précédents, le verrou de dépendances et toutes les étapes historiques S45 restent inchangés.
