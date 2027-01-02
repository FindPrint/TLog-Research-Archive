# S119-C — Contre-exemples d'acquisition, coût de calcul et inverse

**Conclusion : aucune adoption générale.** Sur un catalogue fini, des observations complémentaires peuvent séparer des alias, mais le choix optimal sous un coût incomplet peut devenir un mauvais choix lorsque le coût de comparaison est rétabli. Une mesure instrumentale biaisée ou une déclaration de contexte erronée peuvent aussi fabriquer un singleton faux.

## 1. Modèle et hypothèses

36 états discrets (réponse du système A, de l'instrument B, contexte C, transport G). Observation initiale de quatre rôles : axe=12C, cible=12(A+B), contrôle=12(A+B+G), flux=12(A+B). Les centres sont connus du **catalogue d'hypothèses**, pas les états réels du décideur. Les 20 paires non ordonnées aliasées sont identiques sur ces quatre observables. La répétition en sépare 0, autre cadence 10, capteur indépendant, référence instrumentale, intervention sur système ou sur instrument 20 chacune, en conditions déclarées. Les interventions du modèle changent la réponse (2A+B ou A+2B). Elles ne sont pas des effets causalement identifiés par les séries H8, ni une manipulation réelle.

Bruits bornés ±1, intervalles observés et catalogue ±1. Biais caché +12 au capteur indépendant et −12 sur la référence; contexte erroné = signe opposé. Contexte masqué ne devient jamais observable par les probes restantes car leurs prédictions n'en dépendent pas. Cela explique la dépense inutile dans ce cas. Les quatre projections (système/instrument/contexte/transport) sont conservées séparément. Aucune somme ou moyenne inter-ancres pour produire D.

R0 : 48 DEV, 240 HELD (60 par condition), 1 152/5 760 décisions respectivement. R1 : mêmes effectifs, **nouvelles graines**, sans réutilisation de la réserve R0. Comparaison appariée entre politiques sur les mêmes mondes, observations et coûts. Somme 480 HELD distincts, 11 520 décisions HELD et 2 304 DEV. Les scénarios sont synthétiques, discrétisés, équilibrés arbitrairement, sans inférence de prévalence. Pas de porte confirmatoire d'adoption ni de p-valeur préfixée. Les bootstraps de coût appariés sont descriptifs post-analyse.

## 2. R0 : charge de modèle, non de tous les comparateurs

À budget 180, sans intervention disponible, nominal :

| Politique | Système correct /60 | Coût moyen |
|---|---:|---:|
| Fixe |60|140,3|
| Aléatoire|60|124,0|
| Minimax |60|116,9|
| Adaptative par question|60|116,9|

Minimax − fixe = −23,42 unités, IC bootstrap descriptif [−28,75 ; −18,28]. Les calculs de prédiction, y compris ceux des options non choisies, sont facturés; le coût du scan de résultats possibles en minimax ne l'est pas encore. Il ne faut donc **pas** conclure que la planification coûte moins cher en pratique.

Biais caché, 180 : minimax produit 33 corrects, 15 faux singletons et 12 ensembles vides; un menu d'interventions aide le choix aléatoire (19→30 corrects, 22→16 faux singletons), mais ne valide aucun effet causal réel. Pour contexte déclaré faux, la vraie hypothèse complète est exclue dans 60/60 cas malgré l'identification de certains labels. Les conditions nominales et masquées conservent le vrai état.

## 3. R1 : coût dominant de planification explicite

Nouveau protocole, nouveaux groupes, unités de calcul plus conservatrices (toutes prédictions et intersections, construction du support, projection par issue potentielle, filtrage terminal). Budget cap commun, pas égalité de dépense réelle. Le coût mesure des tâches dominantes, pas le temps CPU ni des euros d'acquisition. Les charges ne comprennent pas tri/gestion mémoire, lecture du modèle, score final expérimental. Aucune garantie que deux tâches élémentaires coûtent la même énergie ou durée. Le score minimax est une heuristique séquentielle qui minimise le plus grand nombre restant de labels, avec coût de mesure comme départage; il ne résout pas la politique optimale globale.

| Condition (sans intervention) | Budget | Fixe | Aléatoire | Minimax | Adaptative |
|---|---:|---:|---:|---:|---:|
| Nominal, bonne réponse système /60 |240|49|58|26|26|
| Masqué, bonne réponse système /60 |240|51|57|11|11|
| Nominal, bonne réponse système /60 |480|60|60|60|60|
| Nominal, coût moyen |480|204,9|187,9|292,2|292,2|

R1 à 480 sans intervention : minimax − fixe = +87,33 unités, IC95 descriptif [+70,23 ; +105,37]. Le passage R0→R1 change unités, graines et budgets : la comparaison directe des coûts absolus n'est pas permise. L'avantage de R0 ne résiste pas dans ce nouveau banc à plus de charge de calcul. À 960 avec intervention disponible et contexte masqué, minimax dépense 913,8 contre 413,2 pour fixe, sans pouvoir lever la même ambiguïté du contexte. L'adaptative centrée sur la première question non résolue et le minimax global coïncident ici; cela ne démontre pas leur équivalence universelle.

Biais caché, 480 avec interventions : aléatoire 40 bonnes réponses /15 faux singletons; minimax 35/17. Sous 240, minimax 27 bonnes réponses, 0 faux singletons, mais rétention du vrai état 60/60 : ce gain de prudence est lié à l'abstention et à l'insuffisance de budget. Même sans biais, le choix des questions ne rend pas le contexte masqué observable. Les résultats par question, coût, intervention et contexte sont fournis dans les quatre JSON de synthèse; tous les mondes synthétiques peuvent être régénérés par les scripts figés.

## 4. Intégration réelle et non-modification du moteur

V3.6.0 R2 SHA256 4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a.
--inverse-catalog récupère exactement la compatibilité prévue (3 hypothèses), conserve les alias avec une observation future et sépare C8/C9/C10 comme vues candidates. La même sortie intégrée à --h8 avec les rôles axe/cible/contrôle/flux et trois fenêtres préserve à l'identique le rapport H8 sans option : 348 slots des 29 estimateurs, 348 profils signés (C2=84, C3=60, C5=72, C6=132), 1044 profils d'orientation et 87 vecteurs de signes. Les statuts non estimables et catégories restent séparés (integration/additional_audit.json). Ces profils sont un témoin logiciel synthétique indépendant, pas des entrées de l'inverse scalarisé. Le fichier joint ayant une cible future non décodable est correctement refusé; le catalogue externe reste descriptif, sans lien de support certifié. Deux rejeux CLI exacts. Aucun moteur changé, aucune référence4 ni classe physique validée.

Témoin S119-F : catalogue modifié uniquement pour l'illustration logique (pas pour la réserve). L={24}, U={16,24}, les deux hypothèses portent contexte −1, la seconde manque une prédiction indépendante. V3.6.0 reste ABSTAIN_INCOMPLETE_SUPPORT malgré ce label unique conditionnel. Ce cas matérialise la distinction entre certification logique par question et complétude globale; aucun changement de politique d'abstention dans le moteur.

## 5. Reproduction

Depuis ce dossier, avec le monolithe gelé disponible :

    python campaign.py --cohort DEV --output private/DEV
    python campaign.py --cohort HELD --output private/HELD
    python campaign.py --cohort DEV --output private/replay_DEV
    python campaign.py --cohort HELD --output private/replay_HELD
    python audit.py --private private --output audit_replay.json
    python campaign_R1.py --cohort DEV --output private/R1/DEV
    python campaign_R1.py --cohort HELD --output private/R1/HELD
    python campaign_R1.py --cohort DEV --output private/R1/replay_DEV
    python campaign_R1.py --cohort HELD --output private/R1/replay_HELD
    python audit_R1.py --private private/R1 --output audit_R1_replay.json
    OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python integration.py --core /chemin/TLog_V3_6_0_Universel_Candidate.py --output integration_replay
    python /chemin/TLog_V3_6_0_Universel_Candidate.py --inverse-catalog --input integration/early_certificate.json > integration_replay/early_certificate_result.json
    python verify_integration.py --directory integration_replay

R0 165 670 assertions et R1 159 738 assertions d'audit (nombre de comparaisons, pas autant de données indépendantes), huit fichiers de sortie par campagne (DEV, HELD, et leurs relectures) identiques à l'octet près par paire. Les résultats du CLI incluent la vérification explicite de la conservation du registre. Données simulées seules, aucune donnée individuelle humaine ou tiers.
