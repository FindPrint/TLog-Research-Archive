# S55-A — monolithe de qualification logicielle, candidate V3.2.0

## Conclusion et garde scientifique

Candidate additive `TLog_V3_2_0_Universel_Candidate_S55A.py`, 1 260 637 octets :
`eb8ed3c75e3b2fece07d8496664777f43e527691641a96f63d765aed28b97bbf`.

**Jamais une adoption physique.** Cette version de l'outil, entièrement autonome et lisible, est un candidat logiciel fondé sur la V3.1.0 gelée ; la V4.4.2 originale n'est ni modifiée ni promue. S55-A ne valide ni la C5, ni le seuil universel 4, ni l'exposant logarithmique, ni une phase, ni une intervention ou une rupture. Les campagnes scientifiques B–F et leurs résultats restent séparées. Les 29 champs et les deux textes théoriques sont inchangés. Le test de correction numérique V4.4.2 (plafond de D2) n'est pas importé.

## Changements et traçabilité

Parent V3.1.0 exact SHA-256 `d147db35c3ae44609d1c4682f2b4e6dade9c9ac4eb30ce4386dd6f1b9473369f`. Source V4.4.2 auditée et non fusionnée SHA-256 `357faf54220aa23e2df7cd39c7d0b8450417b5480a92149329f1bc4ac7e8b98e`. Les scripts de compilation additive et le bloc source ajouté sont archivés hors du monolithe ; la candidate finale ne nécessite aucun de ces scripts pour fonctionner.

| Défaut ou risque observé | Modification délimitée |
|---|---|
| V4.4.2 prétend sceller une section 15 qui échappe au manifeste | 17 sections effectivement scellées, plus empreinte canonique de **tous les octets** (en neutralisant uniquement les 64 chiffres autoréférents du champ SHA). Toute écriture hors marqueur aussi détectée. |
| Nouvelle route susceptible d'écraser l'entrée | Deux nouvelles routes utilisent la protection de chemins V3.1 et écriture JSON atomique; même chemin, alias physique, lien symbolique ou alias du source refusés. Aucun changement des routes historiques à cet égard. |
| Jitter de nuage constant ou substitution TwoNN/LB/PCA | Nuage représenté qualifié sans bruit frais. Géométrie explicite native commune, données non finies refusées sans compaction, refus/minorité du support, statut et valeur distincts. Aucun remplacement par une autre dimension. |
| Mauvais couplage de listes de nuls non appariés | Chaque tirage garde son indice, tuple de trois valeurs et trois statuts. Aucun p du spread conjoint s'il manque un seul tuple ou la référence observée. Déclaration IID explicite requise pour tirer des permutations. |
| Pondérations ignorées / référence calibrée d'office | Les options `--d-crit-w`, `--w-n`, `--w-d`, `--n-value` et `--n-kind` sont propagées au calcul et au JSON. La formule théorique référence 4 reste affichée séparément. Pas de poids implicite. |
| Coupure à l'intérieur d'un ex æquo | Réutilisation de la coupure entre niveaux distincts, canonisation des observations dans chaque niveau. Statistiques descriptives de location et dispersion séparées. Permutation uniquement en cas de déclaration IID ; Holm sur deux hypothèses, résolution Monte-Carlo affichée et abstention lorsque insuffisante. |
| Promoteur causal L1–L5 et faux RDD ; multi-pics confond pente et rupture | Pas de transfert de ces mécanismes. Le nouvel axe mesure une **association statistique à une coupure**, pas un changement temporel, un effet interventionnel ou une transition physique. |
| Pseudo-temps, C4/C5 fabriquées dans un nuage | Le nuage est explicitement non ordonné ; la nouvelle vue à trois descripteurs n'est pas une batterie de 29 champs, ni toutes les C1–C4. Les voies historiques séparées restent disponibles et leur sémantique ne change pas. |

Sur les 16 sections historiques, **13 sont identiques à l'octet près**. Seules 01 (version), 08 (intégrité/provenance), 10 (aide/inventaire) diffèrent. Les sections numériques, F3 et 07B gelée sont exactes. La 17e section, 15, est une extension statique scellée. Le champ de version du monolithe est `3.2.0-candidate-s55a` ; les noms historiques d'outils et les versions de leurs moteurs sont conservés dans leurs blocs par compatibilité.

Le sceau canonique est `a8f8c1912185299ae4d01ee84143d57032c2e9bfdc17e50c220621d08ac847e7`. **Il ne s'agit pas d'une signature d'auteur** : un éditeur peut recalculer les empreintes internes. Comparer le SHA brut ci-dessus au manifeste externe avant exécution. Une copie modifiée, même un commentaire, est volontairement rejetée. Le scellement n'oblige pas à exécuter un fichier non fiable pour en vérifier l'authenticité.

## Résultats logiciels mesurés

Exécution entière `--selftest-all` : code retour 0 ; natifs 49/49 ; rapides 26/26 ; F3 9/9 ; intégration S46 6/6 ; garde LB S47 5/5 ; métadonnées D1 S51 6/6. **101/101 contrôles historiques**, puis 6/6 nouveaux smoke tests, soit **107/107**. Des avertissements de cache police/Matplotlib ont été conservés dans le log (répertoire de cache non inscriptible) ; ils n'affectent pas la réussite des tests, aucune installation ni changement de dépendance.

Suite indépendante : **65/65 par passage** (semence 550101, deux exécutions complètes, toutes deux code retour 0, résultats JSON identiques à l’octet près). Les comparaisons des batteries natives et F3, sur quatre séries sentinelles de 144 points, reproduisent les sorties historiques exactes ; les deux textes et inventaires sont exacts. Il s'agit de contrôles de logiciel ciblés, pas d'un échantillon d'expériences validant la physique.

- Empreintes : rejet de trois copies altérées (section ajoutée modifiée, commentaire inter-section, append hors marqueurs) et succès de la copie non modifiée.
- Géométrie : nuage entièrement constant de 100×3 refusé sans dimension ; grille régulière TwoNN refusée (pas de remplacement par LB/PCA95), pondération requérant cette valeur indisponible. Sur un nuage gaussien ordinaire de 128×3, TwoNN 3,197447, LB 3,156094, PCA95=3 ; invariances globales des unités à 10^-200 et permutation des lignes sur ce témoin. Standardisation par colonnes testée séparément.
- Support nul : 39 tuples appariés qualifiés sur le témoin gaussien, rang Monte-Carlo recompté 33, p=34/40=.85 (simple vérification du calcul, pas une étude de puissance). Sur grille dégénérée le p est absent. Un test d'injection force exprès un champ absent dans le deuxième tirage : le p conjoint reste absent et les neuf tirages sont préservés.
- Ex æquo : deux groupes équilibrés avec autant de 0 que de 1. Coupure unique réellement admissible, scores nuls et p=1. **32/32 permutations de lignes** ont un résultat JSON intégralement identique, y compris les tirages. Aucun résultat de coupure à l'intérieur d'un groupe.
- CLI : permutations sans déclaration IID, doublons de colonnes, paramètre invalide/inconnu, support insuffisant, vecteur mal aligné et budget invalide refusés. Alias direct, hardlink d'entrée, symlink d'entrée, source et hardlink du source refusés ; empreintes d'entrée/source inchangées. Lecture NPY avec paramètres effectifs, CSV et ligne blanche préservée ; sorties strictes JSON sans résidu temporaire. Recalcul indépendant des p et Holm(2) ; avec B=19, résolution initiale Holm insuffisante à .05 et décision absente.

La suite n'autorise pas de conclusion physique universelle, de limite causale ou de seuil optimal. L'absence d'une estimation n'est jamais transformée en preuve de nul ni en valeur zéro.

## Migration / exécution

Un fichier .py seul ; Python 3.10+, NumPy/SciPy. Les dépendances historiques facultatives restent nécessaires si l'on invoque le moteur legacy. Pas de téléchargement ou exécution dynamique. Sur Windows PowerShell, remplacer `python3` par `python` si nécessaire, préserver les octets LF du fichier pour le sceau.

```sh
python TLog_V3_2_0_Universel_Candidate_S55A.py --verify
python TLog_V3_2_0_Universel_Candidate_S55A.py --capabilities
python TLog_V3_2_0_Universel_Candidate_S55A.py --selftest-all
# Descripteurs géométriques du nuage, pas de temps inventé :
python TLog_V3_2_0_Universel_Candidate_S55A.py --s55-spectrum \
  --input nuage.csv --columns A,B,C --metric standardized \
  --d-crit-w 4 --w-n 1 --output rapport_nuage.json
# La pondération ci-dessous est explicitement exploratoire (ordre TwoNN,LB,PCA95) :
python TLog_V3_2_0_Universel_Candidate_S55A.py --s55-spectrum \
  --input nuage.csv --columns A,B,C --w-d 1,2,3 \
  --w-n 2 --d-crit-w 3 --n-value 1000 --n-kind physical_size --output variantes.json
# Association à une coupure de l'axe — descriptif par défaut :
python TLog_V3_2_0_Universel_Candidate_S55A.py --s55-axis \
  --input tableau.csv --control A --target B --output rapport_axe.json
# Ajouter uniquement si IID justifiée indépendamment des données :
python TLog_V3_2_0_Universel_Candidate_S55A.py --s55-axis \
  --input tableau.csv --control A --target B --n-null 99 --exchangeability iid --seed 55 \
  --output rapport_axe_nul.json
```

La liste de colonnes géométriques est obligatoire et explicitement numérique (exclure les identifiants et catégories). Chaque mode accepte CSV ou NPY par les contrats S46 : pour NPY, noms x1, x2… Pas d'imputation, pas de ligne fusionnée. `--metric global` préserve les rapports d'échelle via un facteur global ; `standardized` est un autre contrat d'observation. Pour `--n-value`, la signification est à déclarer (`physical_size`, `effective_size_declared` ou `user_declared`), jamais vérifiée ou déduite de la longueur. Sans poids, aucun composite pondéré ; avec poids, la moyenne pondérée reste un indicateur de représentation déterministe, non la triangulation théorique. PCA95 n'est pas un estimateur de dimension locale et le spread brut ne constitue pas une échelle universelle de contradiction. Les permutations de colonnes testent uniquement la distribution combinée sous un modèle IID des lignes et indépendance des colonnes ; validité de cette hypothèse non établie. Le nombre de tests réels ne s'accroît pas en calculant plusieurs fonctions des mêmes descripteurs.

Les anciennes voies natives/F3/legacy restent accessibles via leurs options habituelles. Les nouveaux modes V4.4.2 (`--tension-spectrum`, classifications « intervention/rupture/C5 » etc.) ne sont **pas** importés et les options non prises en charge ne sont pas silencieusement ignorées.

## Reproduction indépendante

Le protocole logiciel initial est `PROTOCOL_S55_A.md` (empreinte dans `PROTOCOL.sha256`). L'environnement mesuré est dans `ENVIRONMENT.json`. Les tests sont séparés du monolithe, hormis les petits smoke tests annoncés.

```sh
# Prérequis : référence V3.1.0 exacte dans baseline.py, SHA d147db35…3369f
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python build_candidate.py --baseline baseline.py --layer section15_s55.py --out rebuilt.py
cmp rebuilt.py TLog_V3_2_0_Universel_Candidate_S55A.py
python test_s55_a.py --baseline baseline.py --candidate TLog_V3_2_0_Universel_Candidate_S55A.py --output audit_replay.json
cmp audit_replay.json independent_1.json
```

Le générateur a été rejoué en Python optimisé `-O` et restitue les octets exacts. Les invariances sont observées seulement sur les témoins donnés et sur l'environnement de calcul disponible ; pas de promesse d'égalité de flottants cross-architecture. Le contrôle de chemins est une protection d'identité et une écriture atomique du fichier de sortie, pas une isolation contre un autre processus hostile qui modifie les répertoires simultanément. Aucun lancement CI AMD distant en A.
