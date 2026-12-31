# TLog V2.5.3 – maintenance architecturale de l'outil universel

Auteur du cadre théorique : TagPrint / Zackary Drasse-Ménard. Révision uniquement logicielle : aucun nouveau modèle, aucune adoption d'un seuil, d'un estimateur ni d'une classe fondamentale.

## Frontières et provenance

L'outil reste **un fichier Python unique**, lisible, sans chargement de code compressé ni relecture de sa propre source en tant que module. Ce dossier de preuve (constructeur et audits) n'est pas une dépendance de l'outil. Les campagnes et données scientifiques demeurent séparées.

- Parent exact V2.5.2 : SHA-256 `65d601e7c8f6c4e4eb9bb9cfc47dea0402538b57078fe4cba2764f01c46e2dc7`.
- Candidat V2.5.3 : SHA-256 `fedb415616a922ce8d80f8727f9cd5903e24d839dbf35411a95f00f1d2b128f2`.
- Deux textes théoriques inchangés : 18 050 octets a9cf6880… et 19 862 octets faab2271… . Ce sont les textes effectivement embarqués et authentifiés dans les versions antérieures, sans validation nouvelle d'une autre référence historique.
- Les huit ensembles logiques deviennent **neuf sections vérifiables**, avec la séparation explicite 07A/07B. Les sections 01–06 conservent leur rôle et 08 reste l'interface et les tests logiciels.

## Changements exacts

| Section | Modification | Garantie |
|---|---|---|
| 01 | Version 2.5.3 ; théorie conservée | Deux empreintes vérifiées |
| 02 | Garde instrumentale et normalisation rapprochées de leurs fonctions de base | AST numériques identiques |
| 03 | Registre généré regroupé C1–C4 ; appel public adjacent à sa batterie | 29 champs et ordre exact |
| 04 | Audit IAAFT et diagnostics de bruit rapprochés de leurs fonctions sources | AST identiques |
| 05 | Voies 1 et 2 rapprochées de leurs bases natives | AST identiques |
| 06 | Aides d'axes et agrégations avant l'interface principale | AST identiques |
| 07A | Extensions facultatives expérimentales, profil discret, ablations, relations et qualification | Empreinte indépendante, expression orpheline transformée en commentaire |
| 07B | Runtime lexical de compatibilité historique v6.2 | **684 994 octets strictement identiques au segment du parent**, empreinte 9ebde60aecd44472eea59863052e5b3495519516d7e859d53ca6dbe7e121d5f3 |
| 08 | Manifeste et aide CLI, défaut de libellé 2.5.1 corrigé, vérification des sections et du registre | Tests numériques inchangés |

Les noms historiques internes `_v25_legacy_*` dans les sections 02–06 désignent des bases **natives V2.5** encapsulées dans leurs garde-fous ; ils ne désignent pas la branche v6.2. Ils restent inchangés pour ne pas casser les références existantes.

### Registre : maintenance explicite
La source de vérité est le dictionnaire de retour de `_v25_legacy_battery`, et ses quatre commentaires de classes historiques. Le constructeur analyse son AST, conserve l'ordre exact des clés et génère `V25_BATTERY_CLASSES` (C1 7, C2 5, C3 6, C4 11). `V25_BATTERY_NAMES` dérive de cette déclaration et reste exactement le tuple du parent. L'empreinte de registre et les comptes sont exposés par `--verify`. Il s'agit de 29 **champs** de la batterie, non de 29 mesures dimensionnelles indépendantes. `SpectralRegime` est catégoriel ; `LZ76_Witness` est un témoin non dimensionnel. Les listes d'ancres, exclusions et calculs n'ont pas changé.

Une évolution ultérieure doit se faire dans la batterie source, puis passer par le constructeur et les tests de registre/parité ; elle ne doit jamais modifier arbitrairement la liste des noms pour masquer une divergence.

### Gel indépendant 07B et vérification

La tranche 07B entière du parent, y compris le pont de multiprocessing, le chargeur paresseux lexical et les espaces terminaux, est conservée mot pour mot. Une empreinte attendue de cette tranche est mémorisée séparément. L'empreinte réellement calculée de 07B est toujours rapportée. 07A et 07B ont deux empreintes distinctes, et `--verify` échoue aussi en cas de modification d'une autre section. Les empreintes embarquées détectent la corruption accidentelle et une modification non accompagnée de régénération ; elles ne forment pas une signature cryptographique d'auteur. Vérifier également le SHA-256 externe du fichier livré.

## Vérification exécutée

- 126/129 définitions globales de fonctions/classes strictement identiques en AST ; seules trois fonctions d'interface et contrôle logiciel changent : `v25_manifest`, `v25_selftest_fast` et `main`. Aucune définition publique dupliquée ni chaîne orpheline restante. Aucun appel exec/eval/compile ni chargeur de source direct. L'unique import littéral hérité de NumPy est un import de dépendance ordinaire.
- 9/9 sections, 2/2 théories, registre exact, tranche historique 07B exacte.
- Mutation (commentaire sans effet numérique) uniquement en 07A → code retour 1, uniquement 07A invalide, SHA 07B inchangé et gel confirmé. Mutation uniquement en 07B → code 1, uniquement 07B invalide, SHA 07B changé et gel invalidé, 07A intacte.
- `--selftest-all` sur le candidat final : code 0, 49/49 natifs et 11/11 rapides. Profil discret S8, ablation S10, garde numérique S11 : trois résultats CLI identiques au parent à l'octet près.
- Branche v6.2 : références séquentielles, candidat séquentiel, deux processus fork Linux et deux processus spawn forcé, **24/24 itérations dans chacun des quatre modes**. Empreinte scientifique identique, score maximal 0,5330620878577449 et seuil 50,769230769230774 %. Les champs de nombre de processus, budget d'exécution et chunksize décrivent la machine, pas le calcul. Deux horizons walk-forward comparés exactement. L'import natif n'active aucune des dépendances lourdes historiques ; instance lexicale mise en cache, mise à jour des cellules de configuration et isolation de version vérifiées.
- L'aide CLI indique la version effective V2.5.3. Les commandes d'export de théorie ont restitué les deux textes à l'octet près.
- CLI historique réelle `--pipeline --mode fast --max-workers 2` : code 0. Le résultat maître scientifique est exactement celui du parent V2.5.2 exécuté avec 2 workers, hors six métadonnées de mémoire disponible et plafond RAM dans trois emplacements. 18 fichiers JSON/CSV auxiliaires sont identiques à l'octet près. Le mode fast comprend 12 itérations, sous la condition de 20 pour activer un pool ; le banc séparé de 24 itérations vérifie réellement le fork et le spawn.

## Limites et gouvernance

Cette séparation n'est pas une validation scientifique. Tous les résultats négatifs et bancs scientifiques demeurent dans la recherche. Python 3.12 Linux a servi aux vérifications ; spawn forcé n'est pas un essai natif Windows/macOS. Numba/Plotly ne sont pas disponibles dans cet environnement ; chemins associés non certifiés. La compatibilité v6.2 reste une vue lexicale plutôt qu'un ModuleType importable ; les alias d'import et introspection internes historiques ne constituent pas une API supportée. Les effets de bord des bibliothèques historiques activées à la demande restent possibles. Aucun bénéfice de performance n'est revendiqué.

## Rejeu technique
À partir de la racine de recherche contenant le parent S25 et S26 :
```sh
python S26/architecture/build_v253.py --check
cd S26/architecture
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python TLog_V2_5_3_Pipeline_Universel.py --verify
python TLog_V2_5_3_Pipeline_Universel.py --selftest-all --output selftest_all.json
python audit_structure.py
python audit_optional_parity.py
python audit_legacy_parallel.py
python TLog_V2_5_3_Pipeline_Universel.py --s8-discrete --test --output s8.json
python TLog_V2_5_3_Pipeline_Universel.py --s10-ablation ../../S23/outil/fixtures/flux.csv ../../S23/outil/fixtures/flux_held.csv --output s10.json
python TLog_V2_5_3_Pipeline_Universel.py --s11-guard --test --output s11.json
```
La construction reproduit le fichier à partir du parent gelé. L'exécution du fichier seul ne requiert ni le constructeur ni la recherche.

Le script `audit_cli_pipeline.py` compare les sorties complètes des deux commandes CLI historiques. Si seuls les rapports et empreintes ont été inclus dans le dossier de recherche distribué, régénérer d’abord les sorties auxiliaires S25 et S26 par les commandes documentées dans leurs audits : les fichiers graphiques et données de replay ne sont pas requis pour l’outil utilisateur.
