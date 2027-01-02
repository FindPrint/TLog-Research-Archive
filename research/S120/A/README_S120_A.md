# S120-A — V3.6.1 candidate : certificat logique inverse par question

**Une seule extension opt-in intégrée au catalogue fini existant.** V3.6.0 originale préservée, théorie et registre des 29 champs inchangés. Le monolithe ne crée pas de nouveau modèle physique, ne décide pas de régime, n'infère aucune causalité ou probabilité postérieure. Les C1–C8 historiques restent intacts; C8–C10 candidats désignent des qualifications, pas des classes physiques ajoutées.

Parent exact SHA256 4aa04a6f4fcc9ae2c433c0d68db228ac2fa7b4ccd1dba9ff667782db6373598a. Candidat final R1 SHA256 b965636e249a198dde78e9c6182f468d920836d666207fdd7279ecf3dda13732, 1 114 280 octets. Reconstruction déterministe vérifiée. R0 conservé comme brouillon identifié, non version active. R1 clarifie le périmètre et le lien aux tuples conjoints (REVISION_R1.md), sans modifier les règles ni les réserves.

## 1. Ce que le certificat démontre

Dans un catalogue fini déclaré H, soit E l'ensemble des mécanismes effectivement compatibles **dans le modèle cartésien exact déclaré**, L les témoins robustes dont toutes les coordonnées de la vue satisfont la condition exacte, U les états non exclus par une disjonction qualifiée. S'il y a une garantie d'enveloppe externe valable, une disjonction Fast exclut un état; un chevauchement Fast ne prouve aucune existence.

Sous les seules hypothèses déclarées L⊆E⊆U. Pour une question q, q(L)⊆q(E)⊆q(U). La logique exhaustive S119-F est :

| Condition | Statut logique | Réponse |
|---|---|---|
|U=∅|CONDITIONAL_CATALOG_REFUTED|catalogue réfuté dans la portée déclarée|
|q(L) contient au moins deux étiquettes|CONDITIONAL_PROVEN_LABEL_AMBIGUITY|ambiguïté démontrée|
|L non vide, q(U) singleton|CONDITIONAL_UNIQUE_LABEL|étiquette conditionnelle unique|
|L vide, U non vide|NO_EXACT_COMPATIBILITY_WITNESS|pas de témoin d'existence|
|autre|CONDITIONAL_LABEL_UNDETERMINED|réponse non déterminée|
|garanties non déclarées/false|ABSTAIN_UNVALIDATED_DECLARATIONS|aucun certificat logique|

La présence d'un singleton **U** seul ne certifie rien. Si L non vide et tous les états de U partagent la même étiquette, cette question est déterminée même quand L≠U. Il n'en découle pas qu'un mécanisme unique ou une dimension physique est établie. Une étiquette différente existe peut-être pour une autre question. Les joint labels sont chaque tuple déjà déclaré dans catalog.hypotheses[].labels, relié par ID aux ensembles des vues et à label_members. **Les projections marginales ne sont pas recombinées par produit cartésien.**

Le statut de support issu de V3.6.0 (dont ABSTAIN_INCOMPLETE_SUPPORT) demeure strict. Le certificat logique distinct peut établir une unique étiquette conditionnelle malgré ce statut, mais il ne change pas le support. MC est un diagnostic de couverture des identités U et L; aucun tirage, fréquence ou score ne détermine une question, une compatibilité, ni une exclusion. Le moteur n'exécute pas de simulateur, pas d'algorithme Fast/Robust interne, pas de Monte-Carlo causal, ni d'inférence probabiliste.

**Point crucial :** l'intersection des marges ne prouve pas une compatibilité conjointe lorsque les erreurs, paramètres communs ou dépendances restreignent le support. Une déclaration explicite joint_cartesian_feasibility_declared est exigée : la faisabilité conjointe doit exactement coïncider avec l'intersection des deux produits cartésiens (observations ET prédictions) pour toute vue. Sinon les tests marginalement disjoints demeurent sûrs sous leurs autres garanties, mais un chevauchement exact marginal ne produit jamais un L. Le moteur ne vérifie pas physiquement cette déclaration. Un catalogue incomplet ou une calibration commune fausse peut induire des conclusions conditionnelles qui ne décrivent pas le vrai système.

## 2. Utilisation (même interface)

    python TLog_V3_6_1_Universel_Candidate.py --verify
    python TLog_V3_6_1_Universel_Candidate.py --selftest-all
    python TLog_V3_6_1_Universel_Candidate.py --inverse-catalog --input example_certificate_catalog.json

Même route H8 avec observability.inverse_catalog. En cas de souhait, H8 garde l'export --figures-dir en SVG; l'aperçu présente séparément la décision de support et le certificat logique. Les coordonnées physiques/H8 réelles sont distinctes des déclarations du catalogue externe; aucun lien causal ou équivalence implicite n'est établi par H8.

Le schéma de base reste tlog-finite-inverse-v1. Sans certificate_contract, l'ensemble, les statuts, la sortie logique, les limites et la sémantique historiques restent inchangés. Les clés de fidélité non opt-in sont refusées. Pour activer, ajouter explicitement :

    "certificate_contract": {
      "schema": "tlog-finite-inverse-certificate-v1",
      "scope": "DECLARED_FINITE_RECTANGULAR_CATALOG_ONLY",
      "provenance": "source qui établit les bornes",
      "scope_description": "portée mathématique précise",
      "finite_catalog_scope_complete_declared": true,
      "observation_bounds_valid_declared": true,
      "exact_rectangular_predictions_declared": true,
      "outer_envelopes_valid_declared": true,
      "joint_cartesian_feasibility_declared": true
    }

Ces cinq booléens sont des **déclarations**, strictement booléennes, pas des preuves créées par le moteur. Le gel du catalogue avant observation (déjà présent) doit être déclaré. Si l'une manque, est fausse ou si le gel est faux, aucun certificat logique n'est délivré; le tableau de non-exclus reste calculé seulement sous les garanties directionnelles disponibles. Une invalidation de garantie observation empêche par exemple toute exclusion par cette mesure; une invalidation de l'enveloppe fait conserver la valeur Fast comme non évaluée; un souci de faisabilité conjointe garde L vide. Un paquet not_established, une mesure future ou une résolution non déclarée ne crée pas de témoin. L'implémentation choisit volontairement le blocage global des certificats même si certaines exclusions restent utilisables marginalement; les diagnostics de disjonction et le statut de support restent visibles.

Trois déclarations de prédiction :

    {"status":"declared_bound","provenance":"calcul exact dans le modèle","fidelity":"robust_exact","bounds":[1,2]}
    {"status":"declared_bound","provenance":"preuve d'enveloppe externe","fidelity":"fast_outer_envelope","bounds":[0,3]}
    {"status":"not_established","provenance":"non évalué","fidelity":"unexamined"}

Une prédiction robuste exacte peut apporter aussi outer_envelope={"provenance":"preuve","bounds":[0,3]}. Le moteur vérifie l'inclusion de la borne robuste dans l'enveloppe (fermée, arithmétique exacte décodée, sans tolérance ni arrondi silencieux); si non incluse, refus. Cela ne valide pas une enveloppe sur un état **non** raffiné ni n'élève un paquet Fast à témoin robuste. Les catégories sont des ensembles finis, inclusion également vérifiée. Les unités/estimands/backend des champs historiques ne sont jamais convertis implicitement.

Sorties nouvelles, opt-in uniquement :
- scope top-level CONDITIONAL_LOWER_UPPER_COMPATIBILITY_IN_DECLARED_FINITE_CATALOG
- certificate_contract normalisé avec liste de garanties bloquantes et flags de non-vérification physique;
- par vue finite_set_certificate : upper_non_excluded_ids_field = not_excluded_ids ; lower_witness_ids_field = fully_tested_compatible_ids ; counts ; état du support et inclusion conditionnelle. Les états exclus indiquent séparément les disjonctions Robust ou Fast.
- par question conditional_certificate : lower_labels, upper_labels, has_robust_compatible_witness, status, answer ou null ; physical_certification=false, causal_certification=false, posterior_probability=null.
- MC audit lower robust witness count, ids manqués et touchés, explicitement U n'est pas nécessairement E : les noms legacy n'impliquent pas que E aurait été énuméré.
- C10 candidat: acquisition proposée = comparaison de paires conditionnelles; pas de décision, coût, réalisation, indépendance instrumentale ou accès certifiés. Contrat bloqué => pas de comptes d'acquisition. Le rapport opt-in ne prétend pas conserver « exact compatibility » complète lorsque seules les bornes L/U sont connues.

Les budgets legacy restent 16 384 hypothèses, 128 coordonnées, 16 vues/questions, matrices/vues/résultats/paires bornés. Opt-in certificat : limite supplémentaire 131 072 cellules hypothèse×vue×question pour éviter dupliquer sans limite les projections; refus explicite, jamais un sous-échantillonnage silencieux.

## 3. Vérifications mathématiques et logicielles

Réserve externe de deux nouvelles familles analytiques, oscillation amortie signée et convolution spatiale signée, 30 mondes indépendants chacune ×48 hypothèses, deux capteurs/coordonnées par niveau. Fast = enveloppe analytique du terme omis, Robust = point déterministe. Observations bornées, labels conservés par question mécanisme/transport/acquisition/signe. Comparaison directe avec l'oracle complet exact en Fraction via trois stades : partial → raffinement partiel → Robust complet. Prévisions et modes d'évaluation gelés avant réserve. Pas un résultat empirique. Tous les ensembles L/E/U et projections sont confrontés à l'oracle, y compris stabilité du MC, ordre, et emboîtement de raffinement.
Sur les 1 200 questions locales/cumulées en état partial (60 mondes×5 vues×4 questions) : 
- 23 uniques conditionnelles avant raffinement complet (10 convolution,13 oscillation);
- 5 ambiguïtés démontrées par des témoins (convolution) ;
- 124 questions encore indéterminées;
- 1 048 sans témoin robuste compatible;
- aucune erreur face à l'oracle sous contrat. 
Ce nombre est descriptif du masque d'évaluation choisi; ni taux d'erreur réel ni généralité physique. Les contrôles synthétiques de gain extérieur montrent également qu'un singleton exact peut être faux physiquement si le contrat est violé, ce dont le logiciel ne prétend jamais garantir l'absence.

Le test exemple distingue deux questions : transport unique t1, mécanisme indéterminé, support opérationnel incomplet. Le MC ne modifie aucun ensemble. Cas sans témoin, ambiguïté, réfutation, joint non déclaré, scope, observation/outer invalides, gel, future/résolution, inclusions non valides numériques/catégorielles, NaN/overflow/duplication IDs/JSON, égalité fermée numérique (fraction décimale exacte distincte du float binaire), plafond spécifique. Le test réel passe par le CLI autonome isolé, API, H8/SVG et H8 quatre rôles conjoint. Échec des premiers fixtures H8 lié à un nom de fenêtre interdit historiquement (voir HARNESS_NOTE), pas à un nouveau calcul. Les résultats définitifs sont ceux des fixtures corrigés.

## 4. Reproductibilité et rétrocompatibilité

Tous les modules de construction sont des fichiers hors moteur destinés à reproduire, depuis le parent autorisé, **un seul fichier Python autonome**, sans couche installée ni dépendance à ces sources auxiliaires. Les rapports des campagnes et les générateurs analytiques de test demeurent séparés. Registres, textes théoriques, sections et scellement SHA-256 sont vérifiés. Les anciens tests sont rejoués contre le parent V3.6.0 : même catalogue legacy, mêmes 29 champs/diagnostics C8, H8 simple et joint sans nouvelle option, CLI, route de cap acquisition, hypothèses 11 520, mêmes résultats byte-exact de legacy inverse. Ancienne suite S94/S95 rejouée par adaptation des noms et versions seuls. S116 : 111 batteries intégrales identiques, 3 219 sorties 29 champs et 222 diagnostics C8, mêmes 64 TwoNN et 1 LevinaBickel en conflit.

La synthèse chiffrée des tests exécutés et leurs empreintes figure dans test_summary.json. Les résultats scientifiques de S119-F ne sont pas intégrés comme axiomes physiques. Le certificat n'est valide que si la totalité des hypothèses structurantes du catalogue, de l'observation et de l'existence conjointe est établie de façon externe. Aucun résultat de campagne embarqué.
