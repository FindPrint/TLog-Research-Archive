# S97-B — acquisition adaptative et limites C7/C8
96 mondes réservés et trois étiquettes appariées par monde. Les 48 mondes DEV et 48 CAL sont disjoints; 192 batteries F3 V3.4.2, 5568 entrées typées sur préfixes. Les méthodes choisissent au plus un opérateur avant d'accéder à ses 96 observations, budget de 192 créneaux (pas de coût physique universel). 6/12 portes locales passent: quatre duels contre fixe et aléatoire et deux d'abstention nominale. Les portes ne constituent pas une validation globale.

|Méthode|Brier HELD|Couverture|Risque retenu|
|---|---:|---:|---:|
|FIX_A|0,118073|71,88%|15,94%|
|FIX_B (meilleur fixe CAL)|0,117490|89,58%|23,64%|
|FIX_R|0,222222|100%|66,67%|
|RANDOM|0,157508|100%|42,36%|
|SIMPLE|0,037982|70,49%|0%|
|ADAPT_RAW|0,031768|71,53%|0%|
|ADAPT29|0,031788|71,53%|0%|
|ORACLE|0,031768|71,53%|0%|

La politique RAW choisit l'opérateur de l'oracle dans 96/96 cas, ADAPT29 dans 94/96 (deux repliements R); les 29 champs n'apportent pas de gain face au simple. RAW vs SIMPLE : gain 0,006214, IC99 [-0,001387 ; 0,016153] ; 29 : 0,006193, IC99 [-0,001382 ; 0,016799], deux portes non franchies. Un contrôle exploratoire après HELD remplaçant le repli SIMPLE R par l'autre opérateur complémentaire disponible obtient un Brier 0,034368 et 95/96 choix identiques à l'oracle; cette variante n'est pas une validation indépendante. Le résultat favorise l'acquisition adaptée au support, mais ne montre pas une supériorité propre aux estimateurs. Le simulateur rend le régime du préfixe très informatif, et le comparateur simple utilise précisément ce signal; examiner d'autres mécanismes et une vraie acquisition indépendante est nécessaire.

C7 maximum nul CAL: 2/96 FP RAW (puissance 87,5%), 3/96 ADAPT29 (91,15%), aucune borne supérieure 95% <= 5%. C8 sous support déclaré: 0 erreur parmi 206/288 décisions retenues chacune, mais la couverture HELD est inférieure aux 80% recherchés sur CAL. Le seuil minimal HELD préfixé était 60%. Le biais de signe commun inverse exactement les observations et probabilités des deux états non-nuls, sans altérer le préfixe ou le masque de support: risque 79,13% parmi les décisions retenues des deux politiques. Ce biais ne peut être détecté avec les mesures disponibles, même en présence de l'oracle d'opérateur. Une observation indépendante du gain ou du signe serait nécessaire. Aucun régime physique certifié, aucune preuve du seuil 4.

Protocole et script figés avant HELD; ZIP pré-réserve SHA-256 0cb7e4a51f5621b10a45f6b50a1109f2f0c9e98dbf629dd699b3e2af49e38846 (conservé séparément). Rejeu HELD/PRED/RESULTS strictement identique. 9799 assertions indépendantes, dont alias caché et choix dans le support déclaré. La seule modification de code avant gel (pendant DEV/CAL) ajoute une sérialisation explicite des types scalar NumPy; aucun changement des critères ni des données. Aucun changement de monolithe.

Reproduction: placer le dossier sous s97/B, et le monolithe à s95/root/deliver/TLog_V3_4_2_Universel_Candidate.py, SHA-256 950df6e54188440b213aac04422df65b5bbff35cf59f1bbec550a01aa42e0b06. python run.py replay ; python audit.py. Ne pas reconstruire le gel original dans le même dossier. Le contrôle SIMPLE posthoc se reproduit avec python simple_fallback_posthoc.py (non prévu dans le gel).
