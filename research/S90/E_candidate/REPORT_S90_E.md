# S90-E — audit ciblé de V3.3.1 et correction numérique S19

**Bilan : deux erreurs de qualification numérique reproduites.** La V3.3.2 candidate corrige ces deux défauts dans la route historique `--s19-axis`, sans modifier les 29 champs ni introduire de mécanisme de détection. Un correctif admissible a été décidé après reproduction sur la source gelée, et non après l'échec ou la réussite d'une étude physique.

## 1. Périmètre et gel

V3.3.1 parent original, SHA-256 `d95968f81a00e131637c7fe67a3114dbab33e7675578b62410f9eb4218ccb95c`. Protocole de diagnostic écrit avant réparation (`DIAGNOSTIC_PROTOCOL.md`, `PRE_REPAIR_TESTS.sha256`). Les résultats originaux sont conservés, dont le constat de la sortie CLI. Aucune réserve scientifique ouverte. La projection publique `DIAGNOSTIC_PUBLIC.json` retire les chemins d'exécution du traceback du parent, préservant les états et le message d'erreur final.

## 2. Défauts en V3.3.1

### A. Faux alignement numérique créé par arrondi de coordonnées

Deux flux de 64 axes temporels entiers : premier (t_i=10^{18}+128i), second (s_i=t_i+1). Valeurs arbitraires synthétiques, même unité déclarée, même horloge déclarée. À tolérance nulle, l'écart exact est 1 pour chaque position, donc l'alignement numérique doit être refusé. V3.3.1 convertit d'abord en float64. À cette grandeur les deux axes sont représentés à l'identique.

| Résultat, même fixture | V3.3.1 parent | V3.3.2 attendue/vérifiée |
|---|---:|---:|
| Écart maximal, tolérance 0 | 0,0 | 1,0 |
| Qualification, tolérance 0 | QUALIFIED | UNQUALIFIED (AXIS_MISMATCH) |
| Écart maximal, tolérance 1 | 0,0 | 1,0 |
| Qualification, tolérance 1 | QUALIFIED | QUALIFIED |

Le défaut a été confirmé par l'API et la véritable commande CLI. Ce n'est pas une ambiguïté scientifique : c'est une perte de précision introduite avant le calcul de la différence, qui modifie un verdict numérique.

### B. Qualification numérique malgré métadonnées non représentables

Deux axes identiques de 64 coordonnées finies allant d'environ -10^308 à +10^308. Ils contiennent un intervalle trop grand pour float64 et une étendue dépassant cette représentation. Le parent retourne `QUALIFIED`, raisons vides, étendue et écart maximal entre voisins = infinity. Sur stdout, son émission JSON transforme silencieusement ces valeurs en null **sans modifier la qualification**. L'écriture fichier stricte retourne code 1 et traceback : `ValueError: Out of range float values are not JSON compliant: inf`.

Le correctif compare les coordonnées exactement et refuse la qualification si une métadonnée relative n'est pas représentable en binaire64. Les champs non représentables sont null **accompagnés de raisons explicites**. Les sorties stdout et fichier redeviennent cohérentes en contenu JSON.

Aussi constaté : le parser historique S19 accepte des clés JSON dupliquées et des constantes non-standard NaN/Infinity tolérées par Python. Le correctif de cette seule route utilise un parser strict, préservant notamment les tokens décimaux exacts de l'axe et refusant les erreurs d'entrée proprement ; aucun changement à l'autre branche `--s19-contract` (exact4).

## 3. Observabilité, chronologie et fuite : résultats de l'audit (sans règle physique ajoutée)

- Le vieux contrat S19 compare **uniquement la géométrie numérique des coordonnées relatives** ; les deux flux peuvent être des phases différentes, comme dans les protocoles historiques S19/S37. Des horloges distinctes, groupes distincts ou labels d'unité différents peuvent avoir les mêmes coordonnées et passer ce contrôle. C'est un point de lisibilité, pas une preuve de simultanéité ou un défaut de calcul du décalage numérique. Nous conservons cette sémantique historique et documentons le périmètre : aucune conversion d'unité ni reconnaissance d'une horloge réelle. L'utilisateur doit fournir un système commun de coordonnées avant comparaison.
- Ordres externes, spatiaux et joint_shot : une suite monotone n'entraîne aucune preuve de chronologie. Les contrats d'observation et de prospective séparent leurs propres modes. Ne pas convertir une coordonnée latente ou un ordre appris en temps sans provenance d'acquisition.
- `--prospective` : modifier le suffixe situé au-delà du cutoff ne change pas le préfixe calculé ; l'ordre non déclaré/non temporel est refusé pour un cutoff. Ce résultat est un contrôle logiciel de restriction des entrées, pas une validation de prédiction physique.
- `--s57-multiflux` V3.3.1/V3.3.2 : test de support commun par clés exactes, refus en cas de groupe/horloge incompatible, coïncidences d'horloge non déclarée non qualifiées. Le rôle de cible n'est jamais utilisé pour une inférence automatique.
- Contre-exemple d'identifiabilité : prédicteur fabriqué à partir du prochain élément d'une cible quadratique, puis étiqueté avec les clés actuelles. L'alignement joint est exact et un contrôle d'égalité ou d'affinité simple ne détecte pas cette fuite. Le rapport indique néanmoins `NOT_QUALIFIED_NO_PREDICTIVE_FIT`, provenance/indépendance non établies. Sans métadonnées fiables sur la construction et la **disponibilité au moment du cutoff**, le moteur ne peut distinguer une caractéristique future camouflée d'une mesure contemporaine. Il serait scientifiquement faux de promettre une détection universelle. Aucun score prédictif ni événement physique ne doit être interprété de ce rapport.
- La calibration du flot reste inchangée, exige une interaction et une grandeur de couplage positive déclarée, une géométrie indépendamment établie et une séparation TRAIN/HOLDOUT. La correction des coordonnées relatives ne transforme ni un score, ni un proxy, ni une pente d'axe en dimension D. Aucune nouvelle hypothèse C7/C8 n'est intégrée.

Recommandation à plus long terme, indépendante du moteur : qualifier la lignée du flux (sources et instants disponibles par prédicteur), le cutoff et les groupes, puis seulement pré-enregistrer un test de relation cible/contrôle/flux. Cette proposition n'est pas une capacité ajoutée à V3.3.2.

## 4. Correction technique minimale

Fraction rationnelle exacte pour les coordonnées entières/décimales, et pour les flottants déjà décodés (aucun retour à une précision source perdue). Les comparaisons de progression, l'intervalle, la limite/tolérance, la médiane de pas et le décalage sont calculés **avant** conversion des métadonnées en float64. Aucun tri des observations et aucun comblement. Si une métadonnée relative ne peut se représenter finiment/non nullement, le champ demeure inconnu et une raison explicite déqualifie le support. Les masques de finitude des valeurs sont conservés.

La comparaison exacte ne suppose pas une conversion entre degrés, unités temporelles, longueurs et mesures ; ces métadonnées restent déclaratives. Le statut de compatibilité est numérique seulement, non temporel/physique. 

Une seule source cohérente de 24 sections ; la correction remplace directement `s19_axis_contract` en 07A et la branche CLI S19-axis en 08. Ni nouveau wrapper ni nouvelle route. Les sections 01/08/10/23 changent aussi les informations de version, manifeste, aide et test statique. 19/24 empreintes de sections restent strictement identiques au parent. 

Candidate SHA-256 `ccda07cbc78637621b950ec934563ef2325b8850c7bf436bfdd15c3888ace225`, 889 703 octets, 22 914 lignes. Scellement canonique `1c85f752c07e4b41aec9356abe893481b0926549dd763a80b0e50670d0801090`. 360/365 fonctions historiques de premier niveau inchangées au niveau AST. Les cinq fonctions modifiées sont `s19_axis_contract`, `s19_contract_cli`, `main`, `v25_manifest`, `v30_capabilities`. Trois fonctions auxiliaires nouvelles contiennent l'arithmétique exacte, la représentation finie et le contrôle logiciel interne. Pas de modification des calculs d'estimateur ni de la théorie.

## 5. Validation informatique

- Test indépendant fixé par le parent avant la réparation : 110/170 en V3.3.1 ; **170/170** en V3.3.2, sur les grandes origines, pas, décalages, tolérances, overflow, masques, ordre. Aucun changement au script indépendant.
- Le programme de régression S90 est fixé et haché avant build : **644/644 contrôles**, rejeu identique à l’octet près ; tests multiples d'origines, pas, décalage entier et décimal exact, normalisation d'unité explicite, non-représentabilité par overflow/underflow, masque, refus de progression invalide, JSON strict en réel, fichiers et alias protégés, parité de batteries ordinaires et des textes.
- **27/27** contrôles de CLI historiques et **5 067/5 067** régressions S89 (dont parité des 29 champs ordinaires et des anciens rapports), ainsi que **186/186** tests unifiés du parent indépendant (24 rapides, 9 F3, 153 extensions). Le build rejoué produit exactement les mêmes octets et le même audit. Le test autonome complet `--selftest-all`, exécuté directement sur le fichier unique, passe **235/235** (49 natifs, 24 rapides, 9 F3 et 153 extensions), avec sortie JSON stricte et traces humaines sur stderr. Les résultats JSON et journaux figurent dans cette archive.
- Les sorties nouvelles ne certifient que le contrat logiciel examiné. Aucun nouvel état physique déduit, aucune valeur des 29 champs modifiée, aucune nouvelle formule de la théorie. Portabilité multiplateforme non certifiée ; le test est fait en Python 3.12.16 / NumPy 2.3.5 / SciPy 1.17.0 Linux x86-64.

V3.3.2 reste une candidate séparée, sans promotion automatique, et V3.3.1 demeure intacte. Les exemples, le guide et la reproduction sont fournis à part.
