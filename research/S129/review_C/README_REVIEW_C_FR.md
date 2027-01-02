# Contre-audit indépendant S129-C R0/R1
**80 774 vérifications réussies** après contrôle des archives finales. Aucune modification du programme S129-C ou du monolithe. Le contre-audit ne charge pas les scripts de génération/classification de l'équipe C : vérifie les identités modularité/rang, reconstruit les flux à partir des graines, reprend toutes probabilités archivées et contrastes, mais ne réentraîne pas les modèles ni les 29 estimateurs F3. Les audits d'origine sont distincts.

## Erreur de période R0, correction R1
La division d'essai indépendante confirme la primalité des deux moduli. Pour R0 P=2147483647, décomposition P−1=2·3²·7·11·31·151·331, ordre multiplicatif de 2 exactement 31. Le générateur de doublement revisite ainsi 31 états numériques sur 256 dans **32/32 groupes**. L'effet est présent dans les flux de 128/256 points, ce qui invalide l'interprétation initiale comme expérience numérique crédible de chaos. Les niveaux de Brier de R0 ne doivent pas être supprimés ni retenus comme preuve.

Pour R1, P=2147483629 premier, P−1=2²·3²·59652323, ce dernier facteur premier. L'ordre multiplicatif de 2 vaut P−1; aucun retour de 2^j à 1 pour j=1..256. Reconstruction indépendante de chaque phase par pow(2,t,P) sans récurrence de multiplication : les 32/32 trajectoires EXP ont 256 états distincts. La séquence modulaire reste une simulation déterministe finie et éventuellement périodique. Elle ne prouve pas la distribution Haar ou la dimension physique finie. Le changement du modulus **et des graines** ne permet pas de quantifier isolément l'effet du modulus sur les scores. R1 est un amendement exploratoire après examen de R0, pas nouvelle confirmation indépendante.

## Géométrie, support et fuite d'information
1152 hachages de flux reconstruits, 192 égalités FIRST entre dimension basse/haute, 192 contrôles permutation exacte du multiensemble et 192 préfixes courts vérifiés. La somme projetée des cosinus MIX est une observation différente, non une moyenne inter-ancres. Le rang des coordonnées complètes sin/cos (2D)/2 correspond à D dans les 128 nuages R0/R1 ; ce comparateur connaît les coordonnées et leur construction, pas une mesure universelle. L'égalité FIRST empêche toute identification de D bas/haut depuis cette seule vue. Le calcul des résidus angulaires, accès privilégié aux phases complètes, reproduit les 192 étiquettes ; cette acquisition n'est pas de coût équivalent à la projection scalaire.

33 408 slots F3 typés et statuts vérifiés. Les 221 dépassements de borne d'embedding signalés (R0 89, R1 132) conservent la valeur d'origine et ne modifient pas le statut historique; le diagnostic n'établit pas une dimension physique. Les dépendances Hurst/DFA et spectral brute/Beta sont exactes : une opposition entre ces champs peut être conséquence algébrique. Les splits de groupes et la source d'apprentissage DEV-only concordent: 12 groupes DEV, 8 CAL, 6 HELD connus, 6 HELD nouveaux, pas de séparation de mondes appariés entre ensembles. La sélection familiale est calculée depuis les Brier CAL. Nous avons vérifié les scores et le code de partition/fit, pas reproduit indépendamment les ajustements. 

31 552 signes de ledger, agrégats par champ et 348 flags HELD de nuls sont reproduits. Max CAL sur huit nuls de permutation IID, et seuil strict; la permutation conserve exactement la marge et mesure réponse à l'ordre, pas un test isolé de chaos/non-linéarité. G6 R0 26/27, R1 24/27 champs qualifiables sur HELD connu, selon règle du protocole ≥5/6. Les petits effectifs, les estimateurs corrélés, le support D nouveau et la sélection par résultat empêchent d'y voir des garanties simultanées.

## Comparateurs et scores recalculés
Brier multiclasses = moyenne des trois erreurs quadratiques, non somme. Toutes probabilités, scores par split, pertes, et 12 contrastes bootstrap groupés sont reproduits indépendamment. Le G5 primaire conjoint ne se reproduit pas après correction.

| Modèle | R0 Brier HELD | R1 Brier HELD |
|---|---:|---:|
| ET BASE |.064572|.122732|
| ET ALL29 |.002708|.110853|
| LR BASE |.044490|.125022|
| LR ALL29 |.002229|.176542|

R1 gain ET +29 .011879 IC[.004493;.018811] et sélection CAL C2+C3+C5 .015061 [.008426;.021528], mais LR +29 −.051520 [−.096039;−.008419], sélection CAL C3+C6 .0000365 [−.026877;.028259]. IC descriptifs non corrigés pour multiplicité familiale; aucun passage conjoint. Les fortes performances R0 sont affectées par l'artefact périodique, même si la contribution exacte de celui-ci n'a pas été isolée par contrôle apparié des graines.

Le diagnostic DX (post-R0, avant résultats R1) oppose le même flux MIX_HI de 128 points à des corrélations orientées et moments simples. Les 96 vecteurs complémentaires, scores et contrastes ont été recalculés depuis les flux reconstruits. Brier DX ET .089635 vs ALL29 .110853, différence de gain ALL29−DX −.021218 IC[−.033293;−.009436]; LR .065359 vs .176542, gain −.111182 [−.174815;−.045949]. La signature non linéaire simple est motivée par les identités de la carte de doublement et la périodicité R0, pas un comparateur universel sans hypothèse.

La variante SIGN apporte des résultats descriptifs meilleurs que BASE_FIRST à deux acquisitions, mais elle ajoute à la fois les 29 de chaque flux et leurs signes. Ce n'est donc pas une ablation isolant les signes. L'auteur de C a ajouté DX2 explicitement après R1, mêmes deux flux et 58 champs séparés, **sans signe**, même budget de lectures. Contre-audit DX2 reproduit :
- ET RAW_BOTH Brier .008489 vs SIGN .011180, gain propre de SIGN −.002691 [−.004213;−.001126].
- LR RAW_BOTH .025683 vs SIGN .036029, gain de SIGN −.010346 [−.020903;−.002252].
Ces résultats rétrospectifs montrent une limite du signe ajouté dans le modèle sélectionné, non un résultat prospectif. Les deux entrées déjà observées contiennent la différence dérivée ; aucune information indépendante n'est créée. Ici on ne peut pas créditer les signes seuls pour l'avantage de SIGN face à BASE_FIRST.

Le comparateur oracle DX2 de récurrence sur FIRST est contrôlé à partir du premier flux exact. Le coefficient inconnu de translation harmonique est ajusté sur 64 premiers points et testé sur les suivants ; le doublement est vérifié par cos(2θ)=2cos²θ−1. 96/96 étiquettes (dont36/36 HELD) sont reproduites. C'est un mécanisme spécifié a priori par la construction des classes et une exploration post-R1, pas estimation d'une causalité universelle, même si l'oracle n'utilise que le flux FIRST.

## Intégrité et décision
Les six fichiers de preuve R0 et six fichiers R1 sont identiques aux rejeux correspondants ; sceaux protocolaires et source conformes. ZIP publics/privés : 38/59 membres, CRC et 37+58 empreintes conformes, sous-ensemble public vérifié à l’octet près et quatre replays d’audits/DX ainsi que douze fichiers R0/R1 conformes. SHA256 public 1224a63c188eb37b011e87ee66905db03ae51a5365136ddaa98d5336c8748ae9, privé a18d9e3b33449217df3d81de0e79beb9150fc23de3d3dff7765fa4caa674cd9a. Conserver R0 et R1 avec leurs conditions et limites, ne pas fusionner leur interprétation. Le résultat scientifique utile est l'identifiabilité conditionnelle par une acquisition ou un modèle de mécanisme, et le diagnostic d'échec de la référence automatique/construction ; pas une validation de chaos physique ni de classifieur de dimension universel. Tous les chiffres sont sur données synthétiques.
