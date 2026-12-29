# S92-A — Interactions entre flux avec axe, cible et contrôle déclarés
Monolithe V3.4.0 candidate R2 inchangé, SHA e2c0f1ebe919289b0b6181ff8053d2b48c5aff1886beab94c251ea8d2e64666e. Données synthétiques exclusivement. Ce banc étudie la prévision **prospective**, jamais la causalité déduite d'une corrélation. Les modèles sont des comparateurs externes séparés du moteur.

## 1. Quatre rôles et plusieurs flux : ce qui est mesuré
Deux plans d'acquisition appariés, même 5 rôles et même nombre de mesures : axe A, cible Y (histoire disponible à t), contrôle C, flux F1, second flux R (redondant) ou Q (complémentaire). A est une coordonnée observée déclarée dans le rôle d'axe de la relation, distincte des horodatages physiques. C est un contrôle expérimental déclaré, pas automatiquement un confondant ni une intervention. R est une seconde observation bruitée d'un même système F1, Q un autre canal latent, selon la famille expérimentale. Leurs identifiants d'acquisition ne prouvent pas l'indépendance informationnelle.

Horloge t physique 0..159. Les 64 unités de préchauffage sont latentes et non acquises; elles ne sont pas des observations offertes gratuitement à un plan. Les deux plans hypothétiques reçoivent 5 des 6 flux simulés ensemble ; même coût par groupe et mêmes cadences. Quand tous flux ont cadence1, chacun a 160 valeurs, coût800 ; quand C/R/Q ont cadence2, coût640 (A,Y,F1=480, C et second flux=160). Aucun rééchantillonnage, interpolation ou remplissage. Préfixe t<96 pour les batteries et le contrat de support. Prédictions sur les temps communs 96..158 quand la prochaine mesure cible existe, avec entrées au temps t et t−pas,t−2pas. La cible d'apprentissage est Y(t+pas), pas une étiquette disponible dans les prédicteurs. Le pas commun vaut 1 ou 2 unités, ce qui change la portée de la prédiction ; on n'appelle pas ces lags un effet causal au même instant.
 
Réel appel API s57_multiflux_contract de V3.4.0 R2 : joint_sets avec axis=A,target=Y,controls=[C],fluxes=[F1,R/Q], min_common_valid40, exactitude des clés et horloge déclarée, pairs=[] ; contrat évalué uniquement sur le préfixe. La qualification externe refuse une absence de support ou caution de copie/affinité/collusion d'acquisition avec la cible. Le moteur ne prétend pas qualifier la nature causale de la relation : statut DESCRIPTIVE_CONTRACT_ONLY et physical/causal NOT_ESTABLISHED. Le min40 est une condition de support, pas une preuve de suffisance statistique.

## 2. Familles et comparateurs
112 groupes DEV (16 pour chacune des sept familles), 64 CAL (32 COMMON et 32 INDEPENDENT), 232 HELD (64 nuls, 120 autres familles, 48 transferts adversariaux), plus 64 stress de support indépendants. Groupes disjoints, nouvelles graines, mêmes distributions de paramètres nulles afin d'illustrer l'échangeabilité conditionnelle ; nouvelles magnitudes/bruit dans les familles non nulles. 
- DIRECT : F1(t) contribue à Y(t+1).
- COMMON : C(t) contribue à F1(t) et Y(t+1), sans effet direct F1→Y.
- MEDIATED : F1(t) contribue à Q médiateur(t+1), qui contribue à Y(t+2).
- COLLIDER : C(t)=F1(t)+H(t) et H(t) contribue à Y(t+1); H indépendant caché. Ajuster sur C peut faire apparaître une relation F1−Y, sans lien direct.
- FEEDBACK : F1 et Y se répondent à pas discrets, pas causalité instantanée.
- INDEPENDENT : Y autorégressif et flux autonomes.
- COMPLEMENT : produit non linéaire temporel impliquant A,C,F1,Q.
- COMMON_HIDDEN et FLIP : contrôle réel non observé et contexte mesuré remplacé; inversion du signe du mécanisme conjoint, sans changement des entrées.

Ridge avec alpha2, standardisation DEV. BASE histoire Y et rôles A,C ; SINGLE ajoute F1 ; LINEAR ajoute deuxième flux ; JOINT ajoute produits jusqu'ordre4 des rôles A,C,F1,deuxième flux, tous au temps t. Modèles entraînés séparément selon expérience déclarée; on ne prétend pas reconnaître la famille inconnue. Transferts COMMON_HIDDEN/FLIP utilisent respectivement models COMMON/COMPLEMENT figés. Les erreurs MSE comparées sont sur la **même cible**, moyennées d'abord dans chaque groupe, puis entre groupes indépendants. Les contrôles de support sont évalués avant calcul. Le panel H8 pooled distinct ne reçoit pas les noms de familles.

## 3. Le vrai contrat H8 et les 29 champs
L'API h8_analyze réelle est appelée sur le préfixe de chaque canal, fenêtre micro déclarée, axe de temps/cadence et source synthétique explicites, backend F3. Chaque résultat conserve les 29 valeurs, statuts et supports. Les classes H4 historiques et H8 sont tirées du registre exact V3.4.0, aucun reclassement ad hoc. C1 confinement et C4 ralentissement sont NON_ESTIMABLE_NO_DECLARED_MEASURE ; aucun proxy n'est inventé, aucune classe physique établie. C7 interne reste NOT_REQUESTED car le score externe est une calibration statistique de groupes, indépendante des batteries ; C8 du moteur qualifie le support des valeurs, non une causalité. Les champs catégoriels sont codés séparément, masques des absences distincts, variables numériques standardisées sur DEV, aucune moyenne d'estimands. Les 29 champs sont figés à t<96 et ajoutés comme descripteurs de contexte aux modèles prospectifs. Les deux plans n'utilisent que leurs propres cinq flux. Addition et retrait de chaque champ et des classes H8 qualifiées sur le modèle pooled; résultats descriptifs sauf porte G7 sur COMP, aucune sélection de champ après HELD.
 
C7 externe : score max de 12 corrélations partielles absolues (deux plans, deux flux, trois retards) conditionnant histoire Y, A,C et autre flux. Mesures à t et passé; cible Y(t+pas) observée ultérieurement dans le test rétrospectif. Les corrélations brutes et partielles conservent leur signe et lag en unités physiques. Lag minimal = prochain pas commun (1 ou2); il ne correspond pas systématiquement à un délai de mécanisme physique lorsqu'il manque les observations intermédiaires. La calibration est empirique par groupe indépendant CAL déclarée COMMON/INDEPENDENT, rang min1/33; nul indépendant comparateur externe sur les familles non nulles. Un rejet est association conditionnelle sous ce contrat, pas un lien causal direct. Les résultats colliders sont descriptifs de cette ambiguïté. Aucune permutation qui casserait une dépendance temporelle n'est présentée comme nulle valide.

## 4. Résultats HELD — complémentarité non linéaire et contrôle du contexte
**4/7 portes opérationnelles franchies (G2,G3,G4,G6) ; G1,G5,G7 échouent ; G8 structurelle réussit.** Aucun nouveau régime ni intégration de détecteur. 

| Porte | Résultat réservé | Verdict |
|---|---|---|
| G1 SINGLE vs BASE DIRECT et FEEDBACK | DIRECT 0,68831→0,32302 (gain53,07%, IC95 MSE [.30406;.43017]) ; FEEDBACK gain relatif .0093% seulement, expansion extrême | FAIL conjoint |
| G2 COMP JOINT vs RED JOINT sur COMPLEMENT | .32658→.24005, gain 26,49%, IC [.04333;.12583] | PASS |
| G3 COMP LINEAR vs RED LINEAR sur MEDIATED | .56572→.33789, gain40,27%, IC [.17767;.28418] | PASS |
| G4 COMMON différence brute/partielle | moyenne abs .76937→.13274, réduction .63663 | PASS descriptif |
| G5 C7 null global |6/64, Wilson95 [.04368;.18983]; puissance63/72=.875 | FAIL |
| G6 garde d'observation | 64/64 stresses refusés,184/184 groupes normaux conservés | PASS |
| G7 COMP pooled H8 +29 vs base | gain relatif .29%, IC traverse zéro ; feedback explosif domine le fit | FAIL |
| G8 | 4 identités exactes + 3 contrôles rationnels common-cause complémentaires | PASS structurelle |

Les trois gains G1/G2/G3 sont en MSE de la même cible et par groupes indépendants, intervalles marginaux non corrigés globalement. La réussite des comparaisons est spécifique aux interactions construites, à données de rang valide et mécanisme stable. Elle ne prouve pas l'universalité de la formule TLog ni l'équivalence des classes H8 avec des régimes.

| Famille | COMP BASE | COMP SINGLE | COMP LINEAR | COMP JOINT | RED JOINT |
|---|---:|---:|---:|---:|---:|
| DIRECT | .68831 | .32302 | .32316 | .32009 | .32952 |
| COMMON | .31744 | .31775 | .31918 | .32376 | .32332 |
| MEDIATED | .94993 | .56707 | .33789 | .34236 | .57569 |
| COLLIDER | .52287 | .34087 | .34259 | .34691 | .34666 |
| INDEPENDENT | .12013 | .12035 | .12040 | .12140 | .12121 |
| COMPLEMENT | .30092 | .30123 | .30112 | .24005 | .32658 |
| COMMON_HIDDEN | 1.49675 | 1.67866 | 1.67538 | 1.67956 | 1.67889 |
| FLIP | .29661 | .29648 | .29629 | .50352 | .29323 |
FEEDBACK contient des amplitudes extrêmes, reportées séparément ci-dessous plutôt que présenter une moyenne trompeuse.

Le gain conjoint COMPLEMENT est particulièrement intéressant : parmi les quatre entrées A,C,F1,Q, l'effet du produit de la conjonction n'est pas bien accessible aux termes seuls. La présence du second flux Q au lieu d'une réplique de F1 aide le modèle à prévoir au coût égal, comme dans MEDIATED. MAIS la méthode apprend la forme de produits programmée et chacun des modèles principaux sait dans quel type d'expérience il est entraîné. Il ne peut pas retrouver automatiquement le mécanisme inconnu d'une nouvelle série. Sur les mêmes données, C7 bivarié à retards ne déclenche que 2/24 COMPLEMENT malgré le bénéfice prédictif du modèle conjoint : une interaction d'ordre supérieur peut rester invisible à des associations simples.

## 5. L'effet du contrôle : cause commune, médiation, collider
Ces association signées sont les moyennes par groupe de F1→Y au premier lag de mesure COMP. L'effet partiel conditionne simultanément l'histoire Y, A,C et le second flux dans trois retards. La corrélation absolue de G4 n'est pas la valeur absolue d'une moyenne signée.
| Famille | Corrélation signée brute | Partielle | Nombre d'alertes C7 |
|---|---:|---:|---:|
| COMMON | .76937 | −.02039 | 0/32 |
| COLLIDER | .01576 | −.59325 | 17/24 |
| COMMON_HIDDEN | .73109 | .64211 | 19/24 |
| MEDIATED | .55501 | .30454 | 21/24 |
| DIRECT | .77895 | .71194 | 19/24 |
| INDEPENDENT | −.04246 | −.06629 | 6/32 |
| COMPLEMENT | −.01622 | −.06069 | 2/24 |

COMMON : quand le contrôle déclaré est bien observé, la partielle moyenne signée devient très petite, et le bénéfice prédictif F1 au-delà du contrôle disparaît. Quand ce contrôle est masqué, la grande corrélation reste, et ajouter F1 à un modèle appris sous contrôle correctement mesuré dégrade la prédiction. La relation devient **plus convaincante statistiquement mais moins fiable**. COLLIDER : ajuster sur C ouvre une grande association négative et améliore même la prédiction, bien qu'aucun effet direct F1→Y ne soit programmé. Il serait erroné de déclarer une causalité à partir de cette association. MEDIATED : le médiateur Q apporte une valeur complémentaire, mais l'absence d'une mesure intermédiaire au pas physique réel interdit d'identifier le chemin dynamique. C7 calibre au maximum 12 associations par groupe, pas une vérité de médiation. FEEDBACK reçoit une alerte dans 23/24 groupes ; ce ne sont pas des preuves d'une boucle causale estimée.

FLIP conserve les entrées et inverse le signe du produit latent. Le modèle conjoint COMP entraîné sur COMPLEMENT se trompe alors davantage que la base ou RED (.50352 vs .29323), même si les contrats d'observation restent valides. Cette famille contrôlée exemplifie l'impossibilité générale de détecter un renversement caché depuis le seul support. 

Les deux familles nuls C7 sur HELD donnent COMMON0/32 et INDEPENDENT6/32. Somme6/64=9,38%, Wilson haut .18983 (cible≤.15) : échec, malgré puissance élevée sur DIRECT/FEEDBACK/MEDIATED. L'agrégation de p-values localement « faibles » aurait masqué cette défaillance. La condition d'échangeabilité est particulière aux modèles simulés, et l'échec ne doit pas être corrigé après réserve. 

## 6. C8 support conjoint et intégrité des rôles
Tous les 232 groupes HELD principaux et transferts ont un support joint préfixe qualifié dans les deux plans; 184/184 groupes primaires G6 conservés. Effectifs 116 groupes avec coût800 et 96 clés communes, 116 groupes avec coût640 et48 clés communes. Aucun accès à l'index futur par un masque à temps t. Les 64 stress indépendants sont tous refusés par la garde externe:
- 16 horloges conflictuelles : REFUSED_NO_QUALIFIED_ALIGNMENT ;
- 16 valeurs Q manquantes : REFUSED_INSUFFICIENT_COMMON_VALID_OBSERVATIONS ;
- 16 copies exactes de la cible : AVAILABLE_JOINT_SUPPORT_ONLY mais CAUTION_TARGET_COPY_CANDIDATE, refusées par garde de rôle ;
- 16 supports disjoints : REFUSED_NO_COMMON_VALID_OBSERVATIONS.
Il faut donc préserver **support joint** et **intégrité des rôles** séparément. Un support suffisant ne rend pas une copie de la cible acceptable, ni ne garantit absence de confusion ou indépendance des acquisitions. L'intégralité des contrats de préfixe et des horloges est conservée. Ces cas de défauts déclarés ne prouvent pas une détection générale des biais cachés.

## 7. Limite FEEDBACK et panel 29/H8
La boucle linéaire du générateur FEEDBACK a une partie des paramètres hors stabilité (matrice de coefficients dont rayon spectral peut dépasser 1). Les observations sont finies mais à très grande amplitude : max |Y| par groupes DEV de 4,03×10⁷ à 3,05×10¹³ ; HELD de 1,25×10⁵ à 6,27×10¹⁴. Il ne s'agit pas d'une instabilité du moteur V3.4.0 ni d'une singularité physique démontrée. C'est une limite importante du modèle synthétique gelé, qui ne contient pas ici de garde de stabilité ni normalisation par amplitude de la cible. Le MSE COMP BASE est 7,6836076×10²⁶, SINGLE 7,6828958×10²⁶, gain relatif .00009265 (<.15), alors que DIRECT passe. G1 échoue. Les coefficients explosifs sont volontairement conservés. Ne pas interpréter la MSE agrégée comme preuve d'une qualité prédictive en boucle stable.
 
Le modèle pooled H8 BASE et +29 est entraîné sur tous les groupes DEV, donc dominé par les valeurs de feedback très grandes. Sur HELD, COMP pooled 1,0442658×10²⁶→1,0412319×10²⁶, gain relatif .002905, IC95 du gain [−1,04108×10²³ ; 1,08506×10²⁴]. G7 échoue et le banc ne constitue **pas un test propre de l'apport des champs dans les familles stables**. Sensibilité descriptive post-HELD, en excluant le feedback de l'évaluation mais SANS refit (ne change aucun verdict) : sur autres familles principales, MSE COMP base 4,51223×10²⁰, +29 3,28528×10²², RED base 2,90855×10²⁰, +29 1,74496×10²². Le fit reste contaminé; supprimer uniquement les groupes de test ne suffit pas. Toutes les ablations par individuel et classes restent dans les résultats, **aucune** sélection du meilleur champ. Une nouvelle réserve avec boucle stable préqualifiée et échelles comparables est nécessaire. Ne pas remplacer silencieusement cette réserve par une version corrigée.

H8 est utilisé tel quel, et C1/C4 demeurent non estimables faute d'observables directs déclarés. L'expérience démontre une condition de complémentarité des flux sous plusieurs modèles, pas une nouvelle classe physique de TLog. Le G8 structurel et l'annexe rationnelle pré-HELD établissent séparément les contre-exemples de cause commune, collider, inversion de relation, alias de cadence et copie affine. Les rôles déclarés servent avant tout à distinguer ce qu'on mesure et ce qu'on croit mesurer.

## 8. Audit numérique et portée du rejeu
Rejeu ciblé déterministe préfixé avant HELD : six groupes DEV/CAL/HELD régénérés à l'octet avec API multiflux et H8 réelles, empreintes dans REPLAY.json. Le rejeu n'est pas un deuxième calcul complet de tous les fits ni de toutes les batteries. Le programme complet, les modèles et la réserve permettent une reproduction intégrale ultérieure.
 
Audit : l'audit pré-gelé a échoué à la tolérance absolue de MSE sur les amplitudes FEEDBACK, et l'audit R1 (tolérance relative) a échoué à la comparaison de score partiel avec un autre projecteur pseudo-inverse. Ces traces restent conservées. L'audit R2 indépendant reconstruit les mêmes lignes et coefficients, utilise le solveur de moindres carrés du protocole pour le score, et conserve en plus le résultat alternatif par pseudo-inverse, sans modifier les calculs scientifiques ni critères. 472 groupes avec stress, 944 contrats, 70 992 champs, 87 232 prédictions principales (écart relatif max 6,40×10⁻¹²) et échantillon déterministe de 174 464 résultats de prédictions panel (écart MSE relatif 7,92×10⁻¹⁵), les 232 rangs HELD exacts avec le solveur gelé (écart max du score 4,44×10⁻¹⁶). **Sensibilité numérique indépendante :** le projecteur pseudo-inverse alternatif donne 24 écarts de score >10⁻¹⁰, tous FEEDBACK, écart maximum .47238 ; held_FEEDBACK_7 passe de p2/33 à p1/33, une alerte change. Les nuls ne changent pas et G5 reste négatif. Ne pas cacher cette différence sous le qualificatif « exact » : le rejeu de l'algorithme gelé est exact sur les rangs, mais l'accord inter-solveurs est insuffisant pour valider C7 sur flux explosifs. Avant généralisation, il faut qualification numérique de la dynamique et tests indépendants de conditionnement.
 
**Bilan :** les rôles déclarés donnent une meilleure délimitation de ce que l'on connaît : un même ensemble d'axe, cible, contrôle et flux peut être prédictivement complémentaire, causalement ambigu, numériquement mal conditionné ou hors support. La structure conjointe a ici un intérêt local et falsifiable, mais aucune adoption comme théorie universelle. Tous les résultats négatifs, supports, coûts, sorties brutes, essais échoués d'audit et données synthétiques sont conservés.
