# S110 — Audit logiciel indépendant du monolithe V3.5.0 candidate R1

## Objet et portée

Qualification **logicielle et mathématique conditionnelle**, et non validation physique universelle. La référence historique 4 n'est ni promue ni remplacée. Aucun fichier source du monolithe n'a été modifié par l'auditeur. Aucun signal humain, modèle de prédiction clinique ou donnée privée n'est contenu dans ce dossier.

Candidat R1 final audité : SHA-256 `8c5293e6cbb758c1d6ed498fdcf310a94547f7009aaaf76e4727dd33066673be`.
Parent V3.4.6 : SHA-256 `1d2e15c6c97559083a6dd50e5cf5cfb5cedd947bbaafd8905038df4a4f4f9cbb`.
R0 intermédiaire (avant deux ajustements de lisibilité SVG) : SHA-256 `9588b8a573b4c91b7a947d1c792b0e385074dacc46a2c3e5a6eb0d767087f908`.

Le protocole `protocol.json` a été gelé avant l'inspection du candidat (empreinte `c9e80fff68bf17165f8f418424e2c4470ef409d560ea932f20892bd65cbcc912`). Le protocole fixe générateur, oracle et critères d'arrêt. Les adaptateurs lisent le contrat de sortie effectif, sans réutilisation des assertions de l'implémentation.

## Résultats établis sur R1

| Volet | Assertions indépendantes | Échecs |
|---|---:|---:|
| Mathématique exacte et AST | 7 394 | 0 |
| API F3 single/joint et CLI autonome, SVG, sécurité des sorties | 1 766 | 0 |
| R0→R1 : différences AST, API et rendu, sceaux | 44 | 0 |
| Total explicite (avec tests redondants assumés) | 9 204 | 0 |

Le banc natif indépendant complet sur R0 (avant l'ajustement SVG et sans changement des calculs en R1) a également réussi **9 144/9 144 assertions** : mathématique, AST, API single/joint, 348 profils appariés, C7, support refusé, suffixe, masques non ordonnés, CLI autonome, SVG, protections de fichier. Ce résultat apparaît séparément dans `audit_results.json`; il n'est pas compté en plus du total R1.

Le témoin supplémentaire de marginalité a examiné indépendamment 1 681 paires exactes (1 261 faisables), séparément du total d'assertions. Les données sont synthétiques ou déclarées ; aucune indépendance physique n'est ainsi prouvée.

### Enveloppes et seuils
- 160 cas (quatre nœuds, quatre requêtes), variation totale globale, avec ou sans contrat de Lipschitz. L'oracle énumère des ordonnées rationnelles, vérifie directement la variation du chemin polygonal raffiné et les pentes adjacentes ; il ne recalcule pas la formule du candidat.
- 24 cas de seuils décimaux hors de la grille ; égalité stricte, refus de seuil lorsque la borne le rencontre, contrôle des signes positifs/négatifs/zéro/ambigu.
- Translations exactes de très grande amplitude, valeur binaire subnormale conservée, bornes et disponibilité incohérentes, booléens, non-finis, exposants énormes, provenance absente, absence d'indépendance déclarée, nœud incertain non pris en charge : refus explicites. Les valeurs futures ne sont pas lues/renvoyées comme des faits disponibles.
- Les enveloppes sont marginales. Avec X(0)=X(3)=0, V≤2, chacune des deux valeurs X(1),X(2) est dans [-1,1], mais les extrêmes opposés (+1,-1) ne sont pas conjointement réalisables. La différence entre les deux est dans [-1,1] par le budget global, non [-2,2]. Le candidat conserve `joint_extrema_certified=false` et son SVG mentionne le caractère marginal. Aucun solveur conjoint n'est prétendu.

### Référence déclarée et calibration
- 144 paires d'intervalles de D/R, oracle aux quatre coins, signe positif, négatif et à échelle orientée inverse, zéro et ambiguïté. Comparaisons fixes 2–6 et ancre déclarée indépendante sans choix automatique.
- Identité de reparamétrisation testée en rationnels : coefficients libres de ln b ou de l'intercept à log-échelle fixe rendent R indiscernable sous la structure déclarée. Autres structures non certifiées, pas de mécanisme inventé.
- Refus si provenance identique, indépendance non déclarée, unité/estimand/type divergent, borne invalide ou future. La déclaration n'est pas une vérification d'un capteur ; aucun p-value ou intervalle de confiance physique n'est produit.

### API, atlas et portabilité
- V3.4.6 et R1 : les 393 définitions de niveau supérieur d'origine subsistent ; 15 fonctions ajoutées, 0 supprimée, seulement sept fonctions modifiées pour les routes/rapports, manifeste et capacités (`_h8_svg_pages`, `h8_analyze`, `h8_cli`, `h8_multiflux_analyze`, `main`, `v25_manifest`, `v30_capabilities`). Ces deux dernières apparaissent sous « requiring explanation » dans un inventaire du script et sont précisément des fonctions de métadonnées, pas des estimateurs.
- Les 29 champs et deux littéraux théoriques ainsi que leurs empreintes sont exactement conservés. Les fonctions de base batterie, fenêtres, nulls, support, représentation et profils signés ont un AST inchangé.
- Rapports F3 single et quatre rôles conjoint, avec trois fenêtres, anciens résultats strictement inchangés (hors chaîne de version). Activer l'option observabilité conserve l'ancien rapport. Masques, statuts, signes et valeurs natives par champ, C7 explicite, C8, résultats refusés et absence de délai/causalité à partir de l'ordre des fenêtres. Aucun ajout de suffixe non disponible au cutoff n'altère le rapport.
- Invocation réelle `--h8` et `--verify` depuis un répertoire ne contenant que le fichier .py autonome (dépendances Python installées dans l'environnement). JSON strict ; sortie CLI conforme à l'API ; SVG XML sans script/image/href, manifestes, tailles et SHA-256 exacts, deux publications byte-identiques. Alias de fichier d'entrée, fichier existant, dossier existant, parent symbolique, traversal, et sortie JSON à l'intérieur du dossier SVG refusés sans écraser le fichier existant.
- De R0 à R1, seule la définition `_h8_observability_svg` a un AST différent. Le rapport numérique F3 complet est exactement identique ; deux relectures SVG R1 exactes ; sceaux sections, théorie, registre et extensions statiques vrais. Les SVG ne sont pas une preuve scientifique.

## Transparence sur les exécutions et les limites

Le test précurseur A+B avait vérifié 7 358 assertions sur une concaténation de travail, pas un monolithe livré. Cette concaténation n'est pas distribuée. Le draft intermédiaire redondant a été interrompu pour libérer des ressources ; aucun résultat n'en est revendiqué. Après cette étape et avant les résultats du candidat final, des cas de valeurs extrêmes et une exécution F3 miroir du banc API/CLI préenregistré ont été ajoutés, sans modifier les critères. Le contrôle R0 natif complet est séparé et a réussi 9 144 assertions ; R1 est vérifié comme identique numériquement à R0 par contrôle AST et rapports, avec seule modification du rendu SVG. Les autotests natifs historiques sont du ressort de l'intégration D.

Validation ici sur Linux x86_64, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0. Ceci ne signifie pas une validation sur tous OS, versions Python ou architectures (pas de machine AMD/Intel distincte contrôlée dans cet audit). Ne pas revendiquer de généralisation numérique non testée.

## Rejeu

Le ZIP contient les scripts d'audit et les JSON ; pour éviter de dupliquer le monolithe, les exécutables .py scellés R1, R0 et V3.4.6 sont fournis séparément par l'archive du projet. Vérifier leur SHA avant utilisation. Pour déclencher les mêmes contrôles, depuis le dossier extrait :

```bash
sha256sum -c SHA256SUMS.txt
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export TLOG_QA_PARENT=/chemin/TLog_V3_4_6_Universel_Candidate.py
S110_QA_MODE=math python audit.py /chemin/R1.py math_R1.replay.json
S110_QA_MODE=integration S110_QA_BACKEND=f3 python audit.py /chemin/R1.py integration_R1_f3.replay.json
python revision_audit.py /chemin/R0.py /chemin/R1.py revision_audit.replay.json
python marginality_witness.py /chemin/R1.py marginality_R1.replay.json
# Banc R0 natif complet (durée significativement supérieure) :
python audit.py /chemin/R0.py native_R0.replay.json
```

Les JSON d'audit portent les empreintes des révisions contrôlées. Le registre des résultats et les témoins de refus restent consultables. Cet audit indépendant ne change aucun résultat théorique ni empirique antérieur.
