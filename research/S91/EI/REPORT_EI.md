# S91-EI — Revue indépendante de V3.4.0 candidate H8

**Avis : architecture et parité convaincantes, C7 exige une qualification supplémentaire du support interne avant prétendre à une comparaison à estimand/support fixe.** L'outil H8 demeure descriptif. Ni la théorie H8 ni d=4 ne sont validés physiquement par les tests logiciels.

## Périmètre et indépendance
Parent : V3.3.2 SHA-256 `ccda07cbc78637621b950ec934563ef2325b8850c7bf436bfdd15c3888ace225`. Candidat audité : `4a5ba460efe534a235a22a07103a40fddd5d076e7657396c3020bb3da6b7fa7e`. Théorie H8 S75 `fa9cbe7335756a5254224856b635ed9669d920434337c69d8fd8b3c3b0e01e5f`. PROTOCOL_EI.md, base.py, independent.py, sorties parent et fixtures ont été gelés dans PRE_CANDIDATE.sha256 avant examen de la candidate. Aucun changement de moteur effectué par cet auditeur.

Je conserve 420/423 contrôles préfixés et 925/925 contrôles du supplément d'audit (deux ensembles qui se recouvrent sur des vérifications de la fixture ordinaire et ne peuvent être additionnés comme événements indépendants). Les trois échecs bruts ci-dessous sont décrits et préservés :
- notre fixture unordered avait axis_kind=index avec order=unordered, justement refusée par le schéma. Le supplément utilise explicitement axis_kind=unordered, puis les **668/668** assertions des 4 combinaisons backend native/F3 × horloge ordonnée/non ordonnée réussissent ;
- le test n=1 attendait T_log=0 ou une exception; le candidat donne `NON_ESTIMABLE_TENSION_SUPPORT`, t_log=null. Ce refus est scientifiquement prudent : mathématiquement la formule est nulle mais sans pouvoir discriminant. Ne pas y substituer une conclusion physique ;
- `--help` annonce --h8 en première ligne mais n'utilise pas le libellé majuscule H8 demandé par notre test et déroule ensuite les options historiques ; `--help-all` expose clairement H8 principal. Point de lisibilité mineur, pas une panne d'interface. Pour un outil réellement centré H8, préférer que --help seul mène à l'aide H8 et renvoie explicitement vers l'aide historique.

## 1. Architecture et autonomie
| Mesure AST | V3.3.2 | V3.4.0 |
|---|---:|---:|
| Octets |889 703|923 184|
| Lignes |22 914|23 470|
| Définitions top-level |371|383|
| Arcs d'appels directs statiques |822|859|
| Définitions imbriquées |113|113|
| Doublons top-level |0|0|
| Lignes >120 caractères |220|230|

368/371 définitions top-level parent sont identiques par AST (les trois modifiées : main, v25_manifest, v30_capabilities). Les 12 nouvelles définitions sont des fonctions H8 de registre, contrat, observations, nulls, références, analyse, interface et test, aucune définition retirée. H8 atteint la batterie qualifiée continue s57_qualified_battery par le graphe d'appels statiques (127 noms atteignables, y compris des opérations héritées). Aucun nouvel appel dynamique eval/exec/compile/__import__. Quatre appels globals préexistants ; ce n'est pas une preuve exhaustive d'absence de dispatch indirect/attributs. La section 03A suit le registre historique; table de routes unique. Ce n'est pas un nouveau moteur d'estimation parallèle : les calculs historiques sont réutilisés. Le volume et la dette héritée existent cependant toujours, et plusieurs lignes H8 sont longues ; cette réorganisation est une façade de contrat/source cohérente, pas une réécriture des 22 914 lignes ni une preuve de maintenabilité idéale.

Tests réels en dossier temporaire contenant seulement .py et fixtures : --h8 / --analyze mêmes JSON ; --verify et --selftest-unified rc0 et stdout JSON strict ; sortie vers fichier conforme sans stdout parasite, refus d'écraser entrée, alias hardlink et fichier déjà existant ; JSON dupliqué refusé rc2. Les anciennes routes --qualified-battery native/F3 et --prospective fournissent exactement les JSON parent. Parité de 12 batteries parent/candidate (6 signaux × deux backends), 6 analyses prospectives et 3 anciennes CLI. Contrôle suffixe numérique extrême ou chaînes/objets invalides ignorés au-delà du cutoff. Aucune vérification d'autres plateformes ni d'exhaustivité des commandes.

## 2. H8 : métrologie et qualification
Le registre contient les mêmes 29 noms avec H4 historique distinct (C1→C2, C2→C3, C3→C5, C4→C6). Les unités/quantity_type et valeurs/status des 29 champs sur les quatre fixtures admissibles correspondent au moteur parent. Cette carte pilote suit précisément la formulation S75 : onze témoins en C6 ne sont pas onze dimensions de chaos, ni indépendants. C1/C4 non estimables sans observables directes déclarées; mesures directes étiquetées non vérifiées, proxy étendue finie et autocorrélation lag1 séparés. Aucune qualification physique, aucune moyenne inter-ancres, pas de T_log automatique sur les champs. T_log n'est calculé que pour dimension/ratio de taille déclarés, référence 4 étiquetée hypothèse, référence externe comparateur/calibration isolées. À n=1 le moteur s'abstient. 

C8 couvre les 29 champs par statut/contrat/support. Garde sur série courte, constante, lacunaire, précision non résolue, coordonnée manquante, dupliquée, inversée ou cadence irrégulière. Descriptif MaxLyapunov peut être conservé par compatibilité en ordre arbitraire, mais son support temporel est REFUSED_UNORDERED et l'autocorrélation lag1 C4 n'est pas déclarée sans ordre/horloge. Une horloge déclarée ne prouve pas la chronologie physique (clock_verified false). La qualification temporelle n'est pas un test de causalité. L'incertitude par champ est honnêtement non calibrée, jamais inventée. Les contrats raw/trend/residual sont explicitement demandés, support externe commun contigu et même transformation dans contrôle nul ; global Holm compte tous les tests numériques prescrits, incluant les refus.

## 3. C7 : calcul des rangs reproduit exactement
Le candidat nomme permutation/IAAFT/externe et exige déclaration. L'absence de nul demandé reste NOT_REQUESTED. Les p-rangs bilatéraux plus-un ont la résolution correcte 2/(B+1), égalités inclusives, aucune p-value catégorielle. Holm global recomputé indépendamment à partir des p exportés et p=1 réservés aux refus ; aucune valeur p publiée quand le champ est refusé. IAAFT déclare explicitement un rang approximatif et tolérance spectrale, pas un nul exact universel. Pour des références externes, axes/mêmes slots vérifiés, échangeabilité explicitement déclarée, référence descriptive sans rang si non échangeable ; deux copies exactes utilisées comme témoin d'égalité donnent p=1 et les comptes de queues 2/2. Une coordonnée externe altérée entraîne REFUSED_NULL_FAMILY et aucun rang.

Reproduction indépendante des tirages sur un sinus + bruit de 104 points, avec 5 permutations et graine déclarée : appel direct à la batterie historique parent, indépendamment de la fonction H8. Les min/max, nombre de nuls disponibles et comptes `≥` et `≤` pour chaque champ admissible concordent exactement avec p observés, aux deux backends. Aucune erreur arithmétique ou de résolution détectée. Le rang n'établit pas l'échangeabilité du signal sinusoïdal, qui n'est qu'un témoin technique de construction.

### Limite importante : support externe identique ≠ support interne identique
Dans ce même test, l'observé et les cinq substituts ont 104 slots externes identiques. Mais le choix de tau est réestimé à l'intérieur de la batterie, ce qui change le support géométrique et éventuellement l'exclusion temporelle. La sortie family.same_external_support est true (libellé exact et honnête), mais les sorties p sont présentes même lorsque le support interne diffère et les supports de chaque tirage ne sont pas exposés.

| Backend / champ | Observé | Chacun des cinq nuls |
|---|---|---|
| Native TwoNN | m=6, tau=4, 84 vecteurs, 76 ratios retenus | m=6, tau=1, 99 vecteurs, 89 ratios |
| Native LevinaBickel | m=8, tau=4, 76 vecteurs | m=8, tau=1, 97 vecteurs |
| Native InformationD1 | m=4, tau=4, 92 vecteurs | m=4, tau=1, 101 vecteurs |
| F3 TwoNN / InformationD1 | m=6, tau=3, 89 vecteurs, Theiler=3 | m=6, tau=1, 99 vecteurs, Theiler=1 |
| F3 LevinaBickel | m=6, tau=3, 89 vecteurs | m=6, tau=1, 99 vecteurs |
| F3 CorrelationD2 | Theiler=3 | Theiler=1 |

7 champs native et 8 F3 présentent des différences de supports internes exportés (pour 15/15, un rang est publié). Les détails exacts, compte des différences, métadonnées, p et nuls sont dans supplement_results.json. Cette divergence n'est pas un défaut du **calcul de rang** et ne rend pas automatiquement invalide le test non paramétrique du pipeline adaptatif entier : sous une réelle échangeabilité, appliquer la même procédure de sélection à chaque permutation peut être un test d'une statistique adaptative. En revanche elle **ne satisfait pas à la comparabilité d'un estimand à plongement/support fixe** exigée par une lecture stricte de H8 S75. L'utilisateur pourrait attribuer le rejet à la dynamique ou au désaccord au lieu de la sélection instrumentale de tau.

Recommandation : distinguer explicitement le rang adaptatif du pipeline et le rang à support interne fixé. Exposer, par champ et par tirage, support réel, m/tau, nombre de vecteurs, Theiler/stride, résolution et statut ; indiquer quelle partie de la support qualification est non exportée. Pour un mode strict à support fixe, imposer règles et paramètres d'estimation à l'avance identiques ou refuser le rang lorsque le contrat ne peut être établi. Ne pas fabriquer un support "égal" à partir de la seule longueur brute; ne pas comparer les sorties de recettes différentes sous une même étiquette. Le rang adaptatif pourrait être conservé comme descriptif séparé à hypothèse explicitement déclarée, sans certification physique. Une correction R1 devra faire l'objet d'un hash distinct et de mêmes essais indépendants avant promotion.

## 4. Verdict
L'interface H8 principale est **techniquement cohérente** avec les 29 mesures historiques, les rôles distincts et transversaux C7/C8 et l'abstention. Les tests n'autorisent ni modèle physique universel, ni loi de d=4, ni décision de confinement/chaos. Je recommande de ne pas présenter C7 comme support interne harmonisé dans cette version ; ajouter le contrat et la vérification de support avant promotion comme instrument H8 strict. Les preuves et l'original du candidat audité restent intacts.
