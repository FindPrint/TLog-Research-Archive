# S118-A — Fast/Robust inverse : accélérer sans exclure une hypothèse non testée

**Résultat nouveau :** sur ce catalogue synthétique et pour la vue cumulée, des enveloppes analytiques Fast suivies d'évaluations Robust reproduisent intégralement l'ensemble exact dans 132/132 mondes HELD, sous un plafond de 75 % du coût exhaustif déclaré. Coût simulé moyen nominal réduit de 39,75 %, non une accélération CPU mesurée. À plafond 50 %, l'information conservée s'améliore mais 94/96 mondes restent incomplets. À 25 %, aucune décision complète. Les alias exacts et la possibilité d'une calibration instrumentale erronée demeurent. Banc externe, V3.6.0 intacte. Aucun verdict physique, causalité ou référence 4 universelle. Nos questions inverses I1–I4 sont **distinctes** des Q1–Q4 historiques (extrêmes, transition, flux, changement interne).

## 1. Enveloppe certifiée, compatibilité et non-exclusion

Catalogue cartésien S117 de N=11 520 hypothèses : réaction mono/dual, support infini/16/64, acquisition locale/uniforme, D=1…10, α=.5…2, λ et κ déclarés, dérives commune et différentielle. Nouvelles perturbations bornées, groupes indépendants par monde, trois niveaux temporels, deux capteurs. 
Sur le réseau séparable périodique de L points, q_L(t)=L⁻¹Σ_j exp[−κt(4sin²(πj/L))^(α/2)]. Par symétrie j↔L−j, les termes uniques j=0…L/2 ont multiplicité m_j égale à 1 (zéro, Nyquist) ou 2. Sur ce demi-spectre ω_j croît ; si Fast garde j≤K, on obtient

    s_K(t) ≤ q_L(t) ≤ u_K(t)
    u_K(t)=s_K(t)+(L−Σ_{j≤K}m_j)exp(−κtω_(K+1))/L.

Preuve : le reste omis contient un nombre connu de termes positifs chacun inférieur au premier terme omis. Logarithme croissant et s_K>0 (mode j=0). Pour le retour local D normalisé à t0=1,

    D[ln s_K(t)−ln u_K(1)] ≤ D ln(q_L(t)/q_L(1)) ≤ D[ln u_K(t)−ln s_K(1)].

Réaction et dérives s'ajoutent exactement ; acquisition uniforme et continuum ont leurs propres formules exactes déclarées. Une enveloppe disjointe de la mesure exclut réellement l'hypothèse **conditionnellement aux bornes, au générateur et au catalogue**. Une intersection d'enveloppe large ne démontre pas la faisabilité exacte du modèle ou de toutes ses contraintes conjointes. Les matrices Fast de K=1,2,4,8 sont contrôlées exhaustivement contre Robust à tolérance flottante 10⁻¹¹ ; l'audit indépendant reconstruit le spectre complet par cosinus.

Trois statuts conservés (correspondance conceptuelle V3.6.0) :
- exclu par disjonction qualifiée Fast ou Robust ;
- non exclu mais support incomplet / Robust pas évalué ;
- compatible après évaluation exacte sur toutes les coordonnées de la vue.

Une question reçoit une réponse conditionnelle seulement si sa projection est singleton **et** tous les états encore non exclus ont reçu le test exact. Les hypothèses non visitées restent non exclues. Des coordonnées et signes distincts ne sont jamais moyennés.

## 2. Protocole et budget

48 mondes DEV, 132 HELD disjoints des réserves S117 : 96 nominaux, 12 α hors grille, 12 supports LOCAL L=32 absents, 12 biais de capteur commun +.24(t−1). Le contrat de tirage exclut également S117-A2. Réalisation bornée par monde (écart .03 des log-ratios). Les vues micro, méso, macro, micro+méso et cumulée sont distinctes, évaluées rétrospectivement sur les mêmes hypothèses interrogées. Pas de pseudo-réplication par fenêtre. **Les priorités de raffinement sont définies par la vue cumulée, donc les résultats des vues locales ne constituent pas une prédiction au temps de la micro-fenêtre.**

Coût déclaré en opérations abstraites : 16 opérations de comparaison, neuf temps y compris t0, termes exponentiels de réaction + termes spectraux uniques. Fast paie ses termes de troncature, sa borne de queue et son arithmétique d'intervalle ; Robust réinterrogé paie un appel entier même si des calculs pourraient être réutilisés. Les matrices exactes sont pré-calculées hors coût pour l'audit et l'oracle; les politiques ne consultent que les valeurs des appels payés pour leurs décisions de filtrage. Le budget de requêtes simulées ne mesure ni temps CPU, ni coût énergétique/monétaire, ni économie réelle sur la création/mise en cache du catalogue, ni précision empirique des enveloppes. Aucune prétention au coût end-to-end.

| Plafond par monde | Unités | Exhaustif |
|---|---:|---:|
| 25 %|266 400|1 065 600|
| 50 %|532 800|idem|
| 75 %|799 200|idem|

Comparateurs : Robust fixe stratifié, Robust fixe par coût croissant, MC uniforme non adaptatif sans remise (Robust à chaque appel), Fast/Robust par enveloppes puis raffinements exacts; oracle exact complet hors budget. Même plafond, sans consommation artificielle du reste. Lecture MC naïve limitée aux candidats visités mesurée séparément, jamais pour certifier. 
DEV : grille K=1/2/4/8, ordre stratifié/coût, escalade distance au milieu d'enveloppe rapportée au coût/fixe. Choix gelé minimisant le total d'étiquettes projetées excédentaires sur 15 questions, puis états excédentaires et coût. Ce score n'est pas une dimension moyenne, ni un vote d'estimateurs. Aucun réglage HELD. Empreinte DEV calculée avant première génération HELD.

| Plafond | K choisi DEV | Ordre Fast | Raffinement |
|---|---:|---|---|
|25 %|1|coût croissant|distance |
|50 %|1|stratifié|distance |
|75 %|2|stratifié|distance |

Coût passe Fast complète : K1 504 960, K2 539 520, K4 608 640, K8 698 880. Si Fast n'est pas moins cher que Robust ou n'a plus de queue, calcul exact (coût Robust).

## 3. I1–I3 : résultats HELD

Les 96 mondes nominaux conservent la vraie hypothèse dans toutes vues/ensembles conservateurs, à chaque budget. L'ensemble exact est inclus dans tous les ensembles conservateurs y compris les 36 contre-exemples hors contrat. Les projections cumulées n'élargissent jamais le parent. Aucune garantie contre biais caché : l'inclusion est conditionnelle à la définition de l'oracle.

Nombre total **d'états conservés en plus de l'oracle exact**, 96 mondes nominaux, vue cumulée :

| Budget | Fast/Robust | Robust coût fixe | Robust stratifié | MC conservateur |
|---|---:|---:|---:|---:|
|25 %|321 097|332 613|817 486|817 477|
|50 %|49 402|156 277|544 970|545 931|
|75 %|0|77 276|272 572|272 795|

L'ensemble exact cumulé moyen contient 165,94 états (15 930 total). À 75 %, Fast reproduit toutes les projections et tous les ensembles de candidats exhaustifs des **132/132 mondes HELD**, pas seulement leurs singletons ; les non-exclus reçoivent tous le test exact. Coût moyen : nominaux 642 064,74 (60,25 % du coût complet) ; tous HELD 640 853,87 (60,14 %). L'audit externe reconstruit les 11 520 enveloppes K2, vérifie que le coût de raffinement des états non-exclus encore incomplets rentre dans le budget pour chaque monde. Gain spécifique au coût spectral déclaré et à ce catalogue. À 50 %, Fast réduit le volume mais seules 2/96 vues cumulées ont un support complet. À 25 %, 0/96. Les trois comparateurs Robust partiels restent incomplets 96/96 à tous les budgets, sans verdict.

| Budget Fast | Vues cumulées complètes | D singleton complet | D−4 singleton complet |
|---|---:|---:|---:|
|25 %|0|0|0|
|50 %|2|1|2|
|75 %|96|39|42|
|Oracle exact|96|39|42|

À 75 %, même l'exact ne donne qu'une réponse dimension 39/96, orientation D−4 42/96, malgré mécanisme et acquisition décidés 96/96. Orientations D−2, D−6 : 41/96 chacune ; trois orientations conditionnelles D−α(p+1) décidées chacune 44/96. Une convergence Fast/Robust ne définit donc pas D ni une référence universelle.

### Gains signés par question, plafond 50 %

Cardinalité projetée conservatrice, cumulée : (réduction / égalité / élargissement) appariés sur 96 mondes nominaux.

| Question | Fast vs MC conservateur | Fast vs Robust coût fixe | Fast vs Robust stratifié |
|---|---:|---:|---:|
|I1 M|2/94/0|2/94/0|2/94/0|
|I2 D|32/64/0|32/64/0|32/64/0|
|I2 α|3/93/0|3/93/0|3/93/0|
|I2 signe D−4|11/85/0|11/85/0|11/85/0|
|I3 acquisition A|44/52/0|0/96/0|44/52/0|

Les quinze projections et toutes vues/budgets sont conservées individuellement. Un candidat supplémentaire peut partager une étiquette et ne pas affecter la projection : le gain sur le nombre d'états ne se répercute pas nécessairement sur les questions/décisions.

### Pas de victoire précoce par niveau

Le même calcul Fast à 75 % raffine pour l'ensemble cumulé. Sur une vue locale rétrospective, certains états éliminés par une autre vue restent pertinents/incomplètement évalués :

| Vue | États excédentaires | Mondes incomplets |
|---|---:|---:|
|micro|245 185|96|
|méso|65 697|96|
|macro|4 520|83|
|micro+méso|65 658|96|
|toutes|0|0|

Il faudrait définir et payer séparément une vraie stratégie de temps causal / budget croissant par disponibilité. Ne pas attribuer cette capacité au banc cumulé.

## 4. MC naïf, alias et hors contrat

À 50 %, limiter le catalogue aux seuls candidats Robust visités par MC donne 12/96 fausses absences malgré oracle non vide, et un singleton D faux. À 25 %, 23 faux vides, 4 singletons D abusifs dont 2 faux D; à 75 %, 8 faux vides. L'ensemble MC conservateur ne fait pas ces exclusions : il est trop large et s'abstient. Une hypothèse non visitée n'est pas réfutée.

Alias exact du continu local : (D=2,α=1,λ=.02,c=0,κ=.5) et (D=4,α=2,λ=.08,c=.06,κ=2) avec d=.03 identique donnent les mêmes 16 observations : D/α et λ−c identiques. Aucun nombre d'appels Fast ou Robust, ni budget augmenté, ne rompt cet alias si les observations sont les mêmes.

À 75 %, Fast reproduit les limites de l'oracle :
- α hors grille 1.25 : 4/12 vides, 8 demeurent compatibles ;
- support local L=32 : 11/12 vides, un compatible ;
- gain temporel caché commun : 9/12 vides, 3 demeurent compatibles dont un singleton λ faux malgré exhaustivité exacte conditionnelle.

Ce ne sont pas des taux d'erreur empiriques. Le vrai état hors catalogue ou hors borne peut être exclu même par l'oracle. Nécessité de C8, métrologie et nuls indépendants, pas de probabilité physique.

## 5. I4 : quelle acquisition complémentaire ?

À partir de micro+méso, plafond 50 %, planification minimax sur les non-exclus conservateurs : plus petite cardinalité maximale des étiquettes après une mesure simulée bornée. 11 sondes S117 de coût expérimental nominal commun **déclaré**. Le menu utilise une **table externe de prédictions pour toutes les hypothèses**, y compris non examinées dans le calcul inverse ; coût de production, consultation et optimisation non intégré au budget Fast/Robust. Sonde choisie évaluée ensuite contre le catalogue exact micro+méso. Pas d'égalité démontrée du coût end-to-end. Le λ fixe s'abstient seulement si l'ensemble oracle micro+méso est vide ; MC naïf s'abstient si ses seuls visités compatibles sont vides. Aucun coût physique, accessibilité ou indépendance instrumentale établis.

| Question | Minimax oracle | Minimax Fast | Minimax Robust coût fixe | Minimax MC conservateur | MC naïf | λ fixe |
|---|---:|---:|---:|---:|---:|---:|
|D|96|96|96|96|84|39|
|α|96|96|96|96|84|39|
|D−4|96|96|96|96|85|42|
|M|96|96|96|96|85|96|
|A|96|96|96|96|85|96|

MC naïf s'abstient 11/96. **Aucun gain Fast sur les alternatives conservatrices dans la réponse finale.** Une mesure D ±.35 suffit trivialement à départager les D entiers et une sonde α ±.06 le menu discret si réellement disponibles. Fast choisit D géométrique 95/96; MC conservateur et Robust coût fixe 96/96. Pour α, Fast choisit Fourier 44/96 et α direct 52/96, les ensembles larges α direct 96/96. Pas de supériorité sur la mesure directe, ni de preuve qu'un choix nominal réduit le prix ou permet une meilleure acquisition réelle. Mécanisme/acquisition peuvent déjà être départagés sans acquisition supplémentaire dans certaines vues.

## 6. Entrée CLI réelle, vérifications et verdict

Témoin de branchement à quatre hypothèses hors réserves : route --inverse-catalog de V3.6.0 gelée SHA256 4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a. Deux copies **logiques** des mêmes observations ("coarse" enveloppe calculée, "robust" prévision ponctuelle si évaluée) : aucune nouvelle observation indépendante, aucun poids statistique double. L'interface prend des bornes déclarées, sans scheduler Fast intégré. La prévision Robust manquante expose le statut incomplet.

- exhaustif : h0, CONDITIONAL_SINGLETON_NOT_CERTIFIED ;
- partiel Fast et non-examinés : h0,h3 retenus, aucun complètement testé, ABSTAIN_INCOMPLETE_SUPPORT ;
- MC d'une hypothèse manque h0, sans détruire le résultat du catalogue déclaré.
Les deux sorties ont physical_qualification et causal_inference à NOT_ESTABLISHED. Preuve de représentation, pas d'intégration du planificateur ni de bornes disponibles pour des données réelles.

57 151 assertions primaire + 11 806 audit indépendant (11 520 enveloppes K2, contrôle coût et totalité du raffinement par monde) + 12 CLI = **68 969**. Plusieurs assertions structurelles sont redondantes, pas de réplications physiques. Deux exécutions déterministes, résultats et config DEV identiques. Aucun fichier tiers ou donnée humaine.

**Recommandation :** Fast peut exclure seulement lorsque l'enveloppe est certifiée ; sinon il aide à prioriser Robust, jamais à éliminer hors garantie. Portée conditionnelle/rectangulaire. Déclarer unités, coût, précision, support, hypothèses et disponibilité avant d'utiliser les 29 champs réels. C1–C8 et les propositions séparées de méta-rôles C9/C10 restent inchangés; préserver orientations et TLog original. Aucune universalité de 4.

### Reproduction

    python multifidelity.py --only-dev
    sha256sum -c DEV_FROZEN.sha256
    python multifidelity.py --held-only
    python audit.py
    TLOG_V360=/chemin/vers/TLog_V3_6_0_Universel_Candidate.py python cli_witness.py
    sha256sum -c SHA256SUMS

Versions Python 3.12.16, NumPy 2.3.5 (JSON). Résultats, graines, coûts et états auxiliaires archivés.
