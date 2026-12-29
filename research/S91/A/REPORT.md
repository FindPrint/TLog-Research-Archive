# S91-A — Correction des délais propres aux instruments et aux estimateurs
Monolithe V3.3.2 SHA256 ccda07cbc78637621b950ec934563ef2325b8850c7bf436bfdd15c3888ace225 inchangé. Banc synthétique ; un temps de réaction de mesure n'est pas une date d'événement physique certifiée. Aucun ordre causal universel, aucune validation de référence 4 ni modification de la théorie originale.

## 1. Principe
S90-H a montré que des estimateurs peuvent réagir avec des signes opposés et des temps très différents au même changement, voire donner un ordre apparent sous nul. S91-A teste une correction de délai **apprise exclusivement sur des interventions de date connue en DEV**, et contrôlée sur CAL puis HELD, sans recalibrer après lecture. Chaque champ/flux/fenêtre a une latence propre, jamais une moyenne inter-ancres.
Deux flux observés sur 288 unités physiques, cadences 1 et 2, acquisition totale 432 mesures. Sept fins de fenêtres 96,128,160,192,224,256,288. N48 = 48 points dans chaque flux, durées 48 et 96 ; D96 = même durée 96, n=96 et48. Les deux plans sont des lectures de la même acquisition, pas des acquisitions à coût différent. Le canal Y a exactement les mêmes fenêtres dans les deux lectures, calculées une fois puis réutilisées. Les dates sont causales, sans accès au futur d'une fenêtre. Un estimateur renseigne ses valeurs, limites de support et non-estimabilité. Les 29 F3 champs sont conservés séparément. La mention native64 du protocole se rapporte au moteur de comparaison et non au compte de points : dans le script gelé, le panel natif a bien n=48 à chaque fenêtre, apparié au F3 N48 aux fins96/224. Cette comparaison est sparse et n'établit aucun délai natif universel.
 
Les dates intermédiaires sont stipulées avant génération des trajectoires. Les familles nuls sont AR, quasi périodique, changement de contexte mesuré indirectement via le scénario, changement affine de l'instrument. Les deux dernières familles changent le signal observé sans changement de loi latente. Les événements DEV/CAL sont sauts de moyenne, variance et dépendance. HELD SIM vrai simultané, XY/YX véritables décalages de 32 unités, nouvelle transition non linéaire saturée parmi les variantes. Les flux partagent un peu d'innovation, aucun mécanisme de transfert causal X→Y n'est imposé. Le capteur introduit un délai de 0,12,24 et moyenne mobile causale de longueur 1,7,13. Le correcteur ne reçoit que délai et filtre déclarés, un quart des groupes événementiels HELD ont un délai supplémentaire caché24 sur un rôle. La réponse à un filtre causal n'est pas nécessairement décalée de son group delay théorique; soustraire (L−1)/2 est une approximation annoncée, dont le résidu est testé.

## 2. Calibration métrologique
Pour chaque rôle, support, date et champ, variation relative à la première fenêtre, centrée par médiane et échelonnée par IQR des nuls stationnaires ar/quasi DEV. Seuil descriptif directionnel q97.5 de la variation absolue. Les champs non estimables et catégories sont distincts ; aucun signe ordinal forcé. Premier franchissement = date du contrôle de mesure, avec intervalle entre contrôles (32 unités). Aucun franchissement n'est un événement physique certifié.
Sur 36 événements DEV de date vraie connue, on estime la latence résiduelle : date du contrôle − date physique − délai déclaré − approximation du délai de filtre. Médiane par champ/flux/support, au moins huit événements avec franchissement. Intervalle corrigé combine résolution32 et q10/q90 DEV du résidu. Ces intervalles ne sont pas des IC universels, leur couverture empirique est testée en HELD. La correction estime une date rétrospective **après** franchissement ; elle ne fait pas émettre une alerte en temps réel dans le passé. Les trois témoins simples mean/logvar/lag1 ont mêmes règles de calibration indépendantes. MIX vote par source typée et majorité des votes de direction de paires même champ X/Y avant/après correction ; votes H4 et H8 conservés séparément. Une voix par source réduit la redondance sans créer une dimension moyenne. Le comparateur SIMPLE et 29 de G4 se croisent au niveau groupe, pas mêmes estimands physiques.

C7 global max des amplitudes sur champs, dates, rôles et deux supports, avec un rang par groupe contre 24 CAL de la famille déclarée (p min .04). SIMPLE séparé, nul AR masqué comme stress. Pas de p-value indépendante pour chacune des 29×7 combinaisons. Les 96 CAL nuls et 36 CAL événements vérifient la calibration, mais ne refont ni seuils individuels ni latences. La validité est limitée aux familles déclarées et à l'échangeabilité synthétique.
 
Diagnostic CAL (36 événements indépendants avant HELD, aucune latence refite) : N48 29, 382 onsets numériques corrigibles, médiane erreur brute61→32,75, couverture intervalle79,58 % et largeur médiane125,8. SIMPLE N48 : 87 onsets, 63→23, couverture91,95 %, largeur134,9. D96 29 : 434 onsets, 62→34,75, couverture78,57 %, largeur123 ; D96 SIMPLE : 108 onsets, 63→28, couverture81,48 %, largeur128,8. Ces chiffres agrègent des **erreurs temporelles** communes en unités physiques et des comptages, non des valeurs d'estimateurs. Les onsets au sein du même groupe ne sont pas des échantillons indépendants ; les critères HELD utilisent des résumés par groupe ou couverture empirique explicitement descriptive. La baisse CAL est encourageante mais l'intervalle est large, et ne constitue pas une validation prospectivement répliquée.

## 3. Résultats HELD : le correcteur ne se transfère pas
**0/7 portes opérationnelles franchies, G8 trois témoins structurels exacts réussis.** 136 groupes réservés (64 nuls,72 événements), dont 54 événements à métadonnées complètes et 18 à délai supplémentaire caché. 626 contrats de variation DEV qualifiés et seulement 70 contrats de latence (35 par support, 29 champs + témoins simples possibles) : la couverture est une limite importante et reste explicite.
| Porte | Résultat réservé | Verdict |
|---|---|---|
| G1 29 correction timing N48, délai déclaré | gain 3,1435 unités, IC95 bootstrap groupes [−7,8428;13,5231], 54 groupes; seuil≥8 et IC bas>0 | FAIL |
| G2 MIX ordre XY/YX déclaré | 7/12→8/12 corrects, couverture seulement 12/36 (33,33%); cible .75 exactitude/.60 couverture et +.10 | FAIL |
| G3 faux ordre SIM déclaré | 4/5→4/5 dans le sous-ensemble apparié, couverture 5/18 (27,78%); réduction cible .20 | FAIL |
| G4 29 corrigé vs SIMPLE corrigé | médiane différence 16,75 unités, 45 groupes comparables, marge descriptive 8 | FAIL |
| G5 C7 global 29 | 6/64 nuls, borne haute Wilson .18983, couverture100%; puissance 4/72=.05556 | FAIL |
| G6 intervalle corrigé | 283/428 onsets dans intervalle (66,12%), largeur médiane138,8; critères ≥.80 et≤128 | FAIL |
| G7 stabilité N48/D96 MIX corrigé | 1/8 accords (12,5%), couverture 8/36 (22,22%); seuils .75/.60 | FAIL |
| G8 témoins structurels | 3/3 exacts : transport/retard physique, filtre causal, mêmes n vs durées | PASS structurelle |

L'amélioration en CAL ne se confirme pas : pour N48 à délai déclaré, moyenne de l'erreur médiane par groupe 55,85→52,71 unités, elle masque des effets hétérogènes. D96, descriptif : 49,57→42,81. Pour N48 à délai caché, 55,06→55,65 ; D96 caché 39,83→52,61. En D96 déclaré, couverture des intervalles 311/450=69,11%, largeur médiane124,4. En N48 caché, 91/144=63,19%, largeur138,8. Le manque d'identifiabilité d'un retard non mesuré n'est pas résolu par la correction. Une meilleure date de réaction n'implique pas nécessairement un meilleur ordre.
 
### Détails par famille
| Famille HELD, délai déclaré | n | 29 N48 erreur brute moyenne par groupe | corrigé |
|---|---:|---:|---:|
| SIM |18|73,22|50,47|
| XY |18|39,39|58,13|
| YX |18|54,94|49,53|
La correction profite aux SIM sur le temps absolu mais dégrade XY ; elle ne résout pas la fausse cascade. SIMPLE N48 corrigé donne 42,73 (16 groupes), 19,06 (13), 27,67 (16) dans ces trois familles. G4 utilise seulement les 45 groupes appariés effectivement admissibles. Cela n'établit pas une supériorité générale SIMPLE, mais montre que les estimateurs dimensionnels enrichis ne sont pas requis pour plusieurs changements programmés.

## 4. La latence est liée au support et à l'instrument, pas seulement au nom du champ
Exemples de contrats DEV en N48 et D96 : médianes de résidu après délai déclaré et approximation filtre, en unités physiques, et nombre de franchissements. Une absence n'est pas une latence zéro.
| Champ | N48 X | N48 Y | D96 X | D96 Y |
|---|---:|---:|---:|---:|
| Higuchi | non qualifié |57 (15)|70 (13)|57 (15)|
| Katz | non qualifié |41 (23)|37 (9)|41 (23)|
| CorrelationD2 |12,5 (8)|non qualifié|non qualifié|non qualifié|
| LevinaBickel |78 (8)|non qualifié|non qualifié|non qualifié|
| DFA_Dim |9 (9)|35,5 (10)|non qualifié|35,5 (10)|
| Hurst |9 (9)|35,5 (10)|non qualifié|35,5 (10)|
| MaxLyapunov |non qualifié|non qualifié|non qualifié|non qualifié|
L'identité métrologique de DFA_Dim et Hurst (transformation affine opposée) explique leurs latences identiques ; ce ne sont pas deux témoins indépendants de la cascade. Une même estimation à même nombre de points mais à cadence différente change sa fenêtre physique ; à même durée, change son effectif et donc sa résolution. Le canal Y est commun aux deux plans, réutilisé et non compté comme information supplémentaire. La stabilité entre ces deux choix est précisément réfutée ici.
 
Deux exemples contrôlés, choisis **après** lecture HELD à titre descriptif :
- held_XY_9, vraies dates X124,Y156, Katz D96 : première détection X160, Y192 (bon ordre et décalage32). Délais capteurs déclarés X0/Y24, filtres1/13. La correction donne X123,Y121, quasi simultanés, perdant le bon ordre brut bien que les métadonnées capteur soient exactes. Le modèle de latence médiane n'est pas une vérité de mécanisme.
- held_XY_15, vraies dates124/156, simple_mean D96 : mesure192/224, correction112/161 (date nettement améliorée malgré erreur résiduelle). Cela montre une correction locale possible, pas un ordre universel d'estimateurs.
- held_XY_11, vraies dates125/157, Higuchi D96 donne diminution X à192 et augmentation Y à128, antériorité opposée à la vérité; correction104/56. La réaction Y arrive avant le vrai événement Y, et ne doit pas être interprétée comme prévision démontrée ni causalité. Une correction de délai est sans effet sur l'origine d'une fluctuation pré-événement.

## 5. Calibration globale, détection et abstentions
| Famille nulle | 29 global | 29 masqué AR | SIMPLE global |
|---|---:|---:|---:|
| AR |1/16|1/16|1/16|
| quasi |0/16|0/16|0/16|
| contexte |5/16|5/16|0/16|
| instrument |0/16|1/16|3/16|
Sur événements, 29 déclenche 4/72, SIMPLE 11/72. Ainsi même une calibration globale des champs avec familles conditionnelles ne donne pas une puissance de détection suffisante ; elle n'est pas un mécanisme de découverte de cascade. Le contexte externe est la source majeure des faux rejets. La résolution minimale du rang est .04 (24 témoins familiaux). La proportion HELD 6/64 est une estimation empirique avec incertitude, pas une fausse découverte calibrée au niveau de chaque champ. Aucune p-valeur d'arête n'a été dérivée.
Les votes MIX appariés N48 ne couvrent que 12/36 staggers à délais déclarés, dont 8 corrects après correction. Sur SIM, les cinq votants appariés comprennent quatre ordres non simultanés avant comme après correction. Sur groupes nuls, MIX peut également produire une direction : onsets de champs ne sont pas une preuve de changement physique. Les comptages H4/H8 et typed source restent archivés, et ne créent pas une information indépendante. G7 accord corrigé entre N48 et D96 est seulement 1/8 groupes appariés. Les abstentions ne sont pas retirées des critères de couverture.

Panel natif sparse : 71/116 variations champ-rôle compatibles type/unité et numériques, 61/71 signes concordants avec F3 au même N48. Trois chiffres descriptifs sur quatre flux seulement; aucune certification d'équivalence des estimands ni de latence native. Les 29 champs sont conservés avec masques, champs catégoriels distincts et supports. Les tables CSV comprennent toutes les latences et erreurs par famille/support et rôle.

## 6. Interprétation et limites
G8 : retard de transport capteur et retard physique peuvent générer exactement le même signal, le filtre causal d'un saut retarde le franchissement d'un seuil, et égalité de compte n'est pas égalité de durée. Un correcteur estimé sur événements de type connu ne transforme pas cette non-identifiabilité en connaissance. Un intervalle de détection observée ne suffit pas à garantir date physique vraie. 
La prochaine piste scientifiquement recevable serait **un transfert conditionnel des délais par type d'événement, support, filtre et cadence, avec repère de temps réellement indépendant**, et l'apprentissage de la probabilité du délai/abstention plutôt qu'une seule médiane soustraite. Cependant il faut une nouvelle réserve pré-enregistrée pour distinguer bénéfice du correcteur et surajustement aux familles de calibration. Sur les résultats présents : ne pas adopter une correction universelle de latence, ne pas intégrer de cascade automatique au monolithe. Le fait que la correction sur CAL semble utile et échoue en HELD est un résultat méthodologique important.

## 7. Intégrité
Audit indépendant PASS : 352 groupes, 7 408 batteries réellement calculées (Y partagé), 9 872 enregistrements de batteries incluant vues dupliquées, 286 288 champs stockés, 70 contrats de latence reconstitués, 34 304 onsets/corrections CAL+HELD, 272 rangs HELD et 544 résumés temporels. Rejeu **ciblé fixé avant réserve** : six groupes DEV/CAL/HELD régénérés à l'octet, avec F3 et native; quatre fiches onsets CAL/HELD exactes, résumé global exact depuis tous les onsets gelés. Le rejeu intégral de chaque batterie n'a pas été exécuté une deuxième fois; le script de rejeu complet et les empreintes sont fournis. Aucun ajustement des critères après ouverture. Toutes données sont synthétiques et le programme complet est conservé.
