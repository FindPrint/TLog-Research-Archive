# S83-V scientifique — revue ciblée indépendante de B, C, E et du périmètre D

**Périmètre :** revue par un constructeur d'un autre sous-banc (A), sans prétendre à l'indépendance de l'auto-vérification A. Contrastes B/C vérifiés sur fichiers déjà réservés puis ouverts après gel, sans réentraîner, créer de nouvelle réserve ni corriger les résultats. E réétabli par équations rationnelles indépendantes. Pour D, les vérifications techniques complètes indépendantes sont celles de l'archive V_software; la revue présente vérifie l'identité et la frontière scientifique du rapport, pas une seconde validation de la candidate. Cette archive ne contient aucun champ de vérité individuel tiers, aucune donnée brute de terrain, ni modèle ou signal individuel de C.

## C — Usure physique mesurée, détrendage sur un même site

Source officielle de la NASA : [catalogue Milling Wear](https://data.nasa.gov/dataset/milling-wear) et [PCoE Datasets](https://www.nasa.gov/ames/intelligent-systems/pcoe/datasets/), auteurs A. Agogino et K. Goebel (2007), UC Berkeley BEST Lab, donnée instrumentale non humaine. Archive officielle `https://data.nasa.gov/docs/legacy/mill.zip` SHA256 `de9c8685cb0e07b4f39459dc282b49192a3ad660e9577ff99b68dc9994e35d27`, CRC et deux fichiers MAT/PDF exacts. Relecture indépendante de tous les 167 couples uniques cas/coupe du MAT, sans publier les valeurs VB. 527 fichiers de provenance (`SOURCES*`) et Markdown dans le parent S82 ont été cherchés pour nom/URL NASA Milling et mill.zip, zéro correspondance. La nouveauté est donc à l'échelle du catalogue et des documents consultés, non de toute la littérature ni de tout ancien contenu binaire du dépôt.

Droits : la fiche publique NASA affiche `other-license-specified` et sa métadonnée de licence renvoie génériquement à `https://www.usa.gov/government-works`. Le jeu est **fourni par un tiers universitaire**, UC Berkeley BEST Lab : ce lien ne suffit pas à établir une licence explicite des fichiers tiers. Le catalogue PCoE demande l'attribution à la NASA et aux donateurs. La non-redistribution des fichiers bruts et des valeurs individuelles VB est donc la politique prudente retenue. Les droits, l'attribution et la source officielle sont distincts d'une certification juridique du contenu. Les informations dérivées publiées ne sont pas une anonymisation et une suppression de la clé `vb_mm` n'est pas une garantie de non-reconstruction théorique par agrégats/modèles; ne jamais appeler cette projection une garantie d'absence de fuite au sens cryptographique. Les données ne sont pas personnelles. Pour des vérifications de reproduction exactes, télécharger les sources officielles et les traiter localement, pas lever le retrait des cibles individuelles.

**13 443 assertions indépendantes vérifiées.** Le script `review_C.py` recalcule l'alignement case-run/labels mesurés ou manquants, les scores de chaque branche, les pertes appariées, six IC bootstrap à 20 000 tirages, tests exacts des 256 permutations de signes **sur huit moyennes de cas**, Holm et décision d'adoption. Vérification des paires secondaires sans leur attribuer une porte. Les tableaux JSON de V ne contiennent que les agrégats, dénominateurs et vérifications.

| Compte | DEV | HELD |
|---|---:|---:|
| Cas/inserts | 8 | 8 |
| Coupes | 73 | 94 |
| Cibles VB mesurées | 66 | 80 |
| Support micro qualifié | 73 | 94 |
| Support macro qualifié (4 coupes contiguës) | 45 | 67 |
| Batteries F3 (deux canaux, deux représentations) | 292 | 376 |
| Branches-modèles scorées | 38 | 38 |

Tous les refus et cibles absentes sont gardés. Les huit cas réservés sont de nouveaux inserts sous les mêmes huit conditions, une seule machine/un site ; ne pas utiliser chaque coupe comme un cas indépendant et ne pas présenter ce test comme réplication multidomaine. Le terme RAW signifie les valeurs livrées, certaines déjà filtrées par le constructeur. Les références VB sont mesurées après coupe et la fenêtre des signaux précède cette mesure, donc estimation de l'état d'usure de la coupe présente, **pas prévision de la trajectoire future ni diagnostic causal**.

| Comparaison HELD (8 cas communs) | MAE réf → candidat mm | Gain | Holm | Porte |
|---|---:|---:|---:|---|
| Ridge RAW vs BASE | .148625 → .122342 | +.026282 | .046875 | oui |
| Ridge RESID vs RAW | .122342 → .126221 | −.003878 | 1 | non |
| Ridge PAIR vs RAW | .122342 → .147850 | −.025508 | 1 | non |
| ET RAW vs BASE | .165479 → .140811 | +.024668 | .15625 | non |
| ET RESID vs RAW | .140811 → .143697 | −.002886 | 1 | non |
| ET PAIR vs RAW | .140811 → .142118 | −.001307 | 1 | non |

**1/6 porte, sur la mesure brute vs métadonnées avec Ridge uniquement.** Aucun modèle de détrendage ne franchit la porte dans les deux familles d'apprentissage, ni même séparément dans ces quatre contrastes. Les extensions macro/F3 demeurent descriptives. Cette expérience ne calibre aucune dimension physique et n'établit pas une échelle de C1–C8. C'est une falsification pertinente de la prétention à un bénéfice universel du retrait de tendance.

Les quatre projections publiques `dev/held` × `measurements/predictions` ont été comparées champ pour champ à leurs sources : seules les clés directes `vb_mm` disparaissent, pas les statuts, mesures dérivées, prédictions ou refus. Les figures de trajectoires publiques doivent montrer les prédictions, pas les mesures VB exactes. La figure de trajectoire complète, documents et données originales restent exclues. Le vérificateur d'archive final contrôle aussi cette liste de fichiers.

## E — 8 témoins exacts de séparation brut/tendance/résidu

**82 assertions indépendantes, 8/8 témoins.** Équations normales rationnelles au lieu de la méthode centrée d'origine ; projection directe `I−11ᵀ/n−(t−t̄)(t−t̄)ᵀ/Σ(t−t̄)²` plutôt que de réajuster les vecteurs de base. La reconstruction est exacte, une rampe physique et un biais de capteur peuvent être observés identiquement et résidu nul. Un suffixe peut déplacer une tendance rétrospective passée de 18103/330≈54,86, tandis que l'ajustement strictement passé reste identique. Les mêmes valeurs avec lacunes dans l'axe donnent une pente 9/17 au lieu de 1. La trace de projection résiduelle est 6 pour 8 bruits iid et un fit affine rétrospectif de rang 2; les éléments de matrice sont symétriques/idempotents tous vérifiés. Après un saut persistant de 10, le résidu causal revient à 0 sans retour du système. Les pentes opposées ±62/21 donnent exactement le même résidu. Transformation déclarée de l'unité d'axe et de signal donne 31/2100. Aucun de ces témoins ne constitue une preuve empirique ou une justification d'une loi physique.

## D — Qualification de l'architecture technique

Le fichier autonome V3.3.0 candidate S83 a 855 901 octets, SHA256 `84c16c692388d04fad579948d0175fc4196bce2de90a50ff9f64230eda9bfbb3`, conforme à `build_audit.json` et `verify.json`. V3.2.7 et les textes théoriques originaux demeurent intacts. Les 328/331 fonctions historiques de premier niveau inchangées et les trois classes donnent 331/334 définitions préservées ; main, manifest et capabilities portent les seuls changements de fonctions historiques. Les nouvelles routes explicites sont opt-in (`--detrend`, `--calibrate-flow`), sans chaîne de substitution de l'ancien moteur. La section 21 conserve mesures brutes, tendance/résidu, slots et support commun, analyse séparée et nuls déclarés sans génération de verdicts. La section 22 ajuste une forme normale scalaire sur étalons indépendants déclarés et vérifie des groupes HOLDOUT avec critères définis. Elle ne dérive D ni d'une moyenne inter-ancres ni d'une tension calculée sur les mêmes mesures; aucune prétention de généralisation à tous couplages. L'absence d'un modèle d'erreur explicite sur l'ancre et d'un intervalle calibré de la cible est signalée. **Ne pas confondre cette validation logicielle avec une intégration validée du détecteur/intervention-proxy S83-A ou d'un résultat physique.** H8 et toutes les campagnes restent séparés. Les contrôles 195 natifs/extensions, 69 ciblés, 27 CLI historiques et 128 de la revue V_software se recouvrent potentiellement; ne les additionner ni comme groupes ni comme preuve de calibration universelle.

## B — Détendance causale prospective, 29 champs, seuils et warmup

**5 119 assertions indépendantes** : 108 groupes DEV et 108 HELD (9 familles ×12), 48 CAL négatifs, 24 DEV-null, 48 CAL-null, 64 HELD-null. Les 44 064 probabilités HELD des 408 modèles sont présentes, finies et dans [0,1] ; la revue recalcule 408 Brier, les comptes d'alarmes, 5 IC, p-values de permutation sur les **moyennes signées par groupe**, Holm et sept portes. Il ne s'agit pas de recalculer chaque inférence du modèle : cette vérification plus profonde relève de l'audit B. Les supports analytiques sont 80/144/208 valeurs commençant au slot 32. Ne pas confondre 9 orientations avec 9 groupes indépendants. Les combinaisons dont la cible précède la fenêtre sont rétrospectives, et la diagonale est de la détection, non une prédiction avant un événement.

| Porte primaire Brier, méso→méso | n | Gain | p Holm | Décision |
|---|---:|---:|---:|---|
| G1 raw+29 vs raw simple | 108 | +.034354 | .4395 | non |
| G2 résidu robuste+29 vs raw+29 | 108 | −.001779 | 1 | non |
| G3 paire robuste+29 vs résidu robuste+29 (PH_level et PH_trend survenus) | **16** | +.013984 | 1 | non |
| G4 paire robuste+29 vs raw+29 | 108 | −.042882 | 1 | non |
| G5 paire OLS+29 vs raw+29 | 108 | −.046118 | 1 | non |

Les 16 groupes G3 sont 8 changements physiques de niveau et 8 de tendance déjà survenus. Le texte préfixé exige une amélioration positive dans les deux sous-groupes, alors que le code partagé accepte des gains nuls `>=0`. Cette différence ne change aucune décision : PH_level est négatif (−.063120). Le script de revue vérifie la règle stricte et la règle gelée, avec décisions identiques. G2 dégrade PH_trend déjà survenu (−.181783). Le test de signes est correctement normalisé par n; l'erreur de sommes contre moyenne de S82-D ne se répète pas.

G6, unique succès : au seuil calibré CAL, INST_trend déjà survenu 1→0 fausse alerte sur **8** (FPR .125→0) et détection physique 12→16 sur **40**. Toutefois les fausses alertes globales restent **7/68** pour raw+29 et résidu robuste+29 (10,29%, Wilson haut .19758). Les 40 positifs sont des transitions physiques déjà survenues, pas des prédictions prospectives d'événements inconnus. Il s'agit d'un succès descriptif local à population finie, pas preuve d'une meilleure prédiction universelle. G7 échoue : 5/64 nuls alertent (Wilson haut .17020). Les 24 paires d'alias fournissent des observations égales et des vérités physiques/instrumentales distinctes ; les drapeaux de prédiction identique et hash d'observation partagé sont confirmés. La seule archive de prédiction commune ne permet pas de refaire deux inférences indépendantes sans exécuter B, ce que l'audit plus approfondi couvre. Le mécanisme causal n'est donc pas identifié par le flux seul.

**Contrôle warmup séparé :** le calcul causal de tendance/résidu utilise 32 points d'historique additionnels aux supports analysés [32,end), alors que le comparateur raw principal ne les utilise pas. Le protocole auxiliaire a été ajouté après DEV principal, explicitement avant HELD, avec gel indépendant. Il réemploie les 108 DEV et 48 CAL déjà gelés, aucune graine supplémentaire; 18 modèles sur les mêmes acquisitions totales [0,end). Ce n'est pas une modification de la question principale, seulement une sensibilité de comparabilité : 32 points supplémentaires pour le calcul brut, pas de mesure physique supplémentaire par rapport au détrendage.

| Méso→méso, HELD | Brier (108) | TP/40 | FP/68 |
|---|---:|---:|---:|
| raw simple [32,176) | .242617 | 6 | 10 |
| raw+29 [32,176) | .208263 | 12 | 7 |
| résidu robuste+29 [32,176) | .210042 | 16 | 7 |
| raw complet simple [0,176) (supplément) | .242905 | 8 | 9 |
| **raw complet+29 [0,176) (supplément)** | **.168690** | **17** | **6** |

Le brut complet enrichi est meilleur sur ce contraste descriptif agrégé ; il dépasse notamment le résidu robuste en Brier et les deux comptes d'alarme. Cette observation nuance fortement l'interprétation pratique de G6 mais **ne change pas la décision gelée des sept portes** (aucun critère nouveau, aucune sélection de méthode après consultation). La comparaison doit conserver acquisition, support d'analyse, horizon, cadence et mode de traitement. 1/7 porte et aucune adoption scientifique. Préserver le flux original, sa tendance, son résidu et les mêmes transformations du nul (C7), avec C8 d'observabilité/support et avertissement que la suppression de tendance peut effacer une vraie dynamique. Les pentes observées ne disent pas quelle partie est vraie ou instrumentale.

## Intégrité de la projection C et reproduction de la revue

Le ZIP public C final (`S83_C_Milling_Detrend_Public.zip`) a 2 810 560 octets, SHA-256 `666f641ba2e5959a787c9aa0ba6692abc48eb95f04bf04ed27e0fc974205c71b`, 28 entrées et 27 hashes internes conformes; CRC valide, pas de fichiers MAT/PDF/ZIP brut ni de figure de trajectoires VB exactes. Les 11 JSON sont exempts de clé directe `vb_mm`. Les manifests pré-protocole/fit historique de C restent ceux des données d'origine (avant projection) : sur le ZIP public ne pas les comparer directement aux quatre fichiers expurgés aux noms différents ; la reproduction officielle remet les données privées locales à leur forme originale. L'expurgation est de publication, pas une modification du test ni du fit. Source et projections restent contrôlables sans copier les données de vérité dans V.

Scripts indépendants (organisation d'origine `s83/{B,C,D,E,V_science,root/parent}`) :

- `python V_science/review_B.py` lit les sorties B et supplément déjà ouvertes. Les fichiers B sont synthétiques et redistribuables.
- `python V_science/review_C.py --parent chemin_vers_parent_S82` lit les résultats originaux C générés localement par `C/reproduire.sh` à partir du jeu officiel. Il faut reconstituer les noms `dev/`, `held/`, `raw/` et `public_stage/` à partir du rejeu et de la projection (exécuter dans une copie, jamais en écrasant les preuves d'origine). Ce script ne livre que des agrégats, pas les VB sources. Le contrôle de nouveauté est borné aux fichiers explicitement consultés du parent.
- `python V_science/review_E.py` reproduit les huit témoins rationnels.
- `python V_science/check_C_public_D_scope.py` relit l'archive publique C finale et l'identité/périmètre déclaratif du fichier D. Pas d'exécution de code tiers ou de fichier de modèle.

Les 18 644 assertions (B 5 119, C 13 443, E 82) ne sont pas des groupes indépendants ; elles vérifient les calculs archivés et les limites. La revue D porte sur le périmètre, notant l'existence de l'audit logiciel V distinct. Aucune réserve consommée, aucun code de monolithe modifié, aucune promotion du modèle physique.
