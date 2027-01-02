# S121-C — Certificats conditionnels par question et acquisition MC

**Conclusion :** l'arrêt par question peut économiser substantiellement du calcul dans un catalogue fini bien déclaré. Une politique simple préétablie suffit ici; l'adaptation MC n'apporte pas de supériorité générale. Une enveloppe instrumentale invalide peut toujours produire une fausse unicité. Pas d'adoption automatique.

## Dispositif

Moteur inchangé V3.6.1 SHA256 b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732. Le programme appelle directement sa fonction réelle finite_inverse_catalog à chaque étape, sans réimplémentation de la règle de certification, et joint toutes les coordonnées déjà acquises, leur provenance déclarée et leur fidélité. Le MC du moteur est purement diagnostique; un plan MC distinct utilise au plus quatre candidats pour proposer la prochaine acquisition, jamais pour exclure ou certifier. Les vues conservent L (témoins robustement compatibles), U (hypothèses non exclues), et quatre questions: système, contexte, transport, effet potentiel du modèle. Les réponses sont conditionnelles, sans probabilité ni causalité physique.

Le modèle indépendant des campagnes précédentes utilise 36 états (A,B,G,C). Observation cible Y(0)=16(A+B)+4C, axe=16C. Intervention fictive du SCM Y(1)=Y(0)+16A(1−C). Cet effet dérivé de l'hypothèse ne prouve aucune causalité réelle; si C=1, l'intervention n'ajoute pas d'effet. Les données sont synthétiques et les coordonnées de même support rectangulaire sont supposées conjointement réalisables. La simulation n'infère pas d'intervention à partir des estimateurs; aucun changement du registre ni moyenne de dimensions.

25 DEV et 100 HELD, cinq conditions équilibrées distinctes: nominal, déclaration de résolution inégale, joint non qualifié, échange caché du capteur et menu limité. La résolution inégale est un test de **déclaration d'invalidité** après acquisition d'un capteur, non une mesure reproduisant effectivement la quantification à pas 8: les valeurs nominales sont maintenues mais l'enveloppe n'est plus déclarée valide. Le joint non qualifié est bloqué dès le départ. L'échange caché A/B rend les sondes sensibles à l'instrument incompatibles avec la vraie hypothèse du catalogue, tout en permettant de faux labels. Les enveloppes nominales sont exactes pour cette simulation discrète à erreurs indépendantes bornées, pas pour un système physique.

Plan et coûts figés avant HELD; une révision DEV seulement du plafond 1600/3200 à 4200/10500 a été nécessaire parce que le premier appel moteur coûtait déjà 1034 unités et ne pouvait presque pas fournir de témoin avec l'ancien plafond. R0 conservée séparément. Aucun réglage sur la réserve. 800 DEV et 3200 HELD décisions (32 configurations appariées par groupe, pas 3200 groupes indépendants); 2946/11226 appels au vrai moteur respectivement. Comparaison strictement par même question assignée, budget, accès et groupe; seul le critère d'arrêt (question vs tous labels) change dans la comparaison dédiée.

## Travail facturé

Coûts: mesures, accès évalué, modèle rapide par candidat-coordinate, raffinement exact robuste, planification MC et chaque nouvelle exécution du catalogue (matrice, projections, métadonnées, diagnostic MC). Les bornes déjà construites restent en cache mais chaque appel paie son traitement. Chaque cote prospective évaluée du plan MC est facturée, même non choisie; le sample n'est pas un oracle gratuit. Les coefficients sont des unités conventionnelles de tâches dominantes, pas du temps CPU, des dollars, des joules ou une mesure exhaustive de toutes les instructions Python. Les tests d'affordabilité des options rejetées avant examen du modèle, tri/gestion mémoire, sérialisation du rapport et score expérimental final ne sont pas facturés. Aucun coût physique ou avantage énergétique n'est donc démontré. Même plafond, non dépenses égales.

Les politiques considérées sont fixe, random, simple (ordre par question), MC-plan (score heuristique du pire nombre de labels sur petit échantillon de candidats). Le SCM interventionnel est autorisé ou non séparément; cette modalité ne certifie aucune indépendance réelle. Chaque groupe utilise les mêmes erreurs simulées pour tous comparateurs.

## Résultats HELD

Nominal, plafond 10500 avec menu intervention disponible:

| Politique | Question seule: bonnes /20 | Coût moyen question | Tous labels: bonnes /20 | Coût moyen tous |
|---|---:|---:|---:|---:|
| Fixe |15|5780,4|15|9572,3|
| Simple |20|3111,2|20|8641,0|
| Aléatoire |17|4439,9|17|7962,6|
| MC-plan |20|3212,6|20|9320,9|

La règle simple économise 5529,8 unités par groupe environ dans ce cas (~64 %), l'arrêt MC-plan économise 6108,3 (~66 %), mais MC-plan coûte davantage que simple avec même 20/20. Aucune supériorité d'apprentissage/adaptation démontrée. Sur les 1600 duels arrêt-question/tous, 753 économisent du travail, 3 075 522 unités économisées au total; moyenne nominale 2587,3 unités sur 320 configurations appariées (tous plafonds/menus/politiques). Le joint non qualifié arrête immédiatement et ne gagne rien.

L'arrêt sur la première réponse d'une sous-vue permet de conserver sa portée; l'analyse globale ultérieure peut manquer de témoin exact sur une coordonnée supplémentaire ou bloquer une déclaration: dans 364/1600 duels, la réponse unique de l'arrêt-question n'est plus disponible dans la dernière vue de l'analyse globale. Ce n'est pas une « meilleure vérité » de la sous-vue, ni une incohérence de la théorie L/U; il faut conserver la sous-vue avec sa propre provenance et ses hypothèses. Condition de résolution inégale, politique fixe à haut plafond: 7/20 bonnes réponses tôt, 0/20 à la dernière vue; simple 15→1/20, aléatoire 14→7, MC-plan 12→12. Cette comparaison ne valide pas une calibration automatique du capteur.

Biais caché, haut plafond, menu intervention ouvert: simple et MC-plan 16 bonnes/4 fausses sur 20 en arrêt-question; la vraie hypothèse retenue seulement 16/20. La stratégie globale fixe ou simple finit à 5/20 vrais états retenus sur biais caché. La preuve numérique conditionnelle ne protège pas contre une enveloppe mensongère. Dans le menu limité, même à haut plafond toutes politiques plafonnent à 16/20 questions correctes. Les interventions de modèle ne créent pas d'accès réel.

## Témoin CLI et audit

Le CLI réel reproduit dans la réserve le cas groupe 0: L={18}, U={16,18}; label système 0 conditionnellement unique, alors que le statut global reste ABSTAIN_INCOMPLETE_SUPPORT, et le transport demeure ambigu. L'absence de déclaration de faisabilité jointe bloque les quatre réponses. Une valeur future non décodable est refusée comme témoin robuste. Les trois appels CLI donnent exactement les résultats de la méthode importée. Aucun code moteur modifié.

Reproduction (moteur gelé externe):

    python campaign.py --core /chemin/TLog_V3_6_1_Universel_Candidate.py --cohort DEV --output private/DEV
    python campaign.py --core /chemin/TLog_V3_6_1_Universel_Candidate.py --cohort HELD --output private/HELD
    python campaign.py --core /chemin/TLog_V3_6_1_Universel_Candidate.py --cohort DEV --output private/replay_DEV
    python campaign.py --core /chemin/TLog_V3_6_1_Universel_Candidate.py --cohort HELD --output private/replay_HELD
    python audit.py --private private --output audit_replay.json
    python cli_check.py --core /chemin/TLog_V3_6_1_Universel_Candidate.py --rows private/HELD/rows.json --output cli_replay

Les données sont entièrement simulées et régénérables; traces détaillées conservées dans le ZIP privé par commodité. Le registre des coûts et les audits n'impliquent aucune validation de l'universalité de la référence 4, ni adoption de nouvelles classes. C8 observabilité/certificats conditionnels; C9 déclaration/qualification des enveloppes et résolution; C10 accès/mesure/choix d'acquisition: rôles méta séparés.

L'audit indépendant a comparé les intervalles robustes et rapides à un oracle exact, vérifié les inclusions L⊆E⊆U sous garanties, projections, budgets, coûts du moteur et des bornes, ainsi que les préfixes appariés des arrêts par question. Les quatre fichiers DEV/HELD par paire de rejeu sont identiques à l'octet près. Voir audit.json pour le décompte exact des assertions (pas le nombre de mesures physiques indépendantes).
