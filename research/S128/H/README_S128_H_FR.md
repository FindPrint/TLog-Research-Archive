# S128-H — Pourquoi Levina–Bickel peut donner 6,7 sans mesurer D=4
## Conclusion
Le diagnostic de dépendance au plongement est scientifiquement fondé comme **risque métrologique**, et il est maintenant testé. Un bruit blanc scalaire plongé à m=8 donne des valeurs supérieures à 4 sans mécanisme critique; un AR(1) simple fournit aussi des valeurs autour de 6,7. L'archive historique S99-A confirme une forte dépendance à m et aux permutations de M. En revanche, ni le simple signe de M, ni un pic de d_rapide, ni Levina–Bickel ≈6,7 ne prouvent une dimension critique physique. Les nuages spatiaux indépendants de dimension connue restent un autre objet. Aucune modification V3.6.4 ni référence 4.

## 1. Ce que fait V3.6.4 exactement
Version gelée SHA d78ab009da529acaa4314c6780284ee75a9424d6ebd9e9b67fb5fefc3f39a83d.
- **Natif** : two_nn_series appelle _choose_embed_params avec m_target=6, levina_bickel_series avec m_target=8. Le délai AMI est adaptatif, m peut diminuer si peu de points, avec repli tau=1 en support faible. Takens contient n−(m−1)tau vecteurs. Les primitives historiques TwoNN/LB natives ne comportent pas exclusion temporelle Theiler (des variantes de sensibilité distinctes existent dans le moteur). LB natif prend la médiane locale des inverses des moyennes des log-ratios; F3 prend (k−1)/moyenne des sommes des log-ratios. Ce ne sont pas méthodes numériquement interchangeables.
- **F3** : s57_qualified_battery backend='f3' par défaut m_embed=6, donc **les deux** utilisent normalement m≤6. Si m_embed=8 est explicitement demandé, TwoNN garde m≤6 et LB m≤8. Le délai automatique vient de la première ACF sous 1/e, borné à 1..10 dans la batterie; si manque de vecteurs, F3 réduit tau puis m. Les primitives F3 standardisent les colonnes utilisables, sous-échantillonnent par stride ceil(n_vectors/420) si >420 et excluent les voisins dont la séparation d'indices brute est ≤min(6,tau) en batterie. Le k LB est borné 4..10 selon support. Le banc à m=8 explicite des deux primitives n'est donc **pas** la même chose que la batterie TwoNN historique. Une exclusion au moins égale à (m−1)tau évite recouvrement temporel des vecteurs, mais pas toute dépendance d'un processus.
- Le garde S116/C8 signale d>m_effectif sans couper la valeur ni certifier une dynamique. Le nombre de coordonnées du nuage n'est ni le rang effectif ni la dimension spatiale physique. En particulier d_rapide de la Voie1 historique est la médiane des valeurs disponibles CorrelationD2, InformationD1, TwoNN et VisibilityGraph, **pas** Levina–Bickel. Son étiquette de régime utilise ref4 et bande 3,5–4,5, sans nul ou incertitude. Ce calcul n'établit pas que d_rapide est une dimension homogène ou que son pic est causé par du bruit. Ce dernier diagnostic externe précis n'a pas été reproduit.

## 2. Banc primaire gelé
6 groupes par source, 1024 points synthétiques, scénarios bruit blanc, AR(1) rho=.90, sinus à phase régulière sans bruit et sinus avec bruit indépendant .08; pour AR et sinus bruité permutation et IAAFT sur l'extrait exact de chaque longueur et cadence (48 permutations et 48 IAAFT). Longueurs 128/512, cadences 1/2, taus 1/4 exprimés en échantillons de la séquence extraite, m=2/4/6/8. Theiler de batterie et exclusion du recouvrement testés à nuage égal. Les cadences sont deux vues appariées du même signal et ne sont pas des groupes indépendants. Série scalaire bruit blanc : un retard de m coordonnées distinctes possède en population une densité pleine dans R^m; ce n'est **pas** un système physique intrinsèque de dimension m, mais la distribution de l'observation plongée. L'AR gaussien avec innovations continues a également densité pleine à tau fini; la corrélation/anisotropie et longueur finie modifient l'estimation.
 
3 264 lignes de contrôles séries, 144 lignes de géométrie spatiale, 54 batteries qualifiées réelles (18 par backend/configuration). 48/48 permutations exactes en marginale, 48/48 IAAFT marginale exacte, erreur relative spectrale max 0,07011 (48/48 ≤.1). Une faible erreur spectrale n'est pas l'équivalence exacte du nul; IAAFT conserve marginale et approximativement une autocorrélation, ne garantit pas la causalité ni une surrogation valide pour tout processus déterministe. 
Médianes séparées n512, cadence1, tau1, Theiler base F3 :

| Série | LB m2 | LB m4 | LB m6 | LB m8 | TwoNN m8 explicite |
|---|---:|---:|---:|---:|---:|
| Blanc |2,036|3,963|5,779|7,271|7,683|
| AR .90 |1,991|3,638|4,784|5,542|6,512|
| AR permutation |2,044|3,951|5,695|7,135|8,234|
| AR IAAFT |2,025|3,563|4,526|5,347|6,621|
| Sinus propre |1,082|1,084|1,084|1,083|refus6/6|
| Sinus bruité .08 |1,763|2,615|3,103|3,606|6,180|
| Sinus bruité permuté |1,885|3,090|4,248|5,703|5,753|
| Sinus bruité IAAFT |1,905|2,655|3,032|3,444|4,514|

Les quatre critères préfixés passent descriptivement. Blanc m8 LB>4 dans 6/6 et m2<4 dans 6/6, et les deux estimateurs montent de m2 à m8 dans au moins 5/6 cas. Cela ne veut pas dire que toute dimension observée vient du paramètre m : sinus propre LB ≈1 indépendamment de m, tandis que TwoNN s'abstient ici (voisinages/rangs insuffisamment résolus). Le sinus bruité LB m8 n'atteint 6,2–7,2 dans **aucun des 96 contrôles F3** (critère descriptif G5) : l'effet bruit dépend de sa nature et du signal, pas forcément un bruit blanc pleinement dominant. En revanche, blanc n128/m8/tau1 LB médiane 6,542; AR n512/m8/tau4 6,899 et 6,829 après exclusion recouvrement. Un AR .90 de groupe0 avec F3 batterie m_embed8 auto tau7 donne 6,71119. **Plusieurs mécanismes simples donnent donc une valeur proche de 6,7**, sans D critique.
À m8, bruit blanc n128/cadence1/tau1 LB6,542 versus n512 7,271 ; AR 512/tau1 cadence1 LB5,542 vs cadence2 6,050, tau4 cadence1 6,899. Même état latent, changement de support/espacement. Au sens strict le signal AR de contrôle reste stationnaire, pas régime qui diverge. Le F3 TwoNN blanc n512/cadence2/tau1 médiane 8,354 (ambiante8) illustre une surestimation finie sans nouveau degré de liberté. Les diagnostics numériques d>m sont préservés au rapport.
Sur les batteries réelles, tous les 72 champs F3 TwoNN/LB coïncident exactement avec primitives et supports recomputés. Le natif, sous son propre choix AMI, et F3 auto ACF ne partagent pas toujours tau et n'utilisent pas la même moyenne des log-ratios.

## 3. Contrôle spatial indépendant
Nuages gaussiens iid de vraie dimension du support D (1,2,3,4,6,8), projetés isométriquement dans un espace ambiant R8 par base orthonormée. Chaque D a six groupes, n128/512. Sans série temporelle, Theiler=0, k10.

| D du nuage spatial donné | F3 LB n512 | F3 TwoNN n512 |
|---:|---:|---:|
|1|.998|.976|
|2|2.027|2.091|
|3|3.074|3.256|
|4|3.923|4.041|
|6|5.748|6.140|
|8|7.282|7.557|

Avec dimension ambiante constante, les estimateurs répondent à des structures géométriques différentes. Cela montre qu'ils ne lisent pas seulement le nombre de colonnes, et justifie un contrôle indépendant de la géométrie/spatialité. C'est un support euclidien gaussien simple, pas une simulation d'Ising spatiale ou une dimension fractale universelle; les biais de taille finie subsistent.

## 4. Réanalyse S99-A historique, distincte et exploratoire
Archive publique vérifiée SHA a5f66765fb595170b9f2c233917981ec16767a9fbfeda39ffcf36b0ee8f8d195 et 64 SHA de chaînes critiques. Toutes D2–5, quatre tailles chacune, quatre chaînes par taille, 1 024 observations de magnétisation scalaire M à chaque chaîne. Les 4 flips Wolff par observation sont des pas algorithmiques, pas chronologie d'évolution physique. S99-A donne D topologique déclaré indépendamment; aucune nouvelle mesure spatiale ici. Perte de signe/ordre par permutations contrôlées, blanc de même n. Le protocole historique secondaire a été figé avant lecture des valeurs M; il ne consomme pas une nouvelle réserve indépendante.

Médianes LB à tau=1, chaque D/variante 16 chaînes :

| D réseau | M natif m4 | M natif m8 | M F3 m8 | M permuté F3 m8 | Blanc F3 m8 |
|---:|---:|---:|---:|---:|---:|
|2|3,552|2,911|3,665|3,869|7,386|
|3|3,757|5,597|5,489|5,576|7,250|
|4|3,513|5,859|5,909|6,455|7,292|
|5|3,266|5,397|5,569|6,765|7,246|

Pour D4, les 16 LB natifs m4 sont <4 et les 16 m8 sont >4 sur les mêmes chaînes. Le D réseau est 4 et n'a pas changé. Même M permuté préserve marginale et change la dynamique de retard : LB F3 m8 6,455; 14/16 valeurs entre6,2 et7,2. Le blanc indépendant m8 7,292 sans structure spatiale 4. Les deux nuls répondent à des questions différentes : permutation contrôle les marginales discrètes du magnétisme (donc les ex aequo), blanc contrôle un bruit simple de support plongé. Le D2 de petite taille présente beaucoup de répétitions/granularité possibles; les valeurs non monotones en m ne prouvent pas une causalité sur la taille. 
La voie native AUTO m_target8/AMI donne notamment D4 L4 C0=6,51816, C1=6,82936, C2=6,52896, C3=6,69347, tous m8 tau1. Nous retrouvons donc une valeur proche de 6,7 dans des chaînes **identifiées**, mais ne prétendons pas qu'il s'agit du fichier ou de la route de l'autre audit. Le D4 L4 est un très petit système fini. Il ne faut pas substituer LB au D spatial.
Sur les 16 D4, huit moyennes M sont négatives; lag1 échantillonné (−.0198 à +.2242) dépend des chaînes algorithmiques. Negation M→−M pour les 64 séries à m8 tau1 : tous 256 couples (64×2 backends×2 estimateurs) concordent à tolérance numérique. La réflexion globale est une isométrie du nuage; le signe de l'aimantation à champ nul ne détermine donc pas la dimension ou le signe de TLog. La différence de moyenne signée et un d−4 sont deux quantités distinctes. Observables statiques du régime critique d'Ising, couplage en fonction de L, E, S_kmin et chronologie d'échantillonnage doivent rester distinguées.

## 5. Reproduction et prudence
35 405 assertions indépendantes dont 32 recalculs primitifs via matrices de distances et log-ratios indépendants. 3 264 lignes principales, 144 spatiales et 768 historiques, 54 batteries. Rejeu primaire des cinq fichiers et historique des deux fichiers exacts. Source S99 originale non modifiée, non dupliquée dans les archives H; provenance et empreintes publiques. Données générées et preuves calculées intégrales en sauvegarde privée. Reproduire avec python run.py --core /chemin/V364.py --out replay ; python s99_exploratory.py --core /chemin/V364.py --archive /chemin/S99_A_Ising_2D_5D_Public.zip --out replay ; python audit.py replay /chemin/S99_A_Ising_2D_5D_Public.zip audit_replay.json. Deux cœurs au maximum. 
Recommandation : qualifier m_effectif/tau/Theiler/n_points/stride et rang géométrique indépendant avant interprétation, tester nuls de marginale et de spectre au même support, mesurer D spatial à partir de la géométrie déclarée ou nuages indépendants, pas d'un seul signal scalaire Wolff. Aucun seuil 4 généralisé, aucune calibration ajustée pour faire passer LB à 4.
