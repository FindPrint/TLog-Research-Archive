# S128-B — Surveillance signée, comparaison à fausses alertes calibrées et opposition AR(1)
**Conclusion :** les 29 mesures apportent une utilité locale plausible pour détecter davantage de transitions programmées, mais aucune des quatre comparaisons conjointes ne franchit la porte statistique. Une comparaison à budget fixe et à seuil d'alerte calibré révèle un compromis important : conserver les signatures et leurs oppositions est utile, les imposer comme cascades décisionnelles universelles augmente parfois les alarmes hors domaine.

## Protocole et portée
V3.6.4 candidat gelé SHA256 d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d, inchangé. 96 groupes indépendants synthétiques, 192 mondes (perturbation programmée/nul apparié par conditions initiales et innovations). Six mécanismes déclarés : C1 ouverture de confinement, C2 rugosité filtrée, C3 modulation de phase, C4 ralentissement AR, C5 couplage exogène quadratique, C6 changement de paramètre logistique. Leur appartenance n'est pas définie par les 29 résultats et n'est pas un verdict physique. C7 nuls propres à chaque mécanisme, C8 support, C9 métrologie/C10 acquisition candidats. 24 groupes DEV, 24 CAL, 24 HELD, 24 TRANSFER, sans partage d'une paire entre splits. Le label futur est fixé par le générateur (événement à t224 et rampe à t96, ou absence d'événement) ; aucun événement réel n'est prédit, aucune causalité universelle affirmée. 

Même budget passif pour toutes les méthodes, quatre décisions aux instants 127/159/191/223, trois fenêtres strictement alignées à droite 48/80/128 (aucune information future). Les avances possibles sont 97/65/33/1 ticks. Les séquences simulées vont jusqu'à 255 mais les données après 223 ne sont jamais utilisées pour établir les scores. HELD signe déclaré puis restitué (pas preuve d'invariance inconnue). TRANSFER autres paramètres/bruits, quatre contextes (nominal, quantifié .25 déclaré, repère biaisé produisant volontairement observations identiques dans les deux mondes, trou t165 déclaré). Contexte partiellement confondu avec intensité ; aucun ajustement après HELD. Les refus C8 sont traités à l'identique pour tous modèles : abstention lorsqu'aucune fenêtre qualifiée ne subsiste, sinon score sur support partiel signalé. Pas d'interpolation ou compaction silencieuse.

2 304 batteries demandées, 2 217 appels F3 uniques, 87 copies exactes dédupliquées. 66 816 slots : 56 720 AVAILABLE_POINT, 2 229 AVAILABLE_CATEGORY, 5 692 NON_ESTIMABLE, 2 175 REFUSED_PREFLIGHT. Les valeurs, catégories, unités et états sont conservés séparément. CSD direct : variance et lag1 et leurs différences signées; BASE fort ajoute niveaux, tendances, quantiles, variance incréments, spectre, corrélations multi-lag, etc. BASE+29, BASE29+signés (changement de fenêtre et de temps), plus CASCADE (définition gelée ci-dessous). 29 ajouts individuels, 15 ensembles de familles C2/C3/C5/C6, pas de moyenne inter-estimateurs. 49 variantes, 98 ajustements LR et ET, normalisation centre/étendue résolue DEV uniquement (pas de minuscule IQR), choix famille/individu sur CAL exclusivement. 

## Comparaison à fausses alarmes calibrées
Pour toutes les cinq variantes primaires et deux apprenants, le seuil CAL donne exactement **4/96 fausses alertes temporelles**, au plus 4/24 groupes nuls, règle strictement score > seuil. Chaque décision est planifiée à intervalle fixe de 32 ticks : cela correspond à 4/3072 ticks-planifiés (=1.302/1000 ticks), sans considérer les décisions répétées comme événements indépendants. Le dénominateur temporel de l'évaluation reste 96 décisions planifiées du nul, même lorsqu'une mesure est refusée (les refus et ratés sont aussi rapportés). On ne réégalise jamais les fausses alertes en HELD ou TRANSFER. L'exposition est commune aux méthodes, pas une mesure de fausse alarme continue non observée entre les quatre décisions.

### HELD réservé, 24 groupes événements/nuls, 192 décisions qualifiées/192

| Variante | LR détectés/24 | LR FA/96 | ET détectés/24 | ET FA/96 | ET lead médian détectés (ticks) |
|---|---:|---:|---:|---:|---:|
| CSD lag1/variance | 5 |1 |20 |4 |65 |
| BASE fort |9 |2 |17 |3 |65 |
| BASE+29 |15 |4 |21 |2 |65 |
| BASE29+signés |15 |0 |18 |1 |65 |
| CASCADE |15 |0 |19 |2 |65 |

Le nombre de ratés est 24 moins le nombre détecté, y compris les abstentions. Les leads moyens en imputant **zéro aux ratés pour cette seule métrique de délai** (jamais aux dimensions/refus) sont ET 47.5/47.375/52.875/48.75/54.125 ticks (CSD→CASCADE). LR 9.54/20.375/32.625/28.625/28.625. Les groupes nuls avec au moins une alarme ET 3/3/2/1/2 et LR1/2/3/0/0; les comptes d'alarmes temporelles ne sont pas ces nombres de groupes. ET +29 détecte un événement de plus que CSD et génère deux FA de moins dans ce HELD, comparaison secondaire descriptive; il ne faut pas proclamer supériorité puisque les seuils calibrés sont fixes et que les groupes sont peu nombreux.

Les quatre portes préenregistrées nécessitent simultanément une borne inférieure strictement positive de gain de détection et une borne supérieure de différence de taux temporel de fausse alarme ≤.02, dans les deux modèles. Bootstrap par groupe apparié et stratifié 6 mécanismes, 2000 tirages, correction Bonferroni sur 16 contrastes :

| Contraste | LR gain détection [IC] / ΔFA [IC] | ET gain détection [IC] / ΔFA [IC] | Porte |
|---|---|---|---|
| CSD→BASE | .1667 [−.0782;.4583] / .0104 [0;.0417] | −.125 [−.25;0] / −.0104 [−.09375;.0625] | NON |
| BASE→BASE29 | .25 [0;.5417] / .02083 [0;.0417] | .1667 [0;.375] / −.0104 [−.0417;.0417] | NON |
| BASE29→signés | 0 [0;0] / −.0417 [−.0833;0] | −.125 [−.3333;0] / −.0104 [−.0417;0] | NON |
| signés→cascade | 0 [−.125;.1667] / 0 [0;0] | .0417 [0;.1667] / .0104 [−.03125;.05208] | NON |

La famille sélectionnée par CAL pour les deux modèles est C2+C3+C5 (HELD ET20/24 et1/96, LR12/24 et1/96). Pas une validation de cette famille dans tous contextes. Les 29 améliorent le score Brier global sur décisions qualifiées LR .4040→.3765 et ET .2564→.2541, pas la porte conjuguée. LR signé/cascade Brier .3714/.3671, sans gain de détection ni délai affirmé.

### TRANSFER, seulement 175/192 décisions qualifiées (17 abstentions)

| Variante | LR détectés/24 | LR FA/96 | ET détectés/24 | ET FA/96 | ET lead médian détectés |
|---|---:|---:|---:|---:|---:|
| CSD |6|4|20|16|33|
| BASE |7|6|8|3|49|
| BASE+29 |8|7|13|9|33|
| BASE29+signés |9|5|15|16|65|
| CASCADE |8|6|16|16|65|

Le transfert des seuils CAL n'atteint plus le budget nominal de 4/96 (sauf certains comparateurs) ; ET signé/cascade ont 16/96 fausses alarmes =5.208/1000 ticks-planifiés. Leur meilleure détection ou délai ne constitue pas un gain comparable à fausse alarme égale dans HELD. Le repère caché a reproduit exactement la trajectoire événement dans son nul apparié : les probabilités et alarmes de toutes variantes/modèles sont identiques dans ces paires. Aucun réglage de seuil basé sur ces seuls flux ne sépare correctement ces mondes.

## Pourquoi et quand : opposition physique vs redondance
Pour AR(1) stationnaire x_t=φ x_(t−1)+ε_t, Eε=0, variance innovation q fixe, |φ|<1 :
- V=Var(x)=q/(1−φ²).
- Var(Δx)=Var(x_t)+Var(x_(t−1))−2Cov=2V(1−φ)=2q/(1+φ).
- Var(Δx)/Var(x)=2(1−φ).

Pour φ>0 croissant, V monte et Var(Δx) baisse, leur ratio baisse aussi. Deux estimateurs peuvent donc être en opposition tout en mesurant la même évolution d'un seul mécanisme. La connaissance conjointe des deux moments peut aider à estimer φ et q dans le modèle, mais leur opposition ne constitue pas une deuxième preuve causale indépendante ni une propriété fractale universelle. Exemple q=.09 :

| φ | Var x théorique | Var Δx théorique | Var x empirique | Var Δx empirique |
|---:|---:|---:|---:|---:|
|.2|.09375|.15000|.09325|.14938|
|.45|.11285|.12414|.11341|.12422|
|.8|.25000|.10000|.24634|.10046|
|.96|1.14796|.09184|1.15371|.09227|

Les 12 réalisations indépendantes stationnaires (q=.01/.09/.25 × φ=.2/.45/.8/.96, 2^15 points chacune, 12 batteries F3 de leur dernière fenêtre128) vérifient les identités théoriques et un écart empirique maximal 8.80% sur Var x, 1.49% sur Var Δx, 8.67% sur ratio. Ce sont des erreurs d'échantillonnage et non une validation universelle de la référence 4. Les fenêtres courtes de la campagne principale, non stationnaires sous rampe, ne doivent pas être assimilées à ces limites stationnaires. Les 12 batteries témoins sont distinctes des 2 217 appels principaux. 
Dans les trajectoires de surveillance, les signatures changent dans des directions parfois contraires; l'atlas conserve chaque valeur de changement et les couples de signes. Les dépendances exactes Hurst/DFA_Dim sont des relations algébriques, pas des confirmations indépendantes. Le signal de cascade est un motif chronologique de deux excursions successives d'un champ à même taille, chacune au-delà du maximum absolu DEV des nuls **poolés sans utiliser la vraie famille**. Pas de moyenne inter-ancres : nombre de motifs distinct du vecteur de signes. Les motifs existent sur 10/24 événements et **6/24 nuls HELD**; 7/24 événements et 6/24 nuls TRANSFER. Aucun motif nul DEV par construction (calibration maxima), 5/24 nuls CAL. Les fenêtres chevauchantes, les comparaisons multiples et un étalonnage qui ne se transfère pas empêchent de transformer ces motifs en causes. Le seuil d'alarme final est calibré sur tous les scores temporels nuls CAL pour chaque méthode, la correction multiplicité des portes est groupée ; cela ne constitue pas une garantie universelle de risque ou un test indépendant pour chaque paire de champs.

## Audit, décision et reproduction
86 368 assertions indépendantes : 66 816 slots, 1 392 valeurs/statuts F3 recalculés, 2 304 fenêtres alignées et bornées, 96 paires indépendantes, 6 alias, 7 056 délais, les 98 seuils CAL et les 16 intervalles bootstrap de groupes. Les sept fichiers de preuve rejoués exactement au même environnement et 2 cores. Toutes les valeurs/directions de l’atlas restent dans le ZIP, le rapport est descriptif.
Ne pas adopter de règle générale de cascade ou de pondération des 29. Conserver les signes, comparateurs CSD forts, seuils et refus. Pour lever la prochaine ambiguïté, mesurer indépendamment les taux de retour et la calibration du repère ; pré-définir un coût d'acquisition et une fenêtre, calibrer sur bien davantage de nuls indépendants, et rechercher une information de combinaison ou acquisition qui améliore réellement la détection au même risque de transfert. Aucun changement de théorie ou de monolithe. Les archives contiennent uniquement le générateur, trajectoires et preuves synthétiques, mesures typées, modèles/atlas et replays, aucune donnée individuelle ou tierce. Lancer `bash replay.sh /chemin/TLog_V3_6_4_Universel_Candidate.py /chemin/rejeu` depuis public.
