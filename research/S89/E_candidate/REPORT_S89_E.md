# S89-E — Audit et consolidation logicielle de TLog Universal

**Conclusion : candidate V3.3.1 technique, non promue.** Le défaut d'interface reproduit en S88-D est traité sans modifier les calculs des 29 estimateurs, la formule T_log, les voies F1/F2/F3 ou les textes théoriques. La route existante `--s57-multiflux` reçoit deux options explicites pour le support conjoint et une projection agrégée. Aucun nouveau mécanisme physique, contexte optimal ou test de causalité n'est inventé.

## 1. Audit de V3.3.0 (parent original)

Parent exact : `TLog_V3_3_0_Universel_Candidate.py`, SHA-256 `84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3`. Identique à la publication S83. La théorie, les fichiers sources précédents et les campagnes de recherche ne sont pas altérés.

### Reproduction de la lacune

Le témoin `before_gap.py` utilise la **vraie interface CLI** de V3.3.0 sur cinq flux de 100 clés possibles. Chaque flux omet un bloc propre de 20 clés : il dispose de 80 valeurs, donc n'importe quelle paire partage 60 valeurs, mais l'intersection des cinq est vide.

Résultat authentique du parent (voir `before_output.json`, `before_summary.json`) :

| Indicateur | V3.3.0 | Intersection indépendante |
|---|---:|---:|
| Paires orientées | 20 | 20 |
| Clés valides communes par paire | 60 | 60 |
| Clés valides communes à tous les rôles | Non calculées | 0 |
| Statut de la route | DESCRIPTIVE_CONTRACT_ONLY | pas de support conjoint |

Ce n'est **pas une erreur dans le calcul des paires** : l'ancien contrat annonce correctement un rapport descriptif. L'absence d'une qualification conjointe explicite rend toutefois possible une lecture erronée de supports pair à pair comme s'ils étaient complets pour une interaction à plusieurs variables. Le module ne disposait pas non plus d'un mode agrégé masquant les identifiants et données brutes ; le rapport détaillé les contenait intentionnellement.

### Autres routes examinées

- `s46_multiaxis` examine des paires, des profils et des contextes déclarés, sans recherche automatique d'un contexte optimal. Ses géométries dérivées utilisent l'ensemble déclaré des colonnes ; elles ne sont pas de nouveaux prédicteurs indépendants si la cible a participé à leur construction. La séparation prédictive ne peut être déduite de cette sortie descriptive.
- `--joint4`, `--exact4` et `s17/s18` conservent leurs contrats propres sur tables effectives catégorielles à quatre rôles. Une qualification commune de cinq rôles ne les transforme pas en test inférentiel à cinq variables.
- La route `--s57-multiflux` parent produisait déjà du JSON strict sur le témoin. Les tests historiques existants de la CLI unifiée s'exécutent sans traces parasites sur stdout pour les commandes machine testées. Aucune réécriture générale non justifiée de ces moteurs n'a été entreprise.
- Le contrôle des rôles ne peut pas, à lui seul, vérifier une lignée de transformations ou indépendance de mesure. Une acquisition co-enregistrée peut être légitime, et une relation numérique exacte peut être physique autant que dérivée.

## 2. Modification minimale intégrée

L'extension est incorporée directement dans la section existante **17 S57_SUPPORT_MULTI_FLUX**, avec une seule entrée CLI, sans import dynamique de l'ancien fichier ni enveloppe. Les 24 sections historiques restent en place. Les changements aux sections 01, 08, 10 et 23 portent uniquement sur la version, la filiation du manifeste, les métadonnées d'interface et le registre statique des tests. 19/24 empreintes de section sont donc strictement identiques au parent. La variation de la section 01 correspond seulement à la ligne VERSION et à la constante de parent de candidate, pas au texte théorique ni aux fonctions.

- `joint_sets` : déclaration obligatoire des rôles distincts (cible, axe optionnel, contrôle(s), flux) et nombre minimal de clés complètes. Intersection exacte de clés compatibles dans un groupe, avec valeurs valides pour **tous** les rôles. Les pertes par manque de clé, valeur manquante ou support propre sont conservées. Les horloges absentes rendent les coïncidences numériques non qualifiées ; horloges incompatibles ou modes de clé hétérogènes rendent les effectifs communs inconnus, non inventés. Le minimum est déclaré par l'utilisateur, pas une garantie de puissance statistique. Les unités de valeurs incompatibles n'interdisent pas l'alignement de clés, mais aucune arithmétique inter-unité n'est réalisée.
- Les rôles mal définis, dupliqués, inconnus, les minima non entiers et les limites de ressources sont refusés avant calcul. Aucun contexte, rôle ou axe physique n'est déduit du contenu des données.
- Le statut de support et les avertissements de rôle restent indépendants. Une identité numérique exacte ou un lien affine exact non constant entre un prédicteur et la cible est un **indicateur** de copie potentielle, non une preuve de fuite. Une relation de deux niveaux ne qualifie pas un lien affine ; le test exact ne couvre pas les transformations approximatives ou non linéaires, ni les copies masquées. Un identifiant commun d'acquisition est signalé comme provenance commune, pas automatiquement comme fuite. Aucun rôle ne reçoit un certificat d'indépendance. La sortie indique toujours `predictive_use=NOT_QUALIFIED_NO_PREDICTIVE_FIT`.
- `report_scope=counts_only` : projection construite sur liste explicite de champs exportables. Les identifiants bruts, noms, valeurs, clés, unités, index, instants/expositions, différences numériques et identifiants de sources sont omis. Les labels F/G/J sont définis par ordre d'entrée. Le rapport conserve les effectifs et statuts utiles ; les petits effectifs/relations peuvent encore être révélateurs, donc aucune garantie de confidentialité ou d'anonymat. Les erreurs de validation ne sont pas des rapports agrégés. Le mode historique détaillé et ses risques de diffusion restent visibles.
- Les calculs numériques, estimateurs, seuils, modèles nuls, calibration du flot, détrendage et statistiques sont préservés.

Le témoin précédent produit désormais `REFUSED_NO_COMMON_VALID_OBSERVATIONS` avec `common_valid_count=0` explicitement lorsque les cinq rôles sont demandés. Les 20 paires donnent toujours 60 chacune. Quand les options sont omises, sa sortie CLI détaillée est **identique octet pour octet au parent**.

## 3. Source autonome, intégrité et régression

- Version : `3.3.1-candidate-s89`, un seul fichier Python, 22 715 lignes, 879 166 octets.
- SHA-256 exacte : `d95968f81a00e131637c7fe67a3114dbab33e7675578b62410f9eb4218ccb95c`.
- Scellement canonique intégral : `49c9ae1c86108fbc4dd05ce4e30542c1348178939feccb439da75196aad613a4`.
- 24/24 sections vérifiées. Deux textes théoriques et registre de 29 champs vérifiés à l'identique. Analyse AST : 354/359 fonctions de premier niveau du parent strictement inchangées. Les cinq seules fonctions modifiées sont `main`, `v25_manifest`, `v30_capabilities`, `s57_multiflux_contract`, `s57_multiflux_cli`. Six fonctions auxiliaires intégrées en section17, aucune redéfinition dynamique. Le fichier peut être construit de nouveau à partir du parent et des deux fragments d'intégration ; rejeu exact de la candidate et du bilan de construction.
- `--selftest-all` réel : 223/223 contrôles (49 natifs, 24 rapides, 9 F3, 141 d'extensions dont 28 nouveaux). Statistiques et journaux enregistrés séparément.
- Ancien banc autonome de 27 contrôles CLI de S83, testé avec exactement le même script (incluant fichiers d'entrée, protection des alias, mode prospectif, nuages, ordre, alias F3) : 27/27.
- Audit logiciel externe `audit_v331.py`, écrit séparément du banc interne : **5 067 assertions**. 128 constructions déterministes avec intersections indépendantes par ensembles, correspondance aux indices initiaux, partitions de manquants, refus de seuil, permutations des entrées par nom ; 128 comparaisons de sorties anciennes/nouvelles API sans options ; 24 batteries complètes de 29 champs sur six séries ordinaires/constantes/avec lacune, deux moteurs, deux modes, identiques à l'octet près après sérialisation canonique ; 28 égalités de la formule originale ; validation des vrais parcours CLI d'alignement, JSON strict, rejets, limites, alias de fichier et rapport agrégé ; fichiers originaux intacts. Rejeu du bilan audit identique à l’octet près.
- Deux exemples fournis : `example_joint.json` (rapport détaillé) et `example_joint_counts.json` (rapport agrégé). Dans les deux, 3 observations valides sur 4 clés après perte d'une valeur de contrôle. Le minimum explicite 3 est satisfait (support seulement) ; le minimum 4 est refusé. Aucun score inférentiel n'en découle.

Environnement : Python 3.12.16, NumPy 2.3.5 et SciPy 1.17.0, Linux x86-64. Les contrôles couvrent les fonctionnalités décrites dans cet environnement, pas la totalité des conditions numériques possibles ni Windows/AMD/Intel distincts. Les journaux d'exécution comprennent des durées qui ne sont pas des observables scientifiques et ne doivent pas être comparées octet à octet.

## 4. Ce qui n'est pas intégré, et pourquoi

Le principal progrès est métrologique : déclarer l'ensemble exact réellement observable évite de comparer un phénomène à des observations qui n'existent pas ensemble. Pour affirmer ensuite une interaction conjointe ou tester une synergie, il faut un modèle statistique nul conjoint et un protocole prospectif propres à cet ensemble ; une qualification de support n'est ni une détection, ni un p, ni un calibrage de D. Cet outil ne contrôle pas l'effet de sélectionner de nombreux jeux sur la même réserve ; la multiplicité doit être traitée dans la future étude, jamais après sélection d'un résultat favorable.

Les 29 champs et leurs familles ainsi que C1–C8 restent disponibles pour la recherche séparée, sans nouvelle classe ni moyenne d'ancres. La référence 4 est inchangée. La candidate ne transforme aucune relation calculée en prédiction indépendante, n'établit aucune causalité et n'admet aucune voie d'étalonnage physique sans sa déclaration légitime. Les résultats des campagnes S89-A à D ne sont pas inclus dans ce moteur.

Recommandation : maintenir le parent et le nouveau fichier séparés dans l'historique, utiliser cette option dans les futurs bancs et **ne promouvoir aucune loi physique à partir de la réussite des tests logiciels**.
