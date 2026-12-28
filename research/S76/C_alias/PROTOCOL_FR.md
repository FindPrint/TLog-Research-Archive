# S76-C — Alias symbolique : chaos déterministe, bruit stochastique, capteurs

Préspécification avant réserve. Aucun modèle ajusté, aucun seuil choisi sur la réserve.

## Mécanismes et identifiabilité
Le système D est le décalage binaire x_{t+1}=2*x_t mod 1 sur [0,1), x_0 uniforme. En dehors des points de branche, l'exposant tangent exact est ln 2 par itération. Le système R tire à chaque instant un état uniforme indépendant (processus stochastique, aucune prétention d'exposant d'un flot déterministe). A lit le premier bit de l'état. La suite A a exactement la même loi Bernoulli IID dans les deux mécanismes; une réalisation finie couplée avec les mêmes bits A est un alias exact. B lit le deuxième bit dans D ou R : B_t=A_{t+1} pour D avant erreurs, B_t indépendant de A_{t+1} pour R. Nous générons des bits exacts pour éviter l'épuisement numérique de la mantisse d'un x flottant. La vérité dynamique vient de la règle du modèle, pas des estimateurs.

## Instruments appariés
64 instants, deux lectures binaires par instant (128), plus 24 lectures d'un challenge de calibration (24 réponses B à des états connus; même coût pour chaque politique, 152 lectures déclarées). A : taux d'erreur de bit e=.03. Second canal :
1. redondant déclaré : B=A_t avant bruit, c'est une répétition indépendante instrumentale mais pas une mesure de contenu supplémentaire ;
2. complémentaire : B=second bit, e=.03, clock correcte ;
3. buffered : sous R, B lit en réalité le futur A_{t+1} via un décalage de horloge/métadonnée; sous D cela coïncide avec le deuxième bit. Il est déclaré complémentaire. Le même défaut existe lors du challenge;
4. shifted_context : comme buffered pendant la mesure, mais B répond correctement au challenge. Falsifie la suffisance de la calibration hors contexte. Cette vue est un défaut de provenance construit et ne constitue pas un mode admissible d'acquisition prospective ;
5. noisy : B complémentaire, e=.45; faible information malgré capteur distinct.

Les erreurs de lecture A et B sont indépendantes; leurs graines sont appariées entre vues et vérités. La comparaison des 63 paires B_t/A_{t+1} relève de l'association temporelle, pas d'une classification causale. Sous le nul de reset et capteur complémentaire/duplicate, le nombre d'accords K est Binom(63,1/2). Sous le vrai décalage et lecture correcte, K est Binom(63,(1-e_A)(1-e_B)+e_A e_B). Aucune utilisation de la suite future pour une prédiction en ligne : il s'agit d'une vérification rétrospective d'identité entre deux états mesurés.

C7 brut : rejeter le nul d'absence d'association si P(Binom(63,.5)>=K)<=.05. Statistique unique par groupe; seuil exact figé. Ceci ne prouve pas chaos. C8 : refus du canal déclaré redondant, refus si puissance de conception calculée sous l'alternative connue <.8, puis refus si challenge 24 observations n'atteint pas 22 accords avec bit B indépendant connu; aucun réglage adaptatif. H7 qualification fusionnée et H8 décomposée (les mêmes prédicats) produiraient les mêmes décisions. Un défi de calibration n'est pas une garantie contre une dérive de contexte.

## Réserve et critères
512 groupes appariés indépendants, namespace graines [76031017,i]; deux vérités couplées par A et erreurs, cinq vues appariées, ne pas appeler 5120 groupes indépendants. Intervalle Wilson 95 % individuel (non simultané) des proportions ; rapporter nombre accepté, rejets/tous, rejets/acceptés, puissance/FPR et refus. L'estimand de rejet physique cible est conditionnel au contrat connu, pas une preuve générale de chaos.

G1 : en complémentaire, couverture >=.90 pour chaque vérité, FPR opérationnelle borne Wilson haute <=.10 et puissance opérationnelle borne Wilson basse >=.80; même rapport parmi acceptés. G2 : redondant, refus 100%, aucune attribution. G3 : buffered reset mal déclaré, sans challenge FPR >=.90, avec challenge refus >=.90 et FPR opérationnelle <=.10. G4 : shifted_context reset, FPR avec challenge >=.90 (contre-exemple prévu, succès d'une falsification et non performance). G5 : bruit B fort, puissance de conception <.8 et refus 100%. Rapporter les cinq critères séparément; pas de moyenne de dimensions, pas d'adoption physique. Les vérités et conditions sont des constructions mathématiques; aucun jeu de données réel. Les graines HELD sont interdites avant sauvegarde du gel. Deux rejeux exacts et contrôle indépendant des probabilités et de toutes décisions.
