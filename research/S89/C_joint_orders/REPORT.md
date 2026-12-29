# S89-C – Rôles simultanés, interactions continues et observabilité
**5/6 portes statistiques/opérationnelles franchies (G1,G2,G3,G4,G6) ; C7 échoue ; G7 structurelle réussit.** Les comparaisons individuelles ne sont pas une validation physique. Le monolithe V3.3.0 reste intact ; étude exclusivement synthétique sans données humaines.

## 1. Contrat expérimental
1 408 groupes indépendants DEV et 1 408 HELD, 128 pour chacune des onze familles contrôlées (linéaire, interactions d'ordre 2,3,4,5, mélangée, contexte rare, cause commune, renversement caché, deux mécanismes de sélection collider). Chaque groupe consomme 7 × 48 tentatives scalaires : A axe, U commande, F1/F2/F3 flux, Z contexte déclaré, W variable auxiliaire/collider. Chaque rôle contient des mesures continues bruitées et corrélées dans le temps. Le modèle reçoit les cinq moyennes de ses flux (ou sous-ensemble explicitement déclaré), sans moyenner des estimands. La cible probabiliste Y est tirée après la génération des causes latentes de groupe et n'entre pas dans les mesures des prédicteurs. Le budget est identique pour les modèles, y compris lorsqu'un rôle n'est pas employé ; masquage n'est pas acquisition gratuite. Les familles ont des modèles entraînés séparément parce qu'elles sont des expérimentations connues : aucun modèle ne doit reconnaître un domaine ou une famille inconnue ici. En HELD, nouvelles graines, magnitudes continues, bruit/spectre et sélection changés.
 
Le terme simultané d'ordre k est un produit de k rôles distincts, pas un chemin causal. BASE utilise A seulement, LINEAR les cinq rôles simples, PAIR tous termes jusqu'à ordre 2, JOINT tous les 31 produits des cinq rôles jusqu'à cinq, CONTEXT ajoute Z et ses interactions, COLLIDER ajoute W et interactions de W avec les rôles simples. ORACLELESS est exactement CONTEXT, une redondance de nom conservée dans le script et les sorties gelées ; il ne constitue pas un modèle distinct. Les facteurs continus sont de signes équilibrés en moyenne et d'amplitudes aléatoires, le lien avec Y est logistique et probabiliste. L'entraînement LR et la standardisation sont gelés uniquement sur DEV.
 
## 2. Structure conjointe, ordre 2–5 (Brier plus petit meilleur)
| Famille | BASE | LINEAR | PAIR | JOINT | CONTEXT | COLLIDER |
|---|---:|---:|---:|---:|---:|---:|
| linéaire | .02518 | .02845 | .03160 | .03845 | .07402 | .05868 |
| paire | .25235 | .26277 | .04087 | .04148 | .04795 | .05715 |
| triplet | .24963 | .24751 | .26202 | .05975 | .07307 | .07730 |
| ordre 4 | .25229 | .24351 | .26196 | .03815 | .05486 | .05013 |
| ordre 5 | .24788 | .25896 | .26756 | .09189 | .12566 | .12398 |
| mixte | .22140 | .21911 | .17496 | .11601 | .15097 | .15662 |
| rare | .14521 | .14835 | .15944 | .16215 | .06462 | .06956 |
| cause commune | .03849 | .05055 | .06008 | .08953 | .11939 | .07405 |
| collider non sélectionné | .26310 | .27010 | .28277 | .30041 | .31227 | .12799 |
| collider sélectionné | .03359 | .03414 | .03895 | .05450 | .06329 | .06362 |
| flip caché | .25069 | .25240 | .71851 | .71678 | .70867 | .71566 |

Les cinq duels préspécifiés utilisent 10 000 bootstrap par groupes indépendants :
- G1 JOINT vs PAIR pour ordre 3, gain Brier .20227 (IC95 [.15593;.24809]), ordre 4 .22382 ([.18521;.26130]), ordre 5 .17567 ([.13629;.21344]) ; seuil .03, **PASS** sur trois.
- G2 PAIR vs LINEAR sur interaction de deux : gain .22190 ([.19398;.24628]), **PASS**.
- G3 contexte rare mesuré : CONTEXT vs JOINT .09753 ([.05896;.13639]), **PASS** (seuil .015).
- G4 JOINT vs LINEAR sur linéaire : perte supplémentaire .01000, marge descriptive ≤.025, **PASS**. Aucune non-infériorité statistique n'est démontrée.
- G5 contrôle des nuls : **FAIL** (voir section 4).
- G6 garde observation : **PASS** (voir section 5).
- G7 306 identités/témoins exacts : **PASS structurelle**, ne compte pas comme validation empirique.

Les intervalles des cinq duels sont marginaux et non une correction globale de multiplicité sur ces duels. G1 était un critère d'intersection sur les trois comparaisons, non une sélection du meilleur ordre après les résultats. La causalité n'est pas identifiée par ces performances. Les interactions véritables sont programmées dans cette simulation ; ce succès est la conséquence attendue de variables de départ indépendantes et du produit joint suffisamment représenté par la base de modèle. Ce n'est pas une découverte universelle de structure ni un avantage des 29 estimateurs. Le modèle JOINT est moins pertinent que PAIR quand l'ordre exact est deux et moins pertinent que BASE sur linéaire.

## 3. Contexte rare, cause commune et collision
La règle rare Y dépend du signe de A×Z. Le contexte déclaré est une variable mesurée distincte (acquise aussi pour les modèles qui la masquent). Dans 16 groupes HELD rares Z=-1, le Brier JOINT sans Z est .73501, CONTEXT .12937. Hors contexte rare (112 groupes), .08031→.05537. Le sous-groupe rare est petit et le gain n'est pas un droit de généralisation à d'autres contextes.
 
La cause commune H et les deux familles collider donnent des exemples de dissociation entre prédiction et explication. Pour les deux colliders, H cause Y, A n'a pas de rôle causal vers Y, et W recueille le mélange A+H+bruit avant Y. La population non sélectionnée a A,H indépendants. Le deuxième groupe est sélectionné sur |A+H| petit avant tirage de Y. Corrélations HELD calculées sur variables latentes de contrôle, **hors modèles** :
| Famille | corr(A,H) | corr(A,Y) | corr(H,Y) |
|---|---:|---:|---:|
| Cause commune, A mesure H+erreur | .93908 | .89583 | .93372 |
| Collider non sélectionné | −.04421 | −.06087 | .85442 |
| Collider sélectionné | −.97070 | −.90708 | .91754 |
Même règle causale H→Y, mais le conditionnement/sélection a créé une relation marginale A−Y très forte. BASE gagne même dans le groupe sélectionné, alors que A est une cause absente de Y dans le modèle simulé. En non sélectionné, ajouter W au modèle CONTEXT réduit le Brier .31227→.12799, sans prouver un effet causal de A. Il s'agit de prédiction utilisant des mesures d'un contexte latent, et non estimation interventionnelle. W peut être un excellent prédicteur dans une distribution et changer l'association quand le support sélectionné change.
 
## 4. C7 – Contrôle global des tests d'interactions
64 lots CAL, 64 lots nuls HELD de 64 groupes chacun, soit 8 192 groupes nuls. Y dépend de Z uniquement. Le statisticien utilise le Z déclaré, pas un label du régime cible ; le score est **rétrospectif** car il utilise la cible Y. Max des 31 corrélations absolues de produits centrés en chaque strate Z. Les permutations dans un lot ne traversent pas ses deux strates de contexte. Une permutation par lot CAL donne 64 maxima empiriques indépendants pour calibration globale, sans paramètre ajusté depuis HELD. La normalisation de corrélation est intrinsèque, pas calibration de dimension. 
Le taux nul HELD est **8/64 = 12,5 %**, Wilson95 [6,47 % ; 22,77 %]. La cible préfixée est borne haute ≤12 % ; FAIL. Le changement du support DEV/CAL→HELD, l'aléa fini et sa calibration ne sont pas départagés. Aucune adoption d'un score C7 global universel. Le protocole mentionne une puissance descriptive sur lots véritables ; le script R1 ne calcule pas ce test de puissance séparé. Il ne faut donc pas lui attribuer une sensibilité validée. Les scores prédictifs des familles non nulles ne remplacent pas une puissance face au score C7.
 
## 5. C8 – Qualification vs connaissance insuffisante
128 stress groupes supplémentaires, 32 par perturbation : valeurs absentes, désalignement temporel, copie affine exacte, amplification d'amplitude. Budget toujours 336 tentatives. Un contrat pass/fail cible-aveugle vérifie continuité et alignement stricts, non-colinéarité des rôles et intervalle de support des marges appris DEV. **128/128** perturbations déclarées refusées, et **1 408/1 408** groupes HELD non manipulés conservés, G6 PASS. Cette garde est limitée aux stress construits : détecter une copie quasi-affine bruitée ou une dérive plus subtile n'est pas démontré ; une copie exacte peut être légitime mais ne doit pas être créditée comme source nouvelle.
 
Le groupe flip conserve la distribution de X, mais change en HELD le signe de l'interaction entre A et U. Aucun nouveau champ, aucune étiquette ni aucun score de confiance ne peut certifier un mécanisme invisible :
| Famille | Erreur JOINT toutes | Retenir 75 % les plus confiantes | Retenir 75 % proches support |
|---|---:|---:|---:|
| mixed | 15,63 % | 8,33 % | 16,67 % |
| common | 12,50 % | 5,21 % | 11,46 % |
| flip caché | 86,72 % | **93,75 %** | 84,38 % |
Ce tableau est descriptif à couverture fixée, pas qualification prospective d'un seuil d'abstention. La garde parfaite contre corruptions manifestes ne reconnaît aucun des 128 groupes flip comme hors support (tous conservés). Plus de confiance est même pire sur ce transfert. L'exemple sépare C7 (nul rétrospectif conditionnel) de C8 (validité de l'observation) et de la nécessité d'une observation complémentaire ou d'une intervention indépendante pour vérifier une loi.

## 6. Les 29 champs et les familles
Panel exploratoire figé : 12 groupes par famille et par split, 5 flux, 660 batteries par split, soit 38 280 enregistrements de champs. Le pipeline F3 V3.3.0 fournit valeurs et statuts. Dans HELD, absences MFA_Dim, MaxLyapunov, MultifractalDeltaAlpha, SingularityFmax : 660/660 chacun ; SpectralDimension : 624/660 ; LocalPCA 34/660 ; GraphDimension 10/660. Les champs catégoriels et masques sont traités séparément. Les H4 originales et familles typées par source sont évaluées, les H8 C2–C6 par champs associés ; C1,C7,C8 restent contrats hors de cette carte, pas moyennes inventées.
Le modèle pooled de panel ne reçoit pas le nom de famille. Il utilise LINEAR (cinq moyennes) ou 29 champs calculés par chacun des cinq flux, avec standardisation train et masques. **Brier .25776→.35929** à l'ajout des 29 champs, 57→56 erreurs au seuil .5. Le Brier se dégrade alors que le comptage d'erreurs ne change guère : les probabilités de sortie sont moins adaptées. Les 124 modèles d'addition/retrait par champ et famille restent exploratoires, résultats CSV et JSON. Un léger gain local Sevcik seul (.25202) n'a pas été préspécifié comme porte et ne justifie aucun choix. Les groupes de panel sont une sous-réserve déjà consommée, pas réplication indépendante. Aucun changement du moteur.

## 7. Témoins exacts, provenance, audit
306 témoins exacts : tous subsets propres des produits de signes jusqu'ordre 5 restent équilibrés conditionnellement ; copie affine inversible ; cause commune et collider par tables complètes ; renversement de vérité pour les mêmes X ; deux supports décalés, mêmes marginales, corrélation opposée. Ce sont des identités de modèles contrôlés, pas des mesures biologiques.
R0 a échoué avant le fit sur une concaténation tuple/liste de H8 ; R1 a corrigé le type et ajouté les deux familles collider avant tout HELD. Les 1 152 groupes DEV initiaux et nuls R0 sont identiques R1 hors champ H documentaire, traces intactes. Le gel R1 et la sauvegarde privée ont été vérifiés avant HELD.
Audit indépendant : 9 856 probabilités principales (delta max 4,44×10⁻¹⁶), 16 368 probabilités de panel (6,66×10⁻¹⁶), 64 rangs, cinq bootstrap, 1 536 supports, 38 280 champs. Rejouer selon REPLAY.md. Aucun recalibrage après HELD, aucun nouveau moteur ni corpus réel.
 
**Décision scientifique :** étudier les rôles simultanés au-delà de paires, sans croire que l'ordre des classes est une chaîne. La conjonction peut être porteuse d'information, mais les 29 champs ne la retrouvent pas automatiquement sur des supports courts. La validation exige un contexte indépendant déclaré, des mesures complémentaires et une séparation entre pouvoir prédictif, identification et causalité. Garder la référence universelle comme hypothèse, non résultat. C7 doit être réévalué hors de ces supports et C8 ne doit pas promettre les détections d'un changement caché sans observation de celui-ci.

**Rejeu final : neuf fichiers sur neuf identiques à l'octet** (2 → 1 worker). Les manifestes PREHELD et final ont été relus avec CRC et contrôle octet à octet. Les 8 192 groupes nuls, les 2 816 principaux et les 128 stress sont synthétiques; aucune donnée privée individuelle.
